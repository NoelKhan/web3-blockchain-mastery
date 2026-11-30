# 🥩 DeFi Staking Contract

**Build a staking contract with rewards, lockup periods and compounding**

A learning project: how staking protocols such as Ethereum staking, Aave or Curve work, and how to write and test one. It is not audited; don't deploy it with real funds, and nothing here is financial advice.

---

## 📋 What is Staking?

### Concept

**Stake tokens → Earn rewards → Unstake anytime (or after lockup)**

Similar to a high-yield savings account, but decentralized.

---

### Real-World Examples

1. **Ethereum 2.0 Staking**

   - Stake: 32 ETH
   - Reward: 4-5% APY
   - Lockup: Until withdrawals enabled
   - Total staked: $80B+

2. **Curve Finance**

   - Stake: CRV tokens
   - Reward: 3-40% APY (varies by pool)
   - Lockup: Up to 4 years (for max boost)
   - Total staked: $4B+

3. **Lido Finance**

   - Stake: ETH (liquid staking)
   - Reward: 3-5% APY
   - Lockup: None (receive stETH)
   - Total staked: $30B+

---

## 🏗️ Staking Contract Architecture

### Components

```
StakingContract
├── Staking Token (e.g., USDC, DAI, your token)
├── Reward Token (e.g., governance token)
├── Reward Rate (e.g., 10% APY)
├── Lockup Period (e.g., 30 days, or flexible)
├── Compound Interest (optional)
└── Early Withdrawal Penalty (optional)
```

---

### Key Features

1. **Stake tokens** - Deposit ERC20 tokens
2. **Earn rewards** - Calculated per second
3. **Claim rewards** - Withdraw earned rewards
4. **Unstake** - Withdraw staked tokens
5. **Compound** - Automatically restake rewards
6. **Emergency withdraw** - Exit with penalty

---

## 💻 Smart Contract Implementation

### 1. Simple Staking Contract

**File**: `StakingRewards.sol`

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/security/Pausable.sol";

/**
 * @title StakingRewards
 * @dev Stake tokens and earn rewards over time
 *
 * Features:
 * - Stake ERC20 tokens
 * - Earn rewards (different ERC20 token)
 * - Flexible staking (no lockup)
 * - Compound rewards (auto-restake)
 * - Emergency withdraw with penalty
 */
