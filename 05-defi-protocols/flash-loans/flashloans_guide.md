# Flash Loans Deep Dive

> Borrow millions with no collateral (if repaid in same transaction)

## How Flash Loans Work

```
┌────────────────────────────────────────────────────────────────┐
│                    FLASH LOAN FLOW                              │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  SINGLE TRANSACTION                                      │   │
│  │                                                          │   │
│  │  1. Request flash loan (borrow $10M)                    │   │
│  │                     │                                    │   │
│  │                     ▼                                    │   │
│  │  2. Pool transfers $10M to your contract               │   │
│  │                     │                                    │   │
│  │                     ▼                                    │   │
│  │  3. YOUR LOGIC EXECUTES                                 │   │
│  │     • Arbitrage between DEXs                            │   │
│  │     • Liquidate undercollateralized position            │   │
│  │     • Collateral swap                                    │   │
│  │                     │                                    │   │
│  │                     ▼                                    │   │
│  │  4. Repay $10M + fee (0.05-0.09%)                      │   │
│  │                     │                                    │   │
│  │                     ▼                                    │   │
│  │  5. Pool verifies repayment                             │   │
│  │     ✅ Repaid → Transaction succeeds                    │   │
│  │     ❌ Not repaid → Transaction REVERTS (nothing happens)│  │
│  │                                                          │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Aave V3 Flash Loans

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@aave/v3-core/contracts/flashloan/base/FlashLoanSimpleReceiverBase.sol";
import "@aave/v3-core/contracts/interfaces/IPoolAddressesProvider.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract AaveFlashLoan is FlashLoanSimpleReceiverBase {
    address public owner;
    
    constructor(address _provider) 
        FlashLoanSimpleReceiverBase(IPoolAddressesProvider(_provider)) 
    {
        owner = msg.sender;
    }
    
    /**
     * @notice Request a flash loan
     * @param asset Token to borrow
     * @param amount Amount to borrow
     */
    function requestFlashLoan(address asset, uint256 amount) external {
        require(msg.sender == owner, "Not owner");
        
        bytes memory params = "";  // Custom data to pass
        uint16 referralCode = 0;
        
        POOL.flashLoanSimple(
            address(this),  // Receiver
            asset,          // Asset to borrow
            amount,         // Amount
            params,         // Custom params
            referralCode
        );
    }
    
    /**
     * @notice Called by Aave after receiving funds
     * @dev Must repay loan + premium by end of function
     */
    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        address initiator,
        bytes calldata params
    ) external override returns (bool) {
        require(msg.sender == address(POOL), "Only pool");
        require(initiator == address(this), "Invalid initiator");
        
        // ═══════════════════════════════════════════════════════
        // YOUR ARBITRAGE/LIQUIDATION LOGIC HERE
        // ═══════════════════════════════════════════════════════
        
        // Example: You now have `amount` of `asset`
        // Do something profitable...
        
        // ═══════════════════════════════════════════════════════
        // REPAY LOAN
        // ═══════════════════════════════════════════════════════
        
        uint256 amountOwed = amount + premium;
        IERC20(asset).approve(address(POOL), amountOwed);
        
        return true;  // Must return true for success
    }
    
    // Withdraw profits
    function withdraw(address token) external {
        require(msg.sender == owner, "Not owner");
        uint256 balance = IERC20(token).balanceOf(address(this));
        IERC20(token).transfer(owner, balance);
    }
}
```

