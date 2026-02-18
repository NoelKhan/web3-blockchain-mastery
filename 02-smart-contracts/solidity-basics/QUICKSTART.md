# Solidity Basics - Quick Start Guide

**Write your first smart contract in 2 hours**

This guide assumes you've completed blockchain fundamentals. We'll go from zero to deploying a working contract on testnet.

---

## 🎯 What You'll Learn

- ✅ Solidity syntax and structure
- ✅ Data types and variables
- ✅ Functions and modifiers
- ✅ Events and error handling
- ✅ Testing with Hardhat
- ✅ Deploy to testnet

**Time**: 2-3 hours  
**Difficulty**: ⭐⭐ Beginner

---

## 📚 Solidity Basics

### Contract Structure

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract MyContract {
    // State variables (stored on blockchain)
    uint256 public count;
    address public owner;
    
    // Events (logs for frontend)
    event CountUpdated(uint256 newCount);
    
    // Constructor (runs once at deployment)
    constructor() {
        owner = msg.sender;
        count = 0;
    }
    
    // Functions
    function increment() public {
        count += 1;
        emit CountUpdated(count);
    }
    
    // View function (read-only, no gas)
    function getCount() public view returns (uint256) {
        return count;
    }
}
```

---

### Data Types

**Value Types** (hold data directly):

```solidity
// Integers
uint256 public age = 25;        // Unsigned (0 to 2^256-1)
int256 public temperature = -10; // Signed (-2^255 to 2^255-1)
uint8 small = 255;               // Smaller uint (0-255)

// Boolean
bool public isActive = true;

// Address (Ethereum addresses)
address public owner = 0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb;
address payable recipient;      // Can receive ETH

// Bytes
bytes32 public hash;            // Fixed size (more efficient)
bytes public data;              // Dynamic size

// String
string public name = "Alice";
```

**Reference Types** (store references):

```solidity
// Arrays
uint256[] public numbers;           // Dynamic array
uint256[5] public fixedNumbers;     // Fixed size
string[] public names;

// Mappings (like hash tables)
mapping(address => uint256) public balances;
mapping(uint256 => string) public idToName;

// Structs (custom types)
struct User {
    string name;
    uint256 age;
    address wallet;
}
User public user;
```

---

### Functions

```solidity
// Function visibility:
function publicFunc() public {}      // Anyone can call
function externalFunc() external {}  // Only external calls
function internalFunc() internal {}  // This contract + derived
function privateFunc() private {}    // Only this contract

// Function types:
function readData() public view returns (uint256) {}      // Read-only
function pureCalc(uint256 x) public pure returns (uint256) {} // No state access
function writeData() public {}       // Can modify state

// Payable (can receive ETH)
function deposit() public payable {
    // msg.value contains sent ETH
}

// Multiple returns
function getValues() public view returns (uint256, address, bool) {
    return (count, owner, isActive);
}
```

---

### Modifiers

Reusable access control and validation:

```solidity
// Define modifier
modifier onlyOwner() {
    require(msg.sender == owner, "Not owner");
    _;  // Continue execution
}

// Use modifier
function setCount(uint256 _count) public onlyOwner {
    count = _count;
}

// Multiple modifiers
modifier validAmount(uint256 _amount) {
    require(_amount > 0, "Amount must be positive");
    _;
}

function transfer(uint256 _amount) public onlyOwner validAmount(_amount) {
    // Both modifiers apply
}
```

---

### Events

Events are logs stored on blockchain:

```solidity
// Define events
event Transfer(address indexed from, address indexed to, uint256 amount);
event Approval(address indexed owner, address indexed spender, uint256 value);

// Emit events
function transfer(address to, uint256 amount) public {
    // ... transfer logic ...
    emit Transfer(msg.sender, to, amount);
}

// Frontend can listen:
// contract.on("Transfer", (from, to, amount) => { ... });
```

**Why events?**
- Much cheaper than storing in state variables
- Frontend can listen for real-time updates
- Indexed parameters are searchable
- Historical logs available forever

---

### Error Handling

```solidity
// require (most common) - refunds remaining gas
require(condition, "Error message");
require(msg.sender == owner, "Not authorized");
require(balance >= amount, "Insufficient balance");

// assert - should never fail, use for invariants
assert(balance >= 0);  // This should ALWAYS be true

// revert - explicit revert with custom errors
if (someCondition) {
    revert("Custom error message");
}

