# Project: Build a Lending Protocol

> Create a simplified Aave/Compound-style lending platform

## Overview

Build a lending protocol with:

- Supply/borrow assets
- Interest rate model
- Collateralization
- Liquidations

**Time:** 6-10 hours  
**Difficulty:** Advanced

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                   LENDING PROTOCOL                              │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  LENDING POOL                                           │    │
│  │  • Supply assets → receive receipt tokens (aTokens)    │    │
│  │  • Borrow assets against collateral                    │    │
│  │  • Repay loans + interest                              │    │
│  │  • Withdraw collateral                                  │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ Market: ETH  │  │ Market: USDC │  │ Market: DAI  │         │
│  │              │  │              │  │              │         │
│  │ Supply APY   │  │ Supply APY   │  │ Supply APY   │         │
│  │ Borrow APY   │  │ Borrow APY   │  │ Borrow APY   │         │
│  │ LTV: 80%     │  │ LTV: 85%     │  │ LTV: 85%     │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                 │
│  ┌────────────────────────────────────────────────────────┐    │
│  │  ORACLE                                                 │    │
│  │  • Price feeds for all assets                          │    │
│  │  • Used for collateral valuation                       │    │
│  │  • Liquidation triggers                                 │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Step 1: Receipt Token (aToken)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title ReceiptToken
 * @notice Represents user's share of supplied assets
 */
contract ReceiptToken is ERC20, Ownable {
    constructor(
        string memory name_,
        string memory symbol_
    ) ERC20(name_, symbol_) Ownable(msg.sender) {}
    
    function mint(address to, uint256 amount) external onlyOwner {
        _mint(to, amount);
    }
    
    function burn(address from, uint256 amount) external onlyOwner {
        _burn(from, amount);
    }
}
```

## Step 2: Interest Rate Model

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title InterestRateModel
 * @notice Calculates interest rates based on utilization
 */
contract InterestRateModel {
    uint256 public constant BASE_RATE = 2e16;        // 2% base
    uint256 public constant MULTIPLIER = 10e16;      // 10% slope
    uint256 public constant JUMP_MULTIPLIER = 100e16; // 100% jump slope
    uint256 public constant OPTIMAL_UTILIZATION = 80e16; // 80%
    
    /**
     * @notice Calculate borrow rate
     * @param cash Total available liquidity
     * @param borrows Total borrowed amount
     * @param reserves Protocol reserves
     */
    function getBorrowRate(
        uint256 cash,
        uint256 borrows,
        uint256 reserves
    ) public pure returns (uint256) {
        uint256 utilization = getUtilization(cash, borrows, reserves);
        
        if (utilization <= OPTIMAL_UTILIZATION) {
            // Normal rate: baseRate + utilization * multiplier
            return BASE_RATE + (utilization * MULTIPLIER / 1e18);
        } else {
            // Jump rate above optimal
            uint256 normalRate = BASE_RATE + (OPTIMAL_UTILIZATION * MULTIPLIER / 1e18);
            uint256 excessUtilization = utilization - OPTIMAL_UTILIZATION;
            return normalRate + (excessUtilization * JUMP_MULTIPLIER / 1e18);
        }
    }
    
    /**
     * @notice Calculate supply rate
     * @dev supplyRate = borrowRate * utilization * (1 - reserveFactor)
     */
    function getSupplyRate(
        uint256 cash,
        uint256 borrows,
        uint256 reserves,
        uint256 reserveFactor
    ) public pure returns (uint256) {
        uint256 borrowRate = getBorrowRate(cash, borrows, reserves);
        uint256 utilization = getUtilization(cash, borrows, reserves);
        
        uint256 rateToPool = borrowRate * (1e18 - reserveFactor) / 1e18;
        return utilization * rateToPool / 1e18;
    }
    
    function getUtilization(
        uint256 cash,
        uint256 borrows,
        uint256 reserves
    ) public pure returns (uint256) {
        if (borrows == 0) return 0;
        return borrows * 1e18 / (cash + borrows - reserves);
    }
}
```

## Step 3: Lending Pool

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import "./ReceiptToken.sol";
import "./InterestRateModel.sol";

interface IPriceOracle {
    function getPrice(address asset) external view returns (uint256);
}

