# Gas Optimization Guide

> Write efficient smart contracts

## Understanding Gas

```
┌────────────────────────────────────────────────────────────────┐
│                      GAS COSTS                                  │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  STORAGE (Most Expensive)                                       │
│  • SSTORE (new slot): 20,000 gas                               │
│  • SSTORE (update): 5,000 gas                                  │
│  • SSTORE (zero → non-zero): 20,000 gas                        │
│  • SSTORE (non-zero → zero): 5,000 + 15,000 refund             │
│  • SLOAD (cold): 2,100 gas                                     │
│  • SLOAD (warm): 100 gas                                       │
│                                                                 │
│  MEMORY (Medium)                                                │
│  • MLOAD/MSTORE: 3 gas                                         │
│  • Memory expansion: quadratic cost                            │
│                                                                 │
│  CALLDATA (Cheap)                                               │
│  • Zero byte: 4 gas                                            │
│  • Non-zero byte: 16 gas                                       │
│                                                                 │
│  COMPUTATION (Varies)                                           │
│  • ADD/SUB: 3 gas                                              │
│  • MUL/DIV: 5 gas                                              │
│  • CALL (cold): 2,600 gas                                      │
│  • CALL (warm): 100 gas                                        │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Storage Optimization

### Pack Variables

```solidity
// BAD: 3 storage slots (96 bytes, but uses 3 × 32 = 96 bytes of slots)
contract Bad {
    uint256 a;  // slot 0
    uint128 b;  // slot 1
    uint128 c;  // slot 2
}

// GOOD: 2 storage slots
contract Good {
    uint256 a;  // slot 0
    uint128 b;  // slot 1 (first 16 bytes)
    uint128 c;  // slot 1 (last 16 bytes)
}

// OPTIMAL: Pack structs too
struct UserData {
    uint128 balance;    // 16 bytes
    uint64 lastUpdate;  // 8 bytes
    uint32 tier;        // 4 bytes
    bool active;        // 1 byte
    // Total: 29 bytes = 1 slot
}
```

### Use Mappings Over Arrays

```solidity
// BAD: Array iteration is expensive
address[] public users;

function isUser(address user) public view returns (bool) {
    for (uint i = 0; i < users.length; i++) {  // O(n) gas
        if (users[i] == user) return true;
    }
    return false;
}

// GOOD: Mapping lookup is O(1)
mapping(address => bool) public isUser;
```

### Cache Storage Variables

```solidity
// BAD: Multiple storage reads
function bad() external {
    for (uint i = 0; i < array.length; i++) {  // SLOAD each iteration
        total += values[i];
    }
}

// GOOD: Cache in memory
function good() external {
    uint256 len = array.length;  // Cache length
    uint256 _total = total;      // Cache total
    
    for (uint i = 0; i < len; i++) {
        _total += values[i];
    }
    
    total = _total;  // Single SSTORE
}
```

## Function Optimization

### Use External vs Public

```solidity
// External is cheaper when called externally
// (calldata vs memory for array params)
function processExternal(uint256[] calldata data) external {
    // calldata is read-only, cheaper
}

function processPublic(uint256[] memory data) public {
    // memory copies data, more expensive
}
```

### Short-Circuit Conditions

```solidity
// BAD: Always evaluates both
function bad(uint256 x) external view {
    require(expensiveCheck() && x > 0);
}

// GOOD: Cheap check first
function good(uint256 x) external view {
    require(x > 0 && expensiveCheck());
}
```

### Use Custom Errors

```solidity
// BAD: String errors (expensive)
require(balance >= amount, "Insufficient balance");
// ~24 bytes of error string

// GOOD: Custom errors (cheap)
error InsufficientBalance(uint256 available, uint256 required);

