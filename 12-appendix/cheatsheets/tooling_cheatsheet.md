# Hardhat & Foundry Cheat Sheet

## Hardhat

### Setup

```bash
npm init -y
npm install --save-dev hardhat
npx hardhat init
```

### Commands

```bash
npx hardhat compile          # Compile contracts
npx hardhat test            # Run tests
npx hardhat test --grep "transfer"  # Run specific tests
npx hardhat node            # Start local node
npx hardhat run scripts/deploy.ts --network sepolia
npx hardhat verify --network sepolia <address> <args>
npx hardhat coverage        # Code coverage
npx hardhat clean           # Clear cache
```

### Testing (Chai + Ethers)

```typescript
import { expect } from "chai";
import { ethers } from "hardhat";
import { time, loadFixture } from "@nomicfoundation/hardhat-network-helpers";

describe("Token", function () {
  async function deployFixture() {
    const [owner, user] = await ethers.getSigners();
    const Token = await ethers.getContractFactory("Token");
    const token = await Token.deploy();
    return { token, owner, user };
  }

  it("Should mint", async function () {
    const { token, owner } = await loadFixture(deployFixture);
    expect(await token.balanceOf(owner.address)).to.equal(1000);
  });

  it("Should revert", async function () {
    const { token, user } = await loadFixture(deployFixture);
    await expect(token.connect(user).mint())
      .to.be.revertedWith("Not owner");
  });

  it("Should emit event", async function () {
    const { token, owner, user } = await loadFixture(deployFixture);
    await expect(token.transfer(user.address, 100))
      .to.emit(token, "Transfer")
      .withArgs(owner.address, user.address, 100);
  });
});
```

### Helpers

```typescript
// Time manipulation
await time.increase(3600);           // Increase by seconds
await time.increaseTo(timestamp);    // Set to specific time
await time.latest();                 // Get current time

// Account manipulation
await ethers.getImpersonatedSigner(address);
await network.provider.send("hardhat_setBalance", [address, "0x1000"]);

// Snapshots
const snapshotId = await network.provider.send("evm_snapshot");
await network.provider.send("evm_revert", [snapshotId]);
```

---

## Foundry

### Setup

```bash
curl -L https://foundry.paradigm.xyz | bash
foundryup
forge init my-project
```

### Commands

```bash
forge build               # Compile
forge test               # Run tests
forge test -vvvv         # Verbose output
forge test --match-test testTransfer
forge test --fork-url $RPC_URL
forge coverage           # Code coverage
forge snapshot           # Gas snapshot
forge fmt                # Format code

cast call <addr> "balanceOf(address)" <arg>
cast send <addr> "transfer(address,uint)" <args> --private-key $PK
cast wallet new          # Generate wallet
cast --to-wei 1ether     # Convert units
```

### Testing

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../src/Token.sol";

contract TokenTest is Test {
    Token token;
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");

    function setUp() public {
        token = new Token();
        deal(address(token), alice, 1000e18);
    }

    function test_Transfer() public {
        vm.prank(alice);
        token.transfer(bob, 100e18);
        assertEq(token.balanceOf(bob), 100e18);
    }

    function testFuzz_Transfer(uint256 amount) public {
        amount = bound(amount, 1, token.balanceOf(alice));
        vm.prank(alice);
        token.transfer(bob, amount);
        assertEq(token.balanceOf(bob), amount);
    }

    function test_RevertWhen_InsufficientBalance() public {
        vm.prank(alice);
        vm.expectRevert("Insufficient balance");
        token.transfer(bob, 2000e18);
    }

    function test_EmitTransfer() public {
        vm.expectEmit(true, true, false, true);
        emit Transfer(alice, bob, 100e18);
        
        vm.prank(alice);
        token.transfer(bob, 100e18);
    }
}
```

### Cheatcodes

```solidity
// Pranks
vm.prank(alice);                    // Next call as alice
vm.startPrank(alice);               // Multiple calls as alice
vm.stopPrank();

// Deals
deal(alice, 100 ether);             // Set ETH balance
deal(address(token), alice, 1000);  // Set token balance

// Time
vm.warp(block.timestamp + 1 days);  // Set timestamp
skip(1 hours);                      // Skip time
vm.roll(block.number + 100);        // Set block number

// Expect revert
vm.expectRevert();
vm.expectRevert("Error message");
vm.expectRevert(CustomError.selector);

// Expect emit
vm.expectEmit(true, true, false, true);
emit Event(indexed1, indexed2, data);

// Labels
vm.label(alice, "Alice");

// Recording
vm.record();
// ... calls ...
(bytes32[] memory reads, bytes32[] memory writes) = vm.accesses(addr);

// Storage
vm.store(addr, slot, value);
vm.load(addr, slot);

// Fork
vm.createFork(rpcUrl);
vm.selectFork(forkId);
vm.rollFork(blockNumber);
```

### Assertions

```solidity
// Basic
assertTrue(condition);
assertFalse(condition);
assertEq(a, b);
assertNotEq(a, b);
assertGt(a, b);
assertGe(a, b);
assertLt(a, b);
assertLe(a, b);

// Approximate
assertApproxEqAbs(a, b, maxDelta);
assertApproxEqRel(a, b, maxPercentDelta);
```

### Console Logging

```solidity
import "forge-std/console.sol";

console.log("Value:", value);
console.log(value);
console.logBytes(data);
console.logAddress(addr);
```

---

## Comparison

| Feature | Hardhat | Foundry |
|---------|---------|---------|
| Language | TypeScript/JS | Solidity |
| Speed | Slower | Much faster |
| Debugging | console.log | console.log + traces |
| Fuzzing | Plugin needed | Built-in |
| Coverage | Built-in | Built-in |
| Gas reports | Plugin | Built-in |
| Forking | Built-in | Built-in |
| Ecosystem | Larger | Growing |