contract SimpleLendingPool is ReentrancyGuard {
    using SafeERC20 for IERC20;
    
    struct Market {
        IERC20 underlying;
        ReceiptToken receiptToken;
        uint256 totalBorrows;
        uint256 totalReserves;
        uint256 borrowIndex;
        uint256 lastAccrualTime;
        uint256 reserveFactor;      // e.g., 10% = 0.1e18
        uint256 collateralFactor;   // e.g., 80% = 0.8e18
    }
    
    struct UserAccount {
        uint256 borrowBalance;
        uint256 borrowIndex;
    }
    
    InterestRateModel public interestRateModel;
    IPriceOracle public oracle;
    
    mapping(address => Market) public markets;
    mapping(address => mapping(address => UserAccount)) public userAccounts; // user => asset => account
    mapping(address => address[]) public userCollaterals;
    mapping(address => mapping(address => bool)) public hasCollateral;
    
    uint256 public constant LIQUIDATION_INCENTIVE = 1.08e18; // 8% bonus
    uint256 public constant CLOSE_FACTOR = 0.5e18;           // Max 50% liquidation
    
    event Supply(address indexed user, address indexed asset, uint256 amount);
    event Withdraw(address indexed user, address indexed asset, uint256 amount);
    event Borrow(address indexed user, address indexed asset, uint256 amount);
    event Repay(address indexed user, address indexed asset, uint256 amount);
    event Liquidate(address indexed liquidator, address indexed borrower, address collateral, address debt, uint256 amount);
    
    constructor(address _interestRateModel, address _oracle) {
        interestRateModel = InterestRateModel(_interestRateModel);
        oracle = IPriceOracle(_oracle);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // SUPPLY
    // ═══════════════════════════════════════════════════════════════
    
    function supply(address asset, uint256 amount) external nonReentrant {
        Market storage market = markets[asset];
        require(address(market.underlying) != address(0), "Market not exists");
        
        accrueInterest(asset);
        
        // Transfer underlying
        market.underlying.safeTransferFrom(msg.sender, address(this), amount);
        
        // Calculate receipt tokens to mint
        uint256 exchangeRate = getExchangeRate(asset);
        uint256 mintTokens = amount * 1e18 / exchangeRate;
        
        market.receiptToken.mint(msg.sender, mintTokens);
        
        emit Supply(msg.sender, asset, amount);
    }
    
    function withdraw(address asset, uint256 amount) external nonReentrant {
        Market storage market = markets[asset];
        accrueInterest(asset);
        
        // Calculate receipt tokens to burn
        uint256 exchangeRate = getExchangeRate(asset);
        uint256 burnTokens = amount * 1e18 / exchangeRate;
        
        // Check liquidity after withdrawal
        require(
            getAccountLiquidity(msg.sender) >= 0,
            "Insufficient liquidity"
        );
        
        market.receiptToken.burn(msg.sender, burnTokens);
        market.underlying.safeTransfer(msg.sender, amount);
        
        emit Withdraw(msg.sender, asset, amount);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // BORROW
    // ═══════════════════════════════════════════════════════════════
    
    function borrow(address asset, uint256 amount) external nonReentrant {
        Market storage market = markets[asset];
        accrueInterest(asset);
        
        // Check liquidity
        require(
            getHypotheticalLiquidity(msg.sender, asset, amount) >= 0,
            "Insufficient collateral"
        );
        
        // Update borrow balance
        UserAccount storage account = userAccounts[msg.sender][asset];
        account.borrowBalance += amount;
        account.borrowIndex = market.borrowIndex;
        
        market.totalBorrows += amount;
        
        // Transfer
        market.underlying.safeTransfer(msg.sender, amount);
        
        emit Borrow(msg.sender, asset, amount);
    }
    
    function repay(address asset, uint256 amount) external nonReentrant {
        Market storage market = markets[asset];
        accrueInterest(asset);
        
        UserAccount storage account = userAccounts[msg.sender][asset];
        uint256 borrowBalance = getBorrowBalance(msg.sender, asset);
        
        uint256 repayAmount = amount > borrowBalance ? borrowBalance : amount;
        
        // Transfer
        market.underlying.safeTransferFrom(msg.sender, address(this), repayAmount);
        
        // Update
        account.borrowBalance = borrowBalance - repayAmount;
        account.borrowIndex = market.borrowIndex;
        market.totalBorrows -= repayAmount;
        
        emit Repay(msg.sender, asset, repayAmount);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // LIQUIDATION
    // ═══════════════════════════════════════════════════════════════
    
    function liquidate(
        address borrower,
        address debtAsset,
        address collateralAsset,
        uint256 repayAmount
    ) external nonReentrant {
        require(getAccountLiquidity(borrower) < 0, "Account not liquidatable");
        
        Market storage debtMarket = markets[debtAsset];
        Market storage collateralMarket = markets[collateralAsset];
        
        accrueInterest(debtAsset);
        accrueInterest(collateralAsset);
        
        // Check close factor
        uint256 maxRepay = getBorrowBalance(borrower, debtAsset) * CLOSE_FACTOR / 1e18;
        require(repayAmount <= maxRepay, "Exceeds close factor");
        
        // Calculate collateral to seize
        uint256 debtPrice = oracle.getPrice(debtAsset);
        uint256 collateralPrice = oracle.getPrice(collateralAsset);
        uint256 exchangeRate = getExchangeRate(collateralAsset);
        
        uint256 seizeValue = repayAmount * debtPrice * LIQUIDATION_INCENTIVE / 1e18;
        uint256 seizeTokens = seizeValue * 1e18 / (collateralPrice * exchangeRate / 1e18);
        
        // Repay debt
        debtMarket.underlying.safeTransferFrom(msg.sender, address(this), repayAmount);
        
        UserAccount storage borrowerDebt = userAccounts[borrower][debtAsset];
        borrowerDebt.borrowBalance = getBorrowBalance(borrower, debtAsset) - repayAmount;
        borrowerDebt.borrowIndex = debtMarket.borrowIndex;
        debtMarket.totalBorrows -= repayAmount;
        
        // Transfer collateral to liquidator
        collateralMarket.receiptToken.burn(borrower, seizeTokens);
        collateralMarket.receiptToken.mint(msg.sender, seizeTokens);
        
        emit Liquidate(msg.sender, borrower, collateralAsset, debtAsset, repayAmount);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // INTEREST
    // ═══════════════════════════════════════════════════════════════
    
    function accrueInterest(address asset) public {
        Market storage market = markets[asset];
        
        uint256 currentTime = block.timestamp;
        uint256 timeDelta = currentTime - market.lastAccrualTime;
        
        if (timeDelta == 0) return;
        
        uint256 cash = market.underlying.balanceOf(address(this));
        uint256 borrowRate = interestRateModel.getBorrowRate(
            cash,
            market.totalBorrows,
            market.totalReserves
        );
        
        // Calculate interest
        uint256 interestAccumulated = market.totalBorrows * borrowRate * timeDelta / 1e18 / 365 days;
        
        // Update state
        market.totalBorrows += interestAccumulated;
        market.totalReserves += interestAccumulated * market.reserveFactor / 1e18;
        market.borrowIndex = market.borrowIndex * (1e18 + borrowRate * timeDelta / 365 days) / 1e18;
        market.lastAccrualTime = currentTime;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // VIEW FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    function getExchangeRate(address asset) public view returns (uint256) {
        Market storage market = markets[asset];
        uint256 totalSupply = market.receiptToken.totalSupply();
        
        if (totalSupply == 0) return 1e18;
        
        uint256 cash = market.underlying.balanceOf(address(this));
        uint256 totalAssets = cash + market.totalBorrows - market.totalReserves;
        
        return totalAssets * 1e18 / totalSupply;
    }
    
    function getBorrowBalance(address user, address asset) public view returns (uint256) {
        UserAccount storage account = userAccounts[user][asset];
        Market storage market = markets[asset];
        
        if (account.borrowBalance == 0) return 0;
        
        return account.borrowBalance * market.borrowIndex / account.borrowIndex;
    }
    
    function getAccountLiquidity(address user) public view returns (int256) {
        return getHypotheticalLiquidity(user, address(0), 0);
    }
    
    function getHypotheticalLiquidity(
        address user,
        address borrowAsset,
        uint256 borrowAmount
    ) public view returns (int256) {
        uint256 totalCollateral;
        uint256 totalBorrow;
        
        // Sum collateral value
        address[] memory collaterals = userCollaterals[user];
        for (uint i = 0; i < collaterals.length; i++) {
            Market storage market = markets[collaterals[i]];
            uint256 balance = market.receiptToken.balanceOf(user);
            uint256 exchangeRate = getExchangeRate(collaterals[i]);
            uint256 value = balance * exchangeRate / 1e18 * oracle.getPrice(collaterals[i]) / 1e18;
            totalCollateral += value * market.collateralFactor / 1e18;
        }
        
        // Sum borrow value (simplified - would iterate all markets)
        if (borrowAsset != address(0)) {
            totalBorrow += borrowAmount * oracle.getPrice(borrowAsset) / 1e18;
        }
        
        return int256(totalCollateral) - int256(totalBorrow);
    }
}
```

## Step 4: Tests

```typescript
describe("SimpleLendingPool", function () {
  it("Should allow supply and earn interest", async function () {
    // Supply USDC
    await pool.supply(usdc.address, parseUnits("10000", 6));
    
    // Advance time
    await time.increase(365 * 24 * 60 * 60);
    
    // Check increased balance
    const balance = await pool.getSupplyBalance(owner.address, usdc.address);
    expect(balance).to.be.gt(parseUnits("10000", 6));
  });

  it("Should allow borrow against collateral", async function () {
    // Supply ETH as collateral
    await pool.supply(weth.address, parseEther("10"));
    await pool.enableCollateral(weth.address);
    
    // Borrow USDC
    await pool.borrow(usdc.address, parseUnits("1000", 6));
    
    expect(await usdc.balanceOf(owner.address)).to.equal(parseUnits("1000", 6));
  });

  it("Should liquidate underwater positions", async function () {
    // Setup underwater position
    // ... price drops
    
    // Liquidate
    await pool.connect(liquidator).liquidate(
      borrower.address,
      usdc.address,  // debt
      weth.address,  // collateral
      parseUnits("500", 6)
    );
  });
});
```

## Next Steps

1. Add flash loan support
2. Implement governance
3. Add multiple collateral types
4. Build frontend dashboard
5. Deploy to testnet
