# Fuzzing & Property Testing

> Finding bugs with randomized inputs

## Why Fuzzing?

- Discovers edge cases humans miss
- Tests invariants across many inputs
- Finds arithmetic errors, overflows
- Essential for security

```
┌────────────────────────────────────────────────────────────────┐
│                    TESTING PYRAMID                              │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│                        /\                                       │
│                       /  \     Manual Testing                   │
│                      /    \    (expensive, slow)                │
│                     /──────\                                    │
│                    /        \   Formal Verification             │
│                   /          \  (complete, complex)             │
│                  /────────────\                                 │
│                 /              \  Fuzzing / Property Tests      │
│                /                \ (automated, deep coverage)    │
│               /──────────────────\                              │
│              /                    \ Unit Tests                  │
│             /                      \ (fast, targeted)           │
│            ────────────────────────────                        │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Foundry Fuzzing

### Basic Fuzz Test

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../src/SimpleToken.sol";

contract TokenFuzzTest is Test {
    SimpleToken token;
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");
    
    function setUp() public {
        token = new SimpleToken();
        token.mint(alice, 1000e18);
    }
    
    // Foundry auto-generates random amounts
    function testFuzz_Transfer(uint256 amount) public {
        // Bound input to valid range
        amount = bound(amount, 1, token.balanceOf(alice));
        
        uint256 aliceBefore = token.balanceOf(alice);
        uint256 bobBefore = token.balanceOf(bob);
        
        vm.prank(alice);
        token.transfer(bob, amount);
        
        // Assert invariants
        assertEq(token.balanceOf(alice), aliceBefore - amount);
        assertEq(token.balanceOf(bob), bobBefore + amount);
    }
    
    // Test with multiple random inputs
    function testFuzz_TransferMultiple(
        uint256 amount1,
        uint256 amount2,
        address recipient
    ) public {
        // Assume valid addresses
        vm.assume(recipient != address(0));
        vm.assume(recipient != alice);
        
        amount1 = bound(amount1, 0, 500e18);
        amount2 = bound(amount2, 0, 500e18);
        
        vm.startPrank(alice);
        token.transfer(recipient, amount1);
        token.transfer(recipient, amount2);
        vm.stopPrank();
        
        assertEq(token.balanceOf(recipient), amount1 + amount2);
    }
}
```

### Invariant Testing

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../src/Vault.sol";

contract VaultInvariantTest is Test {
    Vault vault;
    Handler handler;
    
    function setUp() public {
        vault = new Vault();
        handler = new Handler(vault);
        
        // Tell Foundry to call handler functions
        targetContract(address(handler));
    }
    
    // This invariant should ALWAYS hold
    function invariant_SolvencyCheck() public {
        // Total deposits should always >= total shares value
        assertGe(
            address(vault).balance,
            vault.totalShares()
        );
    }
    
    function invariant_NoZeroShares() public {
        // If balance > 0, shares should exist
        if (address(vault).balance > 0) {
            assertGt(vault.totalShares(), 0);
        }
    }
}

// Handler: Wrapper to generate valid sequences
contract Handler is Test {
    Vault vault;
    address[] actors;
    
    constructor(Vault _vault) {
        vault = _vault;
        // Create test actors
        for (uint i = 0; i < 10; i++) {
            actors.push(makeAddr(string(abi.encodePacked("actor", i))));
            deal(actors[i], 100 ether);
        }
    }
    
    function deposit(uint256 actorSeed, uint256 amount) public {
        address actor = actors[actorSeed % actors.length];
        amount = bound(amount, 0.01 ether, 10 ether);
        
        vm.prank(actor);
        vault.deposit{value: amount}();
    }
    
    function withdraw(uint256 actorSeed, uint256 shares) public {
        address actor = actors[actorSeed % actors.length];
        uint256 maxShares = vault.shares(actor);
        
        if (maxShares == 0) return;
        shares = bound(shares, 1, maxShares);
        
        vm.prank(actor);
        vault.withdraw(shares);
    }
}
```

### Configuring Foundry Fuzzing

```toml
# foundry.toml
[profile.default]
fuzz = { runs = 1000, max_test_rejects = 65536 }

[profile.ci]
fuzz = { runs = 10000 }

