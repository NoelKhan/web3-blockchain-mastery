# Cryptography Fundamentals for Blockchain

> The mathematical foundation of blockchain security

## Learning Objectives

- Understand hash functions and their properties
- Master public-key cryptography
- Learn digital signatures (ECDSA, Schnorr)
- Understand Merkle trees and proofs
- Apply cryptography in blockchain context

---

## 1. Hash Functions

### What is a Hash Function?

A **cryptographic hash function** takes input of any size and produces a fixed-size output (digest) with specific properties.

```
┌─────────────────────────────────────────────────────────────────┐
│                    HASH FUNCTION                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│   INPUT (any size)              OUTPUT (fixed size)              │
│   ────────────────              ─────────────────                │
│                                                                  │
│   "Hello"          ───┐                                          │
│                       │     ┌──────────────┐                    │
│   "Hello World"   ───────▶  │  HASH(SHA256)│ ──▶ 256 bits       │
│                       │     └──────────────┘     (32 bytes)     │
│   [1 TB file]     ───┘                                          │
│                                                                  │
│                                                                  │
│   EXAMPLE:                                                       │
│   ────────                                                       │
│   Input:  "blockchain"                                           │
│   SHA256: ef7797e13d3a75526946a3bcf00daec9fc9c9c4d51ddc7cc5df888f │
│           74f09166                                               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Properties of Cryptographic Hash Functions

```
┌─────────────────────────────────────────────────────────────────┐
│              HASH FUNCTION PROPERTIES                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. DETERMINISTIC                                                │
│     Same input ALWAYS produces same output                       │
│     hash("hello") = hash("hello")  ✓                             │
│                                                                  │
│  2. PRE-IMAGE RESISTANCE (One-way)                               │
│     Given hash h, infeasible to find m where hash(m) = h         │
│     Can't reverse: hash → original message  ✗                    │
│                                                                  │
│  3. SECOND PRE-IMAGE RESISTANCE                                  │
│     Given m1, infeasible to find m2 where hash(m1) = hash(m2)    │
│     Can't find different input with same hash                    │
│                                                                  │
│  4. COLLISION RESISTANCE                                         │
│     Infeasible to find ANY two inputs with same hash             │
│     hash(m1) ≠ hash(m2) for m1 ≠ m2                              │
│                                                                  │
│  5. AVALANCHE EFFECT                                             │
│     Small input change = completely different output             │
│     "hello" → 2cf24dba...                                        │
│     "hellp" → 5891b5b5...  (totally different!)                  │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Common Hash Functions in Blockchain

| Algorithm | Output Size | Used In |
|-----------|-------------|---------|
| **SHA-256** | 256 bits | Bitcoin, most blockchains |
| **Keccak-256** | 256 bits | Ethereum (slightly different from SHA-3) |
| **RIPEMD-160** | 160 bits | Bitcoin addresses |
| **Blake2b** | Variable | Zcash, Polkadot |
| **Poseidon** | Variable | ZK circuits (SNARK-friendly) |

### Code Example: Hashing in JavaScript

```javascript
const { ethers } = require('ethers');

// Keccak-256 (Ethereum's hash function)
const message = "Hello Blockchain";
const hash = ethers.keccak256(ethers.toUtf8Bytes(message));
console.log("Keccak256:", hash);
// 0x3ea2f1d0abf3fc66cf29eebb70cbd4e7fe762ef8a09bcc06c8edf641230afec0

// Solidity packed encoding + hash (used for signatures)
const packedHash = ethers.solidityPackedKeccak256(
  ["address", "uint256"],
  ["0x1234567890123456789012345678901234567890", 100]
);
console.log("Packed hash:", packedHash);
```