// Custom errors (gas efficient, new in 0.8.4)
error InsufficientBalance(uint256 available, uint256 required);

function withdraw(uint256 amount) public {
    if (balance < amount) {
        revert InsufficientBalance(balance, amount);
    }
}
```

---

## 🏗️ Complete Example: Token Contract

Let's build a simple token (like a basic ERC20):

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SimpleToken {
    // State variables
    string public name = "SimpleToken";
    string public symbol = "STK";
    uint8 public decimals = 18;
    uint256 public totalSupply;
    
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    
    // Events
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    
    // Constructor - mint initial supply to deployer
    constructor(uint256 _initialSupply) {
        totalSupply = _initialSupply * 10 ** uint256(decimals);
        balanceOf[msg.sender] = totalSupply;
        emit Transfer(address(0), msg.sender, totalSupply);
    }
    
    // Transfer tokens
    function transfer(address _to, uint256 _value) public returns (bool success) {
        require(_to != address(0), "Invalid address");
        require(balanceOf[msg.sender] >= _value, "Insufficient balance");
        
        balanceOf[msg.sender] -= _value;
        balanceOf[_to] += _value;
        
        emit Transfer(msg.sender, _to, _value);
        return true;
    }
    
    // Approve spending
    function approve(address _spender, uint256 _value) public returns (bool success) {
        allowance[msg.sender][_spender] = _value;
        emit Approval(msg.sender, _spender, _value);
        return true;
    }
    
    // Transfer from another account (requires approval)
    function transferFrom(address _from, address _to, uint256 _value) 
        public returns (bool success) 
    {
        require(_to != address(0), "Invalid address");
        require(balanceOf[_from] >= _value, "Insufficient balance");
        require(allowance[_from][msg.sender] >= _value, "Allowance exceeded");
        
        balanceOf[_from] -= _value;
        balanceOf[_to] += _value;
        allowance[_from][msg.sender] -= _value;
        
        emit Transfer(_from, _to, _value);
        return true;
    }
}
```

---

## 🧪 Testing Your Contract

Create `test/SimpleToken.test.js`:

```javascript
const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("SimpleToken", function () {
  let token;
  let owner, addr1, addr2;

  beforeEach(async function () {
    [owner, addr1, addr2] = await ethers.getSigners();
    
    const Token = await ethers.getContractFactory("SimpleToken");
    token = await Token.deploy(1000); // 1000 tokens
    await token.waitForDeployment();
  });

  describe("Deployment", function () {
    it("Should set the right owner balance", async function () {
      const ownerBalance = await token.balanceOf(owner.address);
      expect(ownerBalance).to.equal(ethers.parseEther("1000"));
    });

    it("Should set correct total supply", async function () {
      const totalSupply = await token.totalSupply();
      expect(totalSupply).to.equal(ownerBalance);
    });
  });

  describe("Transfers", function () {
    it("Should transfer tokens between accounts", async function () {
      // Transfer 50 tokens from owner to addr1
      await token.transfer(addr1.address, ethers.parseEther("50"));
      expect(await token.balanceOf(addr1.address)).to.equal(
        ethers.parseEther("50")
      );

      // Transfer 50 tokens from addr1 to addr2
      await token.connect(addr1).transfer(addr2.address, ethers.parseEther("50"));
      expect(await token.balanceOf(addr2.address)).to.equal(
        ethers.parseEther("50")
      );
    });

    it("Should fail if sender doesn't have enough tokens", async function () {
      const initialOwnerBalance = await token.balanceOf(owner.address);

      // Try to send more than balance
      await expect(
        token.connect(addr1).transfer(owner.address, ethers.parseEther("1"))
      ).to.be.revertedWith("Insufficient balance");

      // Owner balance shouldn't have changed
      expect(await token.balanceOf(owner.address)).to.equal(
        initialOwnerBalance
      );
    });

    it("Should emit Transfer event", async function () {
      await expect(token.transfer(addr1.address, ethers.parseEther("50")))
        .to.emit(token, "Transfer")
        .withArgs(owner.address, addr1.address, ethers.parseEther("50"));
    });
  });

  describe("Allowances", function () {
    it("Should approve and transferFrom", async function () {
      // Owner approves addr1 to spend 100 tokens
      await token.approve(addr1.address, ethers.parseEther("100"));
      
      expect(await token.allowance(owner.address, addr1.address)).to.equal(
        ethers.parseEther("100")
      );

      // addr1 transfers 50 tokens from owner to addr2
      await token.connect(addr1).transferFrom(
        owner.address,
        addr2.address,
        ethers.parseEther("50")
      );

      expect(await token.balanceOf(addr2.address)).to.equal(
        ethers.parseEther("50")
      );
      expect(await token.allowance(owner.address, addr1.address)).to.equal(
        ethers.parseEther("50")
      );
    });

    it("Should fail transferFrom without approval", async function () {
      await expect(
        token.connect(addr1).transferFrom(
          owner.address,
          addr2.address,
          ethers.parseEther("50")
        )
      ).to.be.revertedWith("Allowance exceeded");
    });
  });
});
```

