# DeFi Lending Protocols: Aave & Compound

> Understanding and integrating with decentralized lending

## How Lending Protocols Work

```
┌────────────────────────────────────────────────────────────────┐
│                  LENDING PROTOCOL ARCHITECTURE                  │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  SUPPLIERS                        BORROWERS                     │
│  ─────────                        ─────────                     │
│  ┌─────────────┐                  ┌─────────────┐               │
│  │  Deposit    │                  │  Provide    │               │
│  │  Assets     │                  │  Collateral │               │
│  └──────┬──────┘                  └──────┬──────┘               │
│         │                                │                      │
│         ▼                                ▼                      │
│  ┌──────────────────────────────────────────────────────┐      │
│  │                  LENDING POOL                         │      │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐              │      │
│  │  │  USDC   │  │  ETH    │  │  WBTC   │   ...        │      │
│  │  │  Pool   │  │  Pool   │  │  Pool   │              │      │
│  │  └─────────┘  └─────────┘  └─────────┘              │      │
│  │                                                       │      │
│  │  Interest Rate Model (based on utilization)          │      │
│  └──────────────────────────────────────────────────────┘      │
│         │                                │                      │
│         ▼                                ▼                      │
│  ┌─────────────┐                  ┌─────────────┐               │
│  │  Receive    │                  │  Borrow     │               │
│  │  Interest   │                  │  Assets     │               │
│  │  (aTokens)  │                  │  (pay int.) │               │
│  └─────────────┘                  └─────────────┘               │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## Interest Rate Model

```
┌────────────────────────────────────────────────────────────────┐
│                    UTILIZATION RATE CURVE                       │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Interest                                                       │
│  Rate %                                                         │
│    │                                              ╱             │
│ 80%│                                            ╱               │
│    │                                          ╱                 │
│ 60%│                                        ╱                   │
│    │                                      ╱                     │
│ 40%│                              ┌─────╱ Kink (80% util)       │
│    │                             ╱                              │
│ 20%│                          ╱                                 │
│    │                       ╱                                    │
│  5%│──────────────────────                                      │
│    │                                                            │
│    └────────────────────────────────────────────────────────    │
│         0%       25%      50%      80%     100%                 │
│                     Utilization Rate                            │
│                                                                 │
│  Utilization = Borrows / (Deposits + Borrows)                  │
│                                                                 │
│  Below kink: Gradual rate increase                             │
│  Above kink: Sharp rate increase (incentivize deposits)        │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Interest Rate Formula

```
Base Rate = 2%
Slope 1 = 4% (below kink)
Slope 2 = 75% (above kink)
Kink = 80%

If utilization <= 80%:
  Rate = Base + (Utilization × Slope1)
  Rate = 2% + (Utilization × 4%)

If utilization > 80%:
  Rate = Base + (Kink × Slope1) + ((Utilization - Kink) × Slope2)
  Rate = 2% + (80% × 4%) + ((Utilization - 80%) × 75%)

Example at 90% utilization:
  Rate = 2% + 3.2% + (10% × 75%) = 12.7%
```

---

## Aave V3

### Key Concepts

