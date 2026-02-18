# MEV: Maximal Extractable Value

> Understanding MEV, front-running, and protection strategies

## What is MEV?

MEV is profit that can be extracted by reordering, including, or excluding transactions within a block.

```
┌────────────────────────────────────────────────────────────────┐
│                       MEV EXTRACTION                            │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  MEMPOOL (pending transactions)                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  🔍 Searcher Bot monitoring...                          │   │
│  │                                                          │   │
│  │  Tx A: Swap 10 ETH → USDC                               │   │
│  │  Tx B: User buys token                                  │   │
│  │  Tx C: Large DEX trade (will move price)                │   │
│  │                                                          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                      │
│                          ▼                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  BLOCK (ordered by builder)                              │   │
│  │                                                          │   │
│  │  1. 🤖 Bot: Buy token (front-run)                       │   │
│  │  2. 👤 Tx C: Large trade (price moves up)               │   │
│  │  3. 🤖 Bot: Sell token (back-run)                       │   │
│  │  4. 👤 Tx A, Tx B: Other transactions                   │   │
│  │                                                          │   │
│  │  Bot Profit: $500                                        │   │
│  │  User Loss: Higher price (slippage)                      │   │
│  │                                                          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## Types of MEV

### 1. Arbitrage

```
┌────────────────────────────────────────────────────────────────┐
│                      DEX ARBITRAGE                              │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Uniswap: 1 ETH = 2000 USDC                                    │
│  Sushiswap: 1 ETH = 2020 USDC                                  │
│                                                                 │
│  Opportunity:                                                   │
│  1. Buy 10 ETH on Uniswap for 20,000 USDC                      │
│  2. Sell 10 ETH on Sushiswap for 20,200 USDC                   │
│  3. Profit: 200 USDC - gas                                     │
│                                                                 │
│  This is "good" MEV - it aligns prices across DEXs             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### 2. Sandwich Attack

```
┌────────────────────────────────────────────────────────────────┐
│                    SANDWICH ATTACK                              │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  User submits: Buy 100 ETH worth of TOKEN                       │
│  (Large trade, will impact price)                               │
│                                                                 │
│  Attacker sees pending tx in mempool:                          │
│                                                                 │
│  Before user tx:                                                │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  1. 🔴 FRONT-RUN: Buy TOKEN (price: $1.00)              │   │
│  │     Cost: 50 ETH → 50 TOKEN                              │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  User tx executes:                                              │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  2. 👤 USER: Buy TOKEN (price moved to $1.05)           │   │
│  │     Gets less TOKEN than expected                        │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  After user tx:                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  3. 🔴 BACK-RUN: Sell TOKEN (price: $1.10)              │   │
│  │     50 TOKEN → 55 ETH                                    │   │
│  │     Profit: 5 ETH                                        │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### 3. Liquidation

```
┌────────────────────────────────────────────────────────────────┐
│                   LIQUIDATION MEV                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Aave Position:                                                 │
│  Collateral: 10 ETH ($20,000)                                  │
│  Debt: 15,000 USDC                                             │
│  Health Factor: 1.11                                           │
│                                                                 │
│  ETH drops 15%:                                                 │
│  Collateral: 10 ETH ($17,000)                                  │
│  Health Factor: 0.94 ← LIQUIDATABLE                            │
│                                                                 │
│  Liquidator:                                                    │
│  1. Repay up to 7,500 USDC (50% of debt)                       │
│  2. Receive: 7,500 / 1,700 × 1.05 = 4.63 ETH                   │
│     (includes 5% liquidation bonus)                             │
│  3. Profit: 0.22 ETH ($374)                                    │
│                                                                 │
│  Competition: Multiple bots race to liquidate                   │
│  Solution: Use flashbots to avoid failed txs                   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## MEV Infrastructure

### Flashbots

