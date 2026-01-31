// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../../contracts/SimpleToken.sol";

contract SimpleTokenTest is Test {
    SimpleToken token;
    address owner;
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");

    function setUp() public {
        owner = address(this);
        token = new SimpleToken("Test Token", "TEST", 1000e18);
    }

    function test_InitialSupply() public {
        assertEq(token.totalSupply(), 1000e18);
        assertEq(token.balanceOf(owner), 1000e18);
    }

    function test_Transfer() public {
        token.transfer(alice, 100e18);
        assertEq(token.balanceOf(alice), 100e18);
        assertEq(token.balanceOf(owner), 900e18);
    }

    function testFuzz_Transfer(uint256 amount) public {
        amount = bound(amount, 1, token.balanceOf(owner));
        
        token.transfer(alice, amount);
        
        assertEq(token.balanceOf(alice), amount);
        assertEq(token.balanceOf(owner), 1000e18 - amount);
    }

    function test_Mint() public {
        token.mint(alice, 500e18);
        assertEq(token.balanceOf(alice), 500e18);
    }

    function test_RevertWhen_NonOwnerMints() public {
        vm.prank(alice);
        vm.expectRevert();
        token.mint(bob, 100e18);
    }

    function test_Burn() public {
        token.burn(100e18);
        assertEq(token.totalSupply(), 900e18);
    }

    function test_Blocklist() public {
        token.setBlocklisted(alice, true);
        assertTrue(token.blocklisted(alice));
        
        token.transfer(alice, 100e18);
        
        vm.prank(alice);
        vm.expectRevert("Sender blocklisted");
        token.transfer(bob, 50e18);
    }

    function test_EmitTransfer() public {
        vm.expectEmit(true, true, false, true);
        emit Transfer(owner, alice, 100e18);
        
        token.transfer(alice, 100e18);
    }

    event Transfer(address indexed from, address indexed to, uint256 value);
}
