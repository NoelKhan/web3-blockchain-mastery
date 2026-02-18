# Solidity Basics: Complete Development Guide

## Table of Contents

1. [Introduction to Solidity](#introduction)
2. [Solidity Structure & Syntax](#structure)
3. [Data Types](#data-types)
4. [Functions](#functions)
5. [Modifiers](#modifiers)
6. [Events](#events)
7. [Inheritance](#inheritance)
8. [Interfaces & Libraries](#interfaces-libraries)
9. [Complete Contract Examples](#examples)
10. [Best Practices](#best-practices)

---

## 1. Introduction to Solidity {#introduction}

Solidity is a statically-typed, contract-oriented programming language designed for developing smart contracts on the Ethereum Virtual Machine (EVM).

### Key Characteristics

- **Statically Typed**: Types must be declared at compile time
- **Contract-Oriented**: Designed specifically for smart contracts
- **EVM Compiled**: Compiles to bytecode for the EVM
- **Influenced by C++, Python, JavaScript**: Familiar syntax for developers
- **High-Level Language**: Abstracts low-level EVM operations

### Version Pragma

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;  // Compiler version

// Exact version
pragma solidity 0.8.20;

// Range
pragma solidity >=0.8.0 <0.9.0;
```

### Contract Structure

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract MyContract {
    // State variables
    uint256 public myNumber;
    
    // Events
    event NumberUpdated(uint256 newNumber);
    
    // Constructor
    constructor(uint256 _initialNumber) {
        myNumber = _initialNumber;
    }
    
    // Functions
    function updateNumber(uint256 _newNumber) public {
        myNumber = _newNumber;
        emit NumberUpdated(_newNumber);
    }
}
```

---

## 2. Solidity Structure & Syntax {#structure}

### Comments

```solidity
// Single-line comment

/*
 * Multi-line comment
 * Useful for documentation
 */

/// @notice NatSpec documentation for users
/// @dev NatSpec for developers
/// @param _value Description of parameter
/// @return Description of return value
```

### Imports

```solidity
// Import entire file
import "./MyContract.sol";

// Named imports
import {MyContract, MyLibrary} from "./Contracts.sol";

// Aliased imports
import * as MyContracts from "./Contracts.sol";

// Import from npm packages
import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
```

### State Variables Storage

```solidity
contract Storage {
    // Storage (persistent on blockchain)
    uint256 public persistentData;
    
    function example() public {
        // Memory (temporary, cheaper)
        uint256[] memory tempArray = new uint256[](10);
        
        // Calldata (read-only, cheapest)
        // Used for external function parameters
    }
}
```

---

## 3. Data Types {#data-types}

### Value Types

#### Integers

```solidity
contract IntegerTypes {
    // Unsigned integers (0 to 2^n - 1)
    uint8 public small;      // 0 to 255
    uint256 public large;    // 0 to 2^256 - 1
    uint public standard;    // Same as uint256
    
    // Signed integers (-2^(n-1) to 2^(n-1) - 1)
    int8 public signedSmall;     // -128 to 127
    int256 public signedLarge;   // -2^255 to 2^255 - 1
    
    // Operations
    function operations() public pure returns (uint256) {
        uint256 a = 10;
        uint256 b = 5;
        
        uint256 sum = a + b;        // 15
        uint256 diff = a - b;       // 5
        uint256 product = a * b;    // 50
        uint256 quotient = a / b;   // 2
        uint256 remainder = a % b;  // 0
        uint256 power = a ** 2;     // 100
        
        return sum;
    }
}
```

#### Boolean

```solidity
contract BooleanType {
    bool public isActive = true;
    
    function logicalOperations() public pure returns (bool) {
        bool a = true;
        bool b = false;
        
        bool andResult = a && b;   // false
        bool orResult = a || b;    // true
        bool notResult = !a;       // false
        bool xorResult = a != b;   // true
        
        return andResult;
    }
}
```

#### Address

```solidity
contract AddressType {
    address public owner;
    address payable public recipient;
    
    constructor() {
        owner = msg.sender;
        recipient = payable(msg.sender);
    }
    
    function addressOperations() public view returns (uint256) {
        // Get balance
        uint256 balance = owner.balance;
        
        // Check if contract
        uint256 codeSize;
        address target = owner;
        assembly {
            codeSize := extcodesize(target)
        }
        bool isContract = codeSize > 0;
        
        return balance;
    }
    
    function sendEther() public payable {
        // Transfer (2300 gas, throws on failure)
        recipient.transfer(1 ether);
        
        // Send (2300 gas, returns bool)
        bool success = recipient.send(1 ether);
        require(success, "Send failed");
        
        // Call (forwards all gas, returns bool and data)
        (bool callSuccess, ) = recipient.call{value: 1 ether}("");
        require(callSuccess, "Call failed");
    }
}
```

#### Bytes

```solidity
contract BytesType {
    // Fixed-size byte arrays
    bytes1 public singleByte;
    bytes32 public hash;
    
    // Dynamic byte array
    bytes public dynamicBytes;
    
    function byteOperations() public pure returns (bytes32) {
        bytes32 data = 0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef;
        
        // Access individual bytes
        bytes1 firstByte = data[0];  // 0x12
        
        // Length
        uint256 length = data.length;  // 32
        
        return data;
    }
    
    function stringToBytes() public pure returns (bytes memory) {
        string memory str = "Hello, Solidity!";
        return bytes(str);
    }
}
```

### Reference Types

#### Arrays

```solidity
contract ArrayTypes {
    // Fixed-size array
    uint[5] public fixedArray;
    
    // Dynamic array
    uint[] public dynamicArray;
    
    // Array of addresses
    address[] public users;
    
    function arrayOperations() public {
        // Add element
        dynamicArray.push(10);
        dynamicArray.push(20);
        
        // Remove last element
        dynamicArray.pop();
        
        // Length
        uint256 length = dynamicArray.length;
        
        // Access element
        uint256 first = dynamicArray[0];
        
        // Modify element
        dynamicArray[0] = 30;
    }
    
    function createMemoryArray() public pure returns (uint[] memory) {
        // Memory arrays must have fixed size
        uint[] memory tempArray = new uint[](5);
        tempArray[0] = 1;
        tempArray[1] = 2;
        return tempArray;
    }
    
    function removeElement(uint index) public {
        // Remove by shifting (maintains order)
        require(index < dynamicArray.length, "Index out of bounds");
        for (uint i = index; i < dynamicArray.length - 1; i++) {
            dynamicArray[i] = dynamicArray[i + 1];
        }
        dynamicArray.pop();
    }
    
    function removeBySwap(uint index) public {
        // Remove by swap (more gas efficient)
        require(index < dynamicArray.length, "Index out of bounds");
        dynamicArray[index] = dynamicArray[dynamicArray.length - 1];
        dynamicArray.pop();
    }
}
```

#### Mappings

```solidity
contract MappingTypes {
    // Basic mapping
    mapping(address => uint256) public balances;
    
    // Nested mapping
    mapping(address => mapping(address => uint256)) public allowances;
    
    // Mapping with struct
    struct User {
        string name;
        uint256 age;
        bool isActive;
    }
    mapping(address => User) public users;
    
    function mappingOperations() public {
        // Set value
        balances[msg.sender] = 100;
        
        // Get value (returns 0 if not set)
        uint256 balance = balances[msg.sender];
        
        // Update value
        balances[msg.sender] += 50;
        
        // Nested mapping
        allowances[msg.sender][address(this)] = 1000;
    }
    
    // Note: Cannot iterate over mappings
    // Cannot get keys or check if key exists
    // Use separate array to track keys
    address[] public userAddresses;
    
    function addUser(string memory _name, uint256 _age) public {
        users[msg.sender] = User(_name, _age, true);
        userAddresses.push(msg.sender);
    }
}
```

#### Structs

```solidity
contract StructTypes {
    struct Book {
        string title;
        string author;
        uint256 pages;
        bool isAvailable;
    }
    
    // Array of structs
    Book[] public books;
    
    // Mapping of structs
    mapping(uint256 => Book) public bookById;
    
    function addBook(
        string memory _title,
        string memory _author,
        uint256 _pages
    ) public returns (uint256) {
        // Method 1: Direct initialization
        Book memory newBook = Book({
            title: _title,
            author: _author,
            pages: _pages,
            isAvailable: true
        });
        
        books.push(newBook);
        
        // Method 2: Positional initialization
        books.push(Book(_title, _author, _pages, true));
        
        // Method 3: Storage struct
        uint256 bookId = books.length;
        bookById[bookId] = Book(_title, _author, _pages, true);
        
        return bookId;
    }
    
    function updateBook(uint256 index, string memory _title) public {
        require(index < books.length, "Invalid index");
        books[index].title = _title;
    }
}
```

#### Enums

```solidity
contract EnumTypes {
    enum Status {
        Pending,    // 0
        Active,     // 1
        Completed,  // 2
        Cancelled   // 3
    }
    
    Status public currentStatus;
    
    function setStatus(Status _status) public {
        currentStatus = _status;
    }
    
    function getStatus() public view returns (Status) {
        return currentStatus;
    }
    
    function cancel() public {
        currentStatus = Status.Cancelled;
    }
    
    // Enum with state machine
    enum OrderState { Created, Paid, Shipped, Delivered, Refunded }
    OrderState public orderState = OrderState.Created;
    
    function pay() public {
        require(orderState == OrderState.Created, "Invalid state");
        orderState = OrderState.Paid;
    }
    
    function ship() public {
        require(orderState == OrderState.Paid, "Invalid state");
        orderState = OrderState.Shipped;
    }
}
```

---

## 4. Functions {#functions}

### Function Visibility

```solidity
contract FunctionVisibility {
    uint256 private secretNumber = 42;
    
    // Public: Can be called internally and externally
    function publicFunction() public pure returns (string memory) {
        return "Public";
    }
    
    // External: Can only be called externally
    function externalFunction() external pure returns (string memory) {
        return "External";
    }
    
    // Internal: Can be called internally and by derived contracts
    function internalFunction() internal pure returns (string memory) {
        return "Internal";
    }
    
    // Private: Can only be called internally
    function privateFunction() private pure returns (string memory) {
        return "Private";
    }
    
    function callFunctions() public view returns (string memory) {
        // Can call public and internal
        publicFunction();
        internalFunction();
        
        // Cannot call external directly, must use this
        this.externalFunction();
        
        return "Done";
    }
}
```

### Function Modifiers (State Mutability)

```solidity
contract StateMutability {
    uint256 public data = 100;
    
    // View: Reads state but doesn't modify
    function getData() public view returns (uint256) {
        return data;
    }
    
    // Pure: Doesn't read or modify state
    function calculate(uint256 a, uint256 b) public pure returns (uint256) {
        return a + b;
    }
    
    // Payable: Can receive Ether
    function deposit() public payable {
        // msg.value contains sent Ether
    }
    
    // Default: Can modify state
    function setData(uint256 _data) public {
        data = _data;
    }
}
```

### Function Parameters and Returns

```solidity
contract FunctionParameters {
    // Multiple parameters
    function multiply(uint256 a, uint256 b) public pure returns (uint256) {
        return a * b;
    }
    
    // Multiple return values
    function getValues() public pure returns (uint256, bool, string memory) {
        return (42, true, "Hello");
    }
    
    // Named return values
    function divide(uint256 a, uint256 b) 
        public 
        pure 
        returns (uint256 quotient, uint256 remainder) 
    {
        quotient = a / b;
        remainder = a % b;
        // Implicit return
    }
    
    // Destructuring returns
    function useReturns() public pure returns (uint256) {
        (uint256 val, bool flag, string memory text) = getValues();
        return val;
    }
    
    // Memory vs Storage parameters
    function processArray(uint[] memory _array) public pure returns (uint256) {
        return _array.length;
    }
}
```

### Function Overloading

```solidity
contract FunctionOverloading {
    function process(uint256 _value) public pure returns (uint256) {
        return _value * 2;
    }
    
    function process(uint256 _value, uint256 _multiplier) 
        public 
        pure 
        returns (uint256) 
    {
        return _value * _multiplier;
    }
    
    function process(string memory _text) public pure returns (string memory) {
        return string(abi.encodePacked("Processed: ", _text));
    }
}
```

---

## 5. Modifiers {#modifiers}

### Basic Modifiers

```solidity
contract ModifierBasics {
    address public owner;
    bool public paused;
    
    constructor() {
        owner = msg.sender;
    }
    
    // Basic modifier
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;  // Placeholder for function body
    }
    
    // Modifier with parameter
    modifier minAmount(uint256 _amount) {
        require(msg.value >= _amount, "Insufficient amount");
        _;
    }
    
    // Multiple conditions
    modifier whenNotPaused() {
        require(!paused, "Contract is paused");
        _;
    }
    
    // Using modifiers
    function changeOwner(address _newOwner) public onlyOwner {
        owner = _newOwner;
    }
    
    function deposit() public payable minAmount(1 ether) whenNotPaused {
        // Function logic
    }
    
    // Multiple modifiers
    function criticalOperation() 
        public 
        onlyOwner 
        whenNotPaused 
    {
        // Function logic
    }
}
```

### Advanced Modifiers

```solidity
contract AdvancedModifiers {
    mapping(address => uint256) public balances;
    
    // Modifier with logic after function
    modifier updateBalance() {
        uint256 balanceBefore = address(this).balance;
        _;  // Execute function
        uint256 balanceAfter = address(this).balance;
        balances[msg.sender] = balanceAfter - balanceBefore;
    }
    
    // Reentrancy guard
    uint256 private locked = 1;
    
    modifier nonReentrant() {
        require(locked == 1, "Reentrancy detected");
        locked = 2;
        _;
        locked = 1;
    }
    
    function withdraw() public nonReentrant {
        uint256 amount = balances[msg.sender];
        balances[msg.sender] = 0;
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
    
    // Time-based modifier
    uint256 public unlockTime;
    
    modifier onlyAfter(uint256 _time) {
        require(block.timestamp >= _time, "Too early");
        _;
    }
    
    function timedFunction() public onlyAfter(unlockTime) {
        // Logic
    }
}
```

---

## 6. Events {#events}

### Event Basics

```solidity
contract EventBasics {
    // Event declaration
    event Transfer(address indexed from, address indexed to, uint256 amount);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    
    // Event with multiple indexed parameters (max 3)
    event DataUpdated(
        address indexed user,
        uint256 indexed id,
        string data,
        uint256 timestamp
    );
    
    mapping(address => uint256) public balances;
    
    function transfer(address _to, uint256 _amount) public {
        require(balances[msg.sender] >= _amount, "Insufficient balance");
        
        balances[msg.sender] -= _amount;
        balances[_to] += _amount;
        
        // Emit event
        emit Transfer(msg.sender, _to, _amount);
    }
    
    function updateData(uint256 _id, string memory _data) public {
        emit DataUpdated(msg.sender, _id, _data, block.timestamp);
    }
}
```

### Event Patterns

```solidity
contract EventPatterns {
    event StateChanged(
        address indexed changer,
        uint256 oldValue,
        uint256 newValue,
        uint256 timestamp
    );
    
    uint256 public value;
    
    // Event for state changes
    function setValue(uint256 _newValue) public {
        uint256 oldValue = value;
        value = _newValue;
        emit StateChanged(msg.sender, oldValue, _newValue, block.timestamp);
    }
    
    // Anonymous events (no event signature in log)
    event Anonymous(uint256 data) anonymous;
    
    // Events for external system integration
    event OrderPlaced(
        bytes32 indexed orderId,
        address indexed buyer,
        uint256 amount,
        string productId
    );
    
    function placeOrder(string memory _productId, uint256 _amount) public {
        bytes32 orderId = keccak256(
            abi.encodePacked(msg.sender, block.timestamp, _productId)
        );
        emit OrderPlaced(orderId, msg.sender, _amount, _productId);
    }
}
```

---

## 7. Inheritance {#inheritance}

### Basic Inheritance

```solidity
contract BaseContract {
    uint256 public data;
    address public owner;
    
    constructor(uint256 _data) {
        data = _data;
        owner = msg.sender;
    }
    
    function getData() public view virtual returns (uint256) {
        return data;
    }
}

contract DerivedContract is BaseContract {
    string public name;
    
    constructor(uint256 _data, string memory _name) BaseContract(_data) {
        name = _name;
    }
    
    // Override function
    function getData() public view override returns (uint256) {
        return data * 2;
    }
}
```

### Multiple Inheritance

```solidity
contract Ownable {
    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
}

contract Pausable {
    bool public paused;
    
    modifier whenNotPaused() {
        require(!paused, "Paused");
        _;
    }
    
    function pause() public {
        paused = true;
    }
}

// Multiple inheritance (order matters: most base-like first)
contract MyContract is Ownable, Pausable {
    function criticalFunction() public onlyOwner whenNotPaused {
        // Logic
    }
}
```

### Abstract Contracts and Virtual Functions

```solidity
abstract contract Token {
    // Must be implemented by derived contracts
    function transfer(address to, uint256 amount) public virtual returns (bool);
    
    // Can be overridden
    function name() public view virtual returns (string memory) {
        return "Token";
    }
    
    // Concrete function
    function decimals() public pure returns (uint8) {
        return 18;
    }
}

contract MyToken is Token {
    mapping(address => uint256) public balances;
    
    // Must implement abstract function
    function transfer(address to, uint256 amount) 
        public 
        override 
        returns (bool) 
    {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        balances[msg.sender] -= amount;
        balances[to] += amount;
        return true;
    }
    
    // Override virtual function
    function name() public pure override returns (string memory) {
        return "MyToken";
    }
}
```

---

## 8. Interfaces & Libraries {#interfaces-libraries}

### Interfaces

```solidity
// Interface definition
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

// Using interface
contract TokenUser {
    function transferTokens(address tokenAddress, address to, uint256 amount) public {
        IERC20 token = IERC20(tokenAddress);
        require(token.transfer(to, amount), "Transfer failed");
    }
}
```

### Libraries

```solidity
// Library definition
library SafeMath {
    function add(uint256 a, uint256 b) internal pure returns (uint256) {
        uint256 c = a + b;
        require(c >= a, "Addition overflow");
        return c;
    }
    
    function sub(uint256 a, uint256 b) internal pure returns (uint256) {
        require(b <= a, "Subtraction underflow");
        return a - b;
    }
    
    function mul(uint256 a, uint256 b) internal pure returns (uint256) {
        if (a == 0) return 0;
        uint256 c = a * b;
        require(c / a == b, "Multiplication overflow");
        return c;
    }
}

library StringUtils {
    function length(string memory str) internal pure returns (uint256) {
        return bytes(str).length;
    }
    
    function concat(string memory a, string memory b) 
        internal 
        pure 
        returns (string memory) 
    {
        return string(abi.encodePacked(a, b));
    }
}

// Using libraries
contract LibraryUser {
    using SafeMath for uint256;
    using StringUtils for string;
    
    function calculate(uint256 a, uint256 b) public pure returns (uint256) {
        // Library function call with 'using for'
        return a.add(b).mul(2);
    }
    
    function processString(string memory text) public pure returns (uint256) {
        return text.length();
    }
}
```

---

## 9. Complete Contract Examples {#examples}

### Example 1: ERC20 Token

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract ERC20Token {
    string public name;
    string public symbol;
    uint8 public decimals;
    uint256 public totalSupply;
    
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    
    constructor(
        string memory _name,
        string memory _symbol,
        uint8 _decimals,
        uint256 _initialSupply
    ) {
        name = _name;
        symbol = _symbol;
        decimals = _decimals;
        totalSupply = _initialSupply * 10**uint256(_decimals);
        balanceOf[msg.sender] = totalSupply;
        emit Transfer(address(0), msg.sender, totalSupply);
    }
    
    function transfer(address _to, uint256 _value) 
        public 
        returns (bool success) 
    {
        require(_to != address(0), "Invalid address");
        require(balanceOf[msg.sender] >= _value, "Insufficient balance");
        
        balanceOf[msg.sender] -= _value;
        balanceOf[_to] += _value;
        
        emit Transfer(msg.sender, _to, _value);
        return true;
    }
    
    function approve(address _spender, uint256 _value) 
        public 
        returns (bool success) 
    {
        require(_spender != address(0), "Invalid address");
        allowance[msg.sender][_spender] = _value;
        emit Approval(msg.sender, _spender, _value);
        return true;
    }
    
    function transferFrom(address _from, address _to, uint256 _value) 
        public 
        returns (bool success) 
    {
        require(_to != address(0), "Invalid address");
        require(balanceOf[_from] >= _value, "Insufficient balance");
        require(allowance[_from][msg.sender] >= _value, "Insufficient allowance");
        
        balanceOf[_from] -= _value;
        balanceOf[_to] += _value;
        allowance[_from][msg.sender] -= _value;
        
        emit Transfer(_from, _to, _value);
        return true;
    }
    
    function mint(address _to, uint256 _amount) public {
        require(_to != address(0), "Invalid address");
        totalSupply += _amount;
        balanceOf[_to] += _amount;
        emit Transfer(address(0), _to, _amount);
    }
    
    function burn(uint256 _amount) public {
        require(balanceOf[msg.sender] >= _amount, "Insufficient balance");
        totalSupply -= _amount;
        balanceOf[msg.sender] -= _amount;
        emit Transfer(msg.sender, address(0), _amount);
    }
}
```

### Example 2: Voting Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract Voting {
    struct Proposal {
        string description;
        uint256 voteCount;
        uint256 deadline;
        bool executed;
        mapping(address => bool) hasVoted;
    }
    
    struct Voter {
        bool isRegistered;
        uint256 weight;
    }
    
    address public chairperson;
    mapping(address => Voter) public voters;
    mapping(uint256 => Proposal) public proposals;
    uint256 public proposalCount;
    
    event VoterRegistered(address indexed voter, uint256 weight);
    event ProposalCreated(uint256 indexed proposalId, string description, uint256 deadline);
    event Voted(uint256 indexed proposalId, address indexed voter, uint256 weight);
    event ProposalExecuted(uint256 indexed proposalId);
    
    modifier onlyChairperson() {
        require(msg.sender == chairperson, "Only chairperson");
        _;
    }
    
    constructor() {
        chairperson = msg.sender;
        voters[chairperson].isRegistered = true;
        voters[chairperson].weight = 1;
    }
    
    function registerVoter(address _voter, uint256 _weight) 
        public 
        onlyChairperson 
    {
        require(!voters[_voter].isRegistered, "Already registered");
        require(_weight > 0, "Weight must be positive");
        
        voters[_voter].isRegistered = true;
        voters[_voter].weight = _weight;
        
        emit VoterRegistered(_voter, _weight);
    }
    
    function createProposal(string memory _description, uint256 _votingPeriod) 
        public 
        onlyChairperson 
        returns (uint256) 
    {
        require(_votingPeriod > 0, "Invalid voting period");
        
        uint256 proposalId = proposalCount++;
        Proposal storage proposal = proposals[proposalId];
        proposal.description = _description;
        proposal.deadline = block.timestamp + _votingPeriod;
        proposal.executed = false;
        
        emit ProposalCreated(proposalId, _description, proposal.deadline);
        return proposalId;
    }
    
    function vote(uint256 _proposalId) public {
        require(voters[msg.sender].isRegistered, "Not registered");
        Proposal storage proposal = proposals[_proposalId];
        require(block.timestamp < proposal.deadline, "Voting ended");
        require(!proposal.hasVoted[msg.sender], "Already voted");
        
        uint256 weight = voters[msg.sender].weight;
        proposal.hasVoted[msg.sender] = true;
        proposal.voteCount += weight;
        
        emit Voted(_proposalId, msg.sender, weight);
    }
    
    function executeProposal(uint256 _proposalId) public onlyChairperson {
        Proposal storage proposal = proposals[_proposalId];
        require(block.timestamp >= proposal.deadline, "Voting not ended");
        require(!proposal.executed, "Already executed");
        require(proposal.voteCount > 0, "No votes");
        
        proposal.executed = true;
        emit ProposalExecuted(_proposalId);
    }
    
    function getProposalInfo(uint256 _proposalId) 
        public 
        view 
        returns (
            string memory description,
            uint256 voteCount,
            uint256 deadline,
            bool executed
        ) 
    {
        Proposal storage proposal = proposals[_proposalId];
        return (
            proposal.description,
            proposal.voteCount,
            proposal.deadline,
            proposal.executed
        );
    }
    
    function hasVoted(uint256 _proposalId, address _voter) 
        public 
        view 
        returns (bool) 
    {
        return proposals[_proposalId].hasVoted[_voter];
    }
}
```

### Example 3: English Auction

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract EnglishAuction {
    address payable public seller;
    uint256 public startingBid;
    uint256 public auctionEndTime;
    
    address public highestBidder;
    uint256 public highestBid;
    
    mapping(address => uint256) public pendingReturns;
    
    bool public ended;
    
    event AuctionStarted(uint256 startingBid, uint256 duration);
    event BidPlaced(address indexed bidder, uint256 amount);
    event AuctionEnded(address winner, uint256 amount);
    event Withdrawal(address indexed bidder, uint256 amount);
    
    modifier onlySeller() {
        require(msg.sender == seller, "Only seller");
        _;
    }
    
    constructor(uint256 _startingBid, uint256 _duration) {
        seller = payable(msg.sender);
        startingBid = _startingBid;
        auctionEndTime = block.timestamp + _duration;
        
        emit AuctionStarted(_startingBid, _duration);
    }
    
    function bid() public payable {
        require(block.timestamp < auctionEndTime, "Auction ended");
        require(msg.value > highestBid, "Bid too low");
        require(msg.value >= startingBid, "Below starting bid");
        
        if (highestBidder != address(0)) {
            // Refund previous highest bidder
            pendingReturns[highestBidder] += highestBid;
        }
        
        highestBidder = msg.sender;
        highestBid = msg.value;
        
        emit BidPlaced(msg.sender, msg.value);
    }
    
    function withdraw() public returns (bool) {
        uint256 amount = pendingReturns[msg.sender];
        require(amount > 0, "No funds to withdraw");
        
        pendingReturns[msg.sender] = 0;
        
        (bool success, ) = payable(msg.sender).call{value: amount}("");
        require(success, "Withdrawal failed");
        
        emit Withdrawal(msg.sender, amount);
        return true;
    }
    
    function endAuction() public {
        require(block.timestamp >= auctionEndTime, "Auction not ended");
        require(!ended, "Already ended");
        
        ended = true;
        
        if (highestBidder != address(0)) {
            (bool success, ) = seller.call{value: highestBid}("");
            require(success, "Transfer to seller failed");
        }
        
        emit AuctionEnded(highestBidder, highestBid);
    }
    
    function getTimeRemaining() public view returns (uint256) {
        if (block.timestamp >= auctionEndTime) {
            return 0;
        }
        return auctionEndTime - block.timestamp;
    }
    
    function getAuctionDetails() 
        public 
        view 
        returns (
            address _seller,
            uint256 _startingBid,
            uint256 _highestBid,
            address _highestBidder,
            uint256 _timeRemaining,
            bool _ended
        ) 
    {
        return (
            seller,
            startingBid,
            highestBid,
            highestBidder,
            getTimeRemaining(),
            ended
        );
    }
}
```

---

## 10. Best Practices {#best-practices}

### Security Patterns

```solidity
contract SecurityPatterns {
    // 1. Checks-Effects-Interactions Pattern
    mapping(address => uint256) public balances;
    
    function withdraw() public {
        uint256 amount = balances[msg.sender];
        
        // Checks
        require(amount > 0, "No balance");
        
        // Effects
        balances[msg.sender] = 0;
        
        // Interactions
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
    
    // 2. Reentrancy Guard
    uint256 private locked = 1;
    
    modifier nonReentrant() {
        require(locked == 1, "Reentrancy");
        locked = 2;
        _;
        locked = 1;
    }
    
    // 3. Pull over Push
    mapping(address => uint256) public pendingWithdrawals;
    
    function allowWithdrawal(address user, uint256 amount) internal {
        pendingWithdrawals[user] += amount;
    }
    
    function withdrawPending() public {
        uint256 amount = pendingWithdrawals[msg.sender];
        pendingWithdrawals[msg.sender] = 0;
        payable(msg.sender).transfer(amount);
    }
    
    // 4. Rate Limiting
    mapping(address => uint256) public lastActionTime;
    uint256 public constant COOLDOWN = 1 hours;
    
    modifier rateLimit() {
        require(
            block.timestamp >= lastActionTime[msg.sender] + COOLDOWN,
            "Too soon"
        );
        lastActionTime[msg.sender] = block.timestamp;
        _;
    }
}
```

### Gas Optimization

```solidity
contract GasOptimization {
    // Use uint256 instead of smaller types (uint8, uint16)
    uint256 public value;  // Good
    uint8 public smallValue;  // Less efficient
    
    // Pack storage variables
    struct Efficient {
        uint128 a;  // 16 bytes
        uint128 b;  // 16 bytes - packed in same slot
        address addr;  // 20 bytes - new slot
        uint96 c;   // 12 bytes - same slot as address
    }
    
    // Cache storage reads
    function expensiveLoop(uint256[] memory data) public {
        uint256 cachedValue = value;  // Cache once
        for (uint i = 0; i < data.length; i++) {
            data[i] = cachedValue;  // Use cached value
        }
    }
    
    // Use calldata for read-only arrays
    function processArray(uint256[] calldata data) 
        external 
        pure 
        returns (uint256) 
    {
        return data.length;
    }
    
    // Batch operations
    function batchTransfer(address[] calldata recipients, uint256[] calldata amounts) 
        external 
    {
        require(recipients.length == amounts.length, "Length mismatch");
        for (uint i = 0; i < recipients.length; i++) {
            // Transfer logic
        }
    }
}
```

### Error Handling

```solidity
contract ErrorHandling {
    error InsufficientBalance(uint256 available, uint256 required);
    error Unauthorized(address caller);
    
    mapping(address => uint256) public balances;
    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
    
    // Custom errors (gas efficient)
    function transfer(address to, uint256 amount) public {
        if (balances[msg.sender] < amount) {
            revert InsufficientBalance(balances[msg.sender], amount);
        }
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
    
    // Require with message
    function requireExample(uint256 value) public pure {
        require(value > 0, "Value must be positive");
    }
    
    // Assert for invariants
    function assertExample(uint256 a, uint256 b) public pure returns (uint256) {
        uint256 c = a + b;
        assert(c >= a);  // Should never fail
        return c;
    }
    
    // Revert
    function revertExample() public view {
        if (msg.sender != owner) {
            revert Unauthorized(msg.sender);
        }
    }
}
```

### Code Organization

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title MyContract
 * @dev Example of well-organized contract
 * @author Your Name
 */
contract WellOrganized {
    // Type declarations
    struct User {
        string name;
        uint256 balance;
    }
    
    enum Status { Active, Inactive }
    
    // State variables
    address public owner;
    mapping(address => User) public users;
    Status public status;
    
    // Events
    event UserRegistered(address indexed user, string name);
    event StatusChanged(Status newStatus);
    
    // Modifiers
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    // Constructor
    constructor() {
        owner = msg.sender;
        status = Status.Active;
    }
    
    // External functions
    
    // Public functions
    function registerUser(string memory _name) public {
        users[msg.sender] = User(_name, 0);
        emit UserRegistered(msg.sender, _name);
    }
    
    // Internal functions
    
    // Private functions
    
    // View/Pure functions
    function getUser(address _addr) public view returns (string memory, uint256) {
        User memory user = users[_addr];
        return (user.name, user.balance);
    }
}
```

---

## Summary

This guide covered:

1. **Solidity Basics**: Pragma, contract structure, comments
2. **Data Types**: Value types (int, bool, address, bytes) and reference types (arrays, mappings, structs, enums)
3. **Functions**: Visibility, state mutability, parameters, returns, overloading
4. **Modifiers**: Access control, reentrancy guards, time locks
5. **Events**: Logging, indexed parameters, external integration
6. **Inheritance**: Single, multiple, abstract contracts, virtual functions
7. **Interfaces & Libraries**: Contract interaction, reusable code
8. **Complete Examples**: ERC20 token, voting system, auction contract
9. **Best Practices**: Security patterns, gas optimization, error handling

### Next Steps

1. **Practice**: Deploy and test the example contracts
2. **Study**: Review OpenZeppelin contracts for production patterns
3. **Advanced Topics**: Gas optimization, proxy patterns, assembly
4. **Security**: Learn common vulnerabilities (reentrancy, overflow, access control)
5. **Testing**: Write comprehensive tests with Hardhat
6. **Tools**: Use Remix, Hardhat, and Foundry for development

### Resources

- **Solidity Documentation**: https://docs.soliditylang.org
- **OpenZeppelin**: https://docs.openzeppelin.com/contracts
- **Solidity by Example**: https://solidity-by-example.org
- **Ethereum.org**: https://ethereum.org/en/developers
- **CryptoZombies**: Interactive Solidity tutorial