```
┌────────────────────────────────────────────────────────────────┐
│                   FLASHBOTS ARCHITECTURE                        │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Traditional Flow:                                              │
│  User → Public Mempool → All Nodes → Block Proposer            │
│         (everyone sees)                                         │
│                                                                 │
│  Flashbots Flow:                                                │
│  User → Flashbots Relay → Block Builders → Block Proposer      │
│         (private, no front-running)                             │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  BUNDLE                                                  │   │
│  │  • Atomic: all txs succeed or all fail                  │   │
│  │  • Private: not visible in mempool                      │   │
│  │  • No failed txs: only pay gas if successful            │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  Key Benefits:                                                  │
│  • Searchers: Submit bundles privately                         │
│  • Users: Protect from sandwich attacks                        │
│  • Validators: Receive MEV tips                                │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Using Flashbots Protect

```typescript
import { ethers } from 'ethers';

// Flashbots Protect RPC (routes through private mempool)
const FLASHBOTS_RPC = 'https://rpc.flashbots.net';

async function sendProtectedTransaction(wallet: ethers.Wallet) {
  // Connect to Flashbots Protect
  const provider = new ethers.JsonRpcProvider(FLASHBOTS_RPC);
  const connectedWallet = wallet.connect(provider);
  
  // Send transaction (will not be visible in public mempool)
  const tx = await connectedWallet.sendTransaction({
    to: '0xRecipient...',
    value: ethers.parseEther('1.0'),
    // Flashbots ignores maxPriorityFeePerGas (no tips to validators)
    maxFeePerGas: ethers.parseUnits('100', 'gwei'),
    maxPriorityFeePerGas: 0n, // Can be 0 for Flashbots
  });
  
  console.log('Transaction sent via Flashbots Protect');
  console.log('Hash:', tx.hash);
  
  // Wait for confirmation
  const receipt = await tx.wait();
  console.log('Confirmed in block:', receipt?.blockNumber);
}

// Add Flashbots RPC to MetaMask:
// Network Name: Flashbots Protect
// RPC URL: https://rpc.flashbots.net
// Chain ID: 1
// Symbol: ETH
```

### Submitting MEV Bundles

```typescript
import { FlashbotsBundleProvider } from '@flashbots/ethers-provider-bundle';
import { ethers } from 'ethers';

async function submitBundle() {
  const provider = new ethers.JsonRpcProvider('https://mainnet.infura.io/v3/KEY');
  const authSigner = ethers.Wallet.createRandom(); // For signing bundles
  
  const flashbotsProvider = await FlashbotsBundleProvider.create(
    provider,
    authSigner,
    'https://relay.flashbots.net',
  );
  
  const wallet = new ethers.Wallet('PRIVATE_KEY', provider);
  
  // Build bundle
  const blockNumber = await provider.getBlockNumber();
  const targetBlock = blockNumber + 1;
  
  const bundle = [
    {
      signer: wallet,
      transaction: {
        to: '0xTarget...',
        value: ethers.parseEther('0.1'),
        gasLimit: 21000n,
        maxFeePerGas: ethers.parseUnits('50', 'gwei'),
        maxPriorityFeePerGas: ethers.parseUnits('3', 'gwei'),
        chainId: 1,
      },
    },
    // Add more transactions to bundle
  ];
  
  // Simulate bundle
  const simulation = await flashbotsProvider.simulate(bundle, targetBlock);
  
  if ('error' in simulation) {
    console.log('Simulation error:', simulation.error);
    return;
  }
  
  console.log('Simulation successful');
  console.log('Gas used:', simulation.totalGasUsed);
  
  // Submit bundle
  const bundleSubmission = await flashbotsProvider.sendBundle(bundle, targetBlock);
  
  const resolution = await bundleSubmission.wait();
  
  if (resolution === 0) {
    console.log('Bundle included!');
  } else if (resolution === 1) {
    console.log('Bundle not included (block passed)');
  } else {
    console.log('Nonce too high');
  }
}
```

---

## Protection Strategies

### For Users

```typescript
// 1. Use Flashbots Protect RPC
const protectedProvider = new ethers.JsonRpcProvider('https://rpc.flashbots.net');

// 2. Set tight slippage tolerance
const minAmountOut = expectedAmount * 995n / 1000n; // 0.5% slippage