### Code Example: Hashing in Solidity

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract HashingExample {
    // Keccak256 - most common in Ethereum
    function hashKeccak(string memory input) public pure returns (bytes32) {
        return keccak256(abi.encodePacked(input));
    }
    
    // SHA256 - Bitcoin compatible
    function hashSHA256(string memory input) public pure returns (bytes32) {
        return sha256(abi.encodePacked(input));
    }
    
    // RIPEMD160 - Bitcoin addresses
    function hashRIPEMD(string memory input) public pure returns (bytes20) {
        return ripemd160(abi.encodePacked(input));
    }
    
    // Commit-reveal pattern using hashing
    mapping(address => bytes32) public commitments;
    
    function commit(bytes32 hashedValue) external {
        commitments[msg.sender] = hashedValue;
    }
    
    function reveal(string memory secret, uint256 value) external view returns (bool) {
        bytes32 commitment = keccak256(abi.encodePacked(secret, value));
        return commitments[msg.sender] == commitment;
    }
}
```

---

## 2. Public-Key Cryptography

### Asymmetric Encryption

```
┌─────────────────────────────────────────────────────────────────┐
│              PUBLIC-KEY CRYPTOGRAPHY                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  KEY GENERATION:                                                 │
│  ───────────────                                                 │
│                                                                  │
│  Random Number ──▶ [Algorithm] ──▶ Private Key (secret)          │
│                         │                                        │
│                         └──────▶ Public Key (shareable)          │
│                                                                  │
│                                                                  │
│  RELATIONSHIP:                                                   │
│  ─────────────                                                   │
│                                                                  │
│  Private Key ──────[easy]──────▶ Public Key                      │
│  Public Key  ──────[hard]──────▶ Private Key  ✗                  │
│                                                                  │
│                                                                  │
│  ETHEREUM KEYS:                                                  │
│  ──────────────                                                  │
│                                                                  │
│  Private Key: 256-bit random number                              │
│  Example: 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae... │
│                                                                  │
│  Public Key: Point on secp256k1 curve (uncompressed: 64 bytes)   │
│  Example: 0x04a5b9c... (04 prefix indicates uncompressed)        │
│                                                                  │
│  Address: Last 20 bytes of keccak256(publicKey)                  │
│  Example: 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266              │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Elliptic Curve Cryptography (ECC)

```
┌─────────────────────────────────────────────────────────────────┐
│              ELLIPTIC CURVE: secp256k1                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Equation: y² = x³ + 7  (mod p)                                  │
│                                                                  │
│  Parameters:                                                     │
│  • p = 2²⁵⁶ - 2³² - 977 (prime field)                            │
│  • G = Generator point (base point)                              │
│  • n = Order of G (number of points)                             │
│                                                                  │
│                                                                  │
│       y                                                          │
│       │        ╭───╮                                             │
│       │      ╭─╯   ╰─╮                                           │
│       │     │    •G   │  ← Generator Point                       │
│       │    │          │                                          │
│  ─────┼────┼──────────┼────▶ x                                   │
│       │    │          │                                          │
│       │     │         │                                          │
│       │      ╰─╮   ╭─╯                                           │
│       │        ╰───╯                                             │
│                                                                  │
│                                                                  │
│  KEY DERIVATION:                                                 │
│  ───────────────                                                 │
│  Private Key (k) = random 256-bit integer                        │
│  Public Key (K)  = k × G  (scalar multiplication)                │
│                                                                  │
│  Security: Given K and G, finding k is computationally           │
│            infeasible (Elliptic Curve Discrete Log Problem)      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Address Derivation

```javascript
const { ethers } = require('ethers');

// Generate random wallet
const wallet = ethers.Wallet.createRandom();

console.log("Private Key:", wallet.privateKey);
// 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80

console.log("Public Key:", wallet.publicKey);
// 0x04a5b9c...

console.log("Address:", wallet.address);
// 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266

// Manual derivation
const privateKey = "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80";
const signingKey = new ethers.SigningKey(privateKey);
const publicKey = signingKey.publicKey;

// Address = last 20 bytes of keccak256(publicKey without 0x04 prefix)
const pubKeyWithoutPrefix = "0x" + publicKey.slice(4); // Remove 0x04
const addressFromPubKey = ethers.keccak256(pubKeyWithoutPrefix).slice(-40);
console.log("Derived Address:", "0x" + addressFromPubKey);
```

---

## 3. Digital Signatures

### ECDSA (Elliptic Curve Digital Signature Algorithm)

```
┌─────────────────────────────────────────────────────────────────┐
│                    ECDSA SIGNATURE                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  SIGNING PROCESS:                                                │
│  ────────────────                                                │
│                                                                  │
│  Message ──▶ Hash(message) ──▶ Sign with Private Key ──▶ (r,s,v) │
│                                                                  │
│                                                                  │
│  SIGNATURE COMPONENTS:                                           │
│  ─────────────────────                                           │
│  r: x-coordinate of random point R = k×G                         │
│  s: signature proof                                              │
│  v: recovery identifier (27 or 28, or 0/1)                       │
│                                                                  │
│                                                                  │
│  VERIFICATION:                                                   │
│  ─────────────                                                   │
│                                                                  │
│  (r, s, v) + message ──▶ Recover Public Key ──▶ Derive Address   │
│                                    │                             │
│                                    ▼                             │
│                          Compare with claimed signer             │
│                                                                  │
│                                                                  │
│  WHY IT WORKS:                                                   │
│  ──────────────                                                  │
│  • Only private key holder can produce valid (r, s)              │
│  • Anyone can verify using public key                            │
│  • Signature is bound to specific message                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Signing and Verification in Code