[profile.deep]
fuzz = { runs = 100000 }

[invariant]
runs = 256
depth = 100
fail_on_revert = false
```

## Echidna (Advanced Fuzzer)

### Installation

```bash
# Using pip
pip3 install crytic-compile slither-analyzer
# Download echidna binary from releases

# Or use Docker
docker pull trailofbits/echidna
```

### Echidna Test Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./MyProtocol.sol";

contract EchidnaTest is MyProtocol {
    
    // Echidna tries to make this return false
    function echidna_balance_bounds() public view returns (bool) {
        return totalSupply() <= MAX_SUPPLY;
    }
    
    function echidna_no_negative_balance() public view returns (bool) {
        // Always true in Solidity, but good sanity check
        return balanceOf(msg.sender) >= 0;
    }
    
    function echidna_invariant_check() public view returns (bool) {
        // Protocol invariant: sum of balances = total supply
        return true; // Simplified
    }
}
```

### Echidna Config

```yaml
# echidna.yaml
testMode: "assertion"
testLimit: 50000
shrinkLimit: 5000
seqLen: 100
deployer: "0x10000"
sender: ["0x10000", "0x20000", "0x30000"]
coverage: true
corpusDir: "corpus"
```

### Running Echidna

```bash
echidna contracts/EchidnaTest.sol --contract EchidnaTest --config echidna.yaml
```

## Common Properties to Test

```solidity
contract InvariantChecks {
    
    // 1. Conservation of value
    function invariant_TotalValueConserved() public {
        assertEq(
            initialTotalValue,
            getCurrentTotalValue()
        );
    }
    
    // 2. Monotonic values
    function invariant_TotalSupplyNeverDecreases() public {
        assertGe(totalSupply(), lastTotalSupply);
    }
    
    // 3. Access control
    function invariant_OnlyOwnerCanMint() public {
        // Tested by trying many unauthorized calls
    }
    
    // 4. Bounds
    function invariant_PriceWithinBounds() public {
        uint256 price = oracle.getPrice();
        assertGe(price, MIN_PRICE);
        assertLe(price, MAX_PRICE);
    }
    
    // 5. State consistency
    function invariant_PoolBalanced() public {
        assertEq(
            pool.reserve0() * pool.reserve1(),
            pool.getK()
        );
    }
}
```

## Mutation Testing

Test your tests by introducing bugs:

```bash
# Using vertigo (Solidity mutation tester)
pip install eth-vertigo

# Run mutation tests
vertigo run --contract MyContract
```

```solidity
// Original
function add(uint256 a, uint256 b) public pure returns (uint256) {
    return a + b;
}

// Mutation 1: Change operator
function add(uint256 a, uint256 b) public pure returns (uint256) {
    return a - b;  // If tests pass, they're weak!
}

// Mutation 2: Return constant
function add(uint256 a, uint256 b) public pure returns (uint256) {
    return 0;
}
```

## Best Practices

```
┌────────────────────────────────────────────────────────────────┐
│                  FUZZING BEST PRACTICES                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. USE HANDLERS                                                │
│     • Wrap contract calls                                       │
│     • Ensure valid state transitions                           │
│     • Track ghost variables                                    │
│                                                                 │
│  2. BOUND INPUTS                                                │
│     • Use bound() for realistic ranges                         │
│     • Use assume() sparingly (slows fuzzing)                   │
│                                                                 │
│  3. DEFINE CLEAR INVARIANTS                                     │
│     • Total supply consistency                                  │
│     • Balance conservation                                      │
│     • Access control                                            │
│                                                                 │
│  4. RUN ENOUGH ITERATIONS                                       │
│     • Dev: 1,000 runs                                          │
│     • CI: 10,000 runs                                          │
│     • Pre-audit: 100,000+ runs                                 │
│                                                                 │
│  5. REVIEW FAILURES                                             │
│     • Foundry shows minimal failing case                       │
│     • Add regression tests for found bugs                      │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Resources

- [Foundry Fuzz Testing](https://book.getfoundry.sh/forge/fuzz-testing)
- [Echidna Tutorials](https://github.com/crytic/echidna)
- [Building Secure Contracts](https://github.com/crytic/building-secure-contracts)
