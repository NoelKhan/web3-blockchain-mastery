# Project: MEV Bot

> Build a searcher bot for MEV extraction

## ⚠️ Disclaimer

This is for **educational purposes only**. MEV extraction:

- Is highly competitive
- Requires significant capital
- Can lose money
- Has ethical considerations

## What is MEV?

```
┌────────────────────────────────────────────────────────────────┐
│              MAXIMAL EXTRACTABLE VALUE                          │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  MEV = Profit from reordering, inserting, or censoring         │
│        transactions within a block                              │
│                                                                 │
│  Types:                                                         │
│  ──────                                                         │
│  • Arbitrage: Price differences across DEXs                    │
│  • Liquidations: Undercollateralized positions                 │
│  • Sandwich: Front+backrun user swaps                          │
│  • JIT Liquidity: Just-in-time LP provision                    │
│                                                                 │
│  Players:                                                       │
│  ────────                                                       │
│  • Searchers: Find and execute MEV opportunities               │
│  • Builders: Construct blocks with MEV                         │
│  • Validators: Propose blocks                                   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Setup

```bash
mkdir mev-bot && cd mev-bot
npm init -y
npm install ethers @flashbots/ethers-provider-bundle dotenv ws
```

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                    MEV BOT ARCHITECTURE                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌───────────────┐                                             │
│  │   Mempool     │                                             │
│  │   Monitor     │                                             │
│  └───────┬───────┘                                             │
│          │                                                      │
│          ▼                                                      │
│  ┌───────────────┐     ┌───────────────┐                       │
│  │  Opportunity  │────►│   Simulator   │                       │
│  │   Detector    │     │   (Anvil)     │                       │
│  └───────────────┘     └───────┬───────┘                       │
│                                │                                │
│                                ▼                                │
│                        ┌───────────────┐                       │
│                        │   Flashbots   │                       │
│                        │   Bundle      │                       │
│                        └───────────────┘                       │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Simple Arbitrage Bot

```typescript
// src/arbitrage.ts
import { ethers } from "ethers";
import {
  FlashbotsBundleProvider,
  FlashbotsBundleResolution,
} from "@flashbots/ethers-provider-bundle";

const UNISWAP_V2_ROUTER = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D";
const SUSHISWAP_ROUTER = "0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F";

interface ArbitrageOpportunity {
  tokenIn: string;
  tokenOut: string;
  amountIn: bigint;
  expectedProfit: bigint;
  buyDex: string;
  sellDex: string;
}

