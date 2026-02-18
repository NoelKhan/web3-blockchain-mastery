# Solidity Basics

> Learn the smart contract programming language

## Learning Objectives

- Understand Solidity syntax and structure
- Master data types and variables
- Learn functions and visibility
- Understand control structures
- Work with mappings and arrays

---

## 1. Contract Structure

### Basic Contract Anatomy

```solidity
// SPDX-License-Identifier: MIT        // License identifier (required)
pragma solidity ^0.8.20;               // Compiler version

// Import statements
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "./MyLibrary.sol";

// Interface definition
interface IMyInterface {
    function doSomething() external returns (uint256);
}

// Contract definition
contract MyContract {
    // State variables (stored on blockchain)
    uint256 public totalSupply;
    address public owner;
    mapping(address => uint256) public balances;
    
    // Events (for logging)
    event Transfer(address indexed from, address indexed to, uint256 value);
    
    // Errors (gas efficient)
    error InsufficientBalance(uint256 available, uint256 required);
    
    // Modifiers (reusable checks)
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    // Constructor (runs once on deployment)
    constructor(uint256 _initialSupply) {
        owner = msg.sender;
        totalSupply = _initialSupply;
        balances[msg.sender] = _initialSupply;
    }
    
    // Functions
    function transfer(address to, uint256 amount) public returns (bool) {
        if (balances[msg.sender] < amount) {
            revert InsufficientBalance(balances[msg.sender], amount);
        }
        
        balances[msg.sender] -= amount;
        balances[to] += amount;
        
        emit Transfer(msg.sender, to, amount);
        return true;
    }
    
    // Receive ETH
    receive() external payable {}
    
    // Fallback
    fallback() external payable {}
}
```

---

## 2. Data Types

### Value Types

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract DataTypes {
    // ═══════════════════════════════════════════════════════════════
    // INTEGERS
    // ═══════════════════════════════════════════════════════════════
    
    // Unsigned integers (>= 0)
    uint8 public smallNumber = 255;           // 0 to 255
    uint16 public mediumNumber = 65535;       // 0 to 65,535
    uint256 public bigNumber = type(uint256).max;  // 0 to 2^256-1
    uint public defaultUint;                  // alias for uint256
    
    // Signed integers (can be negative)
    int8 public signedSmall = -128;           // -128 to 127
    int256 public signedBig;                  // -2^255 to 2^255-1
    
    // ═══════════════════════════════════════════════════════════════
    // BOOLEAN
    // ═══════════════════════════════════════════════════════════════
    
    bool public isActive = true;
    bool public isPaused = false;
    
    // ═══════════════════════════════════════════════════════════════
    // ADDRESS
    // ═══════════════════════════════════════════════════════════════
    
    address public user = 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266;
    address payable public payableUser;  // Can receive ETH
    
    // Address members
    function addressExample() external view returns (uint256) {
        return user.balance;           // ETH balance
        // user.code                   // Contract bytecode
        // user.codehash              // Hash of bytecode
    }
    
    // ═══════════════════════════════════════════════════════════════
    // BYTES
    // ═══════════════════════════════════════════════════════════════
    
    bytes1 public singleByte = 0xff;
    bytes32 public hash = keccak256("hello");
    bytes public dynamicBytes = "hello";     // Dynamic size
    
    // ═══════════════════════════════════════════════════════════════
    // STRING
    // ═══════════════════════════════════════════════════════════════
    
    string public name = "MyToken";
    // Strings are UTF-8 encoded
    // No native string manipulation (use bytes)
    
    // ═══════════════════════════════════════════════════════════════
    // ENUM
    // ═══════════════════════════════════════════════════════════════
    
    enum Status { Pending, Active, Completed, Cancelled }
    Status public currentStatus = Status.Pending;
    
    function setStatus(Status _status) external {
        currentStatus = _status;
    }
}
```

### Reference Types

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ReferenceTypes {
    // ═══════════════════════════════════════════════════════════════
    // ARRAYS
    // ═══════════════════════════════════════════════════════════════
    
    // Fixed-size array
    uint256[5] public fixedArray = [1, 2, 3, 4, 5];
    
    // Dynamic array
    uint256[] public dynamicArray;
    
    function arrayOperations() external {
        // Push (only dynamic arrays)
        dynamicArray.push(100);
        
        // Pop (removes last element)
        dynamicArray.pop();
        
        // Length
        uint256 len = dynamicArray.length;
        
        // Access by index
        uint256 first = dynamicArray[0];
        
        // Delete (sets to default, doesn't shrink)
        delete dynamicArray[0];
    }
    
    // ═══════════════════════════════════════════════════════════════
    // MAPPINGS
    // ═══════════════════════════════════════════════════════════════
    
    // Simple mapping
    mapping(address => uint256) public balances;
    
    // Nested mapping
    mapping(address => mapping(address => uint256)) public allowances;
    
    // Mapping with struct
    mapping(uint256 => User) public users;
    
    function mappingOperations() external {
        // Set value
        balances[msg.sender] = 100;
        
        // Get value (returns 0 for non-existent keys)
        uint256 balance = balances[msg.sender];
        
        // Delete (sets to default)
        delete balances[msg.sender];
        
        // Nested mapping
        allowances[msg.sender][address(this)] = 1000;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // STRUCTS
    // ═══════════════════════════════════════════════════════════════
    
    struct User {
        uint256 id;
        string name;
        address wallet;
        bool isActive;
    }
    
    User public admin;
    User[] public userList;
    
    function structOperations() external {
        // Create struct - method 1 (positional)
        User memory user1 = User(1, "Alice", msg.sender, true);
        
        // Create struct - method 2 (named)
        User memory user2 = User({
            id: 2,
            name: "Bob",
            wallet: msg.sender,
            isActive: true
        });
        
        // Add to array
        userList.push(user1);
        
        // Modify storage struct
        admin.name = "Charlie";
        admin.isActive = true;
    }
}
```

