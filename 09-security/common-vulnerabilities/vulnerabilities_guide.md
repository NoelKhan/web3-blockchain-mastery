# Common Smart Contract Vulnerabilities

> Learn to identify and prevent security flaws

## Learning Objectives

- Recognize common vulnerability patterns
- Understand attack vectors
- Learn mitigation strategies
- Practice with real examples

---

## 1. Reentrancy

### Classic Reentrancy

```solidity
// VULNERABLE CONTRACT
contract VulnerableBank {
    mapping(address => uint256) public balances;
    
    function deposit() external payable {
        balances[msg.sender] += msg.value;
    }
    
    function withdraw() external {
        uint256 balance = balances[msg.sender];
        require(balance > 0, "No balance");
        
        // VULNERABLE: External call before state update
        (bool success,) = msg.sender.call{value: balance}("");
        require(success, "Transfer failed");
        
        balances[msg.sender] = 0; // Too late!
    }
}

// ATTACKER CONTRACT
contract Attacker {
    VulnerableBank public bank;
    
    constructor(address _bank) {
        bank = VulnerableBank(_bank);
    }
    
    function attack() external payable {
        bank.deposit{value: msg.value}();
        bank.withdraw();
    }
    
    receive() external payable {
        if (address(bank).balance >= 1 ether) {
            bank.withdraw(); // Reenter!
        }
    }
}
```

### Prevention

```solidity
// SECURE CONTRACT
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract SecureBank is ReentrancyGuard {
    mapping(address => uint256) public balances;
    
    function withdraw() external nonReentrant {
        uint256 balance = balances[msg.sender];
        require(balance > 0, "No balance");
        
        // Update state BEFORE external call (CEI pattern)
        balances[msg.sender] = 0;
        
        (bool success,) = msg.sender.call{value: balance}("");
        require(success, "Transfer failed");
    }
}
```

---

## 2. Access Control Issues

### Missing Access Control

```solidity
// VULNERABLE
contract VulnerableToken {
    mapping(address => uint256) public balances;
    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
    
    // VULNERABLE: Anyone can call!
    function mint(address to, uint256 amount) external {
        balances[to] += amount;
    }
    
    // VULNERABLE: No access control
    function setOwner(address newOwner) external {
        owner = newOwner;
    }
}
```

### Proper Access Control

```solidity
// SECURE
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/access/AccessControl.sol";

contract SecureToken is AccessControl {
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    
    mapping(address => uint256) public balances;
    
    constructor() {
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(MINTER_ROLE, msg.sender);
    }
    
    function mint(address to, uint256 amount) external onlyRole(MINTER_ROLE) {
        balances[to] += amount;
    }
}
```

---

## 3. Integer Overflow/Underflow

### Pre-Solidity 0.8

```solidity
// VULNERABLE (Solidity < 0.8)
contract VulnerableCounter {
    uint8 public count = 255;
    
    function increment() external {
        count += 1; // Wraps to 0!
    }
    
    function decrement() external {
        count -= 1; // At 0, becomes 255!
    }
}
```

### Safe Math (Pre-0.8)

```solidity
// SECURE (Solidity < 0.8)
import "@openzeppelin/contracts/utils/math/SafeMath.sol";

contract SafeCounter {
    using SafeMath for uint256;
    
    uint256 public count;
    
    function increment() external {
        count = count.add(1); // Reverts on overflow
    }
}
```

### Solidity 0.8+ (Built-in checks)

```solidity
// Solidity 0.8+ has built-in overflow checks
contract ModernCounter {
    uint256 public count;
    
    function increment() external {
        count += 1; // Reverts on overflow automatically
    }
    
    // Use unchecked only when you're certain it's safe
    function unsafeIncrement() external {
        unchecked {
            count += 1; // No overflow check (gas savings)
        }
    }
}
```

---

## 4. Front-Running

### Vulnerable to Front-Running

