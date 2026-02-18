# Yield Farming Guide

> Earn passive income with DeFi

## What is Yield Farming?

Deploying crypto assets across DeFi protocols to maximize returns through:

- Lending interest
- Trading fees (liquidity provision)
- Protocol token rewards
- Staking rewards

```
┌────────────────────────────────────────────────────────────────┐
│                    YIELD SOURCES                                │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. LENDING (Aave, Compound)                                    │
│     Deposit USDC → Earn 3-5% APY from borrowers                │
│                                                                 │
│  2. LIQUIDITY PROVISION (Uniswap, Curve)                       │
│     Provide ETH-USDC → Earn 0.3% of swap fees                  │
│                                                                 │
│  3. INCENTIVE REWARDS                                           │
│     Stake LP tokens → Earn protocol governance tokens          │
│                                                                 │
│  4. STAKING                                                     │
│     Lock tokens → Earn staking rewards + voting power          │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## APY vs APR

```
APR (Annual Percentage Rate)
= Simple interest, not compounded
= (Rewards per year / Principal) × 100

APY (Annual Percentage Yield)  
= Includes compounding
= (1 + r/n)^n - 1
= Where r = rate, n = compounds per year

Example:
10% APR compounded daily = 10.52% APY
10% APR compounded weekly = 10.51% APY
```

## Simple Yield Farm Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title SimpleYieldFarm
 * @notice Stake LP tokens, earn reward tokens
 */
contract SimpleYieldFarm is ReentrancyGuard, Ownable {
    using SafeERC20 for IERC20;
    
    IERC20 public immutable stakingToken;  // LP token
    IERC20 public immutable rewardToken;   // Reward token
    
    uint256 public rewardRate;        // Rewards per second
    uint256 public lastUpdateTime;
    uint256 public rewardPerTokenStored;
    
    uint256 public totalStaked;
    mapping(address => uint256) public stakedBalance;
    mapping(address => uint256) public userRewardPerTokenPaid;
    mapping(address => uint256) public rewards;
    
    event Staked(address indexed user, uint256 amount);
    event Withdrawn(address indexed user, uint256 amount);
    event RewardPaid(address indexed user, uint256 reward);
    
    constructor(
        address _stakingToken,
        address _rewardToken,
        uint256 _rewardRate
    ) Ownable(msg.sender) {
        stakingToken = IERC20(_stakingToken);
        rewardToken = IERC20(_rewardToken);
        rewardRate = _rewardRate;
        lastUpdateTime = block.timestamp;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // MODIFIERS
    // ═══════════════════════════════════════════════════════════════
    
    modifier updateReward(address account) {
        rewardPerTokenStored = rewardPerToken();
        lastUpdateTime = block.timestamp;
        
        if (account != address(0)) {
            rewards[account] = earned(account);
            userRewardPerTokenPaid[account] = rewardPerTokenStored;
        }
        _;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // VIEW FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    function rewardPerToken() public view returns (uint256) {
        if (totalStaked == 0) {
            return rewardPerTokenStored;
        }
        
        return rewardPerTokenStored + (
            (block.timestamp - lastUpdateTime) * rewardRate * 1e18 / totalStaked
        );
    }
    
    function earned(address account) public view returns (uint256) {
        return (
            stakedBalance[account] * 
            (rewardPerToken() - userRewardPerTokenPaid[account]) / 1e18
        ) + rewards[account];
    }
    
    // ═══════════════════════════════════════════════════════════════
    // STAKING
    // ═══════════════════════════════════════════════════════════════
    
    function stake(uint256 amount) external nonReentrant updateReward(msg.sender) {
        require(amount > 0, "Cannot stake 0");
        
        totalStaked += amount;
        stakedBalance[msg.sender] += amount;
        
        stakingToken.safeTransferFrom(msg.sender, address(this), amount);
        
        emit Staked(msg.sender, amount);
    }
    
    function withdraw(uint256 amount) external nonReentrant updateReward(msg.sender) {
        require(amount > 0, "Cannot withdraw 0");
        require(stakedBalance[msg.sender] >= amount, "Insufficient balance");
        
        totalStaked -= amount;
        stakedBalance[msg.sender] -= amount;
        
        stakingToken.safeTransfer(msg.sender, amount);
        
        emit Withdrawn(msg.sender, amount);
    }
    
    function claimReward() external nonReentrant updateReward(msg.sender) {
        uint256 reward = rewards[msg.sender];
        
        if (reward > 0) {
            rewards[msg.sender] = 0;
            rewardToken.safeTransfer(msg.sender, reward);
            emit RewardPaid(msg.sender, reward);
        }
    }
    
    function exit() external {
        withdraw(stakedBalance[msg.sender]);
        claimReward();
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ADMIN
    // ═══════════════════════════════════════════════════════════════
    
    function setRewardRate(uint256 _rewardRate) external onlyOwner updateReward(address(0)) {
        rewardRate = _rewardRate;
    }
    
    function fundRewards(uint256 amount) external onlyOwner {
        rewardToken.safeTransferFrom(msg.sender, address(this), amount);
    }
}
```

## Multi-Pool MasterChef Style

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

