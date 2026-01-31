# Uniswap Deep Dive

> Understanding the world's most popular DEX

## Learning Objectives

- Understand AMM mechanics
- Learn the constant product formula
- Master liquidity provision
- Understand price impact and slippage
- Implement swaps programmatically

---

## 1. AMM Fundamentals

### Constant Product Market Maker

```
┌─────────────────────────────────────────────────────────────────┐
│              CONSTANT PRODUCT FORMULA                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│                     x × y = k                                    │
│                                                                  │
│  Where:                                                          │
│  • x = reserve of token A                                        │
│  • y = reserve of token B                                        │
│  • k = constant (invariant)                                      │
│                                                                  │
│                                                                  │
│  EXAMPLE POOL: ETH/USDC                                          │
│  ─────────────────────────                                       │
│  Initial: 100 ETH × 200,000 USDC = 20,000,000                    │
│                                                                  │
│  Price: 200,000 / 100 = 2,000 USDC per ETH                       │
│                                                                  │
│                                                                  │
│  SWAP: Buy 10 ETH                                                │
│  ─────────────────────                                           │
│  New ETH reserve = 100 - 10 = 90                                 │
│  Required USDC = k / new_eth = 20,000,000 / 90 = 222,222         │
│  USDC to pay = 222,222 - 200,000 = 22,222 USDC                   │
│                                                                  │
│  Effective price: 22,222 / 10 = 2,222 USDC per ETH               │
│  Price impact: 11.1%                                             │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Price Curve Visualization

```
┌─────────────────────────────────────────────────────────────────┐
│              BONDING CURVE: x × y = k                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Token B (USDC)                                                  │
│       │                                                          │
│  400k │╲                                                         │
│       │ ╲                                                        │
│       │  ╲                                                       │
│  300k │   ╲                                                      │
│       │    ╲                                                     │
│       │     ╲                                                    │
│  200k │      ●──────────────  ← Current price point              │
│       │       ╲                                                  │
│       │        ╲                                                 │
│  100k │         ╲                                                │
│       │          ╲                                               │
│       │           ╲____                                          │
│     0 └─────────────────────────────▶ Token A (ETH)              │
│         0   50  100  150  200  250                               │
│                                                                  │
│  KEY INSIGHT:                                                    │
│  • Curve never touches axes (infinite liquidity)                 │
│  • Larger trades = more price impact                             │
│  • Price = slope of tangent line at current point                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Uniswap Versions

```
┌─────────────────────────────────────────────────────────────────┐
│              UNISWAP VERSION COMPARISON                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  UNISWAP V2                                                      │
│  ──────────                                                      │
│  • Simple x*y=k formula                                          │
│  • Fixed 0.3% fee (all to LPs)                                   │
│  • Full range liquidity                                          │
│  • ERC20 LP tokens                                               │
│                                                                  │
│  UNISWAP V3                                                      │
│  ──────────                                                      │
│  • Concentrated liquidity                                        │
│  • Multiple fee tiers (0.01%, 0.05%, 0.3%, 1%)                   │
│  • NFT LP positions                                              │
│  • Much higher capital efficiency                                │
│                                                                  │
│  UNISWAP V4 (Latest)                                             │
│  ────────────────────                                            │
│  • Hooks (custom logic)                                          │
│  • Singleton architecture                                        │
│  • Flash accounting                                              │
│  • Native ETH support                                            │
│  • Dynamic fees                                                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Uniswap V2 Deep Dive

### Core Contracts

```solidity
// Simplified Uniswap V2 Pair
contract UniswapV2Pair {
    address public token0;
    address public token1;
    
    uint112 private reserve0;
    uint112 private reserve1;
    uint32 private blockTimestampLast;
    
    uint public kLast; // reserve0 * reserve1, as of last liquidity event
    
    uint public constant MINIMUM_LIQUIDITY = 10**3;
    
    // Get reserves
    function getReserves() public view returns (
        uint112 _reserve0,
        uint112 _reserve1,
        uint32 _blockTimestampLast
    ) {
        _reserve0 = reserve0;
        _reserve1 = reserve1;
        _blockTimestampLast = blockTimestampLast;
    }
    
    // Swap tokens
    function swap(
        uint amount0Out,
        uint amount1Out,
        address to,
        bytes calldata data
    ) external {
        require(amount0Out > 0 || amount1Out > 0, "INSUFFICIENT_OUTPUT");
        
        (uint112 _reserve0, uint112 _reserve1,) = getReserves();
        require(amount0Out < _reserve0 && amount1Out < _reserve1, "INSUFFICIENT_LIQUIDITY");
        
        // Optimistically transfer tokens out
        if (amount0Out > 0) IERC20(token0).transfer(to, amount0Out);
        if (amount1Out > 0) IERC20(token1).transfer(to, amount1Out);
        
        // Flash swap callback
        if (data.length > 0) {
            IUniswapV2Callee(to).uniswapV2Call(msg.sender, amount0Out, amount1Out, data);
        }
        
        // Get new balances
        uint balance0 = IERC20(token0).balanceOf(address(this));
        uint balance1 = IERC20(token1).balanceOf(address(this));
        
        // Calculate amounts in
        uint amount0In = balance0 > _reserve0 - amount0Out 
            ? balance0 - (_reserve0 - amount0Out) : 0;
        uint amount1In = balance1 > _reserve1 - amount1Out 
            ? balance1 - (_reserve1 - amount1Out) : 0;
        
        require(amount0In > 0 || amount1In > 0, "INSUFFICIENT_INPUT");
        
        // Verify k invariant (with 0.3% fee)
        uint balance0Adjusted = balance0 * 1000 - amount0In * 3;
        uint balance1Adjusted = balance1 * 1000 - amount1In * 3;
        require(
            balance0Adjusted * balance1Adjusted >= uint(_reserve0) * _reserve1 * 1000**2,
            "K"
        );
        
        // Update reserves
        _update(balance0, balance1, _reserve0, _reserve1);
    }
}
```

### Swap Calculation

```javascript
// Calculate output amount for a swap
function getAmountOut(amountIn, reserveIn, reserveOut) {
    const amountInWithFee = amountIn * 997n; // 0.3% fee
    const numerator = amountInWithFee * reserveOut;
    const denominator = reserveIn * 1000n + amountInWithFee;
    return numerator / denominator;
}