contract StakingRewards is Ownable, ReentrancyGuard, Pausable {
    using SafeERC20 for IERC20;

    // Tokens
    IERC20 public immutable stakingToken;  // Token users stake
    IERC20 public immutable rewardToken;   // Token users earn as rewards

    // Reward rate per second (e.g., 10% APY = 0.1 / 365 days / 86400 seconds)
    uint256 public rewardRate;  // Reward tokens per second per staking token

    // Penalty for early withdrawal (basis points, e.g., 500 = 5%)
    uint256 public earlyWithdrawPenalty = 500;  // 5%
    uint256 public constant MAX_PENALTY = 2000;  // 20% max

    // Total staked
    uint256 public totalStaked;

    // User info
    struct UserInfo {
        uint256 stakedAmount;      // Amount of staking tokens deposited
        uint256 rewardDebt;        // Reward debt (for accurate reward calculation)
        uint256 pendingRewards;    // Accumulated rewards not yet claimed
        uint256 lastStakeTime;     // Timestamp of last stake
    }

    mapping(address => UserInfo) public userInfo;

    // Reward tracking
    uint256 public accRewardPerToken;  // Accumulated rewards per staking token
    uint256 public lastRewardTime;     // Last time rewards were calculated

    // Events
    event Staked(address indexed user, uint256 amount);
    event Unstaked(address indexed user, uint256 amount);
    event RewardsClaimed(address indexed user, uint256 amount);
    event RewardsCompounded(address indexed user, uint256 amount);
    event EmergencyWithdraw(address indexed user, uint256 amount, uint256 penalty);
    event RewardRateUpdated(uint256 newRate);

    constructor(
        address _stakingToken,
        address _rewardToken,
        uint256 _rewardRate
    ) {
        require(_stakingToken != address(0), "Invalid staking token");
        require(_rewardToken != address(0), "Invalid reward token");
        require(_rewardRate > 0, "Reward rate must be > 0");

        stakingToken = IERC20(_stakingToken);
        rewardToken = IERC20(_rewardToken);
        rewardRate = _rewardRate;
        lastRewardTime = block.timestamp;
    }

    /**
     * @dev Stake tokens
     * @param amount Amount of staking tokens to deposit
     */
    function stake(uint256 amount) external nonReentrant whenNotPaused {
        require(amount > 0, "Cannot stake 0");

        // Update reward pool
        _updateRewards();

        UserInfo storage user = userInfo[msg.sender];

        // Calculate and store pending rewards
        if (user.stakedAmount > 0) {
            uint256 pending = (user.stakedAmount * accRewardPerToken / 1e18) - user.rewardDebt;
            user.pendingRewards += pending;
        }

        // Transfer staking tokens from user
        stakingToken.safeTransferFrom(msg.sender, address(this), amount);

        // Update user info
        user.stakedAmount += amount;
        user.rewardDebt = user.stakedAmount * accRewardPerToken / 1e18;
        user.lastStakeTime = block.timestamp;

        // Update total staked
        totalStaked += amount;

        emit Staked(msg.sender, amount);
    }

    /**
     * @dev Unstake tokens
     * @param amount Amount of staking tokens to withdraw
     */
    function unstake(uint256 amount) external nonReentrant {
        UserInfo storage user = userInfo[msg.sender];
        require(user.stakedAmount >= amount, "Insufficient staked balance");

        // Update reward pool
        _updateRewards();

        // Calculate pending rewards
        uint256 pending = (user.stakedAmount * accRewardPerToken / 1e18) - user.rewardDebt;
        user.pendingRewards += pending;

        // Update user info
        user.stakedAmount -= amount;
        user.rewardDebt = user.stakedAmount * accRewardPerToken / 1e18;

        // Update total staked
        totalStaked -= amount;

        // Transfer staking tokens back to user
        stakingToken.safeTransfer(msg.sender, amount);

        emit Unstaked(msg.sender, amount);
    }

    /**
     * @dev Claim accumulated rewards
     */
    function claimRewards() external nonReentrant {
        // Update reward pool
        _updateRewards();

        UserInfo storage user = userInfo[msg.sender];

        // Calculate pending rewards
        uint256 pending = (user.stakedAmount * accRewardPerToken / 1e18) - user.rewardDebt;
        uint256 totalRewards = user.pendingRewards + pending;

        require(totalRewards > 0, "No rewards to claim");

        // Reset pending rewards
        user.pendingRewards = 0;
        user.rewardDebt = user.stakedAmount * accRewardPerToken / 1e18;

        // Transfer reward tokens to user
        rewardToken.safeTransfer(msg.sender, totalRewards);

        emit RewardsClaimed(msg.sender, totalRewards);
    }

    /**
     * @dev Compound rewards (restake as staking tokens)
     * Only works if reward token == staking token
     */
    function compound() external nonReentrant whenNotPaused {
        require(address(rewardToken) == address(stakingToken), "Cannot compound different tokens");

        // Update reward pool
        _updateRewards();

        UserInfo storage user = userInfo[msg.sender];

        // Calculate pending rewards
        uint256 pending = (user.stakedAmount * accRewardPerToken / 1e18) - user.rewardDebt;
        uint256 totalRewards = user.pendingRewards + pending;

        require(totalRewards > 0, "No rewards to compound");

        // Reset pending rewards
        user.pendingRewards = 0;

        // Add rewards to staked amount (compound)
        user.stakedAmount += totalRewards;
        user.rewardDebt = user.stakedAmount * accRewardPerToken / 1e18;

        // Update total staked
        totalStaked += totalRewards;

        emit RewardsCompounded(msg.sender, totalRewards);
    }

    /**
     * @dev Emergency withdraw with penalty
     * Withdraw all staked tokens immediately, but pay penalty
     */
    function emergencyWithdraw() external nonReentrant {
        UserInfo storage user = userInfo[msg.sender];
        require(user.stakedAmount > 0, "Nothing staked");

        uint256 amount = user.stakedAmount;
        uint256 penalty = amount * earlyWithdrawPenalty / 10000;
        uint256 amountAfterPenalty = amount - penalty;

        // Reset user info
        user.stakedAmount = 0;
        user.rewardDebt = 0;
        user.pendingRewards = 0;

        // Update total staked
        totalStaked -= amount;

        // Transfer tokens (minus penalty)
        stakingToken.safeTransfer(msg.sender, amountAfterPenalty);

        // Penalty stays in contract (can be used for rewards)

        emit EmergencyWithdraw(msg.sender, amountAfterPenalty, penalty);
    }

    /**
     * @dev View pending rewards for a user
     */
    function pendingRewards(address _user) external view returns (uint256) {
        UserInfo memory user = userInfo[_user];

        uint256 _accRewardPerToken = accRewardPerToken;
        if (block.timestamp > lastRewardTime && totalStaked > 0) {
            uint256 timeElapsed = block.timestamp - lastRewardTime;
            uint256 reward = timeElapsed * rewardRate;
            _accRewardPerToken += (reward * 1e18 / totalStaked);
        }

        uint256 pending = (user.stakedAmount * _accRewardPerToken / 1e18) - user.rewardDebt;
        return user.pendingRewards + pending;
    }

    /**
     * @dev Update reward variables
     */
    function _updateRewards() internal {
        if (block.timestamp <= lastRewardTime) {
            return;
        }

        if (totalStaked == 0) {
            lastRewardTime = block.timestamp;
            return;
        }

        uint256 timeElapsed = block.timestamp - lastRewardTime;
        uint256 reward = timeElapsed * rewardRate;
        accRewardPerToken += (reward * 1e18 / totalStaked);
        lastRewardTime = block.timestamp;
    }

    /**
     * @dev Update reward rate (owner only)
     */
    function setRewardRate(uint256 _rewardRate) external onlyOwner {
        _updateRewards();
        rewardRate = _rewardRate;
        emit RewardRateUpdated(_rewardRate);
    }

    /**
     * @dev Update early withdraw penalty (owner only)
     */
    function setEarlyWithdrawPenalty(uint256 _penalty) external onlyOwner {
        require(_penalty <= MAX_PENALTY, "Penalty too high");
        earlyWithdrawPenalty = _penalty;
    }

    /**
     * @dev Fund contract with reward tokens (owner only)
     */
    function fundRewards(uint256 amount) external onlyOwner {
        rewardToken.safeTransferFrom(msg.sender, address(this), amount);
    }

    /**
     * @dev Withdraw excess reward tokens (owner only)
     * Cannot withdraw staked tokens
     */
    function withdrawRewards(uint256 amount) external onlyOwner {
        require(address(rewardToken) != address(stakingToken), "Cannot withdraw staking token");
        rewardToken.safeTransfer(msg.sender, amount);
    }

    /**
     * @dev Pause staking (emergency)
     */
    function pause() external onlyOwner {
        _pause();
    }

    /**
     * @dev Unpause staking
     */
    function unpause() external onlyOwner {
        _unpause();
    }
}
```

---

### 2. Lockup Staking Contract

**File**: `LockupStaking.sol`

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./StakingRewards.sol";

/**
 * @title LockupStaking
 * @dev Staking with lockup periods and boosted rewards
 *
 * Lockup tiers:
 * - 30 days: 1.0x rewards
 * - 90 days: 1.5x rewards
 * - 180 days: 2.0x rewards
 * - 365 days: 3.0x rewards
 */
contract LockupStaking is StakingRewards {

    struct LockupInfo {
        uint256 amount;           // Staked amount
        uint256 lockupDuration;   // Lockup duration in seconds
        uint256 unlockTime;       // Timestamp when unlock is allowed
        uint256 boost;            // Reward multiplier (1e18 = 1.0x)
    }

    mapping(address => LockupInfo[]) public userLockups;

    // Lockup tiers (duration => boost multiplier)
    mapping(uint256 => uint256) public lockupBoosts;

    event StakedWithLockup(address indexed user, uint256 amount, uint256 lockupDuration, uint256 boost);
    event UnlockedAndWithdrawn(address indexed user, uint256 lockupId, uint256 amount);

    constructor(
        address _stakingToken,
        address _rewardToken,
        uint256 _rewardRate
    ) StakingRewards(_stakingToken, _rewardToken, _rewardRate) {
        // Set lockup boost tiers
        lockupBoosts[30 days] = 1.0e18;   // 1.0x (100%)
        lockupBoosts[90 days] = 1.5e18;   // 1.5x (150%)
        lockupBoosts[180 days] = 2.0e18;  // 2.0x (200%)
        lockupBoosts[365 days] = 3.0e18;  // 3.0x (300%)
    }

    /**
     * @dev Stake with lockup period
     * @param amount Amount to stake
     * @param lockupDuration Duration to lock (30, 90, 180, or 365 days)
     */
    function stakeWithLockup(uint256 amount, uint256 lockupDuration) external nonReentrant whenNotPaused {
        require(amount > 0, "Cannot stake 0");
        require(lockupBoosts[lockupDuration] > 0, "Invalid lockup duration");

        // Transfer tokens
        stakingToken.safeTransferFrom(msg.sender, address(this), amount);

        // Create lockup
        uint256 boost = lockupBoosts[lockupDuration];
        userLockups[msg.sender].push(LockupInfo({
            amount: amount,
            lockupDuration: lockupDuration,
            unlockTime: block.timestamp + lockupDuration,
            boost: boost
        }));

        totalStaked += amount;

        emit StakedWithLockup(msg.sender, amount, lockupDuration, boost);
    }

    /**
     * @dev Unstake after lockup period expires
     * @param lockupId Index of lockup to unstake
     */
    function unstakeLockup(uint256 lockupId) external nonReentrant {
        LockupInfo[] storage lockups = userLockups[msg.sender];
        require(lockupId < lockups.length, "Invalid lockup ID");

        LockupInfo memory lockup = lockups[lockupId];
        require(block.timestamp >= lockup.unlockTime, "Lockup period not expired");

        // Remove lockup (swap with last element)
        lockups[lockupId] = lockups[lockups.length - 1];
        lockups.pop();

        totalStaked -= lockup.amount;

        // Calculate rewards with boost
        uint256 timeStaked = lockup.lockupDuration;
        uint256 baseRewards = lockup.amount * rewardRate * timeStaked / 1e18;
        uint256 boostedRewards = baseRewards * lockup.boost / 1e18;

        // Transfer staked tokens + rewards
        stakingToken.safeTransfer(msg.sender, lockup.amount);
        rewardToken.safeTransfer(msg.sender, boostedRewards);

        emit UnlockedAndWithdrawn(msg.sender, lockupId, lockup.amount);
        emit RewardsClaimed(msg.sender, boostedRewards);
    }

    /**
     * @dev View all lockups for a user
     */
    function getUserLockups(address user) external view returns (LockupInfo[] memory) {
        return userLockups[user];
    }

    /**
     * @dev Calculate pending rewards for a lockup
     */
    function pendingLockupRewards(address user, uint256 lockupId) external view returns (uint256) {
        LockupInfo[] memory lockups = userLockups[user];
        require(lockupId < lockups.length, "Invalid lockup ID");

        LockupInfo memory lockup = lockups[lockupId];
        uint256 timeElapsed = block.timestamp >= lockup.unlockTime
            ? lockup.lockupDuration
            : block.timestamp - (lockup.unlockTime - lockup.lockupDuration);

        uint256 baseRewards = lockup.amount * rewardRate * timeElapsed / 1e18;
        uint256 boostedRewards = baseRewards * lockup.boost / 1e18;

        return boostedRewards;
    }
}
```