if (balance < amount) {
    revert InsufficientBalance(balance, amount);
}
// ~4 bytes selector + encoded args
```

### Unchecked Math

```solidity
// When you're sure there's no overflow
function sum(uint256[] calldata nums) external pure returns (uint256) {
    uint256 total;
    uint256 len = nums.length;
    
    for (uint256 i; i < len;) {
        unchecked {
            total += nums[i];
            ++i;  // Pre-increment is slightly cheaper
        }
    }
    
    return total;
}
```

## Calldata Optimization

```solidity
// Use calldata for read-only array params
function processData(
    bytes calldata data,      // calldata
    uint256[] calldata ids    // calldata
) external {
    // Can't modify calldata, but much cheaper
}

// Use memory only when modification needed
function modifyData(
    uint256[] memory ids  // memory - can modify
) external {
    ids[0] = 100;  // Modification allowed
}
```

## Assembly Optimizations

```solidity
// Check if address is contract
function isContract(address addr) internal view returns (bool) {
    uint256 size;
    assembly {
        size := extcodesize(addr)
    }
    return size > 0;
}

// Efficient address comparison
function efficientCompare(address a, address b) internal pure returns (bool) {
    assembly {
        // Direct comparison without bool conversion
        if eq(a, b) { return(0, 0x20) }
    }
    return false;
}

// Efficient array sum
function sumArray(uint256[] calldata arr) external pure returns (uint256 sum) {
    assembly {
        let len := arr.length
        let ptr := arr.offset
        
        for { let i := 0 } lt(i, len) { i := add(i, 1) } {
            sum := add(sum, calldataload(add(ptr, mul(i, 0x20))))
        }
    }
}
```

## Pattern Optimizations

### Batch Operations

```solidity
// BAD: Multiple transactions
function transferOne(address to, uint256 amount) external;

// GOOD: Batch in one transaction
function transferBatch(
    address[] calldata recipients,
    uint256[] calldata amounts
) external {
    uint256 len = recipients.length;
    for (uint256 i; i < len;) {
        _transfer(recipients[i], amounts[i]);
        unchecked { ++i; }
    }
}
```

### Use Constants & Immutables

```solidity
// Storage slot (expensive)
uint256 public fee = 100;

// Constant (embedded in bytecode, free)
uint256 public constant FEE = 100;

// Immutable (set once in constructor, cheap to read)
address public immutable OWNER;

constructor() {
    OWNER = msg.sender;
}
```

### Minimize State Changes

```solidity
// BAD: Write every iteration
function bad(uint256[] calldata amounts) external {
    for (uint256 i = 0; i < amounts.length; i++) {
        totalSupply += amounts[i];  // SSTORE each time
    }
}

// GOOD: Single write
function good(uint256[] calldata amounts) external {
    uint256 sum;
    for (uint256 i = 0; i < amounts.length; i++) {
        sum += amounts[i];
    }
    totalSupply += sum;  // Single SSTORE
}
```

## Gas Comparison Table

```
┌────────────────────────────────────────────────────────────────┐
│                   GAS SAVINGS CHEATSHEET                        │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Optimization                          │ Gas Saved              │
│  ─────────────────────────────────────────────────────────────  │
│  Custom errors vs require strings      │ ~50-200 gas/error     │
│  Caching storage in memory             │ ~100 gas/read         │
│  ++i vs i++                            │ ~5 gas                │
│  != 0 vs > 0 for unsigned              │ ~3 gas                │
│  external vs public (array params)     │ ~200+ gas             │
│  calldata vs memory                    │ ~60 gas/param         │
│  Short strings (< 32 bytes)            │ ~200 gas              │
│  Immutable vs storage                  │ ~2100 gas/read        │
│  Packing storage variables             │ ~15000 gas/slot       │
│  unchecked { ++i }                     │ ~40 gas/iteration     │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Testing Gas Usage

```typescript
// hardhat.config.ts
import "hardhat-gas-reporter";

// config
gasReporter: {
  enabled: true,
  currency: 'USD',
  coinmarketcap: 'API_KEY',
}
```

```solidity
// In tests
function test_GasUsage() public {
    uint256 gasBefore = gasleft();
    
    contract.expensiveFunction();
    
    uint256 gasUsed = gasBefore - gasleft();
    console.log("Gas used:", gasUsed);
    
    assertLt(gasUsed, 50000, "Too much gas");
}
```
