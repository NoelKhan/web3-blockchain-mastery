# Solidity Advanced: Design Patterns & Optimization

## Table of Contents

1. [Design Patterns](#design-patterns)
2. [Gas Optimization Techniques](#gas-optimization)
3. [Proxy Patterns](#proxy-patterns)
4. [Inline Assembly](#inline-assembly)
5. [Advanced Storage Patterns](#storage-patterns)
6. [Security Patterns](#security-patterns)
7. [Upgradeable Contracts](#upgradeable-contracts)
8. [Complete Advanced Examples](#examples)

---

## 1. Design Patterns {#design-patterns}

### Factory Pattern

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Token {
    string public name;
    address public owner;
    
    constructor(string memory _name, address _owner) {
        name = _name;
        owner = _owner;
    }
}

contract TokenFactory {
    Token[] public tokens;
    mapping(address => Token[]) public userTokens;
    
    event TokenCreated(address indexed token, address indexed owner, string name);
    
    function createToken(string memory _name) public returns (address) {
        Token newToken = new Token(_name, msg.sender);
        tokens.push(newToken);
        userTokens[msg.sender].push(newToken);
        
        emit TokenCreated(address(newToken), msg.sender, _name);
        return address(newToken);
    }
    
    function getUserTokens(address _user) public view returns (Token[] memory) {
        return userTokens[_user];
    }
    
    function getTokenCount() public view returns (uint256) {
        return tokens.length;
    }
}

// CREATE2 Factory for deterministic addresses
contract Create2Factory {
    event Deployed(address addr, uint256 salt);
    
    function deploy(bytes memory bytecode, uint256 salt) 
        public 
        returns (address) 
    {
        address addr;
        assembly {
            addr := create2(0, add(bytecode, 0x20), mload(bytecode), salt)
            if iszero(extcodesize(addr)) {
                revert(0, 0)
            }
        }
        emit Deployed(addr, salt);
        return addr;
    }
    
    function getAddress(bytes memory bytecode, uint256 salt)
        public
        view
        returns (address)
    {
        bytes32 hash = keccak256(
            abi.encodePacked(
                bytes1(0xff),
                address(this),
                salt,
                keccak256(bytecode)
            )
        );
        return address(uint160(uint256(hash)));
    }
}
```

### Registry Pattern

```solidity
contract Registry {
    mapping(string => address) private registry;
    address public owner;
    
    event Registered(string indexed name, address indexed addr);
    event Unregistered(string indexed name);
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    constructor() {
        owner = msg.sender;
    }
    
    function register(string memory name, address addr) public onlyOwner {
        require(registry[name] == address(0), "Name taken");
        registry[name] = addr;
        emit Registered(name, addr);
    }
    
    function unregister(string memory name) public onlyOwner {
        require(registry[name] != address(0), "Not registered");
        delete registry[name];
        emit Unregistered(name);
    }
    
    function resolve(string memory name) public view returns (address) {
        return registry[name];
    }
}
```

### Oracle Pattern

```solidity
contract Oracle {
    address public owner;
    mapping(bytes32 => uint256) private data;
    
    event DataUpdated(bytes32 indexed key, uint256 value, uint256 timestamp);
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    constructor() {
        owner = msg.sender;
    }
    
    function updateData(bytes32 key, uint256 value) public onlyOwner {
        data[key] = value;
        emit DataUpdated(key, value, block.timestamp);
    }
    
    function getData(bytes32 key) public view returns (uint256) {
        return data[key];
    }
}

contract OracleConsumer {
    Oracle public oracle;
    
    constructor(address _oracle) {
        oracle = Oracle(_oracle);
    }
    
    function getPrice(string memory symbol) public view returns (uint256) {
        bytes32 key = keccak256(abi.encodePacked("price", symbol));
        return oracle.getData(key);
    }
}
```

### State Machine Pattern

```solidity
contract StateMachine {
    enum State { Created, Locked, Inactive }
    
    State public state;
    address public seller;
    address public buyer;
    uint256 public value;
    
    event StateChanged(State from, State to);
    
    modifier onlyBuyer() {
        require(msg.sender == buyer, "Not buyer");
        _;
    }
    
    modifier onlySeller() {
        require(msg.sender == seller, "Not seller");
        _;
    }
    
    modifier inState(State _state) {
        require(state == _state, "Invalid state");
        _;
    }
    
    constructor() payable {
        seller = msg.sender;
        value = msg.value / 2;
        require(2 * value == msg.value, "Value must be even");
        state = State.Created;
    }
    
    function confirmPurchase() 
        public 
        payable 
        inState(State.Created) 
    {
        require(msg.value == 2 * value, "Incorrect value");
        buyer = msg.sender;
        changeState(State.Locked);
    }
    
    function confirmReceived() 
        public 
        onlyBuyer 
        inState(State.Locked) 
    {
        changeState(State.Inactive);
        payable(buyer).transfer(value);
        payable(seller).transfer(address(this).balance);
    }
    
    function changeState(State _newState) private {
        emit StateChanged(state, _newState);
        state = _newState;
    }
}
```

### Withdrawal Pattern (Pull over Push)

```solidity
contract WithdrawalPattern {
    mapping(address => uint256) public balances;
    
    event Deposited(address indexed user, uint256 amount);
    event Withdrawn(address indexed user, uint256 amount);
    
    function deposit() public payable {
        balances[msg.sender] += msg.value;
        emit Deposited(msg.sender, msg.value);
    }
    
    // Pull pattern: Users withdraw themselves
    function withdraw() public {
        uint256 amount = balances[msg.sender];
        require(amount > 0, "No balance");
        
        balances[msg.sender] = 0;  // Effects before interaction
        
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        
        emit Withdrawn(msg.sender, amount);
    }
    
    // Allow crediting balances from other functions
    function creditBalance(address user, uint256 amount) internal {
        balances[user] += amount;
    }
}
```

---

## 2. Gas Optimization Techniques {#gas-optimization}

### Storage Optimization

```solidity
contract StorageOptimization {
    // ❌ Bad: Each variable in separate slot (3 slots = 60,000 gas)
    uint256 a;  // Slot 0
    uint256 b;  // Slot 1
    uint256 c;  // Slot 2
    
    // ✅ Good: Pack variables (1 slot = 20,000 gas)
    uint128 x;  // Slot 0 (16 bytes)
    uint64 y;   // Slot 0 (8 bytes)
    uint64 z;   // Slot 0 (8 bytes)
    
    // ✅ Struct packing
    struct EfficientStruct {
        uint128 amount;     // 16 bytes
        uint64 timestamp;   // 8 bytes
        uint64 id;         // 8 bytes
        // Total: 32 bytes = 1 slot
    }
    
    struct InefficientStruct {
        uint256 amount;     // 32 bytes = 1 slot
        uint64 timestamp;   // 8 bytes = 1 slot (wastes 24 bytes)
        uint256 id;        // 32 bytes = 1 slot
        // Total: 96 bytes = 3 slots
    }
    
    // ✅ Pack booleans and addresses
    struct PackedData {
        address owner;      // 20 bytes
        bool isActive;      // 1 byte
        bool isVerified;    // 1 byte
        uint80 data;        // 10 bytes
        // Total: 32 bytes = 1 slot
    }
}
```

### Memory vs Storage

```solidity
contract MemoryVsStorage {
    struct Data {
        uint256 value;
        string text;
    }
    
    Data[] public dataArray;
    
    // ❌ Bad: Expensive storage reads in loop
    function inefficientLoop() public view returns (uint256) {
        uint256 sum = 0;
        for (uint i = 0; i < dataArray.length; i++) {
            sum += dataArray[i].value;  // SLOAD every iteration
        }
        return sum;
    }
    
    // ✅ Good: Cache storage in memory
    function efficientLoop() public view returns (uint256) {
        uint256 sum = 0;
        uint256 length = dataArray.length;  // Cache length
        for (uint i = 0; i < length; i++) {
            Data storage data = dataArray[i];  // Single SLOAD
            sum += data.value;
        }
        return sum;
    }
    
    // ✅ Use memory for temporary data
    function processData(uint256[] memory values) public pure returns (uint256) {
        uint256 sum = 0;
        for (uint i = 0; i < values.length; i++) {
            sum += values[i];
        }
        return sum;
    }
}
```

### Calldata Optimization

```solidity
contract CalldataOptimization {
    // ❌ Bad: Memory copies calldata (expensive)
    function inefficientSum(uint256[] memory data) 
        public 
        pure 
        returns (uint256) 
    {
        uint256 sum = 0;
        for (uint i = 0; i < data.length; i++) {
            sum += data[i];
        }
        return sum;
    }
    
    // ✅ Good: Direct calldata access (no copy)
    function efficientSum(uint256[] calldata data) 
        external 
        pure 
        returns (uint256) 
    {
        uint256 sum = 0;
        for (uint i = 0; i < data.length; i++) {
            sum += data[i];
        }
        return sum;
    }
    
    // ✅ Use calldata for strings
    function processString(string calldata text) 
        external 
        pure 
        returns (uint256) 
    {
        return bytes(text).length;
    }
}
```

### Short-Circuit Evaluation

```solidity
contract ShortCircuit {
    uint256 public expensiveValue;
    
    function expensiveCheck() internal view returns (bool) {
        // Simulate expensive operation
        uint256 temp = expensiveValue;
        for (uint i = 0; i < 100; i++) {
            temp += i;
        }
        return temp > 5000;
    }
    
    // ✅ Good: Cheap check first
    function optimizedValidation(uint256 amount) public view returns (bool) {
        return amount > 0 && expensiveCheck();  // expensiveCheck skipped if amount == 0
    }
    
    // ❌ Bad: Expensive check first
    function inefficientValidation(uint256 amount) public view returns (bool) {
        return expensiveCheck() && amount > 0;  // Always calls expensiveCheck
    }
}
```

### Batch Operations

```solidity
contract BatchOperations {
    mapping(address => uint256) public balances;
    
    // ❌ Bad: Multiple transactions
    function singleTransfer(address to, uint256 amount) public {
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
    
    // ✅ Good: Single transaction for multiple transfers
    function batchTransfer(
        address[] calldata recipients,
        uint256[] calldata amounts
    ) external {
        require(recipients.length == amounts.length, "Length mismatch");
        
        uint256 total = 0;
        for (uint i = 0; i < amounts.length; i++) {
            total += amounts[i];
        }
        
        require(balances[msg.sender] >= total, "Insufficient balance");
        balances[msg.sender] -= total;
        
        for (uint i = 0; i < recipients.length; i++) {
            balances[recipients[i]] += amounts[i];
        }
    }
}
```

### Unchecked Arithmetic

```solidity
contract UncheckedArithmetic {
    // ✅ Use unchecked when overflow is impossible
    function efficientLoop(uint256 n) public pure returns (uint256) {
        uint256 sum = 0;
        for (uint256 i = 0; i < n;) {
            sum += i;
            unchecked { i++; }  // i cannot overflow in realistic scenarios
        }
        return sum;
    }
    
    // ✅ Unchecked for known safe operations
    function calculateFee(uint256 amount) public pure returns (uint256) {
        uint256 fee;
        unchecked {
            fee = amount / 100;  // Division cannot overflow
        }
        return fee;
    }
}
```

### Custom Errors

```solidity
contract CustomErrors {
    error InsufficientBalance(uint256 available, uint256 required);
    error Unauthorized(address caller);
    error InvalidAmount(uint256 amount);
    
    mapping(address => uint256) public balances;
    
    // ✅ Custom errors: ~50 gas cheaper than require with string
    function transfer(address to, uint256 amount) public {
        if (balances[msg.sender] < amount) {
            revert InsufficientBalance(balances[msg.sender], amount);
        }
        if (amount == 0) {
            revert InvalidAmount(amount);
        }
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
    
    // ❌ Expensive: String error messages
    function transferOld(address to, uint256 amount) public {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        require(amount > 0, "Invalid amount");
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
}
```

---

## 3. Proxy Patterns {#proxy-patterns}

### Transparent Proxy

```solidity
// Implementation contract
contract ImplementationV1 {
    uint256 public value;
    
    function initialize(uint256 _value) public {
        value = _value;
    }
    
    function setValue(uint256 _value) public {
        value = _value;
    }
    
    function getValue() public view returns (uint256) {
        return value;
    }
}

// Transparent proxy
contract TransparentProxy {
    address public implementation;
    address public admin;
    
    constructor(address _implementation) {
        implementation = _implementation;
        admin = msg.sender;
    }
    
    modifier onlyAdmin() {
        require(msg.sender == admin, "Not admin");
        _;
    }
    
    function upgrade(address _newImplementation) external onlyAdmin {
        implementation = _newImplementation;
    }
    
    fallback() external payable {
        address impl = implementation;
        require(impl != address(0), "Implementation not set");
        
        assembly {
            calldatacopy(0, 0, calldatasize())
            let result := delegatecall(gas(), impl, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            
            switch result
            case 0 { revert(0, returndatasize()) }
            default { return(0, returndatasize()) }
        }
    }
    
    receive() external payable {}
}
```

### UUPS Proxy (Universal Upgradeable Proxy Standard)

```solidity
// UUPS Implementation
contract UUPSImplementation {
    bytes32 private constant IMPLEMENTATION_SLOT = 
        bytes32(uint256(keccak256("eip1967.proxy.implementation")) - 1);
    
    bytes32 private constant ADMIN_SLOT = 
        bytes32(uint256(keccak256("eip1967.proxy.admin")) - 1);
    
    uint256 public value;
    
    function initialize(uint256 _value) public {
        value = _value;
    }
    
    function setValue(uint256 _value) public {
        value = _value;
    }
    
    function upgradeTo(address newImplementation) public {
        address admin;
        bytes32 adminSlot = ADMIN_SLOT;
        assembly {
            admin := sload(adminSlot)
        }
        require(msg.sender == admin, "Not admin");
        
        bytes32 implSlot = IMPLEMENTATION_SLOT;
        assembly {
            sstore(implSlot, newImplementation)
        }
    }
}

// UUPS Proxy
contract UUPSProxy {
    bytes32 private constant IMPLEMENTATION_SLOT = 
        bytes32(uint256(keccak256("eip1967.proxy.implementation")) - 1);
    
    bytes32 private constant ADMIN_SLOT = 
        bytes32(uint256(keccak256("eip1967.proxy.admin")) - 1);
    
    constructor(address _implementation, address _admin) {
        bytes32 implSlot = IMPLEMENTATION_SLOT;
        bytes32 adminSlot = ADMIN_SLOT;
        assembly {
            sstore(implSlot, _implementation)
            sstore(adminSlot, _admin)
        }
    }
    
    fallback() external payable {
        bytes32 implSlot = IMPLEMENTATION_SLOT;
        address impl;
        assembly {
            impl := sload(implSlot)
        }
        
        assembly {
            calldatacopy(0, 0, calldatasize())
            let result := delegatecall(gas(), impl, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            
            switch result
            case 0 { revert(0, returndatasize()) }
            default { return(0, returndatasize()) }
        }
    }
}
```

### Beacon Proxy

```solidity
// Beacon
contract UpgradeBeacon {
    address public implementation;
    address public owner;
    
    event Upgraded(address indexed implementation);
    
    constructor(address _implementation) {
        implementation = _implementation;
        owner = msg.sender;
    }
    
    function upgrade(address _newImplementation) public {
        require(msg.sender == owner, "Not owner");
        implementation = _newImplementation;
        emit Upgraded(_newImplementation);
    }
}

// Beacon Proxy
contract BeaconProxy {
    address public beacon;
    
    constructor(address _beacon) {
        beacon = _beacon;
    }
    
    fallback() external payable {
        address impl = UpgradeBeacon(beacon).implementation();
        
        assembly {
            calldatacopy(0, 0, calldatasize())
            let result := delegatecall(gas(), impl, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            
            switch result
            case 0 { revert(0, returndatasize()) }
            default { return(0, returndatasize()) }
        }
    }
}
```

### Diamond Pattern (EIP-2535)

```solidity
contract Diamond {
    struct FacetCut {
        address facetAddress;
        bytes4[] functionSelectors;
    }
    
    mapping(bytes4 => address) public selectorToFacet;
    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
    
    function diamondCut(FacetCut[] memory _cuts) external {
        require(msg.sender == owner, "Not owner");
        
        for (uint i = 0; i < _cuts.length; i++) {
            address facetAddress = _cuts[i].facetAddress;
            bytes4[] memory selectors = _cuts[i].functionSelectors;
            
            for (uint j = 0; j < selectors.length; j++) {
                selectorToFacet[selectors[j]] = facetAddress;
            }
        }
    }
    
    fallback() external payable {
        address facet = selectorToFacet[msg.sig];
        require(facet != address(0), "Function not found");
        
        assembly {
            calldatacopy(0, 0, calldatasize())
            let result := delegatecall(gas(), facet, 0, calldatasize(), 0, 0)
            returndatacopy(0, 0, returndatasize())
            
            switch result
            case 0 { revert(0, returndatasize()) }
            default { return(0, returndatasize()) }
        }
    }
}
```

---

## 4. Inline Assembly {#inline-assembly}

### Basic Assembly Operations

```solidity
contract AssemblyBasics {
    function addAssembly(uint256 a, uint256 b) public pure returns (uint256) {
        uint256 result;
        assembly {
            result := add(a, b)
        }
        return result;
    }
    
    function getCodeSize(address addr) public view returns (uint256) {
        uint256 size;
        assembly {
            size := extcodesize(addr)
        }
        return size;
    }
    
    function getBalance(address addr) public view returns (uint256) {
        uint256 balance;
        assembly {
            balance := balance(addr)
        }
        return balance;
    }
}
```

### Memory Operations

```solidity
contract MemoryOperations {
    function allocateMemory(uint256 size) public pure returns (uint256) {
        uint256 ptr;
        assembly {
            ptr := mload(0x40)  // Get free memory pointer
            mstore(0x40, add(ptr, size))  // Update free memory pointer
        }
        return ptr;
    }
    
    function copyBytes(bytes memory data) public pure returns (bytes memory) {
        bytes memory result;
        assembly {
            let len := mload(data)
            result := mload(0x40)
            mstore(result, len)
            
            let dataPtr := add(data, 0x20)
            let resultPtr := add(result, 0x20)
            
            for { let i := 0 } lt(i, len) { i := add(i, 0x20) } {
                mstore(add(resultPtr, i), mload(add(dataPtr, i)))
            }
            
            mstore(0x40, add(resultPtr, len))
        }
        return result;
    }
}
```

### Efficient Hashing

```solidity
contract EfficientHashing {
    function hashTwo(uint256 a, uint256 b) public pure returns (bytes32) {
        bytes32 hash;
        assembly {
            let ptr := mload(0x40)
            mstore(ptr, a)
            mstore(add(ptr, 0x20), b)
            hash := keccak256(ptr, 0x40)
        }
        return hash;
    }
    
    function hashArray(uint256[] memory data) public pure returns (bytes32) {
        bytes32 hash;
        assembly {
            let ptr := add(data, 0x20)
            let len := mload(data)
            hash := keccak256(ptr, mul(len, 0x20))
        }
        return hash;
    }
}
```

### Custom Call Operations

```solidity
contract CustomCalls {
    function efficientCall(address target, bytes memory data) 
        public 
        returns (bool, bytes memory) 
    {
        bool success;
        bytes memory result;
        
        assembly {
            success := call(
                gas(),                  // Gas
                target,                 // Target address
                0,                      // Value
                add(data, 0x20),       // Input data pointer
                mload(data),           // Input data length
                0,                      // Output data pointer
                0                       // Output data length
            )
            
            let size := returndatasize()
            result := mload(0x40)
            mstore(result, size)
            returndatacopy(add(result, 0x20), 0, size)
            mstore(0x40, add(result, add(0x20, size)))
        }
        
        return (success, result);
    }
}
```

---

## 5. Advanced Storage Patterns {#storage-patterns}

### Eternal Storage

```solidity
contract EternalStorage {
    mapping(bytes32 => uint256) private uintStorage;
    mapping(bytes32 => string) private stringStorage;
    mapping(bytes32 => address) private addressStorage;
    mapping(bytes32 => bool) private boolStorage;
    
    address public owner;
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    constructor() {
        owner = msg.sender;
    }
    
    function getUint(bytes32 key) public view returns (uint256) {
        return uintStorage[key];
    }
    
    function setUint(bytes32 key, uint256 value) public onlyOwner {
        uintStorage[key] = value;
    }
    
    function getString(bytes32 key) public view returns (string memory) {
        return stringStorage[key];
    }
    
    function setString(bytes32 key, string memory value) public onlyOwner {
        stringStorage[key] = value;
    }
    
    function getAddress(bytes32 key) public view returns (address) {
        return addressStorage[key];
    }
    
    function setAddress(bytes32 key, address value) public onlyOwner {
        addressStorage[key] = value;
    }
}

// Logic contract using eternal storage
contract LogicContract {
    EternalStorage public eternalStorage;
    
    constructor(address _storage) {
        eternalStorage = EternalStorage(_storage);
    }
    
    function setValue(uint256 value) public {
        bytes32 key = keccak256("myValue");
        eternalStorage.setUint(key, value);
    }
    
    function getValue() public view returns (uint256) {
        bytes32 key = keccak256("myValue");
        return eternalStorage.getUint(key);
    }
}
```

### Struct Storage Pointers

```solidity
contract StructStorage {
    struct User {
        string name;
        uint256 balance;
        bool isActive;
    }
    
    mapping(address => User) private users;
    
    // ✅ Efficient: Direct storage manipulation
    function updateBalance(address user, uint256 amount) public {
        User storage userRef = users[user];
        userRef.balance += amount;  // Single SSTORE
    }
    
    // ❌ Inefficient: Multiple storage operations
    function updateBalanceInefficient(address user, uint256 amount) public {
        users[user].balance += amount;  // Multiple SLOAD/SSTORE
    }
    
    // ✅ Batch updates
    function updateUser(address user, string memory name, uint256 balance) public {
        User storage userRef = users[user];
        userRef.name = name;
        userRef.balance = balance;
        userRef.isActive = true;
    }
}
```

### Sparse Arrays

```solidity
contract SparseArray {
    mapping(uint256 => uint256) private data;
    mapping(uint256 => bool) private exists;
    uint256[] private indices;
    
    function set(uint256 index, uint256 value) public {
        if (!exists[index]) {
            indices.push(index);
            exists[index] = true;
        }
        data[index] = value;
    }
    
    function get(uint256 index) public view returns (uint256) {
        return data[index];
    }
    
    function remove(uint256 index) public {
        require(exists[index], "Index doesn't exist");
        delete data[index];
        delete exists[index];
        
        // Remove from indices array
        for (uint i = 0; i < indices.length; i++) {
            if (indices[i] == index) {
                indices[i] = indices[indices.length - 1];
                indices.pop();
                break;
            }
        }
    }
    
    function getAllIndices() public view returns (uint256[] memory) {
        return indices;
    }
}
```

---

## 6. Security Patterns {#security-patterns}

### Reentrancy Guard

```solidity
contract ReentrancyGuard {
    uint256 private constant NOT_ENTERED = 1;
    uint256 private constant ENTERED = 2;
    uint256 private status;
    
    constructor() {
        status = NOT_ENTERED;
    }
    
    modifier nonReentrant() {
        require(status != ENTERED, "Reentrancy detected");
        status = ENTERED;
        _;
        status = NOT_ENTERED;
    }
    
    mapping(address => uint256) public balances;
    
    function deposit() public payable {
        balances[msg.sender] += msg.value;
    }
    
    function withdraw() public nonReentrant {
        uint256 amount = balances[msg.sender];
        require(amount > 0, "No balance");
        
        balances[msg.sender] = 0;
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
}
```

### Access Control

```solidity
contract AccessControl {
    mapping(bytes32 => mapping(address => bool)) private roles;
    
    bytes32 public constant ADMIN_ROLE = keccak256("ADMIN_ROLE");
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    bytes32 public constant PAUSER_ROLE = keccak256("PAUSER_ROLE");
    
    event RoleGranted(bytes32 indexed role, address indexed account);
    event RoleRevoked(bytes32 indexed role, address indexed account);
    
    constructor() {
        _grantRole(ADMIN_ROLE, msg.sender);
    }
    
    modifier onlyRole(bytes32 role) {
        require(hasRole(role, msg.sender), "Access denied");
        _;
    }
    
    function hasRole(bytes32 role, address account) public view returns (bool) {
        return roles[role][account];
    }
    
    function grantRole(bytes32 role, address account) 
        public 
        onlyRole(ADMIN_ROLE) 
    {
        _grantRole(role, account);
    }
    
    function revokeRole(bytes32 role, address account) 
        public 
        onlyRole(ADMIN_ROLE) 
    {
        _revokeRole(role, account);
    }
    
    function _grantRole(bytes32 role, address account) private {
        if (!roles[role][account]) {
            roles[role][account] = true;
            emit RoleGranted(role, account);
        }
    }
    
    function _revokeRole(bytes32 role, address account) private {
        if (roles[role][account]) {
            roles[role][account] = false;
            emit RoleRevoked(role, account);
        }
    }
}
```

### Rate Limiting

```solidity
contract RateLimiter {
    mapping(address => uint256) public lastAction;
    mapping(address => uint256) public actionCount;
    
    uint256 public constant RATE_LIMIT = 5;  // Max actions
    uint256 public constant TIME_WINDOW = 1 hours;
    
    modifier rateLimit() {
        if (block.timestamp > lastAction[msg.sender] + TIME_WINDOW) {
            actionCount[msg.sender] = 0;
            lastAction[msg.sender] = block.timestamp;
        }
        
        require(actionCount[msg.sender] < RATE_LIMIT, "Rate limit exceeded");
        actionCount[msg.sender]++;
        _;
    }
    
    function performAction() public rateLimit {
        // Action logic
    }
}
```

### Emergency Stop

```solidity
contract EmergencyStop {
    address public owner;
    bool public paused;
    
    event Paused(address indexed account);
    event Unpaused(address indexed account);
    
    constructor() {
        owner = msg.sender;
    }
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    modifier whenNotPaused() {
        require(!paused, "Contract is paused");
        _;
    }
    
    modifier whenPaused() {
        require(paused, "Contract is not paused");
        _;
    }
    
    function pause() public onlyOwner whenNotPaused {
        paused = true;
        emit Paused(msg.sender);
    }
    
    function unpause() public onlyOwner whenPaused {
        paused = false;
        emit Unpaused(msg.sender);
    }
}
```

---

## 7. Upgradeable Contracts {#upgradeable-contracts}

### Initializer Pattern

```solidity
contract Initializable {
    bool private initialized;
    bool private initializing;
    
    modifier initializer() {
        require(
            initializing || !initialized,
            "Already initialized"
        );
        
        bool isTopLevelCall = !initializing;
        if (isTopLevelCall) {
            initializing = true;
            initialized = true;
        }
        
        _;
        
        if (isTopLevelCall) {
            initializing = false;
        }
    }
}

contract MyUpgradeableContract is Initializable {
    address public owner;
    uint256 public value;
    
    // Don't use constructor - use initialize instead
    function initialize(address _owner, uint256 _value) public initializer {
        owner = _owner;
        value = _value;
    }
    
    function setValue(uint256 _value) public {
        require(msg.sender == owner, "Not owner");
        value = _value;
    }
}
```

### Storage Gaps

```solidity
contract BaseV1 {
    uint256 public value1;
    uint256 public value2;
    
    // Reserve storage slots for future versions
    uint256[48] private __gap;
}

contract BaseV2 is BaseV1 {
    uint256 public value3;  // Uses first slot from __gap
    uint256 public value4;  // Uses second slot from __gap
    
    // Update gap
    uint256[46] private __gap;
}
```

---

## 8. Complete Advanced Examples {#examples}

### DEX with AMM (Automated Market Maker)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

interface IERC20 {
    function transfer(address to, uint256 amount) external returns (bool);
    function transferFrom(address from, address to, uint256 amount) external returns (bool);
    function balanceOf(address account) external view returns (uint256);
}

contract SimpleDEX {
    IERC20 public token0;
    IERC20 public token1;
    
    uint256 public reserve0;
    uint256 public reserve1;
    
    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    
    uint256 private constant MINIMUM_LIQUIDITY = 1000;
    
    event Mint(address indexed sender, uint256 amount0, uint256 amount1);
    event Burn(address indexed sender, uint256 amount0, uint256 amount1);
    event Swap(address indexed sender, uint256 amountIn, uint256 amountOut, address tokenIn);
    
    constructor(address _token0, address _token1) {
        token0 = IERC20(_token0);
        token1 = IERC20(_token1);
    }
    
    function addLiquidity(uint256 amount0, uint256 amount1) 
        external 
        returns (uint256 liquidity) 
    {
        token0.transferFrom(msg.sender, address(this), amount0);
        token1.transferFrom(msg.sender, address(this), amount1);
        
        if (totalSupply == 0) {
            liquidity = sqrt(amount0 * amount1) - MINIMUM_LIQUIDITY;
            balanceOf[address(0)] = MINIMUM_LIQUIDITY;
        } else {
            liquidity = min(
                (amount0 * totalSupply) / reserve0,
                (amount1 * totalSupply) / reserve1
            );
        }
        
        require(liquidity > 0, "Insufficient liquidity minted");
        
        balanceOf[msg.sender] += liquidity;
        totalSupply += liquidity;
        
        reserve0 = token0.balanceOf(address(this));
        reserve1 = token1.balanceOf(address(this));
        
        emit Mint(msg.sender, amount0, amount1);
    }
    
    function removeLiquidity(uint256 liquidity) 
        external 
        returns (uint256 amount0, uint256 amount1) 
    {
        require(balanceOf[msg.sender] >= liquidity, "Insufficient liquidity");
        
        amount0 = (liquidity * reserve0) / totalSupply;
        amount1 = (liquidity * reserve1) / totalSupply;
        
        require(amount0 > 0 && amount1 > 0, "Insufficient amounts");
        
        balanceOf[msg.sender] -= liquidity;
        totalSupply -= liquidity;
        
        token0.transfer(msg.sender, amount0);
        token1.transfer(msg.sender, amount1);
        
        reserve0 = token0.balanceOf(address(this));
        reserve1 = token1.balanceOf(address(this));
        
        emit Burn(msg.sender, amount0, amount1);
    }
    
    function swap(address tokenIn, uint256 amountIn) 
        external 
        returns (uint256 amountOut) 
    {
        require(
            tokenIn == address(token0) || tokenIn == address(token1),
            "Invalid token"
        );
        
        bool isToken0 = tokenIn == address(token0);
        (IERC20 tokenInContract, IERC20 tokenOutContract, uint256 reserveIn, uint256 reserveOut) = 
            isToken0 
            ? (token0, token1, reserve0, reserve1)
            : (token1, token0, reserve1, reserve0);
        
        tokenInContract.transferFrom(msg.sender, address(this), amountIn);
        
        // 0.3% fee
        uint256 amountInWithFee = amountIn * 997;
        amountOut = (amountInWithFee * reserveOut) / (reserveIn * 1000 + amountInWithFee);
        
        tokenOutContract.transfer(msg.sender, amountOut);
        
        reserve0 = token0.balanceOf(address(this));
        reserve1 = token1.balanceOf(address(this));
        
        emit Swap(msg.sender, amountIn, amountOut, tokenIn);
    }
    
    function getAmountOut(uint256 amountIn, address tokenIn) 
        public 
        view 
        returns (uint256) 
    {
        require(
            tokenIn == address(token0) || tokenIn == address(token1),
            "Invalid token"
        );
        
        bool isToken0 = tokenIn == address(token0);
        (uint256 reserveIn, uint256 reserveOut) = 
            isToken0 ? (reserve0, reserve1) : (reserve1, reserve0);
        
        uint256 amountInWithFee = amountIn * 997;
        return (amountInWithFee * reserveOut) / (reserveIn * 1000 + amountInWithFee);
    }
    
    function sqrt(uint256 y) internal pure returns (uint256 z) {
        if (y > 3) {
            z = y;
            uint256 x = y / 2 + 1;
            while (x < z) {
                z = x;
                x = (y / x + x) / 2;
            }
        } else if (y != 0) {
            z = 1;
        }
    }
    
    function min(uint256 a, uint256 b) internal pure returns (uint256) {
        return a < b ? a : b;
    }
}
```

---

## Summary

This advanced guide covered:

1. **Design Patterns**: Factory, Registry, Oracle, State Machine, Withdrawal
2. **Gas Optimization**: Storage packing, memory vs storage, calldata, batch operations, custom errors
3. **Proxy Patterns**: Transparent, UUPS, Beacon, Diamond (EIP-2535)
4. **Inline Assembly**: Memory operations, efficient hashing, custom calls
5. **Advanced Storage**: Eternal storage, struct pointers, sparse arrays
6. **Security Patterns**: Reentrancy guard, access control, rate limiting, emergency stop
7. **Upgradeable Contracts**: Initializer pattern, storage gaps
8. **Complete Examples**: DEX with AMM implementation

### Next Steps

1. **Practice**: Implement and test these patterns
2. **Security**: Study audit reports and vulnerabilities
3. **Tools**: Use Hardhat, Slither, Mythril for development and security
4. **Advanced Topics**: MEV, flash loans, cross-chain bridges
5. **Production**: Review OpenZeppelin implementations

### Resources

- **OpenZeppelin**: Production-grade implementations
- **EIPs**: Ethereum Improvement Proposals
- **Consensys Best Practices**: Security guidelines
- **Solidity Documentation**: Advanced features
