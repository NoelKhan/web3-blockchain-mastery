// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title SimpleStaking
 * @notice Stake tokens to earn rewards over time
 * @dev Implements a basic staking mechanism with time-based rewards
 */
contract SimpleStaking is ReentrancyGuard, Ownable {
    using SafeERC20 for IERC20;
    
    // ═══════════════════════════════════════════════════════════════
    // STATE
    // ═══════════════════════════════════════════════════════════════
    
    /// @notice Token being staked
    IERC20 public immutable stakingToken;
    
    /// @notice Token given as rewards
    IERC20 public immutable rewardToken;
    
    /// @notice Duration of rewards distribution
    uint256 public duration;
    
    /// @notice Timestamp when rewards end
    uint256 public finishAt;
    
    /// @notice Last time reward was updated
    uint256 public updatedAt;
    
    /// @notice Reward rate per second
    uint256 public rewardRate;
    
    /// @notice Reward per token stored
    uint256 public rewardPerTokenStored;
    
    /// @notice Total staked amount
    uint256 public totalStaked;
    
    /// @notice User staking info
    mapping(address => uint256) public balanceOf;
    mapping(address => uint256) public userRewardPerTokenPaid;
    mapping(address => uint256) public rewards;
    
    // Events
    event Staked(address indexed user, uint256 amount);
    event Withdrawn(address indexed user, uint256 amount);
    event RewardsClaimed(address indexed user, uint256 amount);
    event RewardsAdded(uint256 amount, uint256 duration);
    
    // Errors
    error ZeroAmount();
    error RewardsDurationNotFinished();
    error RewardRateTooLow();
    
    // ═══════════════════════════════════════════════════════════════
    // CONSTRUCTOR
    // ═══════════════════════════════════════════════════════════════
    
    constructor(
        address stakingToken_,
        address rewardToken_
    ) Ownable(msg.sender) {
        stakingToken = IERC20(stakingToken_);
        rewardToken = IERC20(rewardToken_);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // MODIFIERS
    // ═══════════════════════════════════════════════════════════════
    
    modifier updateReward(address account) {
        rewardPerTokenStored = rewardPerToken();
        updatedAt = lastTimeRewardApplicable();
        
        if (account != address(0)) {
            rewards[account] = earned(account);
            userRewardPerTokenPaid[account] = rewardPerTokenStored;
        }
        _;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // VIEW FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    /**
     * @notice Get the last time rewards are applicable
     */
    function lastTimeRewardApplicable() public view returns (uint256) {
        return block.timestamp < finishAt ? block.timestamp : finishAt;
    }
    
    /**
     * @notice Calculate reward per token
     */
    function rewardPerToken() public view returns (uint256) {
        if (totalStaked == 0) {
            return rewardPerTokenStored;
        }
        
        return rewardPerTokenStored + (
            (lastTimeRewardApplicable() - updatedAt) * rewardRate * 1e18
        ) / totalStaked;
    }
    
    /**
     * @notice Calculate earned rewards for account
     * @param account User address
     */
    function earned(address account) public view returns (uint256) {
        return (
            balanceOf[account] * (rewardPerToken() - userRewardPerTokenPaid[account])
        ) / 1e18 + rewards[account];
    }
    
    /**
     * @notice Get remaining rewards
     */
    function getRewardForDuration() external view returns (uint256) {
        return rewardRate * duration;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // USER FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    /**
     * @notice Stake tokens
     * @param amount Amount to stake
     */
    function stake(uint256 amount) external nonReentrant updateReward(msg.sender) {
        if (amount == 0) revert ZeroAmount();
        
        stakingToken.safeTransferFrom(msg.sender, address(this), amount);
        
        balanceOf[msg.sender] += amount;
        totalStaked += amount;
        
        emit Staked(msg.sender, amount);
    }
    
    /**
     * @notice Withdraw staked tokens
     * @param amount Amount to withdraw
     */
    function withdraw(uint256 amount) external nonReentrant updateReward(msg.sender) {
        if (amount == 0) revert ZeroAmount();
        
        balanceOf[msg.sender] -= amount;
        totalStaked -= amount;
        
        stakingToken.safeTransfer(msg.sender, amount);
        
        emit Withdrawn(msg.sender, amount);
    }
    
    /**
     * @notice Claim earned rewards
     */
    function claimRewards() external nonReentrant updateReward(msg.sender) {
        uint256 reward = rewards[msg.sender];
        
        if (reward > 0) {
            rewards[msg.sender] = 0;
            rewardToken.safeTransfer(msg.sender, reward);
            emit RewardsClaimed(msg.sender, reward);
        }
    }
    
    /**
     * @notice Withdraw all and claim rewards
     */
    function exit() external {
        withdraw(balanceOf[msg.sender]);
        claimRewards();
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ADMIN FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    /**
     * @notice Set rewards duration
     * @param duration_ Duration in seconds
     */
    function setRewardsDuration(uint256 duration_) external onlyOwner {
        if (block.timestamp < finishAt) revert RewardsDurationNotFinished();
        duration = duration_;
    }
    
    /**
     * @notice Notify contract about reward amount
     * @param amount Amount of rewards to distribute
     */
    function notifyRewardAmount(uint256 amount) external onlyOwner updateReward(address(0)) {
        rewardToken.safeTransferFrom(msg.sender, address(this), amount);
        
        if (block.timestamp >= finishAt) {
            rewardRate = amount / duration;
        } else {
            uint256 remainingRewards = (finishAt - block.timestamp) * rewardRate;
            rewardRate = (amount + remainingRewards) / duration;
        }
        
        if (rewardRate == 0) revert RewardRateTooLow();
        if (rewardRate * duration > rewardToken.balanceOf(address(this))) {
            revert RewardRateTooLow();
        }
        
        finishAt = block.timestamp + duration;
        updatedAt = block.timestamp;
        
        emit RewardsAdded(amount, duration);
    }
}