```javascript
const { ethers } = require('ethers');

async function signatureExample() {
    // Create wallet
    const wallet = new ethers.Wallet(
        "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
    );
    
    // Message to sign
    const message = "I authorize this transaction";
    
    // Sign message (EIP-191 personal_sign)
    const signature = await wallet.signMessage(message);
    console.log("Signature:", signature);
    // 0x... (65 bytes: r[32] + s[32] + v[1])
    
    // Recover signer address
    const recoveredAddress = ethers.verifyMessage(message, signature);
    console.log("Recovered:", recoveredAddress);
    console.log("Match:", recoveredAddress === wallet.address);
    
    // Sign typed data (EIP-712) - more secure
    const domain = {
        name: "MyDApp",
        version: "1",
        chainId: 1,
        verifyingContract: "0x1234567890123456789012345678901234567890"
    };
    
    const types = {
        Transfer: [
            { name: "to", type: "address" },
            { name: "amount", type: "uint256" }
        ]
    };
    
    const value = {
        to: "0xabcdefabcdefabcdefabcdefabcdefabcdefabcd",
        amount: ethers.parseEther("1.0")
    };
    
    const typedSignature = await wallet.signTypedData(domain, types, value);
    console.log("EIP-712 Signature:", typedSignature);
}
```

### Signature Verification in Solidity

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/utils/cryptography/MessageHashUtils.sol";

contract SignatureVerifier {
    using ECDSA for bytes32;
    using MessageHashUtils for bytes32;
    
    // Verify personal_sign signature
    function verifySignature(
        address signer,
        string memory message,
        bytes memory signature
    ) public pure returns (bool) {
        // Hash the message
        bytes32 messageHash = keccak256(abi.encodePacked(message));
        
        // Add Ethereum signed message prefix
        bytes32 ethSignedHash = messageHash.toEthSignedMessageHash();
        
        // Recover signer
        address recovered = ethSignedHash.recover(signature);
        
        return recovered == signer;
    }
    
    // Verify EIP-712 typed data signature
    bytes32 public constant TRANSFER_TYPEHASH = 
        keccak256("Transfer(address to,uint256 amount)");
    
    function verifyTransfer(
        address signer,
        address to,
        uint256 amount,
        bytes memory signature
    ) public view returns (bool) {
        bytes32 structHash = keccak256(abi.encode(
            TRANSFER_TYPEHASH,
            to,
            amount
        ));
        
        bytes32 digest = _hashTypedDataV4(structHash);
        address recovered = digest.recover(signature);
        
        return recovered == signer;
    }
    
    // Domain separator for EIP-712
    function _hashTypedDataV4(bytes32 structHash) internal view returns (bytes32) {
        bytes32 domainSeparator = keccak256(abi.encode(
            keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
            keccak256("MyDApp"),
            keccak256("1"),
            block.chainid,
            address(this)
        ));
        
        return keccak256(abi.encodePacked("\x19\x01", domainSeparator, structHash));
    }
}
```

---

## 4. Merkle Trees

### What is a Merkle Tree?

```
┌─────────────────────────────────────────────────────────────────┐
│                    MERKLE TREE                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│                        ROOT HASH                                 │
│                     ┌─────────────┐                              │
│                     │  H(H12+H34) │                              │
│                     └──────┬──────┘                              │
│                            │                                     │
│              ┌─────────────┴─────────────┐                       │
│              │                           │                       │
│        ┌─────┴─────┐               ┌─────┴─────┐                │
│        │   H12     │               │   H34     │                │
│        │ H(H1+H2)  │               │ H(H3+H4)  │                │
│        └─────┬─────┘               └─────┬─────┘                │
│              │                           │                       │
│        ┌─────┴─────┐               ┌─────┴─────┐                │
│        │           │               │           │                │
│    ┌───┴───┐   ┌───┴───┐       ┌───┴───┐   ┌───┴───┐           │
│    │  H1   │   │  H2   │       │  H3   │   │  H4   │           │
│    │H(TX1) │   │H(TX2) │       │H(TX3) │   │H(TX4) │           │
│    └───┬───┘   └───┬───┘       └───┬───┘   └───┬───┘           │
│        │           │               │           │                │
│    ┌───┴───┐   ┌───┴───┐       ┌───┴───┐   ┌───┴───┐           │
│    │ TX1   │   │ TX2   │       │ TX3   │   │ TX4   │           │
│    └───────┘   └───────┘       └───────┘   └───────┘           │
│                                                                  │
│  LEAVES: Individual data items (transactions)                    │
│  NODES:  Hash of child nodes combined                            │
│  ROOT:   Single hash representing ALL data                       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Merkle Proof