### Data Locations

```
┌─────────────────────────────────────────────────────────────────┐
│                    DATA LOCATIONS                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  STORAGE                     MEMORY                  CALLDATA    │
│  ───────                     ──────                  ────────    │
│                                                                  │
│  • Persistent               • Temporary              • Temporary │
│  • Expensive                • Cheaper                • Cheapest  │
│  • State variables          • Local variables        • Read-only │
│  • Between calls            • Within function        • Function  │
│                                                       params     │
│                                                                  │
│  RULES:                                                          │
│  ──────                                                          │
│  • State variables → always storage                              │
│  • Function params:                                              │
│    - external → calldata (required for arrays/structs)           │
│    - public/internal → memory or calldata                        │
│  • Local variables (reference types) → memory or storage ref     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

```solidity
contract DataLocations {
    uint256[] public storageArray;  // Storage
    
    // calldata = read-only, cheapest for external functions
    function processCalldata(uint256[] calldata data) external pure returns (uint256) {
        return data[0];
        // data[0] = 1;  // ERROR: calldata is immutable
    }
    
    // memory = read/write, copies data
    function processMemory(uint256[] memory data) public pure returns (uint256) {
        data[0] = 999;  // OK: modifies copy
        return data[0];
    }
    
    // storage = reference to state
    function processStorage() external {
        uint256[] storage ref = storageArray;  // Reference, not copy
        ref.push(1);  // Modifies storageArray!
    }
}
```

---

## 3. Functions

### Function Visibility

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract FunctionVisibility {
    uint256 private value;
    
    // ═══════════════════════════════════════════════════════════════
    // PUBLIC
    // ═══════════════════════════════════════════════════════════════
    // • Callable from anywhere (internal + external)
    // • Generates automatic getter for state variables
    
    function publicFunction() public view returns (uint256) {
        return value;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // EXTERNAL
    // ═══════════════════════════════════════════════════════════════
    // • Only callable from outside the contract
    // • More gas efficient for large arrays (uses calldata)
    
    function externalFunction(uint256[] calldata data) external pure returns (uint256) {
        return data.length;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // INTERNAL
    // ═══════════════════════════════════════════════════════════════
    // • Callable from this contract and derived contracts
    // • Like "protected" in other languages
    
    function internalFunction() internal view returns (uint256) {
        return value;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // PRIVATE
    // ═══════════════════════════════════════════════════════════════
    // • Only callable from this contract
    // • NOT inherited
    
    function privateFunction() private view returns (uint256) {
        return value;
    }
    
    // Usage example
    function demonstrateVisibility() public view returns (uint256) {
        // publicFunction();      // ✓ OK
        // internalFunction();    // ✓ OK
        // privateFunction();     // ✓ OK
        // externalFunction([]);  // ✗ Cannot call external from inside
        // this.externalFunction([]);  // ✓ OK (but wastes gas)
        
        return value;
    }
}
```