## Uniswap V3 Flash Loans

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@uniswap/v3-core/contracts/interfaces/IUniswapV3Pool.sol";
import "@uniswap/v3-core/contracts/interfaces/callback/IUniswapV3FlashCallback.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract UniswapFlashLoan is IUniswapV3FlashCallback {
    address public owner;
    
    struct FlashCallbackData {
        address token0;
        address token1;
        address pool;
    }
    
    constructor() {
        owner = msg.sender;
    }
    
    function initiateFlash(
        address pool,
        uint256 amount0,
        uint256 amount1
    ) external {
        require(msg.sender == owner, "Not owner");
        
        IUniswapV3Pool(pool).flash(
            address(this),
            amount0,
            amount1,
            abi.encode(FlashCallbackData({
                token0: IUniswapV3Pool(pool).token0(),
                token1: IUniswapV3Pool(pool).token1(),
                pool: pool
            }))
        );
    }
    
    function uniswapV3FlashCallback(
        uint256 fee0,
        uint256 fee1,
        bytes calldata data
    ) external override {
        FlashCallbackData memory decoded = abi.decode(data, (FlashCallbackData));
        require(msg.sender == decoded.pool, "Invalid caller");
        
        // ═══════════════════════════════════════════════════════
        // YOUR LOGIC HERE
        // You have the borrowed tokens
        // ═══════════════════════════════════════════════════════
        
        // Repay with fees
        if (fee0 > 0) {
            IERC20(decoded.token0).transfer(decoded.pool, fee0 + IERC20(decoded.token0).balanceOf(address(this)));
        }
        if (fee1 > 0) {
            IERC20(decoded.token1).transfer(decoded.pool, fee1 + IERC20(decoded.token1).balanceOf(address(this)));
        }
    }
}
```

## Arbitrage Example

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@aave/v3-core/contracts/flashloan/base/FlashLoanSimpleReceiverBase.sol";
import "@uniswap/v2-periphery/contracts/interfaces/IUniswapV2Router02.sol";

contract FlashArbitrage is FlashLoanSimpleReceiverBase {
    IUniswapV2Router02 public immutable dexA;  // e.g., Uniswap
    IUniswapV2Router02 public immutable dexB;  // e.g., Sushiswap
    
    constructor(
        address _provider,
        address _dexA,
        address _dexB
    ) FlashLoanSimpleReceiverBase(IPoolAddressesProvider(_provider)) {
        dexA = IUniswapV2Router02(_dexA);
        dexB = IUniswapV2Router02(_dexB);
    }
    
    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        address,
        bytes calldata params
    ) external override returns (bool) {
        require(msg.sender == address(POOL), "Only pool");
        
        (address tokenB, uint256 minProfit) = abi.decode(params, (address, uint256));
        
        // Step 1: Swap on DEX A (asset → tokenB)
        address[] memory pathA = new address[](2);
        pathA[0] = asset;
        pathA[1] = tokenB;
        
        IERC20(asset).approve(address(dexA), amount);
        uint256[] memory amountsA = dexA.swapExactTokensForTokens(
            amount,
            0,
            pathA,
            address(this),
            block.timestamp
        );
        
        // Step 2: Swap back on DEX B (tokenB → asset)
        address[] memory pathB = new address[](2);
        pathB[0] = tokenB;
        pathB[1] = asset;
        
        IERC20(tokenB).approve(address(dexB), amountsA[1]);
        uint256[] memory amountsB = dexB.swapExactTokensForTokens(
            amountsA[1],
            0,
            pathB,
            address(this),
            block.timestamp
        );
        
        // Verify profit
        uint256 amountOwed = amount + premium;
        require(amountsB[1] >= amountOwed + minProfit, "Not profitable");
        
        // Repay
        IERC20(asset).approve(address(POOL), amountOwed);
        
        return true;
    }
}
```

## Use Cases

```
┌────────────────────────────────────────────────────────────────┐
│                    FLASH LOAN USE CASES                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. ARBITRAGE                                                   │
│     Buy low on DEX A, sell high on DEX B                       │
│     Profit: Price difference - gas - flash fee                 │
│                                                                 │
│  2. LIQUIDATIONS                                                │
│     Borrow funds to liquidate underwater position              │
│     Receive collateral at discount                             │
│     Repay flash loan, keep profit                              │
│                                                                 │
│  3. COLLATERAL SWAP                                             │
│     Change collateral type without closing position            │
│     Flash loan → repay debt → withdraw collateral A            │
│     → swap to collateral B → redeposit → borrow → repay flash │
│                                                                 │
│  4. SELF-LIQUIDATION                                            │
│     Close your own undercollateralized position                │
│     Avoid liquidation penalty                                   │
│                                                                 │
│  5. LEVERAGE                                                    │
│     Flash loan → deposit → borrow → deposit → ...              │
│     Build leveraged position in one tx                         │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Flash Loan Providers

| Provider | Fee | Max Amount |
|----------|-----|------------|
| Aave V3 | 0.05% | Pool liquidity |
| Uniswap V3 | Pool fee (0.05-1%) | Pool liquidity |
| dYdX | Free | Pool liquidity |
| Balancer | 0% (protocol fee) | Pool liquidity |
| Maker | 0% | DAI in surplus |

## Security Considerations

```solidity
// ⚠️ Flash loan attacks are common!

// 1. Price manipulation
// Attacker: Flash loan → manipulate price → exploit protocol → repay

// 2. Reentrancy via flash loans
// Attacker: Flash loan triggers callback → reenter vulnerable function

// 3. Protection
contract Protected {
    bool private locked;
    
    modifier noFlashLoan() {
        require(!locked, "Flash loan detected");
        locked = true;
        _;
        locked = false;
    }
    
    // Use TWAP oracles instead of spot prices
    // Add time delays for large operations
}
```

## Testing Flash Loans

```typescript
import { ethers } from "hardhat";

describe("Flash Loan", function () {
  it("Should execute arbitrage", async function () {
    // Fork mainnet
    await hre.network.provider.request({
      method: "hardhat_reset",
      params: [{
        forking: {
          jsonRpcUrl: process.env.MAINNET_RPC,
          blockNumber: 18000000,
        },
      }],
    });
    
    // Deploy arbitrage contract
    const Arb = await ethers.getContractFactory("FlashArbitrage");
    const arb = await Arb.deploy(
      AAVE_POOL_PROVIDER,
      UNISWAP_ROUTER,
      SUSHI_ROUTER
    );
    
    // Execute (will revert if not profitable)
    await arb.requestFlashLoan(USDC, ethers.parseUnits("1000000", 6));
  });
});
```