// Calculate input amount for desired output
function getAmountIn(amountOut, reserveIn, reserveOut) {
    const numerator = reserveIn * amountOut * 1000n;
    const denominator = (reserveOut - amountOut) * 997n;
    return numerator / denominator + 1n;
}

// Calculate price impact
function getPriceImpact(amountIn, reserveIn, reserveOut) {
    const amountOut = getAmountOut(amountIn, reserveIn, reserveOut);
    const spotPrice = reserveOut / reserveIn;
    const executionPrice = amountOut / amountIn;
    return (spotPrice - executionPrice) / spotPrice;
}
```

---

## 4. Interacting with Uniswap

### Ethers.js Integration

```javascript
const { ethers } = require('ethers');

// Uniswap V2 Router ABI (partial)
const ROUTER_ABI = [
    "function getAmountsOut(uint amountIn, address[] calldata path) external view returns (uint[] memory amounts)",
    "function swapExactTokensForTokens(uint amountIn, uint amountOutMin, address[] calldata path, address to, uint deadline) external returns (uint[] memory amounts)",
    "function swapExactETHForTokens(uint amountOutMin, address[] calldata path, address to, uint deadline) external payable returns (uint[] memory amounts)",
    "function addLiquidity(address tokenA, address tokenB, uint amountADesired, uint amountBDesired, uint amountAMin, uint amountBMin, address to, uint deadline) external returns (uint amountA, uint amountB, uint liquidity)"
];

// Contract addresses (Ethereum mainnet)
const UNISWAP_V2_ROUTER = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D";
const WETH = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2";
const USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48";

async function swapExample() {
    const provider = new ethers.JsonRpcProvider(process.env.RPC_URL);
    const wallet = new ethers.Wallet(process.env.PRIVATE_KEY, provider);
    
    const router = new ethers.Contract(UNISWAP_V2_ROUTER, ROUTER_ABI, wallet);
    
    // Get quote
    const amountIn = ethers.parseEther("1"); // 1 ETH
    const path = [WETH, USDC];
    
    const amounts = await router.getAmountsOut(amountIn, path);
    console.log(`1 ETH = ${ethers.formatUnits(amounts[1], 6)} USDC`);
    
    // Execute swap
    const amountOutMin = amounts[1] * 99n / 100n; // 1% slippage
    const deadline = Math.floor(Date.now() / 1000) + 60 * 20; // 20 minutes
    
    const tx = await router.swapExactETHForTokens(
        amountOutMin,
        path,
        wallet.address,
        deadline,
        { value: amountIn }
    );
    
    console.log("Swap tx:", tx.hash);
    await tx.wait();
    console.log("Swap confirmed!");
}
```

### Uniswap V3 Swap

```javascript
const { ethers } = require('ethers');

// Uniswap V3 SwapRouter ABI
const SWAP_ROUTER_ABI = [
    "function exactInputSingle((address tokenIn, address tokenOut, uint24 fee, address recipient, uint256 deadline, uint256 amountIn, uint256 amountOutMinimum, uint160 sqrtPriceLimitX96)) external payable returns (uint256 amountOut)"
];

const UNISWAP_V3_ROUTER = "0xE592427A0AEce92De3Edee1F18E0157C05861564";

