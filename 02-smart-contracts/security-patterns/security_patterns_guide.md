# Smart Contract Security Patterns

> Write secure, auditable smart contracts

## Learning Objectives

- Understand common vulnerabilities
- Master security patterns and guards
- Learn safe external interactions
- Implement access control properly
- Write audit-ready code

---

## 1. Common Vulnerabilities

### Vulnerability Overview

```
┌─────────────────────────────────────────────────────────────────┐
│              SMART CONTRACT VULNERABILITIES                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  HIGH SEVERITY                                                   │
│  ─────────────                                                   │
│  • Reentrancy           - Recursive calls drain funds            │
│  • Access Control       - Unauthorized function access           │
│  • Oracle Manipulation  - Price feed attacks                     │
│  • Flash Loan Attacks   - Instant arbitrage exploits             │
│                                                                  │
│  MEDIUM SEVERITY                                                 │
│  ───────────────                                                 │
│  • Integer Overflow     - (Fixed in Solidity 0.8+)               │
│  • Front-running        - Transaction ordering exploits          │
│  • Denial of Service    - Blocking contract functionality        │
│  • Signature Replay     - Reusing valid signatures               │
│                                                                  │
│  LOW SEVERITY                                                    │
│  ────────────                                                    │
│  • Gas Griefing         - Causing excess gas consumption         │
│  • Timestamp Dependence - Miner-manipulable timestamps           │
│  • Floating Pragma      - Inconsistent compiler versions         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Reentrancy Protection

### The Reentrancy Attack

```
┌─────────────────────────────────────────────────────────────────┐
│              REENTRANCY ATTACK                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  VULNERABLE CODE:                                                │
│                                                                  │
│  function withdraw(uint256 amount) external {                    │
│      require(balances[msg.sender] >= amount);                    │
│      (bool success,) = msg.sender.call{value: amount}("");  ①   │
│      require(success);                                           │
│      balances[msg.sender] -= amount;  // ← Updated AFTER call ② │
│  }                                                               │
│                                                                  │
│  ATTACK FLOW:                                                    │
│                                                                  │
│  ┌─────────────┐         ┌──────────────┐                       │
│  │  Attacker   │         │   Victim     │                       │
│  │  Contract   │         │   Contract   │                       │
│  └──────┬──────┘         └──────┬───────┘                       │
│         │                       │                                │
│         │───withdraw(1 ETH)────▶│                                │
│         │                       │                                │
│         │◀──call{1 ETH}────────│ ① Send ETH                     │
│         │                       │                                │
│         │───withdraw(1 ETH)────▶│ ← Reenter before ②            │
│         │                       │                                │
│         │◀──call{1 ETH}────────│                                │
│         │                       │                                │
│         │   ... repeat ...      │   Balance never decremented!   │
│         │                       │                                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Protection Patterns

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract SecureVault is ReentrancyGuard {
    mapping(address => uint256) public balances;
    
    // ═══════════════════════════════════════════════════════════════
    // PATTERN 1: Checks-Effects-Interactions (CEI)
    // ═══════════════════════════════════════════════════════════════
    
    function withdrawCEI(uint256 amount) external {
        // CHECKS
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        // EFFECTS (update state BEFORE external call)
        balances[msg.sender] -= amount;
        
        // INTERACTIONS (external call LAST)
        (bool success,) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
    
    // ═══════════════════════════════════════════════════════════════
    // PATTERN 2: Reentrancy Guard (Mutex)
    // ═══════════════════════════════════════════════════════════════
    
    function withdrawWithGuard(uint256 amount) external nonReentrant {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        
        balances[msg.sender] -= amount;
        
        (bool success,) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
    
    // ═══════════════════════════════════════════════════════════════
    // PATTERN 3: Pull Payment (Safest)
    // ═══════════════════════════════════════════════════════════════
    
    mapping(address => uint256) public pendingWithdrawals;
    
    function requestWithdrawal(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        balances[msg.sender] -= amount;
        pendingWithdrawals[msg.sender] += amount;
    }
    
    function claimWithdrawal() external {
        uint256 amount = pendingWithdrawals[msg.sender];
        require(amount > 0, "Nothing to claim");
        
        pendingWithdrawals[msg.sender] = 0;
        
        (bool success,) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
    }
    
    // ═══════════════════════════════════════════════════════════════
    // CROSS-FUNCTION REENTRANCY (More subtle!)
    // ═══════════════════════════════════════════════════════════════
    
    // This is STILL vulnerable to cross-function reentrancy:
    // Attacker calls withdraw() which calls transfer()
    
    function transfer(address to, uint256 amount) public {
        require(balances[msg.sender] >= amount);
        balances[msg.sender] -= amount;
        balances[to] += amount;
    }
    
    // During withdraw callback, attacker calls transfer()
    // before balances[attacker] is decremented
    
    receive() external payable {
        balances[msg.sender] += msg.value;
    }
}
```

---

## 3. Access Control

### Role-Based Access Control

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/AccessControl.sol";

contract SecureToken is AccessControl {
    bytes32 public constant MINTER_ROLE = keccak256("MINTER_ROLE");
    bytes32 public constant PAUSER_ROLE = keccak256("PAUSER_ROLE");
    bytes32 public constant ADMIN_ROLE = keccak256("ADMIN_ROLE");
    
    mapping(address => uint256) public balances;
    uint256 public totalSupply;
    bool public paused;
    
    constructor() {
        // Grant deployer all roles
        _grantRole(DEFAULT_ADMIN_ROLE, msg.sender);
        _grantRole(MINTER_ROLE, msg.sender);
        _grantRole(PAUSER_ROLE, msg.sender);
        _grantRole(ADMIN_ROLE, msg.sender);
    }
    
    function mint(address to, uint256 amount) external onlyRole(MINTER_ROLE) {
        require(!paused, "Contract paused");
        totalSupply += amount;
        balances[to] += amount;
    }
    
    function pause() external onlyRole(PAUSER_ROLE) {
        paused = true;
    }
    
    function unpause() external onlyRole(PAUSER_ROLE) {
        paused = false;
    }
}
```

### Two-Step Ownership Transfer

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable2Step.sol";

contract SecureOwnable is Ownable2Step {
    // Ownable2Step requires new owner to accept ownership
    // Prevents accidental transfers to wrong address
    
    constructor() Ownable(msg.sender) {}
    
    function sensitiveOperation() external onlyOwner {
        // Only owner can call
    }
    
    // Two-step process:
    // 1. owner calls transferOwnership(newOwner)
    // 2. newOwner calls acceptOwnership()
}
```

---

## 4. Safe External Calls

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract SafeExternalCalls {
    using SafeERC20 for IERC20;
    
    // ═══════════════════════════════════════════════════════════════
    // SAFE ERC20 TRANSFERS
    // ═══════════════════════════════════════════════════════════════
    
    // BAD: Some tokens don't return bool
    function unsafeTransfer(IERC20 token, address to, uint256 amount) external {
        // USDT doesn't return bool - this will revert!
        // bool success = token.transfer(to, amount);
    }
    
    // GOOD: Use SafeERC20
    function safeTransfer(IERC20 token, address to, uint256 amount) external {
        token.safeTransfer(to, amount);  // Handles non-standard tokens
    }
    
    // ═══════════════════════════════════════════════════════════════
    // SAFE ETH TRANSFERS
    // ═══════════════════════════════════════════════════════════════
    
    // Method 1: call (recommended)
    function sendEthCall(address payable to, uint256 amount) external {
        (bool success,) = to.call{value: amount}("");
        require(success, "ETH transfer failed");
    }
    
    // Method 2: transfer (2300 gas, can fail with complex receivers)
    function sendEthTransfer(address payable to, uint256 amount) external {
        to.transfer(amount);  // Reverts on failure
    }
    
    // Method 3: send (2300 gas, returns bool)
    function sendEthSend(address payable to, uint256 amount) external {
        bool success = to.send(amount);
        require(success, "ETH transfer failed");
    }
    
    // ═══════════════════════════════════════════════════════════════
    // HANDLING RETURN DATA
    // ═══════════════════════════════════════════════════════════════
    
    function safeExternalCall(
        address target,
        bytes memory data
    ) external returns (bytes memory) {
        (bool success, bytes memory returnData) = target.call(data);
        
        if (!success) {
            // Bubble up revert reason
            if (returnData.length > 0) {
                assembly {
                    let returnDataSize := mload(returnData)
                    revert(add(32, returnData), returnDataSize)
                }
            } else {
                revert("External call failed");
            }
        }
        
        return returnData;
    }
}
```

---

## 5. Input Validation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract InputValidation {
    error ZeroAddress();
    error ZeroAmount();
    error InvalidArrayLength();
    error ArrayTooLong(uint256 length, uint256 max);
    error InvalidPercentage(uint256 percentage);
    error DeadlinePassed(uint256 deadline, uint256 currentTime);
    
    uint256 public constant MAX_BATCH_SIZE = 100;
    uint256 public constant MAX_FEE_PERCENTAGE = 1000; // 10% in basis points
    
    // ═══════════════════════════════════════════════════════════════
    // ADDRESS VALIDATION
    // ═══════════════════════════════════════════════════════════════
    
    modifier validAddress(address addr) {
        if (addr == address(0)) revert ZeroAddress();
        _;
    }
    
    function setRecipient(address _recipient) external validAddress(_recipient) {
        // Safe to use _recipient
    }
    
    // ═══════════════════════════════════════════════════════════════
    // AMOUNT VALIDATION
    // ═══════════════════════════════════════════════════════════════
    
    modifier validAmount(uint256 amount) {
        if (amount == 0) revert ZeroAmount();
        _;
    }
    
    function deposit(uint256 amount) external validAmount(amount) {
        // Safe to use amount
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ARRAY VALIDATION
    // ═══════════════════════════════════════════════════════════════
    
    function batchTransfer(
        address[] calldata recipients,
        uint256[] calldata amounts
    ) external {
        if (recipients.length != amounts.length) revert InvalidArrayLength();
        if (recipients.length > MAX_BATCH_SIZE) {
            revert ArrayTooLong(recipients.length, MAX_BATCH_SIZE);
        }
        
        for (uint256 i = 0; i < recipients.length; i++) {
            if (recipients[i] == address(0)) revert ZeroAddress();
            if (amounts[i] == 0) revert ZeroAmount();
            // Process transfer...
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // PERCENTAGE/BASIS POINTS VALIDATION
    // ═══════════════════════════════════════════════════════════════
    
    function setFee(uint256 feeBasisPoints) external {
        if (feeBasisPoints > MAX_FEE_PERCENTAGE) {
            revert InvalidPercentage(feeBasisPoints);
        }
        // Safe to use fee
    }
    
    // ═══════════════════════════════════════════════════════════════
    // DEADLINE VALIDATION
    // ═══════════════════════════════════════════════════════════════
    
    modifier checkDeadline(uint256 deadline) {
        if (block.timestamp > deadline) {
            revert DeadlinePassed(deadline, block.timestamp);
        }
        _;
    }
    
    function executeWithDeadline(
        uint256 deadline
    ) external checkDeadline(deadline) {
        // Execute time-sensitive operation
    }
}
```

---

## 6. Signature Security

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/utils/cryptography/MessageHashUtils.sol";

contract SignatureSecurity {
    using ECDSA for bytes32;
    using MessageHashUtils for bytes32;
    
    mapping(bytes32 => bool) public usedSignatures;
    mapping(address => uint256) public nonces;
    
    error SignatureAlreadyUsed();
    error InvalidSignature();
    error SignatureExpired();
    
    // ═══════════════════════════════════════════════════════════════
    // PREVENT SIGNATURE REPLAY
    // ═══════════════════════════════════════════════════════════════
    
    // Method 1: Track used signatures
    function executeWithSignature(
        address to,
        uint256 amount,
        bytes memory signature
    ) external {
        bytes32 messageHash = keccak256(abi.encodePacked(to, amount));
        bytes32 signatureHash = keccak256(signature);
        
        if (usedSignatures[signatureHash]) revert SignatureAlreadyUsed();
        
        address signer = messageHash.toEthSignedMessageHash().recover(signature);
        if (signer != msg.sender) revert InvalidSignature();
        
        usedSignatures[signatureHash] = true;
        // Execute...
    }
    
    // Method 2: Use nonces (more gas efficient)
    function executeWithNonce(
        address to,
        uint256 amount,
        uint256 nonce,
        bytes memory signature
    ) external {
        if (nonce != nonces[msg.sender]) revert InvalidSignature();
        
        bytes32 messageHash = keccak256(abi.encodePacked(
            to, amount, nonce, address(this), block.chainid
        ));
        
        address signer = messageHash.toEthSignedMessageHash().recover(signature);
        if (signer != msg.sender) revert InvalidSignature();
        
        nonces[msg.sender]++;
        // Execute...
    }
    
    // ═══════════════════════════════════════════════════════════════
    // EIP-712 TYPED DATA (Most Secure)
    // ═══════════════════════════════════════════════════════════════
    
    bytes32 public constant DOMAIN_TYPEHASH = keccak256(
        "EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"
    );
    
    bytes32 public constant EXECUTE_TYPEHASH = keccak256(
        "Execute(address to,uint256 amount,uint256 nonce,uint256 deadline)"
    );
    
    function executeTypedData(
        address to,
        uint256 amount,
        uint256 nonce,
        uint256 deadline,
        uint8 v,
        bytes32 r,
        bytes32 s
    ) external {
        if (block.timestamp > deadline) revert SignatureExpired();
        if (nonce != nonces[msg.sender]) revert InvalidSignature();
        
        bytes32 domainSeparator = keccak256(abi.encode(
            DOMAIN_TYPEHASH,
            keccak256("MyProtocol"),
            keccak256("1"),
            block.chainid,
            address(this)
        ));
        
        bytes32 structHash = keccak256(abi.encode(
            EXECUTE_TYPEHASH,
            to,
            amount,
            nonce,
            deadline
        ));
        
        bytes32 digest = keccak256(abi.encodePacked(
            "\x19\x01",
            domainSeparator,
            structHash
        ));
        
        address signer = ecrecover(digest, v, r, s);
        if (signer != msg.sender) revert InvalidSignature();
        
        nonces[msg.sender]++;
        // Execute...
    }
}
```

---

## 7. Security Checklist

```
┌─────────────────────────────────────────────────────────────────┐
│              SECURITY AUDIT CHECKLIST                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ☐ REENTRANCY                                                    │
│    • Use CEI pattern                                             │
│    • Add nonReentrant modifier                                   │
│    • Check cross-function reentrancy                             │
│                                                                  │
│  ☐ ACCESS CONTROL                                                │
│    • All sensitive functions protected                           │
│    • Two-step ownership transfer                                 │
│    • Role-based access where needed                              │
│                                                                  │
│  ☐ INPUT VALIDATION                                              │
│    • Check zero addresses                                        │
│    • Validate array lengths                                      │
│    • Bound numeric inputs                                        │
│                                                                  │
│  ☐ EXTERNAL CALLS                                                │
│    • Use SafeERC20 for tokens                                    │
│    • Handle call failures                                        │
│    • Limit gas for untrusted calls                               │
│                                                                  │
│  ☐ ARITHMETIC                                                    │
│    • Use Solidity 0.8+ (built-in overflow)                       │
│    • Use unchecked only when safe                                │
│    • Validate division by zero                                   │
│                                                                  │
│  ☐ SIGNATURES                                                    │
│    • Prevent replay (nonce or hash tracking)                     │
│    • Include chain ID and contract address                       │
│    • Use EIP-712 for typed data                                  │
│                                                                  │
│  ☐ ORACLE/PRICE FEEDS                                            │
│    • Use TWAP or multiple sources                                │
│    • Check for stale data                                        │
│    • Implement circuit breakers                                  │
│                                                                  │
│  ☐ GAS LIMITS                                                    │
│    • Bound loop iterations                                       │
│    • Avoid unbounded arrays                                      │
│    • Consider DoS vectors                                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Self-Check Questions

1. What is the CEI pattern and why is it important?
2. How does cross-function reentrancy differ from single-function?
3. Why should you use SafeERC20?
4. How do you prevent signature replay attacks?
5. What makes EIP-712 more secure than raw signatures?

---

**Next: [Gas Optimization](../gas-optimization/gas_optimization_guide.md)**