---

## 📊 Reward Rate Calculations

### APY to Reward Rate Conversion

**Formula**:

```
Reward Rate (per second per token) = APY / (365 days × 86400 seconds)
```

**Examples**:

| APY  | Reward Rate | Rewards per 1000 tokens per day |
| ---- | ----------- | ------------------------------- |
| 5%   | 1.585e-9    | 0.137 tokens                    |
| 10%  | 3.171e-9    | 0.274 tokens                    |
| 20%  | 6.342e-9    | 0.548 tokens                    |
| 50%  | 1.585e-8    | 1.370 tokens                    |
| 100% | 3.171e-8    | 2.740 tokens                    |

---

### Compound Interest

**Formula** (if rewards auto-compound):

```
Final Amount = Initial × (1 + rate)^time
```

**Example**:

- Stake: 1000 tokens
- APY: 20%
- Compound: Daily
- Time: 1 year

```
Final = 1000 × (1 + 0.20/365)^365 = 1,221 tokens
```

**22.1% effective APY with daily compounding!**

---

## 🚀 Deployment Script

**File**: `deploy.js`

```javascript
const { ethers } = require('hardhat');

async function main() {
  const [deployer] = await ethers.getSigners();
  console.log('Deploying contracts with:', deployer.address);

  // Deploy mock tokens for testing
  const MockToken = await ethers.getContractFactory('MockERC20');

  const stakingToken = await MockToken.deploy('Staking Token', 'STAKE', ethers.parseEther('1000000'));
  await stakingToken.waitForDeployment();
  console.log('Staking Token deployed to:', await stakingToken.getAddress());

  const rewardToken = await MockToken.deploy('Reward Token', 'REWARD', ethers.parseEther('1000000'));
  await rewardToken.waitForDeployment();
  console.log('Reward Token deployed to:', await rewardToken.getAddress());

  // Deploy staking contract
  // 10% APY = 3.171e-9 tokens per second per staked token
  const rewardRate = '3171000000'; // 3.171e-9 (as integer with 18 decimals later)

  const StakingRewards = await ethers.getContractFactory('StakingRewards');
  const staking = await StakingRewards.deploy(
    await stakingToken.getAddress(),
    await rewardToken.getAddress(),
    rewardRate
  );
  await staking.waitForDeployment();
  console.log('Staking contract deployed to:', await staking.getAddress());

  // Fund staking contract with rewards
  const rewardAmount = ethers.parseEther('100000'); // 100k reward tokens
  await rewardToken.transfer(await staking.getAddress(), rewardAmount);
  console.log('Funded staking contract with 100k reward tokens');

  // Transfer some tokens to test users
  const [, user1, user2] = await ethers.getSigners();
  await stakingToken.transfer(user1.address, ethers.parseEther('10000'));
  await stakingToken.transfer(user2.address, ethers.parseEther('10000'));
  console.log('Transferred tokens to test users');

  console.log('\n=== Deployment Summary ===');
  console.log('Staking Token:', await stakingToken.getAddress());
  console.log('Reward Token:', await rewardToken.getAddress());
  console.log('Staking Contract:', await staking.getAddress());
  console.log('Reward Rate: 10% APY');
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

---

## 🧪 Testing

**File**: `test/Staking.test.js`

```javascript
const { expect } = require('chai');
const { ethers } = require('hardhat');
const { time } = require('@nomicfoundation/hardhat-network-helpers');