async function swapV3() {
    const provider = new ethers.JsonRpcProvider(process.env.RPC_URL);
    const wallet = new ethers.Wallet(process.env.PRIVATE_KEY, provider);
    
    const router = new ethers.Contract(UNISWAP_V3_ROUTER, SWAP_ROUTER_ABI, wallet);
    
    // Approve token first
    const tokenIn = WETH;
    const tokenContract = new ethers.Contract(tokenIn, ["function approve(address,uint256)"], wallet);
    await tokenContract.approve(UNISWAP_V3_ROUTER, ethers.MaxUint256);
    
    // Swap parameters
    const params = {
        tokenIn: WETH,
        tokenOut: USDC,
        fee: 3000, // 0.3% pool
        recipient: wallet.address,
        deadline: Math.floor(Date.now() / 1000) + 60 * 20,
        amountIn: ethers.parseEther("1"),
        amountOutMinimum: 0, // Set properly in production!
        sqrtPriceLimitX96: 0
    };
    
    const tx = await router.exactInputSingle(params);
    console.log("V3 Swap tx:", tx.hash);
}
```

---

## 5. Liquidity Provision

### Adding Liquidity

```javascript
async function addLiquidity() {
    const router = new ethers.Contract(UNISWAP_V2_ROUTER, ROUTER_ABI, wallet);
    
    const tokenA = WETH;
    const tokenB = USDC;
    const amountADesired = ethers.parseEther("1");
    const amountBDesired = ethers.parseUnits("2000", 6);
    
    // Approve tokens
    await approveToken(tokenA, UNISWAP_V2_ROUTER, amountADesired);
    await approveToken(tokenB, UNISWAP_V2_ROUTER, amountBDesired);
    
    // Add liquidity
    const tx = await router.addLiquidity(
        tokenA,
        tokenB,
        amountADesired,
        amountBDesired,
        amountADesired * 99n / 100n, // 1% slippage
        amountBDesired * 99n / 100n,
        wallet.address,
        Math.floor(Date.now() / 1000) + 60 * 20
    );
    
    const receipt = await tx.wait();
    console.log("Liquidity added:", receipt.transactionHash);
}
```

### Impermanent Loss Calculator

```javascript
function calculateImpermanentLoss(priceChange) {
    // priceChange = new_price / original_price
    // IL = 2 * sqrt(priceChange) / (1 + priceChange) - 1
    
    const sqrtPrice = Math.sqrt(priceChange);
    const il = (2 * sqrtPrice) / (1 + priceChange) - 1;
    
    return il;
}

// Example
const scenarios = [0.5, 0.75, 1.25, 1.5, 2, 3, 4];
console.log("Price Change | IL Loss");
scenarios.forEach(change => {
    const il = calculateImpermanentLoss(change);
    console.log(`${change}x         | ${(il * 100).toFixed(2)}%`);
});

// Output:
// 0.5x  | -5.72%
// 0.75x | -1.03%
// 1.25x | -0.62%
// 1.5x  | -2.02%
// 2x    | -5.72%
// 3x    | -13.40%
// 4x    | -20.00%
```

---

## 6. Flash Swaps

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@uniswap/v2-core/contracts/interfaces/IUniswapV2Callee.sol";
import "@uniswap/v2-core/contracts/interfaces/IUniswapV2Pair.sol";

contract FlashSwapExample is IUniswapV2Callee {
    address public immutable pair;
    address public immutable token0;
    address public immutable token1;
    
    constructor(address _pair) {
        pair = _pair;
        token0 = IUniswapV2Pair(_pair).token0();
        token1 = IUniswapV2Pair(_pair).token1();
    }
    
    // Initiate flash swap
    function flashSwap(uint256 amount0Out, uint256 amount1Out) external {
        // Request tokens with callback
        IUniswapV2Pair(pair).swap(
            amount0Out,
            amount1Out,
            address(this),
            bytes("flash") // Non-empty data triggers callback
        );
    }
    
    // Callback function - called by pair during swap
    function uniswapV2Call(
        address sender,
        uint256 amount0,
        uint256 amount1,
        bytes calldata data
    ) external override {
        require(msg.sender == pair, "Not pair");
        require(sender == address(this), "Not sender");
        
        // We have the tokens now!
        // Do arbitrage, liquidation, etc.
        
        // Calculate repayment (borrowed + 0.3% fee)
        uint256 fee = 3; // 0.3%
        uint256 amountToRepay;
        
        if (amount0 > 0) {
            amountToRepay = amount0 + (amount0 * fee / 997) + 1;
            IERC20(token0).transfer(pair, amountToRepay);
        }
        if (amount1 > 0) {
            amountToRepay = amount1 + (amount1 * fee / 997) + 1;
            IERC20(token1).transfer(pair, amountToRepay);
        }
    }
}
```

---

## Self-Check Questions

1. How does x*y=k determine token prices?
2. What causes impermanent loss?
3. How do flash swaps work?
4. What's the difference between V2 and V3 liquidity?
5. How is the 0.3% fee applied?

---

**Next: [Aave Lending](../../lending/aave/aave_guide.md)**