```
┌────────────────────────────────────────────────────────────────┐
│                       AAVE V3 FEATURES                          │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  aTokens (Interest-Bearing)                                     │
│  ──────────────────────────                                     │
│  • 1:1 pegged to underlying                                     │
│  • Balance increases over time (rebasing)                       │
│  • aUSDC, aETH, aWBTC, etc.                                    │
│                                                                 │
│  Variable Debt Tokens                                           │
│  ────────────────────                                           │
│  • Track borrowed amount + accrued interest                     │
│  • variableDebtUSDC, variableDebtETH, etc.                     │
│                                                                 │
│  E-Mode (Efficiency Mode)                                       │
│  ────────────────────────                                       │
│  • Higher LTV for correlated assets                            │
│  • ETH/stETH pair: up to 97% LTV                               │
│  • Stablecoin pairs: up to 97% LTV                             │
│                                                                 │
│  Isolation Mode                                                 │
│  ──────────────                                                 │
│  • New/risky assets can only borrow specific stablecoins       │
│  • Limited debt ceiling                                         │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Aave Integration

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {IPool} from "@aave/v3-core/contracts/interfaces/IPool.sol";
import {IPoolAddressesProvider} from "@aave/v3-core/contracts/interfaces/IPoolAddressesProvider.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract AaveIntegration {
    IPoolAddressesProvider public immutable ADDRESSES_PROVIDER;
    IPool public immutable POOL;
    
    // Mainnet addresses
    address constant USDC = 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48;
    address constant WETH = 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2;
    
    constructor(address provider) {
        ADDRESSES_PROVIDER = IPoolAddressesProvider(provider);
        POOL = IPool(ADDRESSES_PROVIDER.getPool());
    }
    
    /**
     * @notice Supply assets to Aave
     * @param asset Token to supply
     * @param amount Amount to supply
     */
    function supply(address asset, uint256 amount) external {
        IERC20(asset).transferFrom(msg.sender, address(this), amount);
        IERC20(asset).approve(address(POOL), amount);
        
        // Supply to Aave, receive aTokens
        POOL.supply(
            asset,
            amount,
            msg.sender,  // onBehalfOf - who receives aTokens
            0            // referralCode
        );
    }
    
    /**
     * @notice Withdraw assets from Aave
     * @param asset Token to withdraw
     * @param amount Amount to withdraw (type(uint256).max for all)
     */
    function withdraw(address asset, uint256 amount) external {
        // User must transfer aTokens to this contract first
        // Or this contract should hold user's aTokens
        
        POOL.withdraw(
            asset,
            amount,
            msg.sender  // to - who receives underlying
        );
    }
    
    /**
     * @notice Borrow assets from Aave
     * @param asset Token to borrow
     * @param amount Amount to borrow
     */
    function borrow(address asset, uint256 amount) external {
        POOL.borrow(
            asset,
            amount,
            2,           // interestRateMode: 2 = variable
            0,           // referralCode
            msg.sender   // onBehalfOf - who receives debt
        );
        
        // Transfer borrowed tokens to user
        IERC20(asset).transfer(msg.sender, amount);
    }
    
    /**
     * @notice Repay borrowed assets
     * @param asset Token to repay
     * @param amount Amount to repay (type(uint256).max for all)
     */
    function repay(address asset, uint256 amount) external {
        IERC20(asset).transferFrom(msg.sender, address(this), amount);
        IERC20(asset).approve(address(POOL), amount);
        
        POOL.repay(
            asset,
            amount,
            2,           // interestRateMode
            msg.sender   // onBehalfOf - whose debt to repay
        );
    }
    
    /**
     * @notice Get user's account data
     */
    function getUserData(address user) external view returns (
        uint256 totalCollateralBase,
        uint256 totalDebtBase,
        uint256 availableBorrowsBase,
        uint256 currentLiquidationThreshold,
        uint256 ltv,
        uint256 healthFactor
    ) {
        return POOL.getUserAccountData(user);
    }
}
```

### JavaScript Integration

```typescript
import { ethers } from 'ethers';

const POOL_ABI = [
  'function supply(address asset, uint256 amount, address onBehalfOf, uint16 referralCode)',
  'function withdraw(address asset, uint256 amount, address to) returns (uint256)',
  'function borrow(address asset, uint256 amount, uint256 interestRateMode, uint16 referralCode, address onBehalfOf)',
  'function repay(address asset, uint256 amount, uint256 interestRateMode, address onBehalfOf) returns (uint256)',
  'function getUserAccountData(address user) view returns (uint256 totalCollateralBase, uint256 totalDebtBase, uint256 availableBorrowsBase, uint256 currentLiquidationThreshold, uint256 ltv, uint256 healthFactor)',
];

const ERC20_ABI = [
  'function approve(address spender, uint256 amount) returns (bool)',
  'function balanceOf(address account) view returns (uint256)',
];

// Addresses (Ethereum mainnet)
const POOL_ADDRESS = '0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2';
const USDC = '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48';
const aUSDC = '0x98C23E9d8f34FEFb1B7BD6a91B7FF122F4e16F5c';

async function supplyToAave(signer: ethers.Signer, amount: bigint) {
  const pool = new ethers.Contract(POOL_ADDRESS, POOL_ABI, signer);
  const usdc = new ethers.Contract(USDC, ERC20_ABI, signer);
  
  // Approve Pool to spend USDC
  const approveTx = await usdc.approve(POOL_ADDRESS, amount);
  await approveTx.wait();
  
  // Supply USDC
  const supplyTx = await pool.supply(
    USDC,
    amount,
    await signer.getAddress(),
    0
  );
  await supplyTx.wait();
  
  console.log('Supplied', ethers.formatUnits(amount, 6), 'USDC to Aave');
}

async function getUserHealth(provider: ethers.Provider, user: string) {
  const pool = new ethers.Contract(POOL_ADDRESS, POOL_ABI, provider);
  
  const [
    totalCollateralBase,
    totalDebtBase,
    availableBorrowsBase,
    currentLiquidationThreshold,
    ltv,
    healthFactor
  ] = await pool.getUserAccountData(user);
  
  console.log('Health Factor:', ethers.formatUnits(healthFactor, 18));
  console.log('Total Collateral (USD):', ethers.formatUnits(totalCollateralBase, 8));
  console.log('Total Debt (USD):', ethers.formatUnits(totalDebtBase, 8));
  
  // Health factor < 1 means position can be liquidated
  if (healthFactor < ethers.parseUnits('1', 18)) {
    console.log('⚠️ Position at risk of liquidation!');
  }
}
```

