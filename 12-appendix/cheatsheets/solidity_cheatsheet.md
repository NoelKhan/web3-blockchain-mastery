# Solidity Cheat Sheet

## Data Types

```solidity
// Value Types
bool flag = true;
uint256 num = 100;           // 0 to 2^256-1
int256 signed = -50;         // -2^255 to 2^255-1
address addr = 0x123...;     // 20 bytes
address payable pay = payable(addr);
bytes32 hash = keccak256("data");

// Reference Types
string memory name = "hello";
bytes memory data = hex"001122";
uint256[] memory arr = new uint256[](10);
mapping(address => uint256) balances;

// Fixed Arrays
uint256[5] fixed;

// Structs
struct User {
    address addr;
    uint256 balance;
}

// Enums
enum Status { Pending, Active, Closed }
```

## Visibility

```solidity
public    // Anyone can call, auto-getter for state vars
external  // Only from outside (cheaper for arrays)
internal  // This contract + children
private   // Only this contract
```

## Functions

```solidity
// Basic
function name() public returns (uint256) {}

// View (reads state)
function get() public view returns (uint256) {}

// Pure (no state access)
function add(uint a, uint b) public pure returns (uint) {}

// Payable (receives ETH)
function deposit() public payable {}

// Modifiers
function admin() public onlyOwner {}

// Multiple returns
function multi() public returns (uint a, uint b) {
    return (1, 2);
}
```

## Modifiers

```solidity
modifier onlyOwner() {
    require(msg.sender == owner, "Not owner");
    _;  // Continue execution
}

modifier nonReentrant() {
    require(!locked);
    locked = true;
    _;
    locked = false;
}
```

## Events

```solidity
event Transfer(
    address indexed from,
    address indexed to,
    uint256 value
);

emit Transfer(msg.sender, recipient, amount);
```

## Errors

```solidity
// Custom errors (gas efficient)
error InsufficientBalance(uint256 available, uint256 required);

function withdraw(uint256 amount) public {
    if (balance < amount) {
        revert InsufficientBalance(balance, amount);
    }
}

// Require (legacy)
require(amount > 0, "Amount must be positive");

// Assert (invariants)
assert(totalSupply == sum);
```

## Control Flow

```solidity
// If/else
if (x > 0) {
    // ...
} else if (x == 0) {
    // ...
} else {
    // ...
}

// Loops
for (uint i = 0; i < 10; i++) {}
while (condition) {}

// Ternary
uint max = a > b ? a : b;
```

## Inheritance

```solidity
contract Child is Parent1, Parent2 {
    constructor() Parent1() Parent2() {}
    
    function foo() public override(Parent1, Parent2) {}
}

abstract contract Base {
    function mustImplement() public virtual;
}

interface IERC20 {
    function transfer(address to, uint256 amount) external returns (bool);
}
```

## Global Variables

```solidity
msg.sender      // Caller address
msg.value       // ETH sent (wei)
msg.data        // Calldata

block.timestamp // Current time
block.number    // Block number
block.chainid   // Chain ID

tx.origin       // Original sender (avoid!)
tx.gasprice     // Gas price

gasleft()       // Remaining gas
```

## ETH Transfer

```solidity
// Recommended
(bool success, ) = recipient.call{value: amount}("");
require(success, "Transfer failed");

// Legacy (avoid)
payable(addr).transfer(amount);  // 2300 gas, reverts
payable(addr).send(amount);      // 2300 gas, returns bool
```

## Storage vs Memory vs Calldata

```solidity
// Storage: persistent, expensive
uint256 public stored;

// Memory: temporary, modifiable
function process(uint256[] memory data) public {}

// Calldata: temporary, read-only, cheapest
function process(uint256[] calldata data) external {}
```

## Common Patterns

```solidity
// Ownable
address public owner;
modifier onlyOwner() {
    require(msg.sender == owner);
    _;
}

// Pausable
bool public paused;
modifier whenNotPaused() {
    require(!paused);
    _;
}

// Reentrancy Guard
bool private locked;
modifier nonReentrant() {
    require(!locked);
    locked = true;
    _;
    locked = false;
}

// Pull Payment
mapping(address => uint256) public pendingWithdrawals;
function withdraw() public {
    uint256 amount = pendingWithdrawals[msg.sender];
    pendingWithdrawals[msg.sender] = 0;
    payable(msg.sender).transfer(amount);
}
```

## Assembly (Yul)

```solidity
function getBalance(address addr) public view returns (uint256) {
    assembly {
        let bal := balance(addr)
        mstore(0x00, bal)
        return(0x00, 32)
    }
}
```

## Gas Optimization Tips

```solidity
// Use calldata instead of memory for external functions
// Use uint256 instead of smaller uints (unless packing)
// Cache storage reads in memory
// Use ++i instead of i++
// Use custom errors instead of require strings
// Short-circuit conditions (cheap checks first)
// Pack storage variables
// Use immutable for constructor-set values
// Use constant for compile-time values
```

## ERC Standards

```
ERC-20:   Fungible tokens
ERC-721:  Non-fungible tokens (NFTs)
ERC-1155: Multi-token standard
ERC-2612: Permit (gasless approvals)
ERC-4626: Tokenized vaults
ERC-4337: Account abstraction
```