```
┌─────────────────────────────────────────────────────────────────┐
│              MERKLE PROOF (for TX2)                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  To prove TX2 is in tree, provide:                               │
│  1. TX2 (the data)                                               │
│  2. H1 (sibling)                                                 │
│  3. H34 (uncle)                                                  │
│                                                                  │
│                        ROOT                                      │
│                     ┌─────────┐                                  │
│                     │ VERIFY  │ ← Compute and compare            │
│                     └────┬────┘                                  │
│                          │                                       │
│              ┌───────────┴───────────┐                           │
│              │                       │                           │
│        ┌─────┴─────┐           ┌─────┴─────┐                    │
│        │ COMPUTE   │           │   [H34]   │ ← Provided         │
│        └─────┬─────┘           └───────────┘                    │
│              │                                                   │
│        ┌─────┴─────┐                                            │
│        │           │                                            │
│    ┌───┴───┐   ┌───┴───┐                                       │
│    │ [H1]  │   │COMPUTE │                                       │
│    └───────┘   └───┬───┘                                       │
│    Provided        │                                            │
│                ┌───┴───┐                                        │
│                │ [TX2] │ ← Data to prove                        │
│                └───────┘                                        │
│                                                                  │
│  Proof: [H1, H34] (log₂(n) elements)                             │
│  Verification: O(log n) hash computations                        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Merkle Tree Implementation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";

contract MerkleAirdrop {
    bytes32 public immutable merkleRoot;
    mapping(address => bool) public hasClaimed;
    
    constructor(bytes32 _merkleRoot) {
        merkleRoot = _merkleRoot;
    }
    
    function claim(
        uint256 amount,
        bytes32[] calldata merkleProof
    ) external {
        require(!hasClaimed[msg.sender], "Already claimed");
        
        // Create leaf from address and amount
        bytes32 leaf = keccak256(
            bytes.concat(keccak256(abi.encode(msg.sender, amount)))
        );
        
        // Verify proof
        require(
            MerkleProof.verify(merkleProof, merkleRoot, leaf),
            "Invalid proof"
        );
        
        hasClaimed[msg.sender] = true;
        
        // Transfer tokens...
    }
}
```

```javascript
// Generate Merkle tree off-chain
const { MerkleTree } = require('merkletreejs');
const { ethers } = require('ethers');

// Airdrop data
const airdropList = [
    { address: "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", amount: "1000" },
    { address: "0x70997970C51812dc3A010C7d01b50e0d17dc79C8", amount: "2000" },
    { address: "0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC", amount: "500" },
    // ... more addresses
];

// Create leaves
const leaves = airdropList.map(item => {
    return ethers.solidityPackedKeccak256(
        ["bytes32"],
        [ethers.solidityPackedKeccak256(
            ["address", "uint256"],
            [item.address, item.amount]
        )]
    );
});

// Build tree
const tree = new MerkleTree(leaves, ethers.keccak256, { sortPairs: true });
const root = tree.getHexRoot();
console.log("Merkle Root:", root);

// Generate proof for specific address
const leaf = ethers.solidityPackedKeccak256(
    ["bytes32"],
    [ethers.solidityPackedKeccak256(
        ["address", "uint256"],
        ["0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266", "1000"]
    )]
);
const proof = tree.getHexProof(leaf);
console.log("Proof:", proof);
```

---

## 5. Practice Exercises

### Exercise 1: Hash Collision Exploration

```javascript
// Try to understand hash properties
// Can you find two inputs that produce the same first 4 bytes of hash?
// (Birthday attack - much easier than full collision)

function findPartialCollision() {
    const seen = new Map();
    let attempts = 0;
    
    while (true) {
        const input = Math.random().toString();
        const hash = ethers.keccak256(ethers.toUtf8Bytes(input));
        const prefix = hash.slice(0, 10); // First 4 bytes
        
        if (seen.has(prefix)) {
            console.log(`Collision found after ${attempts} attempts!`);
            console.log(`Input 1: ${seen.get(prefix)}`);
            console.log(`Input 2: ${input}`);
            console.log(`Prefix: ${prefix}`);
            return;
        }
        
        seen.set(prefix, input);
        attempts++;
    }
}
```

### Exercise 2: Implement Simple Signature Verification

Create a contract that:
1. Stores a message
2. Allows owner to authorize addresses via signature
3. Authorized addresses can call a protected function

### Exercise 3: Build a Merkle Whitelist

Create a system that:
1. Generates Merkle tree from whitelist
2. Contract verifies membership
3. Each address can only claim once

---

## Self-Check Questions

1. Why can't you reverse a hash to get the original input?
2. What makes ECDSA signatures secure?
3. Why does Ethereum use Keccak-256 instead of SHA-256?
4. How does a Merkle proof achieve O(log n) verification?
5. What is the `v` value in an Ethereum signature?
6. Why do we use `\x19Ethereum Signed Message:\n` prefix?

---

**Next: [Consensus Mechanisms](../consensus-mechanisms/consensus_guide.md)**