---

## Liquidations

### How Liquidation Works

```
┌────────────────────────────────────────────────────────────────┐
│                    LIQUIDATION PROCESS                          │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. User deposits $1000 ETH as collateral                       │
│  2. Borrows $750 USDC (75% LTV)                                │
│  3. ETH price drops 20%                                         │
│                                                                 │
│  BEFORE:                         AFTER DROP:                    │
│  Collateral: $1000               Collateral: $800               │
│  Debt: $750                      Debt: $750                     │
│  LTV: 75%                        LTV: 93.75%                    │
│  Health: 1.11                    Health: 0.89 ← LIQUIDATABLE    │
│                                                                 │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━   │
│                                                                 │
│  LIQUIDATION:                                                   │
│  • Liquidator repays up to 50% of debt ($375)                  │
│  • Receives collateral + bonus (5% on Aave)                    │
│  • Liquidator gets: $375 / ETH_price × 1.05 in ETH             │
│                                                                 │
│  Health Factor = (Collateral × Liq.Threshold) / Debt           │
│  If Health Factor < 1, position is liquidatable                 │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Liquidation Bot Example

```typescript
import { ethers } from 'ethers';

const POOL_ABI = [
  'function liquidationCall(address collateralAsset, address debtAsset, address user, uint256 debtToCover, bool receiveAToken)',
  'function getUserAccountData(address user) view returns (uint256, uint256, uint256, uint256, uint256, uint256)',
];

async function checkAndLiquidate(
  pool: ethers.Contract,
  user: string,
  collateralAsset: string,
  debtAsset: string
) {
  // Check health factor
  const [,,,,, healthFactor] = await pool.getUserAccountData(user);
  
  if (healthFactor >= ethers.parseUnits('1', 18)) {
    console.log('Position is healthy');
    return;
  }
  
  console.log('Position is liquidatable!');
  console.log('Health Factor:', ethers.formatUnits(healthFactor, 18));
  
  // Calculate profit
  // debtToCover = min(50% of debt, available liquidity)
  // profit = collateral received - debt paid - gas
  
  // Execute liquidation
  const tx = await pool.liquidationCall(
    collateralAsset,  // Collateral to receive
    debtAsset,        // Debt to repay
    user,             // User to liquidate
    ethers.MaxUint256, // Max debt to cover (50% max)
    false             // Receive underlying, not aToken
  );
  
  const receipt = await tx.wait();
  console.log('Liquidation successful!', receipt.hash);
}
```

---

## Flash Loans

### What are Flash Loans?

```
┌────────────────────────────────────────────────────────────────┐
│                      FLASH LOAN FLOW                            │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  All happens in ONE transaction:                                │
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ 1. Borrow $1M (no collateral needed)                    │   │
│  │                    │                                     │   │
│  │ 2. Use funds:      ▼                                     │   │
│  │    • Arbitrage between DEXs                              │   │
│  │    • Liquidate positions                                 │   │
│  │    • Collateral swaps                                    │   │
│  │    • Self-liquidation                                    │   │
│  │                    │                                     │   │
│  │ 3. Repay $1M + fee ▼ (0.09% on Aave)                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  If not repaid → entire transaction reverts                     │
│  (atomicity ensures no risk to protocol)                        │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Flash Loan Implementation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {FlashLoanSimpleReceiverBase} from "@aave/v3-core/contracts/flashloan/base/FlashLoanSimpleReceiverBase.sol";
import {IPoolAddressesProvider} from "@aave/v3-core/contracts/interfaces/IPoolAddressesProvider.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

/**
 * @title SimpleFlashLoan
 * @notice Basic flash loan implementation
 */
