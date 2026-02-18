# Smart Contract Security & Auditing Complete Guide

## Table of Contents

- [Introduction to Smart Contract Security](#introduction-to-smart-contract-security)
- [Common Vulnerabilities](#common-vulnerabilities)
- [Reentrancy Attacks](#reentrancy-attacks)
- [Integer Overflow/Underflow](#integer-overflowunderflow)
- [Access Control Issues](#access-control-issues)
- [Front-Running](#front-running)
- [Oracle Manipulation](#oracle-manipulation)
- [Denial of Service](#denial-of-service)
- [Logic Errors](#logic-errors)
- [Gas Optimization Risks](#gas-optimization-risks)
- [Static Analysis Tools](#static-analysis-tools)
- [Symbolic Execution](#symbolic-execution)
- [Fuzzing](#fuzzing)
- [Formal Verification](#formal-verification)
- [Audit Methodology](#audit-methodology)
- [Security Checklist](#security-checklist)
- [Best Practices](#best-practices)

---

## Introduction to Smart Contract Security

### Why Security Matters

Smart contracts are:

- **Immutable**: Cannot be modified after deployment
- **Financial**: Often control large amounts of money
- **Public**: Code and state visible to everyone
- **Permanent**: Vulnerabilities persist forever

**Major Hacks:**
- The DAO (2016): $60M stolen via reentrancy
- Parity Wallet (2017): $150M frozen via delegate call
- Ronin Bridge (2022): $625M stolen via key compromise
- Wormhole (2022): $325M stolen via signature verification

### Security Principles

```
1. Defense in Depth
   - Multiple security layers
   - Fail-safe defaults
   - Emergency pause mechanisms

2. Principle of Least Privilege
   - Minimal access rights
   - Role-based permissions
   - Time-locked admin functions

3. Secure by Default
   - Safe initial states
   - Explicit permissions
   - Conservative assumptions

4. Simplicity
   - Minimal complexity
   - Clear code structure
   - Well-tested patterns

5. Transparency
   - Open source code
   - Comprehensive documentation
   - Public audits
```

---

## Common Vulnerabilities

### OWASP Smart Contract Top 10

1. **Reentrancy**
2. **Access Control**
3. **Arithmetic Issues**
4. **Unchecked Return Values**
5. **Denial of Service**
6. **Bad Randomness**
7. **Front-Running**
8. **Time Manipulation**
9. **Short Address Attack**
10. **Unknown Unknowns**

---

## Reentrancy Attacks

### Vulnerability

```solidity
// ❌ VULNERABLE: Classic Reentrancy
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract VulnerableBank {
    mapping(address => uint256) public balances;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    // ❌ Vulnerable to reentrancy
    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // ❌ External call before state update
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        
        // ❌ State updated after external call
        balances[msg.sender] -= amount;
    }
}

// Attacker contract
contract ReentrancyAttack {
    VulnerableBank public bank;
    uint256 public constant ATTACK_AMOUNT = 1 ether;

    constructor(address _bank) {
        bank = VulnerableBank(_bank);
    }

    function attack() external payable {
        require(msg.value >= ATTACK_AMOUNT);
        bank.deposit{value: ATTACK_AMOUNT}();
        bank.withdraw(ATTACK_AMOUNT);
    }

    // Reentrancy point
    receive() external payable {
        if (address(bank).balance >= ATTACK_AMOUNT) {
            bank.withdraw(ATTACK_AMOUNT);
        }
    }
}
```

### Solution: Checks-Effects-Interactions

```solidity
// ✅ SECURE: Checks-Effects-Interactions Pattern
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SecureBank {
    mapping(address => uint256) public balances;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    // ✅ Secure against reentrancy
    function withdraw(uint256 amount) external {
        // 1. Checks
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // 2. Effects (state changes first)
        balances[msg.sender] -= amount;
        
        // 3. Interactions (external calls last)
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
}
```

### Solution: ReentrancyGuard

```solidity
// ✅ SECURE: Using OpenZeppelin ReentrancyGuard
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/security/ReentrancyGuard.sol";

contract SecureBankWithGuard is ReentrancyGuard {
    mapping(address => uint256) public balances;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }

    // ✅ nonReentrant modifier prevents reentrancy
    function withdraw(uint256 amount) external nonReentrant {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        balances[msg.sender] -= amount;
        
        (bool success, ) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
}
```

### Cross-Function Reentrancy

```solidity
// ❌ VULNERABLE: Cross-function reentrancy
contract VulnerableDAO {
    mapping(address => uint256) public shares;
    mapping(address => uint256) public rewards;

    function withdrawReward() external {
        uint256 reward = rewards[msg.sender];
        require(reward > 0, "No reward");
        
        // ❌ State not cleared before external call
        (bool success, ) = msg.sender.call{value: reward}("");
        require(success);
        
        rewards[msg.sender] = 0;
    }

    function transferShares(address to, uint256 amount) external {
        require(shares[msg.sender] >= amount);
        
        // ❌ Can be exploited during reentrancy
        shares[msg.sender] -= amount;
        shares[to] += amount;
    }
}

// ✅ SECURE: Proper state management
contract SecureDAO is ReentrancyGuard {
    mapping(address => uint256) public shares;
    mapping(address => uint256) public rewards;

    function withdrawReward() external nonReentrant {
        uint256 reward = rewards[msg.sender];
        require(reward > 0, "No reward");
        
        rewards[msg.sender] = 0; // State cleared first
        
        (bool success, ) = msg.sender.call{value: reward}("");
        require(success);
    }

    function transferShares(address to, uint256 amount) external nonReentrant {
        require(shares[msg.sender] >= amount);
        shares[msg.sender] -= amount;
        shares[to] += amount;
    }
}
```

---

## Integer Overflow/Underflow

### Vulnerability (Solidity < 0.8.0)

```solidity
// ❌ VULNERABLE: Integer overflow in Solidity < 0.8.0
pragma solidity ^0.7.0;

contract VulnerableToken {
    mapping(address => uint256) public balances;

    function transfer(address to, uint256 amount) external {
        // ❌ Can underflow: 0 - 1 = 2^256 - 1
        balances[msg.sender] -= amount;
        
        // ❌ Can overflow: 2^256 - 1 + 1 = 0
        balances[to] += amount;
    }
}
```

### Solution: SafeMath (< 0.8.0)

```solidity
// ✅ SECURE: Using SafeMath in Solidity < 0.8.0
pragma solidity ^0.7.0;

import "@openzeppelin/contracts/math/SafeMath.sol";

contract SecureToken {
    using SafeMath for uint256;
    
    mapping(address => uint256) public balances;

    function transfer(address to, uint256 amount) external {
        // ✅ SafeMath reverts on overflow/underflow
        balances[msg.sender] = balances[msg.sender].sub(amount);
        balances[to] = balances[to].add(amount);
    }
}
```

### Solution: Solidity 0.8.0+

```solidity
// ✅ SECURE: Built-in overflow checks in Solidity 0.8.0+
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract ModernToken {
    mapping(address => uint256) public balances;

    function transfer(address to, uint256 amount) external {
        // ✅ Automatic overflow/underflow checks
        balances[msg.sender] -= amount; // Reverts on underflow
        balances[to] += amount; // Reverts on overflow
    }

    // Use unchecked only when safe
    function safeIncrement() external {
        uint256 counter = 0;
        
        unchecked {
            // ✅ Safe: counter < 10, no overflow possible
            for (uint256 i = 0; i < 10; i++) {
                counter++;
            }
        }
    }
}
```

### Casting Vulnerabilities

```solidity
// ❌ VULNERABLE: Unsafe casting
contract VulnerableCasting {
    function unsafeCast(uint256 value) external pure returns (uint8) {
        // ❌ Truncates: 256 becomes 0
        return uint8(value);
    }
}

// ✅ SECURE: Safe casting
contract SecureCasting {
    function safeCast(uint256 value) external pure returns (uint8) {
        require(value <= type(uint8).max, "Value too large");
        return uint8(value);
    }
    
    // Or use OpenZeppelin SafeCast
    using SafeCast for uint256;
    
    function safeCastLib(uint256 value) external pure returns (uint8) {
        return value.toUint8(); // Reverts if > 255
    }
}
```

---

## Access Control Issues

### Missing Access Control

```solidity
// ❌ VULNERABLE: No access control
contract VulnerableContract {
    address public owner;
    uint256 public totalSupply;

    constructor() {
        owner = msg.sender;
        totalSupply = 1000000;
    }

    // ❌ Anyone can call this
    function mint(address to, uint256 amount) external {
        totalSupply += amount;
    }

    // ❌ Anyone can change owner
    function setOwner(address newOwner) external {
        owner = newOwner;
    }
}
```

### Solution: Proper Access Control

```solidity
// ✅ SECURE: Proper access control
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable.sol";

contract SecureContract is Ownable {
    uint256 public totalSupply;

    constructor() Ownable(msg.sender) {
        totalSupply = 1000000;
    }

    // ✅ Only owner can mint
    function mint(address to, uint256 amount) external onlyOwner {
        totalSupply += amount;
    }

    // ✅ transferOwnership from Ownable with proper checks
}
```

### Role-Based Access Control

```solidity
// ✅ SECURE: Role-based access control
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/AccessControl.sol";

contract SecureDAO is AccessControl {
    bytes32 public constant ADMIN_ROLE = keccak256("ADMIN_ROLE");
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    bytes32 public constant BURNER_ROLE = keccak256("BURNER_ROLE");

    mapping(address => uint256) public balances;

    constructor() {
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(ADMIN_ROLE, msg.sender);
    }

    // ✅ Only minters can mint
    function mint(address to, uint256 amount) external onlyRole(MINTER_ROLE) {
        balances[to] += amount;
    }

    // ✅ Only burners can burn
    function burn(address from, uint256 amount) external onlyRole(BURNER_ROLE) {
        require(balances[from] >= amount);
        balances[from] -= amount;
    }

    // ✅ Only admins can grant roles
    function grantMinterRole(address account) external onlyRole(ADMIN_ROLE) {
        grantRole(MINTER_ROLE, account);
    }
}
```

### Delegatecall Vulnerabilities

```solidity
// ❌ VULNERABLE: Unprotected delegatecall
contract VulnerableProxy {
    address public implementation;
    address public owner;

    // ❌ Anyone can call arbitrary code
    function delegateCallAnything(address target, bytes memory data) 
        external 
    {
        (bool success, ) = target.delegatecall(data);
        require(success);
    }
}

// Attacker can change storage
contract Attacker {
    address public implementation; // slot 0
    address public owner; // slot 1

    function attack() external {
        owner = msg.sender; // Overwrites VulnerableProxy.owner
    }
}

// ✅ SECURE: Protected delegatecall
contract SecureProxy {
    address public implementation;
    address public owner;

    modifier onlyOwner() {
        require(msg.sender == owner);
        _;
    }

    // ✅ Only owner can delegatecall
    // ✅ Only to approved implementation
    function upgradeTo(address newImplementation) external onlyOwner {
        require(newImplementation != address(0));
        implementation = newImplementation;
    }

    fallback() external payable {
        address impl = implementation;
        require(impl != address(0));
        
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

---

## Front-Running

### Vulnerability

```solidity
// ❌ VULNERABLE: Front-running
contract VulnerableAuction {
    address public highestBidder;
    uint256 public highestBid;

    // ❌ Bidders can see pending bids in mempool
    function bid() external payable {
        require(msg.value > highestBid, "Bid too low");
        
        // Refund previous bidder
        if (highestBidder != address(0)) {
            payable(highestBidder).transfer(highestBid);
        }
        
        highestBidder = msg.sender;
        highestBid = msg.value;
    }
}
```

### Solution: Commit-Reveal

```solidity
// ✅ SECURE: Commit-reveal pattern
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SecureAuction {
    struct Bid {
        bytes32 commitment;
        uint256 deposit;
        bool revealed;
    }

    mapping(address => Bid) public bids;
    address public highestBidder;
    uint256 public highestBid;
    
    uint256 public commitDeadline;
    uint256 public revealDeadline;

    constructor(uint256 commitDuration, uint256 revealDuration) {
        commitDeadline = block.timestamp + commitDuration;
        revealDeadline = commitDeadline + revealDuration;
    }

    // Phase 1: Commit (hide bid amount)
    function commit(bytes32 commitment) external payable {
        require(block.timestamp < commitDeadline, "Commit phase ended");
        require(bids[msg.sender].commitment == bytes32(0), "Already committed");
        
        bids[msg.sender] = Bid({
            commitment: commitment,
            deposit: msg.value,
            revealed: false
        });
    }

    // Phase 2: Reveal (show actual bid)
    function reveal(uint256 amount, bytes32 salt) external {
        require(block.timestamp >= commitDeadline, "Commit phase not ended");
        require(block.timestamp < revealDeadline, "Reveal phase ended");
        
        Bid storage bid = bids[msg.sender];
        require(!bid.revealed, "Already revealed");
        
        // Verify commitment
        bytes32 commitment = keccak256(abi.encodePacked(amount, salt));
        require(commitment == bid.commitment, "Invalid reveal");
        
        bid.revealed = true;
        
        // Update highest bid
        if (amount > highestBid && bid.deposit >= amount) {
            highestBid = amount;
            highestBidder = msg.sender;
        }
        
        // Refund excess deposit
        if (bid.deposit > amount) {
            payable(msg.sender).transfer(bid.deposit - amount);
        }
    }

    // Phase 3: Finalize
    function finalize() external {
        require(block.timestamp >= revealDeadline, "Reveal phase not ended");
        require(highestBidder != address(0), "No valid bids");
        
        // Transfer funds to seller, refund losing bidders, etc.
    }
}
```

### Solution: Flashbots

```javascript
// Use Flashbots to send private transactions
import { FlashbotsBundleProvider } from '@flashbots/ethers-provider-bundle';
import { ethers } from 'ethers';

const provider = new ethers.JsonRpcProvider('https://mainnet.infura.io/v3/...');
const authSigner = new ethers.Wallet('0x...', provider);

const flashbotsProvider = await FlashbotsBundleProvider.create(
    provider,
    authSigner,
    'https://relay.flashbots.net'
);

// Send bundle (not visible in public mempool)
const signedBundle = await flashbotsProvider.signBundle([
    {
        signer: wallet,
        transaction: {
            to: contractAddress,
            data: bidData,
            value: bidAmount,
            gasLimit: 100000
        }
    }
]);

const bundleReceipt = await flashbotsProvider.sendRawBundle(
    signedBundle,
    targetBlockNumber
);
```

---

## Oracle Manipulation

### Vulnerability

```solidity
// ❌ VULNERABLE: Single-block price oracle
contract VulnerableDEX {
    IUniswapV2Pair public pair;

    // ❌ Can be manipulated in same block
    function getPrice() public view returns (uint256) {
        (uint112 reserve0, uint112 reserve1, ) = pair.getReserves();
        return (reserve1 * 1e18) / reserve0;
    }

    function swap(uint256 amountIn) external {
        uint256 price = getPrice(); // ❌ Manipulated price
        uint256 amountOut = (amountIn * price) / 1e18;
        
        // Attacker profits from manipulated price
        // ...
    }
}
```

### Solution: TWAP Oracle

```solidity
// ✅ SECURE: Time-Weighted Average Price (TWAP)
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@uniswap/v2-core/contracts/interfaces/IUniswapV2Pair.sol";

contract TWAPOracle {
    IUniswapV2Pair public immutable pair;
    
    uint256 public price0CumulativeLast;
    uint256 public price1CumulativeLast;
    uint32 public blockTimestampLast;
    
    uint256 public price0Average;
    uint256 public price1Average;
    
    uint256 public constant PERIOD = 1 hours;

    constructor(address _pair) {
        pair = IUniswapV2Pair(_pair);
        price0CumulativeLast = pair.price0CumulativeLast();
        price1CumulativeLast = pair.price1CumulativeLast();
        (,, blockTimestampLast) = pair.getReserves();
    }

    // ✅ Update TWAP (call periodically)
    function update() external {
        (uint256 price0Cumulative, uint256 price1Cumulative, uint32 blockTimestamp) =
            currentCumulativePrices();
        
        uint32 timeElapsed = blockTimestamp - blockTimestampLast;
        
        require(timeElapsed >= PERIOD, "Period not elapsed");
        
        // Calculate average price
        price0Average = (price0Cumulative - price0CumulativeLast) / timeElapsed;
        price1Average = (price1Cumulative - price1CumulativeLast) / timeElapsed;
        
        price0CumulativeLast = price0Cumulative;
        price1CumulativeLast = price1Cumulative;
        blockTimestampLast = blockTimestamp;
    }

    // ✅ Use TWAP (resistant to manipulation)
    function consult(address token, uint256 amountIn) 
        external 
        view 
        returns (uint256 amountOut) 
    {
        if (token == pair.token0()) {
            amountOut = (amountIn * price0Average) / (2**112);
        } else {
            require(token == pair.token1(), "Invalid token");
            amountOut = (amountIn * price1Average) / (2**112);
        }
    }

    function currentCumulativePrices() 
        public 
        view 
        returns (
            uint256 price0Cumulative,
            uint256 price1Cumulative,
            uint32 blockTimestamp
        ) 
    {
        blockTimestamp = uint32(block.timestamp);
        price0Cumulative = pair.price0CumulativeLast();
        price1Cumulative = pair.price1CumulativeLast();
        
        // If time has elapsed, add current price
        (uint112 reserve0, uint112 reserve1, uint32 blockTimestampPair) = 
            pair.getReserves();
        
        if (blockTimestampPair != blockTimestamp) {
            uint32 timeElapsed = blockTimestamp - blockTimestampPair;
            price0Cumulative += uint256((reserve1 * 2**112) / reserve0) * timeElapsed;
            price1Cumulative += uint256((reserve0 * 2**112) / reserve1) * timeElapsed;
        }
    }
}
```

### Solution: Chainlink Oracles

```solidity
// ✅ SECURE: Chainlink price feeds
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@chainlink/contracts/src/v0.8/interfaces/AggregatorV3Interface.sol";

contract ChainlinkPriceConsumer {
    AggregatorV3Interface internal priceFeed;

    constructor(address _priceFeed) {
        priceFeed = AggregatorV3Interface(_priceFeed);
    }

    // ✅ Get latest price from Chainlink
    function getLatestPrice() public view returns (int256) {
        (
            /* uint80 roundID */,
            int256 price,
            /* uint256 startedAt */,
            uint256 updatedAt,
            /* uint80 answeredInRound */
        ) = priceFeed.latestRoundData();
        
        // ✅ Check price is fresh
        require(updatedAt > block.timestamp - 1 hours, "Stale price");
        require(price > 0, "Invalid price");
        
        return price;
    }

    // ✅ Use multiple oracles for redundancy
    function getAveragePrice(address[] memory feeds) 
        public 
        view 
        returns (int256) 
    {
        require(feeds.length >= 3, "Need at least 3 feeds");
        
        int256[] memory prices = new int256[](feeds.length);
        
        for (uint256 i = 0; i < feeds.length; i++) {
            AggregatorV3Interface feed = AggregatorV3Interface(feeds[i]);
            (, int256 price,, uint256 updatedAt,) = feed.latestRoundData();
            
            require(updatedAt > block.timestamp - 1 hours, "Stale price");
            require(price > 0, "Invalid price");
            
            prices[i] = price;
        }
        
        // Calculate median (more robust than average)
        return median(prices);
    }

    function median(int256[] memory data) internal pure returns (int256) {
        // Sort and return middle value
        // Implementation omitted for brevity
        return data[data.length / 2];
    }
}
```

---

## Denial of Service

### Unbounded Loops

```solidity
// ❌ VULNERABLE: Unbounded loop
contract VulnerableDAO {
    address[] public members;

    function addMember(address member) external {
        members.push(member);
    }

    // ❌ Can run out of gas if too many members
    function distributeRewards() external {
        uint256 rewardPerMember = address(this).balance / members.length;
        
        for (uint256 i = 0; i < members.length; i++) {
            payable(members[i]).transfer(rewardPerMember);
        }
    }
}

// ✅ SECURE: Pull pattern
contract SecureDAO {
    mapping(address => uint256) public rewards;
    mapping(address => bool) public members;
    uint256 public totalMembers;
    uint256 public lastDistribution;

    function addMember(address member) external {
        if (!members[member]) {
            members[member] = true;
            totalMembers++;
        }
    }

    // ✅ Update rewards mapping instead of transferring
    function distributeRewards() external {
        require(block.timestamp > lastDistribution + 1 days);
        
        uint256 rewardPerMember = address(this).balance / totalMembers;
        lastDistribution = block.timestamp;
        
        // Store reward amount for each member to claim
        // (actual distribution done off-chain or in batches)
    }

    // ✅ Members pull their rewards
    function claimReward() external {
        require(members[msg.sender]);
        uint256 amount = rewards[msg.sender];
        require(amount > 0);
        
        rewards[msg.sender] = 0;
        payable(msg.sender).transfer(amount);
    }
}
```

### External Call Failures

```solidity
// ❌ VULNERABLE: DoS via revert
contract VulnerableAuction {
    address public highestBidder;
    uint256 public highestBid;

    function bid() external payable {
        require(msg.value > highestBid);
        
        // ❌ If transfer fails, entire function reverts
        if (highestBidder != address(0)) {
            payable(highestBidder).transfer(highestBid);
        }
        
        highestBidder = msg.sender;
        highestBid = msg.value;
    }
}

// Attacker prevents others from bidding
contract MaliciousContract {
    VulnerableAuction public auction;
    
    function attack() external payable {
        auction.bid{value: msg.value}();
    }
    
    // ❌ Revert on receive, blocking refunds
    receive() external payable {
        revert("DoS attack");
    }
}

// ✅ SECURE: Pull payment pattern
contract SecureAuction {
    address public highestBidder;
    uint256 public highestBid;
    mapping(address => uint256) public pendingReturns;

    function bid() external payable {
        require(msg.value > highestBid);
        
        // ✅ Store refund instead of sending immediately
        if (highestBidder != address(0)) {
            pendingReturns[highestBidder] += highestBid;
        }
        
        highestBidder = msg.sender;
        highestBid = msg.value;
    }

    // ✅ Bidders withdraw their refunds
    function withdraw() external {
        uint256 amount = pendingReturns[msg.sender];
        require(amount > 0);
        
        pendingReturns[msg.sender] = 0;
        
        (bool success, ) = payable(msg.sender).call{value: amount}("");
        require(success);
    }
}
```

---

## Logic Errors

### Rounding Errors

```solidity
// ❌ VULNERABLE: Rounding to zero
contract VulnerableStaking {
    uint256 public rewardRate = 5; // 5% APY
    
    function calculateReward(uint256 staked, uint256 duration) 
        public 
        pure 
        returns (uint256) 
    {
        // ❌ Small amounts round to zero
        return (staked * rewardRate * duration) / (100 * 365 days);
    }
}

// ✅ SECURE: Use higher precision
contract SecureStaking {
    uint256 public constant PRECISION = 1e18;
    uint256 public rewardRate = 5 * PRECISION / 100; // 0.05 with 18 decimals
    
    function calculateReward(uint256 staked, uint256 duration) 
        public 
        view 
        returns (uint256) 
    {
        // ✅ Maintains precision
        return (staked * rewardRate * duration) / (PRECISION * 365 days);
    }
}
```

### Incorrect Comparison

```solidity
// ❌ VULNERABLE: Incorrect comparison
contract VulnerableVesting {
    mapping(address => uint256) public vestingEnd;
    
    function withdraw() external {
        // ❌ Should use >= not >
        require(block.timestamp > vestingEnd[msg.sender], "Not vested");
        // Users must wait extra second
    }
}

// ✅ SECURE: Correct comparison
contract SecureVesting {
    mapping(address => uint256) public vestingEnd;
    
    function withdraw() external {
        // ✅ Correct: unlocks exactly at vestingEnd
        require(block.timestamp >= vestingEnd[msg.sender], "Not vested");
    }
}
```

### Signature Replay

```solidity
// ❌ VULNERABLE: Signature replay
contract VulnerableMetaTx {
    mapping(address => bool) public executed;
    
    function executeMetaTx(
        address to,
        uint256 value,
        bytes memory data,
        bytes memory signature
    ) external {
        bytes32 hash = keccak256(abi.encodePacked(to, value, data));
        address signer = recoverSigner(hash, signature);
        
        // ❌ Same signature can be used on different chains
        require(!executed[signer], "Already executed");
        executed[signer] = true;
        
        (bool success, ) = to.call{value: value}(data);
        require(success);
    }
    
    function recoverSigner(bytes32 hash, bytes memory signature) 
        internal 
        pure 
        returns (address) 
    {
        // Signature recovery implementation
        return address(0);
    }
}

// ✅ SECURE: Include nonce and chain ID
contract SecureMetaTx {
    mapping(address => uint256) public nonces;
    uint256 public immutable chainId;
    
    constructor() {
        chainId = block.chainid;
    }
    
    function executeMetaTx(
        address to,
        uint256 value,
        bytes memory data,
        uint256 nonce,
        bytes memory signature
    ) external {
        require(nonce == nonces[msg.sender]++, "Invalid nonce");
        
        // ✅ Include nonce and chain ID in hash
        bytes32 hash = keccak256(abi.encodePacked(
            to, 
            value, 
            data, 
            nonce, 
            chainId,
            address(this)
        ));
        
        address signer = recoverSigner(hash, signature);
        require(signer != address(0), "Invalid signature");
        
        (bool success, ) = to.call{value: value}(data);
        require(success);
    }
    
    function recoverSigner(bytes32 hash, bytes memory signature) 
        internal 
        pure 
        returns (address) 
    {
        bytes32 ethSignedHash = keccak256(abi.encodePacked(
            "\x19Ethereum Signed Message:\n32",
            hash
        ));
        
        (uint8 v, bytes32 r, bytes32 s) = splitSignature(signature);
        return ecrecover(ethSignedHash, v, r, s);
    }
    
    function splitSignature(bytes memory sig)
        internal
        pure
        returns (uint8 v, bytes32 r, bytes32 s)
    {
        require(sig.length == 65);
        
        assembly {
            r := mload(add(sig, 32))
            s := mload(add(sig, 64))
            v := byte(0, mload(add(sig, 96)))
        }
    }
}
```

---

## Gas Optimization Risks

### Short-Circuiting Security

```solidity
// ❌ DANGEROUS: Optimizing away security checks
contract DangerousOptimization {
    mapping(address => uint256) public balances;
    
    function transfer(address to, uint256 amount) external {
        // ❌ Removed balance check for "gas optimization"
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
}

// ✅ SECURE: Keep necessary checks
contract SecureTransfer {
    mapping(address => uint256) public balances;
    
    function transfer(address to, uint256 amount) external {
        // ✅ Essential security check
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
}
```

---

## Static Analysis Tools

### Slither

**Installation:**

```bash
pip3 install slither-analyzer
```

**Usage:**

```bash
# Analyze contract
slither contracts/MyContract.sol

# Analyze specific contract
slither contracts/MyContract.sol --contract MyContract

# Output JSON
slither contracts/MyContract.sol --json output.json

# Check specific detectors
slither contracts/MyContract.sol --detect reentrancy-eth

# Exclude detectors
slither contracts/MyContract.sol --exclude naming-convention
```

**Common Detectors:**

```
High Severity:
- reentrancy-eth: Reentrancy vulnerabilities
- arbitrary-send: Arbitrary send of ETH
- controlled-delegatecall: Controlled delegatecall
- uninitialized-state: Uninitialized state variables
- suicidal: Functions allowing contract self-destruct

Medium Severity:
- uninitialized-storage: Uninitialized storage pointers
- locked-ether: Contracts that lock ether
- shadowing-state: State variable shadowing

Low Severity:
- naming-convention: Non-conformant naming
- solc-version: Old compiler version
```

**Example Configuration (.slither.json):**

```json
{
  "detectors_to_exclude": [
    "naming-convention",
    "solc-version"
  ],
  "filter_paths": "node_modules",
  "exclude_informational": false,
  "exclude_low": false,
  "exclude_medium": false,
  "exclude_high": false
}
```

### Mythril

**Installation:**

```bash
pip3 install mythril
```

**Usage:**

```bash
# Analyze contract
myth analyze contracts/MyContract.sol

# Specify contract
myth analyze contracts/MyContract.sol:MyContract

# Set execution timeout
myth analyze contracts/MyContract.sol --execution-timeout 300

# Output JSON
myth analyze contracts/MyContract.sol -o json

# Max transaction depth
myth analyze contracts/MyContract.sol --transaction-count 3
```

**Example Output:**

```
==== Integer Overflow ====
SWC ID: 101
Severity: High
Contract: VulnerableToken
Function name: transfer(address,uint256)
PC address: 725
A possible integer overflow exists in the function transfer.
The addition or multiplication may result in a value higher than the maximum representable integer.
```

---

## Symbolic Execution

### Manticore

**Installation:**

```bash
pip3 install manticore
```

**Usage:**

```python
from manticore.ethereum import ManticoreEVM

# Initialize
m = ManticoreEVM()

# Create account with balance
user = m.create_account(balance=1000)

# Deploy contract
with open('MyContract.sol') as f:
    contract = m.solidity_create_contract(f, owner=user)

# Symbolic transaction
symbolic_value = m.make_symbolic_value()
contract.transfer(user, symbolic_value)

# Run analysis
m.finalize()

# Get results
for state in m.ready_states:
    print("Found state:", state)
```

### Echidna (Fuzzing)

**Installation:**

```bash
brew install echidna  # macOS
# or
docker pull trailofbits/echidna
```

**Property Testing:**

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract TestToken {
    mapping(address => uint256) public balances;
    uint256 public totalSupply;

    function transfer(address to, uint256 amount) external {
        require(balances[msg.sender] >= amount);
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }

    // Echidna property tests (must return bool)
    function echidna_total_supply_constant() public view returns (bool) {
        // Property: total supply should never change
        return totalSupply == 1000000;
    }

    function echidna_balance_under_supply() public view returns (bool) {
        // Property: no balance should exceed total supply
        return balances[msg.sender] <= totalSupply;
    }
}
```

**Configuration (echidna.yaml):**

```yaml
testMode: property
testLimit: 10000
deployer: "0x30000"
sender: ["0x10000", "0x20000", "0x30000"]
format: text
```

**Run Echidna:**

```bash
echidna-test contracts/TestToken.sol --contract TestToken --config echidna.yaml
```

---

## Formal Verification

### Certora Prover

**Specification (.spec file):**

```
methods {
    balanceOf(address) returns uint256 envfree
    transfer(address, uint256) returns bool
    totalSupply() returns uint256 envfree
}

// Rule: Balance can't exceed total supply
rule balanceUnderSupply(address user) {
    require balanceOf(user) <= totalSupply();
    
    env e;
    address to;
    uint256 amount;
    
    transfer(e, to, amount);
    
    assert balanceOf(user) <= totalSupply();
}

// Rule: Transfer preserves total balance
rule transferPreservesSum(address from, address to) {
    require from != to;
    
    uint256 balanceFromBefore = balanceOf(from);
    uint256 balanceToBefore = balanceOf(to);
    uint256 sum = balanceFromBefore + balanceToBefore;
    
    env e;
    uint256 amount;
    transfer(e, to, amount);
    
    uint256 balanceFromAfter = balanceOf(from);
    uint256 balanceToAfter = balanceOf(to);
    
    assert balanceFromAfter + balanceToAfter == sum;
}

// Invariant: Sum of all balances equals total supply
invariant sumOfBalancesEqualsTotalSupply()
    sumOfBalances() == totalSupply()
```

---

## Audit Methodology

### Audit Process

```
1. Information Gathering
   ├─ Read documentation
   ├─ Understand business logic
   ├─ Identify trust boundaries
   └─ Map attack surface

2. Automated Analysis
   ├─ Run Slither
   ├─ Run Mythril
   ├─ Run Echidna
   └─ Check compiler warnings

3. Manual Review
   ├─ Access control
   ├─ Input validation
   ├─ State management
   ├─ External calls
   ├─ Arithmetic operations
   └─ Gas optimization risks

4. Testing
   ├─ Unit tests
   ├─ Integration tests
   ├─ Stress tests
   └─ Edge cases

5. Reporting
   ├─ Document findings
   ├─ Assign severity
   ├─ Suggest fixes
   └─ Verify fixes
```

### Severity Classification

```
Critical:
- Funds can be stolen
- Contract can be destroyed
- Immediate financial loss

High:
- Funds can be locked
- Core functionality broken
- Significant financial impact

Medium:
- Non-core functionality affected
- Potential financial loss
- Requires specific conditions

Low:
- Minor issues
- Best practice violations
- Informational findings
```

---

## Security Checklist

### Pre-Deployment Checklist

```
General
[ ] Latest Solidity version (or justified reason for old version)
[ ] No compiler warnings
[ ] All public/external functions necessary
[ ] Events emitted for state changes
[ ] Input validation on all functions
[ ] Access control properly implemented
[ ] Emergency pause mechanism
[ ] Upgrade mechanism (if applicable)

Reentrancy
[ ] Checks-Effects-Interactions pattern followed
[ ] ReentrancyGuard on payable functions
[ ] No state changes after external calls
[ ] Pull payment pattern for refunds

Access Control
[ ] Ownership properly initialized
[ ] Role-based permissions where needed
[ ] Time-locks on critical functions
[ ] Multi-sig for admin functions

Arithmetic
[ ] Solidity 0.8+ or SafeMath used
[ ] No unsafe casting
[ ] Division by zero checks
[ ] Rounding errors considered

External Calls
[ ] Return values checked
[ ] Gas limits considered
[ ] Reentrancy protection
[ ] DoS via revert prevented

Oracles
[ ] TWAP or Chainlink used
[ ] Staleness checks
[ ] Multiple oracle sources
[ ] Manipulation resistance

Testing
[ ] 100% code coverage
[ ] Edge cases tested
[ ] Integration tests pass
[ ] Fuzz testing performed

Auditing
[ ] Slither run with no high/medium issues
[ ] Mythril analysis performed
[ ] Manual code review completed
[ ] External audit conducted (if mainnet)
```

---

## Best Practices

### Development Practices

```solidity
// ✅ BEST PRACTICES EXAMPLE
// SPDX-License-Identifier: MIT
pragma solidity 0.8.20; // ✅ Specific version

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/security/Pausable.sol";

/// @title Secure Token
/// @author Security Team
/// @notice ERC20 token with security best practices
/// @dev Implements pausable, reentrancy guard, and access control
contract SecureToken is ERC20, Ownable, ReentrancyGuard, Pausable {
    // ✅ Use immutable for values set in constructor
    uint256 public immutable MAX_SUPPLY;
    
    // ✅ Use constant for true constants
    uint256 public constant DECIMALS = 18;
    
    // ✅ Events for all state changes
    event TokensMinted(address indexed to, uint256 amount);
    event TokensBurned(address indexed from, uint256 amount);
    
    /// @notice Contract constructor
    /// @param maxSupply Maximum token supply
    constructor(uint256 maxSupply) 
        ERC20("Secure Token", "SEC") 
        Ownable(msg.sender) 
    {
        // ✅ Input validation
        require(maxSupply > 0, "Max supply must be > 0");
        MAX_SUPPLY = maxSupply;
    }
    
    /// @notice Mint new tokens
    /// @dev Only owner can mint, total supply cannot exceed max
    /// @param to Address to mint tokens to
    /// @param amount Amount of tokens to mint
    function mint(address to, uint256 amount) 
        external 
        onlyOwner // ✅ Access control
        whenNotPaused // ✅ Pausable
    {
        // ✅ Input validation
        require(to != address(0), "Cannot mint to zero address");
        require(amount > 0, "Amount must be > 0");
        require(totalSupply() + amount <= MAX_SUPPLY, "Exceeds max supply");
        
        _mint(to, amount);
        emit TokensMinted(to, amount);
    }
    
    /// @notice Burn tokens
    /// @param amount Amount of tokens to burn
    function burn(uint256 amount) 
        external 
        nonReentrant // ✅ Reentrancy protection
        whenNotPaused 
    {
        require(amount > 0, "Amount must be > 0");
        require(balanceOf(msg.sender) >= amount, "Insufficient balance");
        
        _burn(msg.sender, amount);
        emit TokensBurned(msg.sender, amount);
    }
    
    /// @notice Pause contract
    /// @dev Only owner can pause
    function pause() external onlyOwner {
        _pause();
    }
    
    /// @notice Unpause contract
    /// @dev Only owner can unpause
    function unpause() external onlyOwner {
        _unpause();
    }
    
    // ✅ Override transfer to add pause functionality
    function _update(address from, address to, uint256 amount)
        internal
        override
        whenNotPaused
    {
        super._update(from, to, amount);
    }
}
```

### Testing Best Practices

```javascript
const { expect } = require("chai");
const { ethers } = require("hardhat");
const { loadFixture } = require("@nomicfoundation/hardhat-network-helpers");

describe("SecureToken", function () {
    // ✅ Use fixtures for clean test state
    async function deployTokenFixture() {
        const [owner, user1, user2] = await ethers.getSigners();
        const maxSupply = ethers.parseEther("1000000");
        
        const Token = await ethers.getContractFactory("SecureToken");
        const token = await Token.deploy(maxSupply);
        
        return { token, owner, user1, user2, maxSupply };
    }

    describe("Deployment", function () {
        it("Should set the correct max supply", async function () {
            const { token, maxSupply } = await loadFixture(deployTokenFixture);
            expect(await token.MAX_SUPPLY()).to.equal(maxSupply);
        });

        it("Should set the correct owner", async function () {
            const { token, owner } = await loadFixture(deployTokenFixture);
            expect(await token.owner()).to.equal(owner.address);
        });
    });

    describe("Minting", function () {
        it("Should mint tokens", async function () {
            const { token, user1 } = await loadFixture(deployTokenFixture);
            const amount = ethers.parseEther("100");
            
            await token.mint(user1.address, amount);
            expect(await token.balanceOf(user1.address)).to.equal(amount);
        });

        it("Should emit TokensMinted event", async function () {
            const { token, user1 } = await loadFixture(deployTokenFixture);
            const amount = ethers.parseEther("100");
            
            await expect(token.mint(user1.address, amount))
                .to.emit(token, "TokensMinted")
                .withArgs(user1.address, amount);
        });

        it("Should reject minting over max supply", async function () {
            const { token, user1, maxSupply } = await loadFixture(deployTokenFixture);
            
            await expect(token.mint(user1.address, maxSupply + 1n))
                .to.be.revertedWith("Exceeds max supply");
        });

        it("Should reject minting from non-owner", async function () {
            const { token, user1 } = await loadFixture(deployTokenFixture);
            const amount = ethers.parseEther("100");
            
            await expect(token.connect(user1).mint(user1.address, amount))
                .to.be.revertedWithCustomError(token, "OwnableUnauthorizedAccount");
        });

        it("Should reject minting when paused", async function () {
            const { token, user1 } = await loadFixture(deployTokenFixture);
            const amount = ethers.parseEther("100");
            
            await token.pause();
            await expect(token.mint(user1.address, amount))
                .to.be.revertedWithCustomError(token, "EnforcedPause");
        });
    });

    // ✅ Test edge cases
    describe("Edge Cases", function () {
        it("Should handle zero address validation", async function () {
            const { token } = await loadFixture(deployTokenFixture);
            const amount = ethers.parseEther("100");
            
            await expect(token.mint(ethers.ZeroAddress, amount))
                .to.be.revertedWith("Cannot mint to zero address");
        });

        it("Should handle zero amount validation", async function () {
            const { token, user1 } = await loadFixture(deployTokenFixture);
            
            await expect(token.mint(user1.address, 0))
                .to.be.revertedWith("Amount must be > 0");
        });
    });

    // ✅ Test gas usage
    describe("Gas Usage", function () {
        it("Should track gas for minting", async function () {
            const { token, user1 } = await loadFixture(deployTokenFixture);
            const amount = ethers.parseEther("100");
            
            const tx = await token.mint(user1.address, amount);
            const receipt = await tx.wait();
            console.log("Gas used for mint:", receipt.gasUsed.toString());
        });
    });
});
```

---

## Summary

### Key Security Principles

1. **Defense in Depth**: Multiple security layers
2. **Checks-Effects-Interactions**: Prevent reentrancy
3. **Fail Securely**: Safe defaults, explicit permissions
4. **Least Privilege**: Minimal access rights
5. **Simplicity**: Reduce attack surface

### Essential Tools

- **Slither**: Fast static analysis
- **Mythril**: Symbolic execution
- **Echidna**: Fuzzing and property testing
- **Manticore**: Deep symbolic execution
- **Certora**: Formal verification

### Audit Workflow

```
1. Automated scanning (Slither, Mythril)
2. Manual code review
3. Property testing (Echidna)
4. Unit/integration testing
5. External audit (for mainnet)
6. Bug bounty program
7. Continuous monitoring
```

---

*Security is an ongoing process. Stay updated with latest vulnerabilities and best practices.*