**Run tests**:

```bash
npx hardhat test
```

---

## 🚀 Deploy to Testnet

Create `scripts/deploy.js`:

```javascript
async function main() {
  const [deployer] = await ethers.getSigners();
  console.log("Deploying with account:", deployer.address);

  const Token = await ethers.getContractFactory("SimpleToken");
  const token = await Token.deploy(1000000); // 1 million tokens
  await token.waitForDeployment();

  const address = await token.getAddress();
  console.log("Token deployed to:", address);
  console.log("View on Etherscan:", `https://sepolia.etherscan.io/address/${address}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

**Deploy**:

```bash
npx hardhat run scripts/deploy.js --network sepolia
```

---

## 📖 Common Patterns

### 1. Ownable Pattern

```solidity
contract Ownable {
    address public owner;
    
    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);
    
    constructor() {
        owner = msg.sender;
    }
    
    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }
    
    function transferOwnership(address newOwner) public onlyOwner {
        require(newOwner != address(0), "Invalid address");
        emit OwnershipTransferred(owner, newOwner);
        owner = newOwner;
    }
}
```

### 2. Pausable Pattern

```solidity
contract Pausable {
    bool public paused;
    
    event Paused(address account);
    event Unpaused(address account);
    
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

### 3. ReentrancyGuard Pattern

```solidity
contract ReentrancyGuard {
    uint256 private _status;
    
    modifier nonReentrant() {
        require(_status != 2, "ReentrancyGuard: reentrant call");
        _status = 2;
        _;
        _status = 1;
    }
}
```

---

## 💡 Best Practices

### Security

1. **Use latest Solidity version** (0.8.x has overflow protection)
2. **Check all external calls** - assume they can fail or be malicious
3. **Use OpenZeppelin** - battle-tested contract libraries
4. **Test everything** - aim for 100% code coverage
5. **Get audits** - for anything handling real value

### Gas Optimization

1. **Use uint256** - cheaper than smaller uints in most cases
2. **Pack variables** - group variables to fit in 32-byte slots
3. **Use events** - much cheaper than storage
4. **Cache storage** - read once, use many times in memory
5. **Use external** - cheaper than public for external-only functions

### Code Quality

1. **Follow naming conventions** - _privateVar, PUBLIC_CONSTANT
2. **Comment complex logic** - NatSpec format
3. **Keep functions small** - easier to test and audit
4. **Use modifiers** - DRY (Don't Repeat Yourself)
5. **Emit events** - for all state changes

---

## 🎯 Practice Exercises

### Exercise 1: Counter (30 min)

Build a counter contract with:

- `increment()` - increases counter
- `decrement()` - decreases counter  
- `reset()` - resets to zero (only owner)
- Events for each action

### Exercise 2: Simple Voting (1 hour)

Build a voting contract:

- Add candidates
- Vote for candidates (once per address)
- Get winner
- Only owner can add candidates

### Exercise 3: Todo List (1.5 hours)

Build a todo list contract:

- Create todo (text, completed bool)
- Mark as completed
- Delete todo
- Get all todos for an address

---

## 🚀 Next Steps

You now know Solidity basics! Move on to:

1. **OpenZeppelin Contracts**:

   - Study their implementations (ERC20, ERC721, Ownable, etc.)
   - Use as building blocks

2. **Advanced Solidity**:

   - Inheritance and interfaces
   - Libraries and assembly
   - Proxy patterns for upgrades

3. **DeFi Protocols**:

   - Study Uniswap V2 code
   - Understand liquidity pools
   - Build your own DEX

---

*Ready for more? Continue to `solidity-advanced/` folder!*