contract SimpleFlashLoan is FlashLoanSimpleReceiverBase {
    address public owner;
    
    constructor(address provider) 
        FlashLoanSimpleReceiverBase(IPoolAddressesProvider(provider)) 
    {
        owner = msg.sender;
    }
    
    /**
     * @notice Execute flash loan
     * @param asset Token to borrow
     * @param amount Amount to borrow
     * @param params Encoded parameters for executeOperation
     */
    function requestFlashLoan(
        address asset,
        uint256 amount,
        bytes calldata params
    ) external {
        POOL.flashLoanSimple(
            address(this),  // receiverAddress
            asset,          // asset to borrow
            amount,         // amount
            params,         // params passed to executeOperation
            0               // referralCode
        );
    }
    
    /**
     * @notice Called by Aave after receiving flash loan
     * @dev Must repay loan + premium before function ends
     */
    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,  // Fee: 0.09% = 9 bps
        address initiator,
        bytes calldata params
    ) external override returns (bool) {
        // Verify callback is from Pool
        require(msg.sender == address(POOL), "Caller must be Pool");
        require(initiator == address(this), "Initiator must be this contract");
        
        // ═══════════════════════════════════════════════════════
        // Your arbitrage/liquidation logic here
        // You have `amount` of `asset` available
        // ═══════════════════════════════════════════════════════
        
        // Decode custom params if needed
        // (address target, bytes memory data) = abi.decode(params, (address, bytes));
        
        // Example: Simple arbitrage placeholder
        uint256 profit = _executeArbitrage(asset, amount);
        
        // ═══════════════════════════════════════════════════════
        // Repay flash loan
        // ═══════════════════════════════════════════════════════
        
        uint256 amountOwed = amount + premium;
        IERC20(asset).approve(address(POOL), amountOwed);
        
        // Transfer profit to owner
        if (profit > premium) {
            IERC20(asset).transfer(owner, profit - premium);
        }
        
        return true;
    }
    
    function _executeArbitrage(address asset, uint256 amount) 
        internal 
        returns (uint256 profit) 
    {
        // Implement your arbitrage logic:
        // 1. Buy on DEX A
        // 2. Sell on DEX B
        // 3. Return profit
        
        // Placeholder - real implementation would interact with DEXs
        return 0;
    }
    
    // Withdraw any stuck tokens
    function withdraw(address token) external {
        require(msg.sender == owner, "Only owner");
        uint256 balance = IERC20(token).balanceOf(address(this));
        IERC20(token).transfer(owner, balance);
    }
}
```

---

## Risk Management

### Key Metrics to Monitor

```typescript
interface PositionHealth {
  healthFactor: bigint;      // < 1 = liquidatable
  ltv: bigint;               // Current loan-to-value
  maxLtv: bigint;            // Maximum allowed LTV
  liquidationThreshold: bigint;
  totalCollateralUSD: bigint;
  totalDebtUSD: bigint;
  availableBorrowsUSD: bigint;
}

async function monitorPosition(pool: ethers.Contract, user: string) {
  const data = await pool.getUserAccountData(user);
  
  const position: PositionHealth = {
    healthFactor: data[5],
    totalCollateralUSD: data[0],
    totalDebtUSD: data[1],
    availableBorrowsUSD: data[2],
    liquidationThreshold: data[3],
    ltv: data[4],
    maxLtv: data[4], // From asset configuration
  };
  
  // Warning thresholds
  const WARNING_HEALTH = ethers.parseUnits('1.5', 18);
  const DANGER_HEALTH = ethers.parseUnits('1.2', 18);
  
  if (position.healthFactor < DANGER_HEALTH) {
    console.log('🚨 DANGER: Health factor critically low!');
    console.log('Consider adding collateral or repaying debt');
  } else if (position.healthFactor < WARNING_HEALTH) {
    console.log('⚠️ WARNING: Health factor getting low');
  } else {
    console.log('✅ Position is healthy');
  }
  
  return position;
}
```

---

## Quick Reference

```
┌────────────────────────────────────────────────────────────────┐
│                    AAVE V3 QUICK REFERENCE                      │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  MAINNET ADDRESSES:                                             │
│  Pool: 0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2              │
│  Provider: 0x2f39d218133AFaB8F2B819B1066c7E434Ad94E9e          │
│                                                                 │
│  COMMON TOKENS:                                                 │
│  USDC: 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48              │
│  WETH: 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2              │
│  WBTC: 0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599              │
│                                                                 │
│  INTEREST RATE MODES:                                           │
│  1 = Stable (deprecated in V3)                                  │
│  2 = Variable                                                   │
│                                                                 │
│  FLASH LOAN FEE: 0.09% (9 bps)                                 │
│                                                                 │
│  HEALTH FACTOR:                                                 │
│  > 1: Safe                                                      │
│  = 1: At liquidation threshold                                  │
│  < 1: Can be liquidated                                         │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## Next Steps

1. **Practice** - Deploy on testnet and experiment
2. **Advanced** - [Flash Loan Strategies](../flash-loans/flashloans_guide.md)
3. **Build** - Create a yield aggregator
4. **Security** - Study past lending protocol exploits