async function findArbitrage(
  provider: ethers.Provider,
  tokenA: string,
  tokenB: string,
  amount: bigint
): Promise<ArbitrageOpportunity | null> {
  const routerABI = [
    "function getAmountsOut(uint amountIn, address[] path) view returns (uint[] amounts)",
  ];
  
  const uniswap = new ethers.Contract(UNISWAP_V2_ROUTER, routerABI, provider);
  const sushi = new ethers.Contract(SUSHISWAP_ROUTER, routerABI, provider);
  
  const path = [tokenA, tokenB];
  const reversePath = [tokenB, tokenA];
  
  try {
    // Get prices on both DEXs
    const [uniOut] = await uniswap.getAmountsOut(amount, path);
    const [sushiOut] = await sushi.getAmountsOut(amount, path);
    
    // Check Uni -> Sushi arbitrage
    const [sushiBack] = await sushi.getAmountsOut(uniOut, reversePath);
    const profitUniToSushi = sushiBack - amount;
    
    // Check Sushi -> Uni arbitrage
    const [uniBack] = await uniswap.getAmountsOut(sushiOut, reversePath);
    const profitSushiToUni = uniBack - amount;
    
    if (profitUniToSushi > 0n && profitUniToSushi > profitSushiToUni) {
      return {
        tokenIn: tokenA,
        tokenOut: tokenB,
        amountIn: amount,
        expectedProfit: profitUniToSushi,
        buyDex: UNISWAP_V2_ROUTER,
        sellDex: SUSHISWAP_ROUTER,
      };
    }
    
    if (profitSushiToUni > 0n) {
      return {
        tokenIn: tokenA,
        tokenOut: tokenB,
        amountIn: amount,
        expectedProfit: profitSushiToUni,
        buyDex: SUSHISWAP_ROUTER,
        sellDex: UNISWAP_V2_ROUTER,
      };
    }
    
    return null;
  } catch {
    return null;
  }
}
```

## Arbitrage Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

interface IUniswapV2Router {
    function swapExactTokensForTokens(
        uint amountIn,
        uint amountOutMin,
        address[] calldata path,
        address to,
        uint deadline
    ) external returns (uint[] memory amounts);
    
    function getAmountsOut(
        uint amountIn,
        address[] calldata path
    ) external view returns (uint[] memory amounts);
}

contract FlashArbitrage is Ownable {
    constructor() Ownable(msg.sender) {}
    
    /**
     * @notice Execute arbitrage between two DEXs
     */
    function executeArbitrage(
        address router1,
        address router2,
        address tokenIn,
        address tokenOut,
        uint256 amountIn,
        uint256 minProfit
    ) external onlyOwner {
        // Transfer tokens from owner
        IERC20(tokenIn).transferFrom(msg.sender, address(this), amountIn);
        
        // Approve router1
        IERC20(tokenIn).approve(router1, amountIn);
        
        // Swap on router1: tokenIn -> tokenOut
        address[] memory path1 = new address[](2);
        path1[0] = tokenIn;
        path1[1] = tokenOut;
        
        uint[] memory amounts1 = IUniswapV2Router(router1)
            .swapExactTokensForTokens(
                amountIn,
                0,
                path1,
                address(this),
                block.timestamp
            );
        
        uint256 tokenOutReceived = amounts1[1];
        
        // Approve router2
        IERC20(tokenOut).approve(router2, tokenOutReceived);
        
        // Swap on router2: tokenOut -> tokenIn
        address[] memory path2 = new address[](2);
        path2[0] = tokenOut;
        path2[1] = tokenIn;
        
        uint[] memory amounts2 = IUniswapV2Router(router2)
            .swapExactTokensForTokens(
                tokenOutReceived,
                amountIn + minProfit,
                path2,
                msg.sender,
                block.timestamp
            );
        
        // Profit goes to caller
    }
    
    /**
     * @notice Rescue stuck tokens
     */
    function rescue(address token) external onlyOwner {
        uint256 balance = IERC20(token).balanceOf(address(this));
        IERC20(token).transfer(owner(), balance);
    }
    
    receive() external payable {}
}
```

## Flashbots Integration

```typescript
// src/flashbots.ts
import { ethers } from "ethers";
import {
  FlashbotsBundleProvider,
  FlashbotsBundleResolution,
} from "@flashbots/ethers-provider-bundle";

async function submitBundle(
  provider: ethers.Provider,
  wallet: ethers.Wallet,
  arbitrageTx: ethers.TransactionRequest
) {
  // Connect to Flashbots
  const flashbotsProvider = await FlashbotsBundleProvider.create(
    provider,
    wallet,
    "https://relay.flashbots.net",
    "mainnet"
  );
  
  const blockNumber = await provider.getBlockNumber();
  const targetBlock = blockNumber + 1;
  
  // Create bundle
  const bundle = [
    {
      signer: wallet,
      transaction: arbitrageTx,
    },
  ];
  
  // Simulate bundle
  const simulation = await flashbotsProvider.simulate(bundle, targetBlock);
  
  if ("error" in simulation) {
    console.error("Simulation error:", simulation.error);
    return;
  }
  
  console.log("Simulation success:");
  console.log("Gas used:", simulation.totalGasUsed);
  console.log("Coinbase transfer:", simulation.coinbaseDiff);
  
  // Submit bundle
  const bundleSubmission = await flashbotsProvider.sendBundle(
    bundle,
    targetBlock
  );
  
  // Wait for inclusion
  const resolution = await bundleSubmission.wait();
  
  if (resolution === FlashbotsBundleResolution.BundleIncluded) {
    console.log("Bundle included in block", targetBlock);
  } else if (resolution === FlashbotsBundleResolution.BlockPassedWithoutInclusion) {
    console.log("Bundle not included");
  } else if (resolution === FlashbotsBundleResolution.AccountNonceTooHigh) {
    console.log("Nonce too high");
  }
}
```

