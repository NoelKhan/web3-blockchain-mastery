# Smart Contract Auditing

> Finding bugs before hackers do

## Audit Process

```
┌────────────────────────────────────────────────────────────────┐
│                    AUDIT WORKFLOW                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. PREPARATION (Day 1-2)                                       │
│     • Read documentation & whitepaper                          │
│     • Understand business logic                                 │
│     • Review previous audits                                    │
│     • Set up local environment                                  │
│                                                                 │
│  2. MANUAL REVIEW (Day 3-7)                                     │
│     • Line-by-line code review                                  │
│     • Check against known vulnerabilities                       │
│     • Business logic verification                               │
│     • Access control analysis                                   │
│                                                                 │
│  3. AUTOMATED ANALYSIS (Day 8-9)                                │
│     • Static analysis (Slither, Mythril)                       │
│     • Fuzzing (Foundry, Echidna)                               │
│     • Symbolic execution                                        │
│                                                                 │
│  4. TESTING (Day 10-12)                                         │
│     • Write exploit PoCs                                        │
│     • Edge case testing                                         │
│     • Integration testing                                       │
│                                                                 │
│  5. REPORTING (Day 13-14)                                       │
│     • Document findings                                         │
│     • Severity classification                                   │
│     • Remediation recommendations                               │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Severity Classification

```
┌────────────────────────────────────────────────────────────────┐
│                 SEVERITY LEVELS                                 │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  CRITICAL                                                       │
│  • Direct loss of funds                                         │
│  • Permanent freezing of funds                                  │
│  • Protocol takeover                                            │
│  Example: Reentrancy allowing drain                            │
│                                                                 │
│  HIGH                                                           │
│  • Significant loss of funds (with conditions)                 │
│  • Temporary freezing of funds                                  │
│  • Severe protocol disruption                                   │
│  Example: Price manipulation allowing bad debt                 │
│                                                                 │
│  MEDIUM                                                         │
│  • Limited fund loss                                            │
│  • State manipulation                                           │
│  • Griefing attacks                                             │
│  Example: DoS on specific function                             │
│                                                                 │
│  LOW                                                            │
│  • Minor issues                                                 │
│  • Best practice violations                                     │
│  • Code quality                                                 │
│  Example: Missing event emission                               │
│                                                                 │
│  INFORMATIONAL                                                  │
│  • Suggestions                                                  │
│  • Gas optimizations                                            │
│  • Documentation                                                │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Audit Checklist

### Access Control

```solidity
// ✓ Check all external/public functions
// ✓ Verify modifier usage
// ✓ Check admin functions
// ✓ Verify role assignments
// ✓ Check for centralization risks

// BAD: Missing access control
function withdraw(uint256 amount) external {
    payable(msg.sender).transfer(amount);
}

// GOOD: Proper access control
function withdraw(uint256 amount) external onlyOwner {
    payable(msg.sender).transfer(amount);
}
```

### Reentrancy

```solidity
// ✓ Check all external calls
// ✓ Verify CEI pattern
// ✓ Check callback functions
// ✓ Verify nonReentrant usage

// BAD: State after external call
function withdraw() external {
    uint256 amount = balances[msg.sender];
    (bool success,) = msg.sender.call{value: amount}("");
    balances[msg.sender] = 0; // After call!
}

// GOOD: CEI pattern
function withdraw() external {
    uint256 amount = balances[msg.sender];
    balances[msg.sender] = 0; // Before call
    (bool success,) = msg.sender.call{value: amount}("");
    require(success);
}
```

### Math & Precision

```solidity
// ✓ Check division before multiplication
// ✓ Verify decimal handling
// ✓ Check for rounding errors
// ✓ Verify overflow scenarios

// BAD: Precision loss
uint256 share = (amount / totalSupply) * totalShares;

// GOOD: Multiply first
uint256 share = (amount * totalShares) / totalSupply;
```

### Oracle Usage

```solidity
// ✓ Check for stale prices
// ✓ Verify price bounds
// ✓ Check manipulation resistance
// ✓ Verify fallback handling
```

