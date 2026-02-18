# Advanced Solidity

> Master advanced patterns and low-level optimization

## Learning Objectives

- Understand inheritance and interfaces
- Master assembly and low-level calls
- Learn proxy patterns for upgradeability
- Optimize gas consumption
- Implement advanced design patterns

---

## 1. Inheritance & Interfaces

### Inheritance Hierarchy

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// Base contract
contract Ownable {
    address public owner;
    
    event OwnershipTransferred(address indexed oldOwner, address indexed newOwner);
    
    constructor() {
        owner = msg.sender;
    }
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    function transferOwnership(address newOwner) public virtual onlyOwner {
        require(newOwner != address(0), "Invalid address");
        emit OwnershipTransferred(owner, newOwner);
        owner = newOwner;
    }
}

// Derived contract
contract Pausable is Ownable {
    bool public paused;
    
    event Paused(address account);
    event Unpaused(address account);
    
    modifier whenNotPaused() {
        require(!paused, "Paused");
        _;
    }
    
    function pause() external onlyOwner {
        paused = true;
        emit Paused(msg.sender);
    }
    
    function unpause() external onlyOwner {
        paused = false;
        emit Unpaused(msg.sender);
    }
}

// Multiple inheritance
contract MyToken is Ownable, Pausable {
    mapping(address => uint256) public balances;
    
    // Override with super call
    function transferOwnership(address newOwner) public override onlyOwner {
        // Additional logic
        require(balances[newOwner] > 0, "New owner must have balance");
        super.transferOwnership(newOwner);
    }
    
    function transfer(address to, uint256 amount) external whenNotPaused {
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
}
```

### Interfaces and Abstract Contracts

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// Interface - only function signatures
interface IERC20 {
    function totalSupply() external view returns (uint256);
    function balanceOf(address account) external view returns (uint256);
    function transfer(address to, uint256 amount) external returns (bool);
    function allowance(address owner, address spender) external view returns (uint256);
    function approve(address spender, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
    
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
}

// Abstract contract - partial implementation
abstract contract ERC20Base is IERC20 {
    mapping(address => uint256) internal _balances;
    mapping(address => mapping(address => uint256)) internal _allowances;
    uint256 internal _totalSupply;
    
    function totalSupply() public view virtual override returns (uint256) {
        return _totalSupply;
    }
    
    function balanceOf(address account) public view virtual override returns (uint256) {
        return _balances[account];
    }
    
    // Must be implemented by derived contract
    function _beforeTokenTransfer(address from, address to, uint256 amount) internal virtual;
}

// Concrete implementation
contract MyERC20 is ERC20Base {
    string public name;
    string public symbol;
    
    constructor(string memory _name, string memory _symbol) {
        name = _name;
        symbol = _symbol;
    }
    
    function transfer(address to, uint256 amount) external override returns (bool) {
        _beforeTokenTransfer(msg.sender, to, amount);
        _balances[msg.sender] -= amount;
        _balances[to] += amount;
        emit Transfer(msg.sender, to, amount);
        return true;
    }
    
    // Implement abstract function
    function _beforeTokenTransfer(address from, address to, uint256 amount) internal virtual override {
        // Hook for derived contracts
    }
    
    // Implement remaining interface functions...
    function allowance(address owner, address spender) external view override returns (uint256) {
        return _allowances[owner][spender];
    }
    
    function approve(address spender, uint256 amount) external override returns (bool) {
        _allowances[msg.sender][spender] = amount;
        emit Approval(msg.sender, spender, amount);
        return true;
    }
    
    function transferFrom(address from, address to, uint256 amount) external override returns (bool) {
        _allowances[from][msg.sender] -= amount;
        _beforeTokenTransfer(from, to, amount);
        _balances[from] -= amount;
        _balances[to] += amount;
        emit Transfer(from, to, amount);
        return true;
    }
}
```

---

## 2. Low-Level Calls

### Call Types

```
┌─────────────────────────────────────────────────────────────────┐
│                    LOW-LEVEL CALLS                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  CALL                                                            │
│  ────                                                            │
│  • Executes code in TARGET's context                             │
│  • msg.sender = calling contract                                 │
│  • Storage changes affect TARGET                                 │
│                                                                  │
│  ┌─────────┐    call()     ┌─────────┐                          │
│  │Contract │──────────────▶│ Target  │                          │
│  │    A    │               │         │                          │
│  │         │               │ storage │ ← Modified               │
│  └─────────┘               └─────────┘                          │
│                                                                  │
│  DELEGATECALL                                                    │
│  ────────────                                                    │
│  • Executes TARGET's code in CALLER's context                    │
│  • msg.sender = original caller (preserved)                      │
│  • Storage changes affect CALLER                                 │
│                                                                  │
│  ┌─────────┐  delegatecall ┌─────────┐                          │
│  │Contract │──────────────▶│ Target  │                          │
│  │    A    │               │  code   │                          │
│  │ storage │ ← Modified    └─────────┘                          │
│  └─────────┘                                                    │
│                                                                  │
│  STATICCALL                                                      │
│  ──────────                                                      │
│  • Read-only call (reverts if state modified)                    │
│  • Used for view/pure functions                                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Implementation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract LowLevelCalls {
    event CallResult(bool success, bytes data);
    
    // ═══════════════════════════════════════════════════════════════
    // CALL
    // ═══════════════════════════════════════════════════════════════
    
    function callFunction(
        address target,
        bytes memory data
    ) external payable returns (bool, bytes memory) {
        // Low-level call with value
        (bool success, bytes memory returnData) = target.call{value: msg.value}(data);
        
        emit CallResult(success, returnData);
        return (success, returnData);
    }
    
    // Encoding calldata
    function encodeCall(uint256 amount) external pure returns (bytes memory) {
        // Method 1: abi.encodeWithSignature
        bytes memory data1 = abi.encodeWithSignature("transfer(address,uint256)", 
            0x1234567890123456789012345678901234567890, amount);
        
        // Method 2: abi.encodeWithSelector (more gas efficient)
        bytes4 selector = bytes4(keccak256("transfer(address,uint256)"));
        bytes memory data2 = abi.encodeWithSelector(selector,
            0x1234567890123456789012345678901234567890, amount);
        
        // Method 3: Using interface (safest)
        bytes memory data3 = abi.encodeCall(IERC20.transfer, 
            (0x1234567890123456789012345678901234567890, amount));
        
        return data3;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // DELEGATECALL
    // ═══════════════════════════════════════════════════════════════
    
    // Storage slot for implementation (used in proxies)
    bytes32 private constant IMPL_SLOT = 
        bytes32(uint256(keccak256("eip1967.proxy.implementation")) - 1);
    
    function delegateToImplementation(bytes memory data) external returns (bytes memory) {
        address impl;
        assembly {
            impl := sload(IMPL_SLOT)
        }
        
        (bool success, bytes memory returnData) = impl.delegatecall(data);
        require(success, "Delegatecall failed");
        
        return returnData;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // STATICCALL
    // ═══════════════════════════════════════════════════════════════
    
    function staticCallView(
        address target,
        bytes memory data
    ) external view returns (bytes memory) {
        (bool success, bytes memory returnData) = target.staticcall(data);
        require(success, "Staticcall failed");
        return returnData;
    }
}

interface IERC20 {
    function transfer(address to, uint256 amount) external returns (bool);
}
```

---

## 3. Inline Assembly (Yul)

### Basic Assembly

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract AssemblyBasics {
    // ═══════════════════════════════════════════════════════════════
    // BASIC OPERATIONS
    // ═══════════════════════════════════════════════════════════════
    
    function add(uint256 a, uint256 b) external pure returns (uint256 result) {
        assembly {
            result := add(a, b)
        }
    }
    
    function bitwiseOps(uint256 a, uint256 b) external pure returns (
        uint256 andResult,
        uint256 orResult,
        uint256 xorResult,
        uint256 notResult
    ) {
        assembly {
            andResult := and(a, b)
            orResult := or(a, b)
            xorResult := xor(a, b)
            notResult := not(a)
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // MEMORY OPERATIONS
    // ═══════════════════════════════════════════════════════════════
    
    function memoryOps() external pure returns (bytes32 result) {
        assembly {
            // Get free memory pointer
            let freePtr := mload(0x40)
            
            // Store value at free memory
            mstore(freePtr, 0x1234)
            
            // Load value
            result := mload(freePtr)
            
            // Update free memory pointer
            mstore(0x40, add(freePtr, 0x20))
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // STORAGE OPERATIONS
    // ═══════════════════════════════════════════════════════════════
    
    uint256 private storedValue; // Slot 0
    
    function storageOps(uint256 newValue) external returns (uint256 oldValue) {
        assembly {
            // Load from storage slot 0
            oldValue := sload(0)
            
            // Store to storage slot 0
            sstore(0, newValue)
        }
    }
    
    // Read arbitrary storage slot
    function readSlot(uint256 slot) external view returns (bytes32 value) {
        assembly {
            value := sload(slot)
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // CALLDATA OPERATIONS
    // ═══════════════════════════════════════════════════════════════
    
    function calldataOps() external pure returns (
        bytes4 selector,
        uint256 firstArg
    ) {
        assembly {
            // First 4 bytes = function selector
            selector := calldataload(0)
            
            // Arguments start at byte 4
            firstArg := calldataload(4)
            
            // Total calldata size
            let size := calldatasize()
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // CONTROL FLOW
    // ═══════════════════════════════════════════════════════════════
    
    function max(uint256 a, uint256 b) external pure returns (uint256 result) {
        assembly {
            // if-else using switch
            switch gt(a, b)
            case 1 { result := a }
            default { result := b }
        }
    }
    
    function sumArray(uint256[] memory arr) external pure returns (uint256 sum) {
        assembly {
            // Array layout in memory:
            // [length (32 bytes)][element 0][element 1]...
            
            let len := mload(arr)           // First word is length
            let dataPtr := add(arr, 0x20)   // Data starts after length
            
            // Loop
            for { let i := 0 } lt(i, len) { i := add(i, 1) } {
                sum := add(sum, mload(add(dataPtr, mul(i, 0x20))))
            }
        }
    }
}
```

### Advanced Assembly Patterns

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract AdvancedAssembly {
    // ═══════════════════════════════════════════════════════════════
    // EFFICIENT ETHER TRANSFER
    // ═══════════════════════════════════════════════════════════════
    
    function sendEther(address to, uint256 amount) external {
        assembly {
            // call(gas, to, value, inputOffset, inputSize, outputOffset, outputSize)
            let success := call(gas(), to, amount, 0, 0, 0, 0)
            if iszero(success) {
                revert(0, 0)
            }
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // EFFICIENT REVERT WITH MESSAGE
    // ═══════════════════════════════════════════════════════════════
    
    function revertWithMessage(string memory message) external pure {
        assembly {
            // Error(string) selector = 0x08c379a0
            let freePtr := mload(0x40)
            mstore(freePtr, 0x08c379a000000000000000000000000000000000000000000000000000000000)
            mstore(add(freePtr, 0x04), 0x20)  // String offset
            
            let len := mload(message)
            mstore(add(freePtr, 0x24), len)   // String length
            
            // Copy string data
            let dataPtr := add(message, 0x20)
            for { let i := 0 } lt(i, len) { i := add(i, 0x20) } {
                mstore(add(add(freePtr, 0x44), i), mload(add(dataPtr, i)))
            }
            
            revert(freePtr, add(0x44, mul(div(add(len, 31), 32), 32)))
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // CREATE2 DEPLOYMENT
    // ═══════════════════════════════════════════════════════════════
    
    function deployWithCreate2(
        bytes memory bytecode,
        bytes32 salt
    ) external returns (address deployed) {
        assembly {
            deployed := create2(
                0,                          // Value (ETH to send)
                add(bytecode, 0x20),       // Bytecode start
                mload(bytecode),           // Bytecode length
                salt                        // Salt
            )
            
            if iszero(deployed) {
                revert(0, 0)
            }
        }
    }
    
    // Compute CREATE2 address
    function computeCreate2Address(
        bytes memory bytecode,
        bytes32 salt
    ) external view returns (address) {
        bytes32 hash = keccak256(abi.encodePacked(
            bytes1(0xff),
            address(this),
            salt,
            keccak256(bytecode)
        ));
        return address(uint160(uint256(hash)));
    }
    
    // ═══════════════════════════════════════════════════════════════
    // EFFICIENT SIGNATURE RECOVERY
    // ═══════════════════════════════════════════════════════════════
    
    function recoverSigner(
        bytes32 hash,
        uint8 v,
        bytes32 r,
        bytes32 s
    ) external pure returns (address signer) {
        assembly {
            // Store data for ecrecover precompile
            let freePtr := mload(0x40)
            mstore(freePtr, hash)
            mstore(add(freePtr, 0x20), v)
            mstore(add(freePtr, 0x40), r)
            mstore(add(freePtr, 0x60), s)
            
            // Call ecrecover precompile at address 0x01
            let success := staticcall(
                gas(),
                0x01,           // ecrecover address
                freePtr,        // Input
                0x80,           // Input size (128 bytes)
                freePtr,        // Output location
                0x20            // Output size (32 bytes)
            )
            
            if iszero(success) {
                revert(0, 0)
            }
            
            signer := mload(freePtr)
        }
    }
}
```

---

## 4. Design Patterns

### Factory Pattern

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract TokenFactory {
    event TokenCreated(address indexed token, address indexed creator);
    
    address[] public deployedTokens;
    mapping(address => address[]) public creatorTokens;
    
    function createToken(
        string memory name,
        string memory symbol,
        uint256 initialSupply
    ) external returns (address) {
        SimpleToken token = new SimpleToken(name, symbol, initialSupply, msg.sender);
        
        deployedTokens.push(address(token));
        creatorTokens[msg.sender].push(address(token));
        
        emit TokenCreated(address(token), msg.sender);
        return address(token);
    }
    
    // CREATE2 for deterministic addresses
    function createTokenDeterministic(
        string memory name,
        string memory symbol,
        uint256 initialSupply,
        bytes32 salt
    ) external returns (address) {
        SimpleToken token = new SimpleToken{salt: salt}(
            name, symbol, initialSupply, msg.sender
        );
        
        deployedTokens.push(address(token));
        emit TokenCreated(address(token), msg.sender);
        return address(token);
    }
    
    function computeTokenAddress(
        string memory name,
        string memory symbol,
        uint256 initialSupply,
        bytes32 salt
    ) external view returns (address) {
        bytes memory bytecode = abi.encodePacked(
            type(SimpleToken).creationCode,
            abi.encode(name, symbol, initialSupply, msg.sender)
        );
        
        bytes32 hash = keccak256(abi.encodePacked(
            bytes1(0xff),
            address(this),
            salt,
            keccak256(bytecode)
        ));
        
        return address(uint160(uint256(hash)));
    }
}

contract SimpleToken {
    string public name;
    string public symbol;
    uint256 public totalSupply;
    address public owner;
    mapping(address => uint256) public balanceOf;
    
    constructor(string memory _name, string memory _symbol, uint256 _supply, address _owner) {
        name = _name;
        symbol = _symbol;
        totalSupply = _supply;
        owner = _owner;
        balanceOf[_owner] = _supply;
    }
}
```

### Clone Pattern (Minimal Proxy - EIP-1167)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract CloneFactory {
    address public immutable implementation;
    
    event CloneCreated(address indexed clone);
    
    constructor(address _implementation) {
        implementation = _implementation;
    }
    
    function createClone() external returns (address clone) {
        clone = _createClone(implementation);
        emit CloneCreated(clone);
    }
    
    function _createClone(address impl) internal returns (address clone) {
        assembly {
            // EIP-1167 minimal proxy bytecode
            // 0x3d602d80600a3d3981f3363d3d373d3d3d363d73{impl}5af43d82803e903d91602b57fd5bf3
            
            let ptr := mload(0x40)
            mstore(ptr, 0x3d602d80600a3d3981f3363d3d373d3d3d363d73000000000000000000000000)
            mstore(add(ptr, 0x14), shl(0x60, impl))
            mstore(add(ptr, 0x28), 0x5af43d82803e903d91602b57fd5bf30000000000000000000000000000000000)
            
            clone := create(0, ptr, 0x37)
            if iszero(clone) { revert(0, 0) }
        }
    }
    
    function createCloneDeterministic(bytes32 salt) external returns (address clone) {
        clone = _createCloneDeterministic(implementation, salt);
        emit CloneCreated(clone);
    }
    
    function _createCloneDeterministic(address impl, bytes32 salt) internal returns (address clone) {
        assembly {
            let ptr := mload(0x40)
            mstore(ptr, 0x3d602d80600a3d3981f3363d3d373d3d3d363d73000000000000000000000000)
            mstore(add(ptr, 0x14), shl(0x60, impl))
            mstore(add(ptr, 0x28), 0x5af43d82803e903d91602b57fd5bf30000000000000000000000000000000000)
            
            clone := create2(0, ptr, 0x37, salt)
            if iszero(clone) { revert(0, 0) }
        }
    }
}
```

---

## 5. Practice Exercises

### Exercise 1: Implement Multi-Sig Wallet

Create a contract requiring multiple signatures for transactions.

### Exercise 2: Create Upgradeable Token

Implement a token using the proxy pattern that can be upgraded.

### Exercise 3: Gas Golf Challenge

Optimize a given contract to use minimum gas.

---

## Self-Check Questions

1. What's the difference between `call` and `delegatecall`?
2. How does `CREATE2` determine contract addresses?
3. What is the EIP-1167 minimal proxy pattern?
4. When would you use inline assembly?
5. How do you safely use `delegatecall`?

---

**Next: [Security Patterns](../security-patterns/security_patterns_guide.md)**