contract MasterChef {
    using SafeERC20 for IERC20;
    
    struct PoolInfo {
        IERC20 lpToken;
        uint256 allocPoint;      // How many allocation points assigned
        uint256 lastRewardTime;
        uint256 accRewardPerShare;
    }
    
    struct UserInfo {
        uint256 amount;
        uint256 rewardDebt;
    }
    
    IERC20 public rewardToken;
    uint256 public rewardPerSecond;
    uint256 public totalAllocPoint;
    
    PoolInfo[] public poolInfo;
    mapping(uint256 => mapping(address => UserInfo)) public userInfo;
    
    function addPool(uint256 _allocPoint, IERC20 _lpToken) external {
        totalAllocPoint += _allocPoint;
        
        poolInfo.push(PoolInfo({
            lpToken: _lpToken,
            allocPoint: _allocPoint,
            lastRewardTime: block.timestamp,
            accRewardPerShare: 0
        }));
    }
    
    function pendingReward(uint256 _pid, address _user) external view returns (uint256) {
        PoolInfo storage pool = poolInfo[_pid];
        UserInfo storage user = userInfo[_pid][_user];
        
        uint256 accRewardPerShare = pool.accRewardPerShare;
        uint256 lpSupply = pool.lpToken.balanceOf(address(this));
        
        if (block.timestamp > pool.lastRewardTime && lpSupply != 0) {
            uint256 multiplier = block.timestamp - pool.lastRewardTime;
            uint256 reward = multiplier * rewardPerSecond * pool.allocPoint / totalAllocPoint;
            accRewardPerShare += reward * 1e12 / lpSupply;
        }
        
        return user.amount * accRewardPerShare / 1e12 - user.rewardDebt;
    }
    
    function deposit(uint256 _pid, uint256 _amount) external {
        PoolInfo storage pool = poolInfo[_pid];
        UserInfo storage user = userInfo[_pid][msg.sender];
        
        updatePool(_pid);
        
        if (user.amount > 0) {
            uint256 pending = user.amount * pool.accRewardPerShare / 1e12 - user.rewardDebt;
            if (pending > 0) {
                rewardToken.safeTransfer(msg.sender, pending);
            }
        }
        
        if (_amount > 0) {
            pool.lpToken.safeTransferFrom(msg.sender, address(this), _amount);
            user.amount += _amount;
        }
        
        user.rewardDebt = user.amount * pool.accRewardPerShare / 1e12;
    }
    
    function updatePool(uint256 _pid) public {
        PoolInfo storage pool = poolInfo[_pid];
        
        if (block.timestamp <= pool.lastRewardTime) {
            return;
        }
        
        uint256 lpSupply = pool.lpToken.balanceOf(address(this));
        
        if (lpSupply == 0) {
            pool.lastRewardTime = block.timestamp;
            return;
        }
        
        uint256 multiplier = block.timestamp - pool.lastRewardTime;
        uint256 reward = multiplier * rewardPerSecond * pool.allocPoint / totalAllocPoint;
        
        pool.accRewardPerShare += reward * 1e12 / lpSupply;
        pool.lastRewardTime = block.timestamp;
    }
}
```

## Yield Strategies

```
┌────────────────────────────────────────────────────────────────┐
│                    YIELD STRATEGIES                             │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  CONSERVATIVE (5-15% APY)                                       │
│  • Stablecoin lending (Aave, Compound)                         │
│  • Stablecoin LP (Curve 3pool)                                 │
│  • Low impermanent loss risk                                   │
│                                                                 │
│  MODERATE (15-50% APY)                                          │
│  • ETH-stablecoin LPs                                          │
│  • Blue-chip token LPs + incentives                            │
│  • Liquid staking (Lido, Rocket Pool)                          │
│                                                                 │
│  AGGRESSIVE (50%+ APY)                                          │
│  • New protocol incentives                                      │
│  • Leveraged yield farming                                      │
│  • High impermanent loss risk                                  │
│  • ⚠️ Often unsustainable                                      │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Impermanent Loss

```
┌────────────────────────────────────────────────────────────────┐
│                  IMPERMANENT LOSS                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  When you provide liquidity:                                    │
│  • Deposit: 1 ETH + 2000 USDC (ETH = $2000)                    │
│  • Total value: $4000                                           │
│                                                                 │
│  If ETH price doubles to $4000:                                │
│                                                                 │
│  HOLD (no LP):                                                  │
│  • 1 ETH = $4000, 2000 USDC = $2000                            │
│  • Total: $6000                                                 │
│                                                                 │
│  LP POSITION (AMM rebalances):                                  │
│  • 0.707 ETH ($2828) + 2828 USDC                               │
│  • Total: $5656                                                 │
│                                                                 │
│  Impermanent Loss: $6000 - $5656 = $344 (5.7%)                 │
│                                                                 │
│  Break-even: Trading fees + rewards > IL                       │
│                                                                 │
│  IL at various price changes:                                   │
│  • 1.25x: 0.6%                                                  │
│  • 1.5x: 2.0%                                                   │
│  • 2x: 5.7%                                                     │
│  • 3x: 13.4%                                                    │
│  • 5x: 25.5%                                                    │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Popular Yield Aggregators

| Protocol | Strategy | Risk |
|----------|----------|------|
| Yearn | Auto-compound, best yield | Medium |
| Convex | Boosted Curve rewards | Medium |
| Beefy | Multi-chain auto-compound | Medium |
| Harvest | Auto-compound + FARM | Medium-High |

## Risks

```
⚠️ YIELD FARMING RISKS

1. Smart Contract Risk
   - Bugs, exploits, hacks
   - Always check audits

2. Impermanent Loss
   - LP value vs holding
   - Higher for volatile pairs

3. Protocol Risk
   - Governance attacks
   - Rug pulls

4. Liquidation Risk
   - Leveraged positions
   - Collateral ratio drops

5. Gas Costs
   - Can eat into profits
   - L2s help reduce

6. Token Price Risk
   - Reward token dumps
   - "Farm and dump"
```