### Function Modifiers

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract FunctionModifiers {
    // ═══════════════════════════════════════════════════════════════
    // STATE MUTABILITY
    // ═══════════════════════════════════════════════════════════════
    
    uint256 public value;
    
    // view: reads state, doesn't modify
    function getValue() public view returns (uint256) {
        return value;  // ✓ Reading OK
        // value = 1;  // ✗ Cannot modify
    }
    
    // pure: doesn't read or modify state
    function add(uint256 a, uint256 b) public pure returns (uint256) {
        return a + b;
        // return value;  // ✗ Cannot read state
    }
    
    // payable: can receive ETH
    function deposit() public payable {
        // msg.value contains sent ETH
    }
    
    // default (no modifier): can read and modify state
    function setValue(uint256 _value) public {
        value = _value;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // CUSTOM MODIFIERS
    // ═══════════════════════════════════════════════════════════════
    
    address public owner;
    bool public paused;
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;  // Continue with function
    }
    
    modifier whenNotPaused() {
        require(!paused, "Contract paused");
        _;
    }
    
    modifier validAddress(address _addr) {
        require(_addr != address(0), "Invalid address");
        _;
    }
    
    // Modifier with logic before AND after
    modifier noReentrant() {
        require(!locked, "Reentrant call");
        locked = true;
        _;
        locked = false;
    }
    
    bool private locked;
    
    // Using multiple modifiers
    function sensitiveFunction(address to) 
        external 
        onlyOwner 
        whenNotPaused 
        validAddress(to) 
    {
        // Function body
    }
}
```

### Return Values

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ReturnValues {
    // Single return
    function getNumber() public pure returns (uint256) {
        return 42;
    }
    
    // Named return (auto-returns)
    function getNamedNumber() public pure returns (uint256 result) {
        result = 42;
        // No explicit return needed
    }
    
    // Multiple returns
    function getMultiple() public pure returns (uint256, bool, string memory) {
        return (42, true, "hello");
    }
    
    // Named multiple returns
    function getNamedMultiple() public pure returns (
        uint256 num,
        bool flag,
        string memory text
    ) {
        num = 42;
        flag = true;
        text = "hello";
    }
    
    // Receiving multiple returns
    function useMultiple() public pure {
        // Get all values
        (uint256 a, bool b, string memory c) = getMultiple();
        
        // Ignore some values
        (uint256 x, , ) = getMultiple();
        
        // Get only last value
        (, , string memory z) = getMultiple();
    }
}
```

---