## Mempool Monitoring

```typescript
// src/mempool.ts
import { WebSocket } from "ws";
import { ethers } from "ethers";

const UNISWAP_ROUTER = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D";

interface PendingSwap {
  hash: string;
  from: string;
  path: string[];
  amountIn: bigint;
  amountOutMin: bigint;
}

function decodeSwapTransaction(data: string): PendingSwap | null {
  const iface = new ethers.Interface([
    "function swapExactTokensForTokens(uint amountIn, uint amountOutMin, address[] path, address to, uint deadline)",
    "function swapExactETHForTokens(uint amountOutMin, address[] path, address to, uint deadline)",
    "function swapTokensForExactTokens(uint amountOut, uint amountInMax, address[] path, address to, uint deadline)",
  ]);
  
  try {
    const decoded = iface.parseTransaction({ data });
    
    if (decoded?.name === "swapExactTokensForTokens") {
      return {
        hash: "",
        from: "",
        path: decoded.args.path,
        amountIn: decoded.args.amountIn,
        amountOutMin: decoded.args.amountOutMin,
      };
    }
  } catch {
    return null;
  }
  
  return null;
}

async function monitorMempool(wsUrl: string) {
  const ws = new WebSocket(wsUrl);
  
  ws.on("open", () => {
    // Subscribe to pending transactions
    ws.send(
      JSON.stringify({
        jsonrpc: "2.0",
        id: 1,
        method: "eth_subscribe",
        params: ["newPendingTransactions"],
      })
    );
  });
  
  ws.on("message", async (data) => {
    const message = JSON.parse(data.toString());
    
    if (message.params?.result) {
      const txHash = message.params.result;
      
      // Fetch full transaction
      // Check if it's a swap on Uniswap
      // Look for arbitrage opportunity
    }
  });
}
```

## Profitability Calculation

```typescript
function calculateProfitability(
  grossProfit: bigint,
  gasUsed: bigint,
  gasPrice: bigint,
  priorityFee: bigint
): { netProfit: bigint; isProfitable: boolean } {
  const gasCost = gasUsed * (gasPrice + priorityFee);
  
  // Include Flashbots tip (e.g., 90% of profit)
  const flashbotsTip = (grossProfit * 90n) / 100n;
  
  const netProfit = grossProfit - gasCost - flashbotsTip;
  
  return {
    netProfit,
    isProfitable: netProfit > 0n,
  };
}
```

## Competition & Reality

```
┌────────────────────────────────────────────────────────────────┐
│                   MEV BOT REALITY CHECK                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  The Competition:                                               │
│  • Professional firms with PhDs                                │
│  • Millions in capital                                          │
│  • Custom hardware & colocated servers                         │
│  • Years of experience                                          │
│                                                                 │
│  Your Challenges:                                               │
│  • Latency (milliseconds matter)                               │
│  • Gas price estimation                                         │
│  • Failed transactions = lost gas                              │
│  • Smart contract bugs = lost funds                            │
│                                                                 │
│  Realistic Opportunities:                                       │
│  • Long-tail arbitrage (small profits)                         │
│  • New chain launches                                          │
│  • Novel MEV strategies                                         │
│  • Building infrastructure tools                                │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Resources

- [Flashbots Docs](https://docs.flashbots.net/)
- [MEV Explore](https://explore.flashbots.net/)
- [Paradigm MEV Research](https://www.paradigm.xyz/2020/08/ethereum-is-a-dark-forest)
- [Flashbots Protect](https://protect.flashbots.net/) - Submit txs privately