describe('StakingRewards', function () {
  let staking, stakingToken, rewardToken;
  let owner, user1, user2;

  beforeEach(async function () {
    [owner, user1, user2] = await ethers.getSigners();

    // Deploy tokens
    const MockToken = await ethers.getContractFactory('MockERC20');
    stakingToken = await MockToken.deploy('STAKE', 'STAKE', ethers.parseEther('1000000'));
    rewardToken = await MockToken.deploy('REWARD', 'REWARD', ethers.parseEther('1000000'));

    // Deploy staking contract (10% APY)
    const StakingRewards = await ethers.getContractFactory('StakingRewards');
    staking = await StakingRewards.deploy(
      await stakingToken.getAddress(),
      await rewardToken.getAddress(),
      '3171000000' // 10% APY
    );

    // Fund staking contract
    await rewardToken.transfer(await staking.getAddress(), ethers.parseEther('100000'));

    // Give users tokens
    await stakingToken.transfer(user1.address, ethers.parseEther('1000'));
    await stakingToken.transfer(user2.address, ethers.parseEther('1000'));

    // Approve staking contract
    await stakingToken.connect(user1).approve(await staking.getAddress(), ethers.MaxUint256);
    await stakingToken.connect(user2).approve(await staking.getAddress(), ethers.MaxUint256);
  });

  describe('Staking', function () {
    it('Should allow users to stake tokens', async function () {
      await staking.connect(user1).stake(ethers.parseEther('100'));

      const userInfo = await staking.userInfo(user1.address);
      expect(userInfo.stakedAmount).to.equal(ethers.parseEther('100'));
    });

    it('Should update total staked', async function () {
      await staking.connect(user1).stake(ethers.parseEther('100'));
      await staking.connect(user2).stake(ethers.parseEther('200'));

      expect(await staking.totalStaked()).to.equal(ethers.parseEther('300'));
    });
  });

  describe('Rewards', function () {
    it('Should earn rewards over time', async function () {
      await staking.connect(user1).stake(ethers.parseEther('1000'));

      // Fast forward 30 days
      await time.increase(30 * 24 * 60 * 60);

      const pending = await staking.pendingRewards(user1.address);

      // 1000 tokens × 10% APY × 30/365 days ≈ 8.22 tokens
      expect(pending).to.be.closeTo(ethers.parseEther('8.22'), ethers.parseEther('0.1'));
    });

    it('Should claim rewards', async function () {
      await staking.connect(user1).stake(ethers.parseEther('1000'));
      await time.increase(30 * 24 * 60 * 60);

      await staking.connect(user1).claimRewards();

      const balance = await rewardToken.balanceOf(user1.address);
      expect(balance).to.be.closeTo(ethers.parseEther('8.22'), ethers.parseEther('0.1'));
    });

    it('Should compound rewards', async function () {
      // Deploy staking where staking token = reward token
      const StakingRewards = await ethers.getContractFactory('StakingRewards');
      const sameTokenStaking = await StakingRewards.deploy(
        await stakingToken.getAddress(),
        await stakingToken.getAddress(), // Same token
        '3171000000'
      );
      await stakingToken.transfer(await sameTokenStaking.getAddress(), ethers.parseEther('100000'));
      await stakingToken.connect(user1).approve(await sameTokenStaking.getAddress(), ethers.MaxUint256);

      await sameTokenStaking.connect(user1).stake(ethers.parseEther('1000'));
      await time.increase(30 * 24 * 60 * 60);

      await sameTokenStaking.connect(user1).compound();

      const userInfo = await sameTokenStaking.userInfo(user1.address);
      expect(userInfo.stakedAmount).to.be.closeTo(ethers.parseEther('1008.22'), ethers.parseEther('0.1'));
    });
  });

  describe('Unstaking', function () {
    it('Should unstake tokens', async function () {
      await staking.connect(user1).stake(ethers.parseEther('100'));
      await staking.connect(user1).unstake(ethers.parseEther('50'));

      const userInfo = await staking.userInfo(user1.address);
      expect(userInfo.stakedAmount).to.equal(ethers.parseEther('50'));
    });

    it('Should emergency withdraw with penalty', async function () {
      await staking.connect(user1).stake(ethers.parseEther('100'));
      await staking.connect(user1).emergencyWithdraw();

      // Should receive 95 tokens (5% penalty)
      const balance = await stakingToken.balanceOf(user1.address);
      expect(balance).to.equal(ethers.parseEther('995')); // 1000 - 100 + 95
    });
  });
});
```

---

## 💰 Worked Example: Funding a Reward Pool

### Parameters

- Staking token: USDC
- Total staked: $10 million
- APY: 10%
- Annual rewards needed: $1 million USDC

### Revenue Sources (how to fund rewards)

1. **Protocol fees**: Charge 0.3% fee on DEX → $3M volume/day = $9k fees/day = $3.3M/year
2. **Lending interest**: Lend staked USDC at 5% → $500k/year
3. **Treasury investments**: Invest treasury in bonds/stocks
4. **Token emissions**: Mint governance tokens (inflationary)

### Break-Even Analysis

```
Fees: $3.3M/year
Lending: $500k/year
Total revenue: $3.8M/year
Rewards paid: $1M/year
Surplus: $2.8M/year
```

The numbers are made up to show the arithmetic; real fee volume and lending rates vary and can fall to zero.

---

## 📈 Lockup Tiers

**A contract design option: longer lockups earn a higher reward rate.** The rates below are example parameters for your own contract, not real returns.

| Lockup            | APY | $10k stake | 1-year earnings |
| ----------------- | --- | ---------- | --------------- |
| Flexible (0 days) | 5%  | $10,000    | $500            |
| 30 days           | 8%  | $10,000    | $800            |
| 90 days           | 12% | $10,000    | $1,200          |
| 180 days          | 18% | $10,000    | $1,800          |
| 365 days          | 30% | $10,000    | $3,000          |

---

## 🔒 Security Considerations

### 1. Reentrancy Protection

✅ Use `ReentrancyGuard` from OpenZeppelin
✅ Use `SafeERC20` for token transfers

### 2. Reward Calculation Precision

✅ Use 1e18 precision for `accRewardPerToken`
✅ Calculate rewards per second (not per block - block times vary)

### 3. Reward Funding

✅ Ensure contract has enough reward tokens
✅ Owner can add more rewards anytime
✅ Emergency pause if rewards depleted

### 4. Emergency Functions

✅ Pause staking (owner only)
✅ Emergency withdraw (users, with penalty)
✅ Cannot withdraw staked tokens (owner)

### 5. Testing

✅ Test reward calculations extensively
✅ Test edge cases (1 wei stake, max uint256)
✅ Test time-based logic (fast forward time in tests)

---

## 🚀 Enhancements

### 1. NFT Boost

Stake NFT → Get 2x rewards

### 2. Referral Rewards

Refer friend → Earn 10% of their rewards

### 3. Penalty Distribution

Distribute emergency withdraw penalties to stakers

### 4. Tiered APYs by Amount

- < $1k: 5% APY
- $1k-$10k: 8% APY
- $10k-$100k: 12% APY
- > $100k: 15% APY

### 5. Liquidity Mining

Stake LP tokens instead of single tokens

---

## 💎 Staking Protocols to Study

1. **Curve Finance** ($4B staked)

   - Stake CRV for 4 years → Get max voting power
   - Boosted rewards (up to 2.5x)

2. **Lido** ($30B staked)

   - Liquid staking (receive stETH immediately)
   - No lockup period

3. **Aave** ($7B staked)

   - Stake AAVE to earn fees
   - Safety module (protect protocol)

4. **Synthetix** ($500M staked)

   - Stake SNX, earn fees + inflation rewards
   - Early inflation-funded APYs were very high and fell sharply

---

Staked amounts above are rough figures from when this was written and change constantly.