// 3. Use private transaction services
// - Flashbots Protect
// - MEV Blocker (by CoW Protocol)
// - Merkle
```

### For Protocols

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title MEVProtection
 * @notice Patterns to reduce MEV extraction
 */
contract MEVProtection {
    // 1. COMMIT-REVEAL SCHEME
    // Users commit hash first, reveal later
    
    mapping(address => bytes32) public commitments;
    mapping(address => uint256) public commitBlock;
    uint256 public constant REVEAL_DELAY = 2; // blocks
    
    function commit(bytes32 hash) external {
        commitments[msg.sender] = hash;
        commitBlock[msg.sender] = block.number;
    }
    
    function reveal(uint256 amount, bytes32 salt) external {
        require(
            block.number >= commitBlock[msg.sender] + REVEAL_DELAY,
            "Too early"
        );
        require(
            keccak256(abi.encodePacked(amount, salt)) == commitments[msg.sender],
            "Invalid reveal"
        );
        
        // Execute action with `amount`
        delete commitments[msg.sender];
    }
    
    // 2. BATCH AUCTIONS
    // Collect orders, execute at uniform price
    
    struct Order {
        address user;
        uint256 amount;
        bool isBuy;
    }
    
    Order[] public orders;
    uint256 public batchEndTime;
    
    function submitOrder(uint256 amount, bool isBuy) external {
        require(block.timestamp < batchEndTime, "Batch closed");
        orders.push(Order(msg.sender, amount, isBuy));
    }
    
    function settleBatch() external {
        require(block.timestamp >= batchEndTime, "Batch not ended");
        
        // Calculate clearing price
        // Execute all orders at same price
        // No front-running possible
    }
    
    // 3. TIME-WEIGHTED AVERAGE PRICE (TWAP)
    // Execute large orders over time
    
    struct TWAPOrder {
        uint256 totalAmount;
        uint256 executedAmount;
        uint256 startTime;
        uint256 duration;
        uint256 interval;
        uint256 lastExecution;
    }
    
    function executeTWAPChunk(TWAPOrder storage order) internal {
        require(
            block.timestamp >= order.lastExecution + order.interval,
            "Too soon"
        );
        
        uint256 elapsed = block.timestamp - order.startTime;
        uint256 targetExecuted = (order.totalAmount * elapsed) / order.duration;
        uint256 toExecute = targetExecuted - order.executedAmount;
        
        // Execute `toExecute` amount
        order.executedAmount += toExecute;
        order.lastExecution = block.timestamp;
    }
}
```

---

## MEV Supply Chain (Post-Merge)

```
┌────────────────────────────────────────────────────────────────┐
│                  PBS: PROPOSER-BUILDER SEPARATION               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. SEARCHERS                                                   │
│     Find MEV opportunities                                      │
│     Submit bundles to builders                                  │
│     │                                                           │
│     ▼                                                           │
│  2. BLOCK BUILDERS                                              │
│     Aggregate bundles + public txs                              │
│     Build most profitable block                                 │
│     Bid for block space                                         │
│     │                                                           │
│     ▼                                                           │
│  3. MEV-BOOST RELAY                                             │
│     Escrow service between builders & proposers                 │
│     Ensures builders can't steal                                │
│     │                                                           │
│     ▼                                                           │
│  4. VALIDATORS (PROPOSERS)                                      │
│     Accept highest bid                                          │
│     Propose winning block                                       │
│     Receive payment                                             │
│                                                                 │
│  ┌──────────────────────────────────────────────────────┐      │
│  │ MEV Distribution:                                     │      │
│  │ • Searchers: Keep profit above bid                   │      │
│  │ • Builders: Small margin                             │      │
│  │ • Validators: Majority of MEV as tips               │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## Resources

### Tools

- [Flashbots](https://docs.flashbots.net/) - MEV protection & extraction
- [MEV-Boost](https://github.com/flashbots/mev-boost) - PBS implementation
- [Eigenphi](https://eigenphi.io/) - MEV data explorer
- [Zeromev](https://zeromev.org/) - MEV dashboard

### Reading

- [Flashbots Research](https://writings.flashbots.net/)
- [MEV Wiki](https://www.mev.wiki/)
- [Paradigm MEV Research](https://www.paradigm.xyz/writing)

---

## Self-Check Questions

1. What's the difference between "good" MEV (arbitrage) and "bad" MEV (sandwich)?
2. How does Flashbots Protect prevent front-running?
3. Why can't you fully eliminate MEV?
4. How does PBS (Proposer-Builder Separation) work?
5. What's a commit-reveal scheme and when would you use it?