## 4. Control Structures

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ControlStructures {
    // ═══════════════════════════════════════════════════════════════
    // IF / ELSE
    // ═══════════════════════════════════════════════════════════════
    
    function checkValue(uint256 x) public pure returns (string memory) {
        if (x < 10) {
            return "small";
        } else if (x < 100) {
            return "medium";
        } else {
            return "large";
        }
    }
    
    // Ternary operator
    function ternary(uint256 x) public pure returns (uint256) {
        return x > 10 ? x * 2 : x;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // FOR LOOP
    // ═══════════════════════════════════════════════════════════════
    
    function sumArray(uint256[] memory arr) public pure returns (uint256) {
        uint256 sum = 0;
        for (uint256 i = 0; i < arr.length; i++) {
            sum += arr[i];
        }
        return sum;
    }
    
    // ⚠️ WARNING: Unbounded loops are dangerous!
    // Can run out of gas with large arrays
    
    // ═══════════════════════════════════════════════════════════════
    // WHILE LOOP
    // ═══════════════════════════════════════════════════════════════
    
    function countDown(uint256 start) public pure returns (uint256) {
        uint256 count = 0;
        while (start > 0) {
            start--;
            count++;
        }
        return count;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // DO WHILE
    // ═══════════════════════════════════════════════════════════════
    
    function doWhileExample(uint256 x) public pure returns (uint256) {
        uint256 result = 0;
        do {
            result += x;
            x--;
        } while (x > 0);
        return result;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // BREAK & CONTINUE
    // ═══════════════════════════════════════════════════════════════
    
    function findFirstEven(uint256[] memory arr) public pure returns (uint256) {
        for (uint256 i = 0; i < arr.length; i++) {
            if (arr[i] % 2 != 0) {
                continue;  // Skip odd numbers
            }
            return arr[i];  // Found even, return it
        }
        return 0;  // No even number found
    }
    
    function sumUntilLimit(uint256[] memory arr, uint256 limit) public pure returns (uint256) {
        uint256 sum = 0;
        for (uint256 i = 0; i < arr.length; i++) {
            if (sum + arr[i] > limit) {
                break;  // Stop if would exceed limit
            }
            sum += arr[i];
        }
        return sum;
    }
}
```

---

## 5. Error Handling

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ErrorHandling {
    mapping(address => uint256) public balances;
    
    // Custom errors (most gas efficient since 0.8.4)
    error InsufficientBalance(uint256 available, uint256 required);
    error Unauthorized(address caller);
    error InvalidAmount();
    
    // ═══════════════════════════════════════════════════════════════
    // REQUIRE - validate inputs and conditions
    // ═══════════════════════════════════════════════════════════════
    
    function transfer(address to, uint256 amount) public {
        // Validate input
        require(to != address(0), "Invalid address");
        require(amount > 0, "Amount must be positive");
        
        // Check condition
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // REVERT - with custom errors (gas efficient)
    // ═══════════════════════════════════════════════════════════════
    
    function transferWithCustomError(address to, uint256 amount) public {
        if (amount == 0) {
            revert InvalidAmount();
        }
        
        if (balances[msg.sender] < amount) {
            revert InsufficientBalance(balances[msg.sender], amount);
        }
        
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ASSERT - check invariants (should never fail)
    // ═══════════════════════════════════════════════════════════════
    
    function assertExample(uint256 x) public pure returns (uint256) {
        uint256 result = x * 2;
        
        // This should NEVER fail if code is correct
        // Used for catching bugs, not input validation
        assert(result >= x);  // Overflow check (redundant in 0.8+)
        
        return result;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // TRY / CATCH - handle external call failures
    // ═══════════════════════════════════════════════════════════════
    
    function tryCatchExample(address target) public returns (bool success) {
        IExternal external_ = IExternal(target);
        
        try external_.riskyFunction() returns (uint256 result) {
            // Success case
            return true;
        } catch Error(string memory reason) {
            // Revert with reason string
            emit CatchError(reason);
            return false;
        } catch Panic(uint256 errorCode) {
            // Assert failure or arithmetic error
            emit CatchPanic(errorCode);
            return false;
        } catch (bytes memory lowLevelData) {
            // Low level error
            emit CatchLowLevel(lowLevelData);
            return false;
        }
    }
    
    event CatchError(string reason);
    event CatchPanic(uint256 code);
    event CatchLowLevel(bytes data);
}

interface IExternal {
    function riskyFunction() external returns (uint256);
}
```

---

## 6. Complete Example: Simple Token

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title SimpleToken
 * @notice A basic ERC20-like token implementation
 * @dev Educational example - use OpenZeppelin for production
 */
contract SimpleToken {
    // State variables
    string public name;
    string public symbol;
    uint8 public constant decimals = 18;
    uint256 public totalSupply;
    
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    
    // Events
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    
    // Errors
    error InsufficientBalance(uint256 available, uint256 required);
    error InsufficientAllowance(uint256 available, uint256 required);
    error InvalidAddress();
    
    // Constructor
    constructor(string memory _name, string memory _symbol, uint256 _initialSupply) {
        name = _name;
        symbol = _symbol;
        
        // Mint initial supply to deployer
        _mint(msg.sender, _initialSupply * 10**decimals);
    }
    
    // Transfer tokens
    function transfer(address to, uint256 amount) external returns (bool) {
        _transfer(msg.sender, to, amount);
        return true;
    }
    
    // Approve spender
    function approve(address spender, uint256 amount) external returns (bool) {
        if (spender == address(0)) revert InvalidAddress();
        
        allowance[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }
    
    // Transfer from (using allowance)
    function transferFrom(address from, address to, uint256 amount) external returns (bool) {
        uint256 currentAllowance = allowance[from][msg.sender];
        
        if (currentAllowance < amount) {
            revert InsufficientAllowance(currentAllowance, amount);
        }
        
        // Decrease allowance (unless unlimited)
        if (currentAllowance != type(uint256).max) {
            allowance[from][msg.sender] = currentAllowance - amount;
        }
        
        _transfer(from, to, amount);
        return true;
    }
    
    // Internal transfer
    function _transfer(address from, address to, uint256 amount) internal {
        if (from == address(0) || to == address(0)) revert InvalidAddress();
        
        uint256 fromBalance = balanceOf[from];
        if (fromBalance < amount) {
            revert InsufficientBalance(fromBalance, amount);
        }
        
        unchecked {
            balanceOf[from] = fromBalance - amount;
            balanceOf[to] += amount;
        }
        
        emit Transfer(from, to, amount);
    }
    
    // Internal mint
    function _mint(address to, uint256 amount) internal {
        if (to == address(0)) revert InvalidAddress();
        
        totalSupply += amount;
        balanceOf[to] += amount;
        
        emit Transfer(address(0), to, amount);
    }
}
```

---

## Practice Exercises

### Exercise 1: Counter Contract

Create a contract with:

- A counter that can be incremented/decremented
- Only owner can reset to zero
- Event emitted on each change

### Exercise 2: Simple Vault

Create a contract where:

- Users can deposit ETH
- Users can withdraw their balance
- Owner can pause withdrawals

### Exercise 3: Whitelist

Create a contract with:

- Owner can add/remove addresses from whitelist
- Only whitelisted addresses can call protected function
- Event emitted on whitelist changes

---

## Self-Check Questions

1. What's the difference between `memory` and `calldata`?
2. When should you use `external` vs `public`?
3. What's the difference between `require` and `revert`?
4. Why are custom errors more gas efficient?
5. What does the `unchecked` block do?
6. How are mappings stored in contract storage?

---

**Next: [Solidity Advanced](../solidity-advanced/solidity_advanced_guide.md)**