```solidity
// VULNERABLE
contract VulnerableAuction {
    address public highestBidder;
    uint256 public highestBid;
    
    // Anyone can see pending bids in mempool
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

### Commit-Reveal Pattern

```solidity
// SECURE: Commit-Reveal
contract SecureAuction {
    struct Bid {
        bytes32 blindedBid;
        uint256 deposit;
    }
    
    mapping(address => Bid[]) public bids;
    uint256 public biddingEnd;
    uint256 public revealEnd;
    
    // Phase 1: Commit (hidden bid)
    function bid(bytes32 blindedBid) external payable {
        require(block.timestamp < biddingEnd, "Bidding ended");
        
        bids[msg.sender].push(Bid({
            blindedBid: blindedBid,
            deposit: msg.value
        }));
    }
    
    // Phase 2: Reveal
    function reveal(uint256[] calldata values, bytes32[] calldata secrets) external {
        require(block.timestamp >= biddingEnd, "Still bidding");
        require(block.timestamp < revealEnd, "Reveal ended");
        
        Bid[] storage userBids = bids[msg.sender];
        require(values.length == userBids.length, "Length mismatch");
        
        for (uint256 i = 0; i < values.length; i++) {
            Bid storage bidToCheck = userBids[i];
            
            bytes32 expectedHash = keccak256(abi.encodePacked(
                values[i],
                secrets[i]
            ));
            
            if (bidToCheck.blindedBid == expectedHash) {
                // Valid reveal - process bid
            }
        }
    }
}
```

---

## 5. Oracle Manipulation

### Vulnerable Oracle Usage

```solidity
// VULNERABLE: Single source, spot price
contract VulnerableLending {
    IUniswapV2Pair public pair;
    
    function getPrice() public view returns (uint256) {
        (uint112 reserve0, uint112 reserve1,) = pair.getReserves();
        // Easily manipulated with flash loans!
        return uint256(reserve1) * 1e18 / uint256(reserve0);
    }
    
    function liquidate(address user) external {
        uint256 price = getPrice(); // Manipulated!
        // ... liquidation logic
    }
}
```

### Secure Oracle Usage

```solidity
// SECURE: Use Chainlink or TWAP
import "@chainlink/contracts/src/v0.8/interfaces/AggregatorV3Interface.sol";

