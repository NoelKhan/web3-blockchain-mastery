// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../../contracts/SimpleNFT.sol";

contract SimpleNFTTest is Test {
    SimpleNFT nft;
    address owner;
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");

    function setUp() public {
        owner = address(this);
        nft = new SimpleNFT("Test NFT", "TNFT", 100, 0.01 ether);
        
        // Add alice to whitelist
        address[] memory whitelist = new address[](1);
        whitelist[0] = alice;
        nft.setWhitelist(whitelist, true);
    }

    function test_WhitelistMint() public {
        vm.deal(alice, 1 ether);
        
        vm.prank(alice);
        nft.whitelistMint{value: 0.01 ether}(1);
        
        assertEq(nft.balanceOf(alice), 1);
        assertEq(nft.ownerOf(1), alice);
    }

    function test_PublicMint() public {
        vm.deal(bob, 1 ether);
        
        // Enable public mint
        nft.setPublicMint(true);
        
        vm.prank(bob);
        nft.mint{value: 0.01 ether}(1);
        
        assertEq(nft.balanceOf(bob), 1);
    }

    function test_RevertWhen_InsufficientPayment() public {
        nft.setPublicMint(true);
        vm.deal(bob, 1 ether);
        
        vm.prank(bob);
        vm.expectRevert("Insufficient payment");
        nft.mint{value: 0.001 ether}(1);
    }

    function test_RevertWhen_ExceedsMaxSupply() public {
        // Deploy with max supply of 2
        SimpleNFT smallNft = new SimpleNFT("Small", "SM", 2, 0.01 ether);
        smallNft.setPublicMint(true);
        vm.deal(bob, 1 ether);
        
        vm.startPrank(bob);
        smallNft.mint{value: 0.02 ether}(2);
        
        vm.expectRevert("Exceeds max supply");
        smallNft.mint{value: 0.01 ether}(1);
        vm.stopPrank();
    }

    function test_Reveal() public {
        nft.setBaseURI("ipfs://revealed/");
        nft.reveal();
        
        assertTrue(nft.revealed());
    }

    function test_Withdraw() public {
        vm.deal(alice, 1 ether);
        
        vm.prank(alice);
        nft.whitelistMint{value: 0.01 ether}(1);
        
        uint256 balanceBefore = owner.balance;
        nft.withdraw();
        uint256 balanceAfter = owner.balance;
        
        assertEq(balanceAfter - balanceBefore, 0.01 ether);
    }

    function testFuzz_BatchMint(uint8 quantity) public {
        quantity = uint8(bound(quantity, 1, 10));
        
        nft.setPublicMint(true);
        vm.deal(bob, 10 ether);
        
        vm.prank(bob);
        nft.mint{value: uint256(quantity) * 0.01 ether}(quantity);
        
        assertEq(nft.balanceOf(bob), quantity);
    }
}
