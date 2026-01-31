// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../../contracts/SimpleStaking.sol";
import "../../contracts/mocks/MockERC20.sol";

contract SimpleStakingTest is Test {
    SimpleStaking staking;
    MockERC20 stakingToken;
    MockERC20 rewardToken;
    
    address owner;
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");

    uint256 constant REWARD_RATE = 100e18; // 100 tokens per second
    uint256 constant STAKE_AMOUNT = 1000e18;

    function setUp() public {
        owner = address(this);
        
        // Deploy tokens
        stakingToken = new MockERC20("Stake Token", "STK", 18);
        rewardToken = new MockERC20("Reward Token", "RWD", 18);
        
        // Deploy staking contract
        staking = new SimpleStaking(
            address(stakingToken),
            address(rewardToken),
            REWARD_RATE
        );
        
        // Fund staking contract with rewards
        rewardToken.mint(address(staking), 1_000_000e18);
        
        // Give users stake tokens
        stakingToken.mint(alice, STAKE_AMOUNT);
        stakingToken.mint(bob, STAKE_AMOUNT);
        
        // Approve staking contract
        vm.prank(alice);
        stakingToken.approve(address(staking), type(uint256).max);
        
        vm.prank(bob);
        stakingToken.approve(address(staking), type(uint256).max);
    }

    function test_Stake() public {
        vm.prank(alice);
        staking.stake(STAKE_AMOUNT);
        
        assertEq(staking.stakedBalance(alice), STAKE_AMOUNT);
        assertEq(staking.totalStaked(), STAKE_AMOUNT);
    }

    function test_Withdraw() public {
        vm.startPrank(alice);
        staking.stake(STAKE_AMOUNT);
        
        // Wait for minimum stake time
        vm.warp(block.timestamp + 1 days + 1);
        
        staking.withdraw(STAKE_AMOUNT);
        vm.stopPrank();
        
        assertEq(staking.stakedBalance(alice), 0);
        assertEq(stakingToken.balanceOf(alice), STAKE_AMOUNT);
    }

    function test_RevertWhen_WithdrawTooEarly() public {
        vm.startPrank(alice);
        staking.stake(STAKE_AMOUNT);
        
        // Try to withdraw before minimum time
        vm.expectRevert("Stake still locked");
        staking.withdraw(STAKE_AMOUNT);
        vm.stopPrank();
    }

    function test_EarnRewards() public {
        vm.prank(alice);
        staking.stake(STAKE_AMOUNT);
        
        // Wait for some time
        skip(100); // 100 seconds
        
        uint256 earned = staking.earned(alice);
        
        // Should have earned ~10000 tokens (100 tokens/sec * 100 sec)
        assertApproxEqAbs(earned, 10000e18, 1e18);
    }

    function test_ClaimRewards() public {
        vm.prank(alice);
        staking.stake(STAKE_AMOUNT);
        
        skip(100);
        
        vm.prank(alice);
        staking.claimRewards();
        
        assertGt(rewardToken.balanceOf(alice), 0);
    }

    function test_MultipleStakers() public {
        // Alice stakes
        vm.prank(alice);
        staking.stake(STAKE_AMOUNT);
        
        skip(50);
        
        // Bob stakes
        vm.prank(bob);
        staking.stake(STAKE_AMOUNT);
        
        skip(50);
        
        // Check rewards are split proportionally
        uint256 aliceEarned = staking.earned(alice);
        uint256 bobEarned = staking.earned(bob);
        
        // Alice should have more (staked for full 100 sec, first 50 alone)
        assertGt(aliceEarned, bobEarned);
    }

    function testFuzz_StakeAmount(uint256 amount) public {
        amount = bound(amount, 1e18, STAKE_AMOUNT);
        
        vm.prank(alice);
        staking.stake(amount);
        
        assertEq(staking.stakedBalance(alice), amount);
    }

    function test_EmergencyWithdraw() public {
        vm.prank(alice);
        staking.stake(STAKE_AMOUNT);
        
        // Emergency withdraw forfeits rewards
        vm.prank(alice);
        staking.emergencyWithdraw();
        
        assertEq(staking.stakedBalance(alice), 0);
        assertEq(stakingToken.balanceOf(alice), STAKE_AMOUNT);
    }
}