contract SecureLending {
    AggregatorV3Interface public priceFeed;
    uint256 public constant PRICE_STALENESS = 1 hours;
    
    constructor(address _priceFeed) {
        priceFeed = AggregatorV3Interface(_priceFeed);
    }
    
    function getPrice() public view returns (uint256) {
        (
            uint80 roundId,
            int256 price,
            uint256 startedAt,
            uint256 updatedAt,
            uint80 answeredInRound
        ) = priceFeed.latestRoundData();
        
        // Validate oracle data
        require(price > 0, "Invalid price");
        require(updatedAt > block.timestamp - PRICE_STALENESS, "Stale price");
        require(answeredInRound >= roundId, "Stale round");
        
        return uint256(price);
    }
}
```

---

## 6. Signature Replay

### Vulnerable Signature Handling

```solidity
// VULNERABLE
contract VulnerablePermit {
    mapping(address => uint256) public balances;
    
    function transferWithSig(
        address from,
        address to,
        uint256 amount,
        bytes memory signature
    ) external {
        bytes32 hash = keccak256(abi.encodePacked(from, to, amount));
        address signer = recoverSigner(hash, signature);
        require(signer == from, "Invalid signature");
        
        // Signature can be replayed!
        balances[from] -= amount;
        balances[to] += amount;
    }
}
```

### Secure Signature Handling

```solidity
// SECURE
contract SecurePermit {
    mapping(address => uint256) public nonces;
    
    bytes32 public DOMAIN_SEPARATOR;
    bytes32 public constant PERMIT_TYPEHASH = keccak256(
        "Permit(address from,address to,uint256 amount,uint256 nonce,uint256 deadline)"
    );
    
    constructor() {
        DOMAIN_SEPARATOR = keccak256(abi.encode(
            keccak256("EIP712Domain(string name,uint256 chainId,address verifyingContract)"),
            keccak256("SecurePermit"),
            block.chainid,
            address(this)
        ));
    }
    
    function transferWithSig(
        address from,
        address to,
        uint256 amount,
        uint256 deadline,
        uint8 v,
        bytes32 r,
        bytes32 s
    ) external {
        require(block.timestamp <= deadline, "Expired");
        
        bytes32 structHash = keccak256(abi.encode(
            PERMIT_TYPEHASH,
            from,
            to,
            amount,
            nonces[from]++,  // Increment nonce
            deadline
        ));
        
        bytes32 digest = keccak256(abi.encodePacked(
            "\x19\x01",
            DOMAIN_SEPARATOR,
            structHash
        ));
        
        address signer = ecrecover(digest, v, r, s);
        require(signer == from, "Invalid signature");
        
        // Transfer...
    }
}
```

---

## 7. Denial of Service

### DoS with Revert

```solidity
// VULNERABLE
contract VulnerableRefund {
    address[] public users;
    mapping(address => uint256) public balances;
    
    function refundAll() external {
        for (uint256 i = 0; i < users.length; i++) {
            // If one transfer fails, all fail!
            payable(users[i]).transfer(balances[users[i]]);
            balances[users[i]] = 0;
        }
    }
}
```

### Pull Payment Pattern

```solidity
// SECURE: Pull payments
contract SecureRefund {
    mapping(address => uint256) public pendingWithdrawals;
    
    function withdraw() external {
        uint256 amount = pendingWithdrawals[msg.sender];
        require(amount > 0, "Nothing to withdraw");
        
        pendingWithdrawals[msg.sender] = 0;
        
        (bool success,) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
}
```

### DoS with Gas Limit

```solidity
// VULNERABLE: Unbounded loop
contract VulnerableAirdrop {
    function airdrop(address[] calldata recipients, uint256 amount) external {
        // Could exceed block gas limit!
        for (uint256 i = 0; i < recipients.length; i++) {
            // transfer...
        }
    }
}

// SECURE: Batch with limits
contract SecureAirdrop {
    uint256 public constant MAX_BATCH = 100;
    
    function airdrop(address[] calldata recipients, uint256 amount) external {
        require(recipients.length <= MAX_BATCH, "Batch too large");
        
        for (uint256 i = 0; i < recipients.length; i++) {
            // transfer...
        }
    }
}
```

---

## 8. Vulnerability Checklist

```
┌─────────────────────────────────────────────────────────────────┐
│              SECURITY CHECKLIST                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ☐ REENTRANCY                                                    │
│    • CEI pattern followed                                        │
│    • ReentrancyGuard used                                        │
│    • Cross-function reentrancy checked                           │
│                                                                  │
│  ☐ ACCESS CONTROL                                                │
│    • All sensitive functions protected                           │
│    • Proper role management                                      │
│    • No unprotected initializers                                 │
│                                                                  │
│  ☐ INPUT VALIDATION                                              │
│    • Zero address checks                                         │
│    • Array bounds                                                │
│    • Overflow/underflow (unchecked blocks)                       │
│                                                                  │
│  ☐ EXTERNAL INTERACTIONS                                         │
│    • Return values checked                                       │
│    • SafeERC20 for tokens                                        │
│    • Reentrancy considerations                                   │
│                                                                  │
│  ☐ ORACLES                                                       │
│    • Multiple sources / TWAP                                     │
│    • Staleness checks                                            │
│    • Manipulation resistance                                     │
│                                                                  │
│  ☐ SIGNATURES                                                    │
│    • Replay protection (nonce/deadline)                          │
│    • Chain ID included                                           │
│    • EIP-712 for typed data                                      │
│                                                                  │
│  ☐ DOS VECTORS                                                   │
│    • Bounded loops                                               │
│    • Pull over push                                              │
│    • Gas considerations                                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Self-Check Questions

1. How does reentrancy work?
2. Why is CEI pattern important?
3. How can oracles be manipulated?
4. What is signature replay?
5. How do you prevent DoS attacks?

---

**Next: [Audit Techniques](../audit-techniques/audit_guide.md)**