## Tools

### Slither (Static Analysis)

```bash
# Install
pip install slither-analyzer

# Run
slither . --print human-summary
slither . --print contract-summary

# Check specific detector
slither . --detect reentrancy-eth

# Generate report
slither . --checklist > audit-checklist.md
```

### Mythril (Symbolic Execution)

```bash
# Install
pip install mythril

# Analyze
myth analyze contracts/MyContract.sol

# With specific checks
myth analyze contracts/MyContract.sol --execution-timeout 300
```

### Foundry Fuzzing

```solidity
// test/Fuzz.t.sol
contract FuzzTest is Test {
    MyContract target;
    
    function setUp() public {
        target = new MyContract();
    }
    
    // Foundry will try many random inputs
    function testFuzz_Deposit(uint256 amount) public {
        vm.assume(amount > 0 && amount < 1e30);
        
        deal(address(this), amount);
        target.deposit{value: amount}();
        
        assertEq(target.balances(address(this)), amount);
    }
    
    // Invariant testing
    function invariant_TotalSupplyMatchesBalances() public {
        uint256 total;
        // Sum all balances
        // Assert equals totalSupply
    }
}
```

### Echidna (Property-Based Fuzzing)

```solidity
// contracts/EchidnaTest.sol
contract EchidnaTest is MyContract {
    // Echidna will try to break this
    function echidna_balance_under_max() public view returns (bool) {
        return totalSupply <= MAX_SUPPLY;
    }
    
    function echidna_no_zero_address_balance() public view returns (bool) {
        return balanceOf(address(0)) == 0;
    }
}
```

```bash
echidna contracts/EchidnaTest.sol --contract EchidnaTest
```

## Finding Template

```markdown
## [H-01] Reentrancy in withdraw function

### Severity
High

### Description
The `withdraw` function in `Vault.sol` updates state after making an external call, allowing reentrancy.

### Impact
An attacker can drain all funds from the vault.

### Location
`Vault.sol#L45-L52`

### Proof of Concept
```solidity

contract Attack {
    Vault vault;
    
    function attack() external payable {
        vault.deposit{value: msg.value}();
        vault.withdraw();
    }
    
    receive() external payable {
        if (address(vault).balance > 0) {
            vault.withdraw();
        }
    }
}

```

### Recommendation
Use the CEI pattern or add a reentrancy guard:

```solidity

function withdraw() external nonReentrant {
    uint256 amount = balances[msg.sender];
    balances[msg.sender] = 0;
    (bool success,) = msg.sender.call{value: amount}("");
    require(success);
}

```
```

## Common Patterns to Check

```
┌────────────────────────────────────────────────────────────────┐
│                COMMON VULNERABILITY CHECKLIST                   │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  □ Reentrancy (all external calls)                             │
│  □ Access control (all state-changing functions)               │
│  □ Integer overflow/underflow (pre-0.8.0)                      │
│  □ Oracle manipulation                                          │
│  □ Flash loan attacks                                           │
│  □ Front-running / MEV                                          │
│  □ Signature malleability                                       │
│  □ Replay attacks                                               │
│  □ Denial of Service                                            │
│  □ Centralization risks                                         │
│  □ Upgrade safety                                               │
│  □ Token compatibility (weird ERC20s)                          │
│  □ Timestamp dependence                                         │
│  □ Block number dependence                                      │
│  □ Gas griefing                                                 │
│  □ Storage collision (proxies)                                  │
│  □ Initialization issues                                        │
│  □ Precision loss                                               │
│  □ Missing input validation                                     │
│  □ Unchecked return values                                      │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Resources

- [SWC Registry](https://swcregistry.io/) - Smart Contract Weakness Classification
- [Rekt News](https://rekt.news/) - Hack post-mortems
- [Immunefi](https://immunefi.com/) - Bug bounties
- [Code4rena](https://code4rena.com/) - Competitive audits
- [Sherlock](https://www.sherlock.xyz/) - Audit contests
