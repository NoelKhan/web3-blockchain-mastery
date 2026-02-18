# Blockchain Cryptography: Complete Guide

## Table of Contents

1. [Introduction to Cryptography](#introduction)
2. [Hash Functions](#hash-functions)
3. [Public Key Cryptography](#public-key-crypto)
4. [Digital Signatures](#digital-signatures)
5. [Merkle Trees](#merkle-trees)
6. [Elliptic Curve Cryptography](#ecc)
7. [Zero-Knowledge Proofs](#zkp)
8. [Key Derivation](#key-derivation)
9. [Practical Implementation](#implementation)
10. [Security Best Practices](#security)

---

## 1. Introduction to Cryptography {#introduction}

### Why Cryptography in Blockchain?

**Core Functions:**
- **Integrity**: Hash functions ensure data immutability
- **Authentication**: Digital signatures prove ownership
- **Privacy**: Encryption protects sensitive data
- **Consensus**: Cryptographic puzzles secure networks
- **Efficiency**: Merkle trees enable light clients

### Cryptographic Primitives

```
┌─────────────────────────────────────────────────────────┐
│         Blockchain Cryptography Stack                   │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Hash Functions (SHA-256, Keccak-256)                  │
│    • One-way: Cannot reverse                           │
│    • Collision-resistant: Unique outputs              │
│    • Use: Block IDs, Transaction IDs, Proof-of-Work   │
│                                                         │
│  Public Key Cryptography (ECDSA, EdDSA)               │
│    • Asymmetric: Public/private key pairs             │
│    • Sign with private key                            │
│    • Use: Wallet addresses, Transaction signatures    │
│                                                         │
│  Merkle Trees                                          │
│    • Binary hash tree structure                       │
│    • Efficient verification                           │
│    • Use: Transaction lists, State roots              │
│                                                         │
│  Zero-Knowledge Proofs (zk-SNARKs, zk-STARKs)         │
│    • Prove knowledge without revealing it             │
│    • Use: Privacy coins, L2 scaling                   │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 2. Hash Functions {#hash-functions}

### SHA-256 (Bitcoin)

```javascript
/*
 * SHA-256 hashing in JavaScript
 * Bitcoin uses SHA-256 for mining and block IDs
 */

const crypto = require('crypto');

function sha256(data) {
    return crypto.createHash('sha256')
        .update(data)
        .digest('hex');
}

// Example: Hash a message
const message = "Hello, Bitcoin!";
const hash = sha256(message);
console.log(`SHA-256: ${hash}`);
// Output: 8f434346648f6b96df89dda901c5176b10a6d83961dd3c1ac88b59b2dc327aa4

// Bitcoin block hash (double SHA-256)
function doubleSha256(data) {
    const hash1 = crypto.createHash('sha256').update(data).digest();
    const hash2 = crypto.createHash('sha256').update(hash1).digest('hex');
    return hash2;
}

// Block header structure
class BlockHeader {
    constructor(version, prevBlock, merkleRoot, timestamp, bits, nonce) {
        this.version = version;
        this.prevBlock = prevBlock;
        this.merkleRoot = merkleRoot;
        this.timestamp = timestamp;
        this.bits = bits;
        this.nonce = nonce;
    }
    
    serialize() {
        // Little-endian serialization
        const buffer = Buffer.alloc(80);
        buffer.writeUInt32LE(this.version, 0);
        Buffer.from(this.prevBlock, 'hex').reverse().copy(buffer, 4);
        Buffer.from(this.merkleRoot, 'hex').reverse().copy(buffer, 36);
        buffer.writeUInt32LE(this.timestamp, 68);
        buffer.writeUInt32LE(this.bits, 72);
        buffer.writeUInt32LE(this.nonce, 76);
        return buffer;
    }
    
    hash() {
        const serialized = this.serialize();
        return doubleSha256(serialized);
    }
}

// Mining example
function mineBlock(header, difficulty) {
    const target = '0'.repeat(difficulty);
    let nonce = 0;
    
    while (true) {
        header.nonce = nonce;
        const hash = header.hash();
        
        if (hash.startsWith(target)) {
            console.log(`Block mined! Nonce: ${nonce}, Hash: ${hash}`);
            return { nonce, hash };
        }
        
        nonce++;
        if (nonce % 100000 === 0) {
            console.log(`Tried ${nonce} nonces...`);
        }
    }
}
```

### Keccak-256 (Ethereum)

```javascript
/*
 * Keccak-256 hashing (Ethereum)
 * Different from SHA-3 standard!
 */

const { keccak256 } = require('ethers');

function hashEthereum(data) {
    // Ethereum uses Keccak-256, NOT SHA3-256
    return keccak256(Buffer.from(data));
}

// Example: Hash Ethereum data
const message = "Hello, Ethereum!";
const hash = hashEthereum(message);
console.log(`Keccak-256: ${hash}`);

// Contract address generation
function getContractAddress(deployerAddress, nonce) {
    const { encode } = require('@ethersproject/rlp');
    const { keccak256 } = require('ethers');
    
    // RLP encode [address, nonce]
    const rlpEncoded = encode([
        deployerAddress,
        `0x${nonce.toString(16)}`
    ]);
    
    // Hash and take last 20 bytes
    const hash = keccak256(rlpEncoded);
    const address = '0x' + hash.slice(-40);
    
    return address;
}

// CREATE2 address (deterministic)
function getCreate2Address(deployerAddress, salt, bytecodeHash) {
    const { solidityPackedKeccak256 } = require('ethers');
    
    const hash = solidityPackedKeccak256(
        ['bytes1', 'address', 'bytes32', 'bytes32'],
        ['0xff', deployerAddress, salt, bytecodeHash]
    );
    
    return '0x' + hash.slice(-40);
}
```

### Proof of Work

```javascript
/*
 * Simple Proof of Work implementation
 * Find nonce such that hash(data + nonce) starts with N zeros
 */

class ProofOfWork {
    constructor(difficulty = 4) {
        this.difficulty = difficulty;
        this.target = '0'.repeat(difficulty);
    }
    
    mine(data) {
        let nonce = 0;
        const startTime = Date.now();
        
        while (true) {
            const hash = sha256(data + nonce);
            
            if (hash.startsWith(this.target)) {
                const duration = (Date.now() - startTime) / 1000;
                const hashRate = nonce / duration;
                
                return {
                    nonce,
                    hash,
                    attempts: nonce,
                    duration,
                    hashRate: Math.round(hashRate)
                };
            }
            
            nonce++;
        }
    }
    
    verify(data, nonce, hash) {
        return sha256(data + nonce) === hash && 
               hash.startsWith(this.target);
    }
}

// Example usage
const pow = new ProofOfWork(5);
const blockData = "Block #123 | Previous: 0x00004abc... | Transactions: 42";
const result = pow.mine(blockData);

console.log(`Mined block:`);
console.log(`  Nonce: ${result.nonce}`);
console.log(`  Hash: ${result.hash}`);
console.log(`  Attempts: ${result.attempts}`);
console.log(`  Duration: ${result.duration}s`);
console.log(`  Hash rate: ${result.hashRate} H/s`);
```

---

## 3. Public Key Cryptography {#public-key-crypto}

### ECDSA (Elliptic Curve Digital Signature Algorithm)

```javascript
/*
 * ECDSA key generation and signing
 * Bitcoin and Ethereum use secp256k1 curve
 */

const { ethers } = require('ethers');

// Generate random wallet
function createWallet() {
    const wallet = ethers.Wallet.createRandom();
    
    return {
        privateKey: wallet.privateKey,
        publicKey: wallet.publicKey,
        address: wallet.address
    };
}

// Derive public key from private key
function getPublicKey(privateKey) {
    const wallet = new ethers.Wallet(privateKey);
    return wallet.publicKey;
}

// Derive Ethereum address from public key
function getEthereumAddress(publicKey) {
    // Remove '0x04' prefix (uncompressed format)
    const pubKeyBytes = publicKey.slice(4);
    
    // Keccak-256 hash of public key
    const hash = keccak256(Buffer.from(pubKeyBytes, 'hex'));
    
    // Take last 20 bytes
    return '0x' + hash.slice(-40);
}

// Example
const wallet = createWallet();
console.log('Private Key:', wallet.privateKey);
console.log('Public Key:', wallet.publicKey);
console.log('Address:', wallet.address);

// Bitcoin address (P2PKH)
const bitcoin = require('bitcoinjs-lib');

function getBitcoinAddress(privateKey) {
    const keyPair = bitcoin.ECPair.fromPrivateKey(
        Buffer.from(privateKey.slice(2), 'hex')
    );
    
    const { address } = bitcoin.payments.p2pkh({
        pubkey: keyPair.publicKey,
        network: bitcoin.networks.bitcoin
    });
    
    return address;
}
```

### Key Pair Operations

```javascript
/*
 * Complete key pair operations
 */

class KeyPair {
    constructor(privateKey) {
        if (privateKey) {
            this.wallet = new ethers.Wallet(privateKey);
        } else {
            this.wallet = ethers.Wallet.createRandom();
        }
    }
    
    get privateKey() {
        return this.wallet.privateKey;
    }
    
    get publicKey() {
        return this.wallet.publicKey;
    }
    
    get address() {
        return this.wallet.address;
    }
    
    // Sign message
    async signMessage(message) {
        return await this.wallet.signMessage(message);
    }
    
    // Sign transaction
    async signTransaction(tx) {
        return await this.wallet.signTransaction(tx);
    }
    
    // Verify signature
    static verifyMessage(message, signature) {
        const recoveredAddress = ethers.verifyMessage(message, signature);
        return recoveredAddress;
    }
    
    // Encrypt with public key (ECIES)
    encrypt(data, publicKey) {
        const eccrypto = require('eccrypto');
        const pubKeyBuffer = Buffer.from(publicKey.slice(2), 'hex');
        return eccrypto.encrypt(pubKeyBuffer, Buffer.from(data));
    }
    
    // Decrypt with private key
    async decrypt(encrypted) {
        const eccrypto = require('eccrypto');
        const privKeyBuffer = Buffer.from(this.privateKey.slice(2), 'hex');
        const decrypted = await eccrypto.decrypt(privKeyBuffer, encrypted);
        return decrypted.toString();
    }
}

// Usage
const alice = new KeyPair();
const bob = new KeyPair();

// Alice sends encrypted message to Bob
const message = "Secret: Meet at the bridge at midnight";
const encrypted = alice.encrypt(message, bob.publicKey);
const decrypted = await bob.decrypt(encrypted);
console.log('Decrypted:', decrypted);
```

---

## 4. Digital Signatures {#digital-signatures}

### ECDSA Signing

```javascript
/*
 * Digital signatures for transactions
 */

async function signTransaction(privateKey, txData) {
    const wallet = new ethers.Wallet(privateKey);
    
    const tx = {
        to: txData.to,
        value: ethers.parseEther(txData.value),
        gasLimit: 21000,
        gasPrice: ethers.parseUnits('50', 'gwei'),
        nonce: txData.nonce,
        chainId: 1  // Mainnet
    };
    
    // Sign transaction
    const signedTx = await wallet.signTransaction(tx);
    
    // Parse signed transaction
    const parsed = ethers.Transaction.from(signedTx);
    
    return {
        signedTx,
        r: parsed.signature.r,
        s: parsed.signature.s,
        v: parsed.signature.v,
        hash: parsed.hash
    };
}

// Verify signature
function verifySignature(message, signature, expectedAddress) {
    const recoveredAddress = ethers.verifyMessage(message, signature);
    return recoveredAddress.toLowerCase() === expectedAddress.toLowerCase();
}

// Example: Sign and verify
(async () => {
    const wallet = ethers.Wallet.createRandom();
    const message = "I authorize this transaction";
    
    // Sign
    const signature = await wallet.signMessage(message);
    console.log('Signature:', signature);
    
    // Verify
    const isValid = verifySignature(message, signature, wallet.address);
    console.log('Valid signature:', isValid);
    
    // Recover signer
    const signer = ethers.verifyMessage(message, signature);
    console.log('Recovered address:', signer);
    console.log('Expected address:', wallet.address);
})();
```

### EIP-712 Typed Data Signing

```javascript
/*
 * EIP-712: Typed structured data hashing and signing
 * Used by dApps for human-readable signatures
 */

async function signTypedData(privateKey, domain, types, value) {
    const wallet = new ethers.Wallet(privateKey);
    
    // Sign typed data
    const signature = await wallet.signTypedData(domain, types, value);
    
    return signature;
}

// Example: ERC20 Permit
const domain = {
    name: 'MyToken',
    version: '1',
    chainId: 1,
    verifyingContract: '0x1234567890123456789012345678901234567890'
};

const types = {
    Permit: [
        { name: 'owner', type: 'address' },
        { name: 'spender', type: 'address' },
        { name: 'value', type: 'uint256' },
        { name: 'nonce', type: 'uint256' },
        { name: 'deadline', type: 'uint256' }
    ]
};

const value = {
    owner: '0xOwnerAddress...',
    spender: '0xSpenderAddress...',
    value: ethers.parseEther('100'),
    nonce: 0,
    deadline: Math.floor(Date.now() / 1000) + 3600  // 1 hour
};

(async () => {
    const wallet = ethers.Wallet.createRandom();
    const signature = await signTypedData(
        wallet.privateKey, 
        domain, 
        types, 
        value
    );
    
    console.log('EIP-712 Signature:', signature);
    
    // Split signature
    const sig = ethers.Signature.from(signature);
    console.log('r:', sig.r);
    console.log('s:', sig.s);
    console.log('v:', sig.v);
})();
```

### Signature Verification in Solidity

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SignatureVerifier {
    // Verify message signature
    function verifyMessage(
        bytes32 messageHash,
        bytes memory signature,
        address expectedSigner
    ) public pure returns (bool) {
        bytes32 ethSignedMessageHash = getEthSignedMessageHash(messageHash);
        address recovered = recoverSigner(ethSignedMessageHash, signature);
        return recovered == expectedSigner;
    }
    
    // Add Ethereum prefix
    function getEthSignedMessageHash(bytes32 messageHash) 
        public pure returns (bytes32) 
    {
        return keccak256(abi.encodePacked(
            "\x19Ethereum Signed Message:\n32",
            messageHash
        ));
    }
    
    // Recover signer from signature
    function recoverSigner(bytes32 ethSignedMessageHash, bytes memory signature)
        public pure returns (address)
    {
        (bytes32 r, bytes32 s, uint8 v) = splitSignature(signature);
        return ecrecover(ethSignedMessageHash, v, r, s);
    }
    
    // Split signature into r, s, v
    function splitSignature(bytes memory sig)
        public pure returns (bytes32 r, bytes32 s, uint8 v)
    {
        require(sig.length == 65, "Invalid signature length");
        
        assembly {
            r := mload(add(sig, 32))
            s := mload(add(sig, 64))
            v := byte(0, mload(add(sig, 96)))
        }
    }
    
    // EIP-712 verification
    function verifyTypedData(
        address owner,
        address spender,
        uint256 value,
        uint256 nonce,
        uint256 deadline,
        bytes memory signature
    ) public view returns (bool) {
        bytes32 structHash = keccak256(abi.encode(
            keccak256("Permit(address owner,address spender,uint256 value,uint256 nonce,uint256 deadline)"),
            owner,
            spender,
            value,
            nonce,
            deadline
        ));
        
        bytes32 domainSeparator = keccak256(abi.encode(
            keccak256("EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
            keccak256(bytes("MyToken")),
            keccak256(bytes("1")),
            block.chainid,
            address(this)
        ));
        
        bytes32 digest = keccak256(abi.encodePacked(
            "\x19\x01",
            domainSeparator,
            structHash
        ));
        
        address recovered = recoverSigner(digest, signature);
        return recovered == owner;
    }
}
```

---

## 5. Merkle Trees {#merkle-trees}

### Merkle Tree Implementation

```javascript
/*
 * Merkle tree for efficient verification
 * Used in Bitcoin (transactions) and Ethereum (state)
 */

class MerkleTree {
    constructor(leaves) {
        // Hash all leaves
        this.leaves = leaves.map(leaf => sha256(leaf));
        this.tree = this.buildTree(this.leaves);
        this.root = this.tree[this.tree.length - 1][0];
    }
    
    buildTree(leaves) {
        if (leaves.length === 0) return [[]];
        
        const tree = [leaves];
        let currentLevel = leaves;
        
        while (currentLevel.length > 1) {
            const nextLevel = [];
            
            for (let i = 0; i < currentLevel.length; i += 2) {
                const left = currentLevel[i];
                const right = i + 1 < currentLevel.length 
                    ? currentLevel[i + 1] 
                    : left;  // Duplicate if odd number
                
                const parent = sha256(left + right);
                nextLevel.push(parent);
            }
            
            tree.push(nextLevel);
            currentLevel = nextLevel;
        }
        
        return tree;
    }
    
    getRoot() {
        return this.root;
    }
    
    // Generate proof for a leaf
    getProof(leafIndex) {
        const proof = [];
        let index = leafIndex;
        
        for (let level = 0; level < this.tree.length - 1; level++) {
            const currentLevel = this.tree[level];
            const isRightNode = index % 2 === 1;
            const siblingIndex = isRightNode ? index - 1 : index + 1;
            
            if (siblingIndex < currentLevel.length) {
                proof.push({
                    hash: currentLevel[siblingIndex],
                    position: isRightNode ? 'left' : 'right'
                });
            }
            
            index = Math.floor(index / 2);
        }
        
        return proof;
    }
    
    // Verify proof
    static verify(leaf, proof, root) {
        let hash = sha256(leaf);
        
        for (const node of proof) {
            if (node.position === 'left') {
                hash = sha256(node.hash + hash);
            } else {
                hash = sha256(hash + node.hash);
            }
        }
        
        return hash === root;
    }
    
    // Print tree structure
    printTree() {
        console.log('Merkle Tree:');
        for (let i = this.tree.length - 1; i >= 0; i--) {
            const level = this.tree[i];
            console.log(`Level ${this.tree.length - 1 - i}:`, 
                       level.map(h => h.slice(0, 8) + '...'));
        }
    }
}

// Example: Bitcoin block transactions
const transactions = [
    'tx1: Alice -> Bob: 1 BTC',
    'tx2: Bob -> Charlie: 0.5 BTC',
    'tx3: Charlie -> Dave: 0.25 BTC',
    'tx4: Dave -> Eve: 0.1 BTC'
];

const merkleTree = new MerkleTree(transactions);
console.log('Merkle Root:', merkleTree.getRoot());

// Prove tx2 is in the block
const proof = merkleTree.getProof(1);  // Index 1 = tx2
console.log('\nProof for tx2:', proof);

// Verify proof
const isValid = MerkleTree.verify(transactions[1], proof, merkleTree.getRoot());
console.log('Proof valid:', isValid);

merkleTree.printTree();
```

### Sparse Merkle Tree (Ethereum State)

```javascript
/*
 * Sparse Merkle Tree
 * Used in Ethereum for state storage
 */

class SparseMerkleTree {
    constructor(depth = 256) {
        this.depth = depth;
        this.nodes = new Map();
        this.root = this.emptyRoot();
    }
    
    emptyRoot() {
        // Empty nodes at each level
        let hash = sha256('0');
        for (let i = 0; i < this.depth; i++) {
            hash = sha256(hash + hash);
        }
        return hash;
    }
    
    insert(key, value) {
        const path = this.keyToBits(key);
        this.root = this.insertRecursive(this.root, path, 0, sha256(value));
    }
    
    insertRecursive(nodeHash, path, depth, valueHash) {
        if (depth === this.depth) {
            return valueHash;
        }
        
        const node = this.nodes.get(nodeHash) || { left: null, right: null };
        
        if (path[depth] === 0) {
            node.left = this.insertRecursive(
                node.left || this.emptyRoot(),
                path,
                depth + 1,
                valueHash
            );
        } else {
            node.right = this.insertRecursive(
                node.right || this.emptyRoot(),
                path,
                depth + 1,
                valueHash
            );
        }
        
        const newHash = sha256((node.left || '') + (node.right || ''));
        this.nodes.set(newHash, node);
        return newHash;
    }
    
    keyToBits(key) {
        const hash = sha256(key);
        const bits = [];
        for (let i = 0; i < hash.length; i += 2) {
            const byte = parseInt(hash.substr(i, 2), 16);
            for (let j = 7; j >= 0; j--) {
                bits.push((byte >> j) & 1);
            }
        }
        return bits;
    }
    
    get(key) {
        const path = this.keyToBits(key);
        return this.getRecursive(this.root, path, 0);
    }
    
    getRecursive(nodeHash, path, depth) {
        if (depth === this.depth) {
            return nodeHash;
        }
        
        const node = this.nodes.get(nodeHash);
        if (!node) return null;
        
        if (path[depth] === 0) {
            return this.getRecursive(node.left, path, depth + 1);
        } else {
            return this.getRecursive(node.right, path, depth + 1);
        }
    }
}

// Example: Store account state
const smt = new SparseMerkleTree(10);  // Small depth for demo
smt.insert('account1', JSON.stringify({ balance: 100, nonce: 0 }));
smt.insert('account2', JSON.stringify({ balance: 50, nonce: 1 }));

console.log('State Root:', smt.root);
console.log('Account1:', smt.get('account1'));
```

---

## 6. Elliptic Curve Cryptography {#ecc}

### secp256k1 Curve (Bitcoin/Ethereum)

```javascript
/*
 * secp256k1 elliptic curve operations
 * y² = x³ + 7 (mod p)
 */

const { secp256k1 } = require('ethereum-cryptography/secp256k1');

// Curve parameters
const CURVE = {
    p: 2n ** 256n - 2n ** 32n - 977n,  // Prime field
    n: 2n ** 256n - 432420386565659656852420866394968145599n,  // Order
    G: {  // Generator point
        x: 55066263022277343669578718895168534326250603453777594175500187360389116729240n,
        y: 32670510020758816978083085130507043184471273380659243275938904335757337482424n
    }
};

// Point addition on elliptic curve
function addPoints(p1, p2) {
    // Special cases
    if (!p1) return p2;
    if (!p2) return p1;
    if (p1.x === p2.x && p1.y !== p2.y) return null;  // Point at infinity
    
    // Calculate slope
    let slope;
    if (p1.x === p2.x) {
        // Point doubling
        slope = (3n * p1.x ** 2n) * modInverse(2n * p1.y, CURVE.p) % CURVE.p;
    } else {
        // Point addition
        slope = (p2.y - p1.y) * modInverse(p2.x - p1.x, CURVE.p) % CURVE.p;
    }
    
    // Calculate new point
    const x3 = (slope ** 2n - p1.x - p2.x) % CURVE.p;
    const y3 = (slope * (p1.x - x3) - p1.y) % CURVE.p;
    
    return { x: x3, y: y3 };
}

// Scalar multiplication (k * P)
function scalarMultiply(k, point) {
    let result = null;
    let addend = point;
    
    while (k > 0n) {
        if (k & 1n) {
            result = addPoints(result, addend);
        }
        addend = addPoints(addend, addend);
        k >>= 1n;
    }
    
    return result;
}

// Modular inverse (Extended Euclidean Algorithm)
function modInverse(a, m) {
    a = ((a % m) + m) % m;
    let [old_r, r] = [a, m];
    let [old_s, s] = [1n, 0n];
    
    while (r !== 0n) {
        const quotient = old_r / r;
        [old_r, r] = [r, old_r - quotient * r];
        [old_s, s] = [s, old_s - quotient * s];
    }
    
    return ((old_s % m) + m) % m;
}

// Generate public key from private key
function getPublicKey(privateKey) {
    const privateKeyBigInt = BigInt('0x' + privateKey);
    const publicPoint = scalarMultiply(privateKeyBigInt, CURVE.G);
    
    // Compressed format: 02/03 + x-coordinate
    const prefix = publicPoint.y % 2n === 0n ? '02' : '03';
    return prefix + publicPoint.x.toString(16).padStart(64, '0');
}
```

### ECDH Key Exchange

```javascript
/*
 * Elliptic Curve Diffie-Hellman
 * Two parties derive shared secret
 */

function ecdhKeyExchange() {
    // Alice generates key pair
    const alicePrivate = ethers.Wallet.createRandom().privateKey;
    const aliceWallet = new ethers.Wallet(alicePrivate);
    const alicePublic = aliceWallet.publicKey;
    
    // Bob generates key pair
    const bobPrivate = ethers.Wallet.createRandom().privateKey;
    const bobWallet = new ethers.Wallet(bobPrivate);
    const bobPublic = bobWallet.publicKey;
    
    // Alice computes shared secret: alice_private * bob_public
    const sharedSecret1 = secp256k1.getSharedSecret(
        alicePrivate.slice(2),
        bobPublic.slice(2)
    );
    
    // Bob computes shared secret: bob_private * alice_public
    const sharedSecret2 = secp256k1.getSharedSecret(
        bobPrivate.slice(2),
        alicePublic.slice(2)
    );
    
    // Both secrets are identical!
    console.log('Alice shared secret:', Buffer.from(sharedSecret1).toString('hex'));
    console.log('Bob shared secret:', Buffer.from(sharedSecret2).toString('hex'));
    console.log('Secrets match:', 
                Buffer.from(sharedSecret1).equals(Buffer.from(sharedSecret2)));
    
    // Derive AES key from shared secret
    const aesKey = sha256(Buffer.from(sharedSecret1).toString('hex'));
    return aesKey;
}
```

---

## 7. Zero-Knowledge Proofs {#zkp}

### Simple ZK Proof (Discrete Log)

```javascript
/*
 * Zero-Knowledge Proof: Prove knowledge of x such that y = g^x
 * Without revealing x
 */

class SchnorrZKP {
    constructor(g, p, q) {
        this.g = g;  // Generator
        this.p = p;  // Prime modulus
        this.q = q;  // Prime order
    }
    
    // Prover generates commitment
    generateCommitment(secret) {
        // Random value
        const r = this.randomInRange(1n, this.q - 1n);
        
        // Commitment: t = g^r mod p
        const t = this.modPow(this.g, r, this.p);
        
        return { r, t };
    }
    
    // Verifier generates challenge
    generateChallenge() {
        return this.randomInRange(1n, this.q - 1n);
    }
    
    // Prover generates response
    generateResponse(secret, r, challenge) {
        // s = r + c*x mod q
        return (r + challenge * secret) % this.q;
    }
    
    // Verifier checks proof
    verify(publicKey, commitment, challenge, response) {
        // Check: g^s = t * y^c mod p
        const lhs = this.modPow(this.g, response, this.p);
        const rhs = (commitment * this.modPow(publicKey, challenge, this.p)) % this.p;
        
        return lhs === rhs;
    }
    
    modPow(base, exp, mod) {
        let result = 1n;
        base = base % mod;
        
        while (exp > 0n) {
            if (exp % 2n === 1n) {
                result = (result * base) % mod;
            }
            exp = exp / 2n;
            base = (base * base) % mod;
        }
        
        return result;
    }
    
    randomInRange(min, max) {
        const range = max - min;
        const bytes = Math.ceil(range.toString(2).length / 8);
        let random;
        
        do {
            random = BigInt('0x' + crypto.randomBytes(bytes).toString('hex'));
        } while (random >= range);
        
        return min + random;
    }
}

// Example usage
const p = 23n;  // Prime (small for demo)
const q = 11n;  // Prime order
const g = 2n;   // Generator

const zkp = new SchnorrZKP(g, p, q);

// Prover has secret x
const secret = 7n;
const publicKey = zkp.modPow(g, secret, p);  // y = g^x
console.log('Public key:', publicKey);

// Interactive proof
const { r, t } = zkp.generateCommitment(secret);
console.log('1. Commitment:', t);

const challenge = zkp.generateChallenge();
console.log('2. Challenge:', challenge);

const response = zkp.generateResponse(secret, r, challenge);
console.log('3. Response:', response);

const isValid = zkp.verify(publicKey, t, challenge, response);
console.log('4. Proof valid:', isValid);
```

### zk-SNARK Concepts

```javascript
/*
 * zk-SNARK (Zero-Knowledge Succinct Non-Interactive Argument of Knowledge)
 * Used in Zcash, Tornado Cash, zkSync
 */

// Conceptual example using snarkjs
const snarkjs = require('snarkjs');
const fs = require('fs');

async function generateZKProof() {
    // Circuit: Prove you know x such that x^2 = y
    // Without revealing x
    
    // 1. Setup (done once per circuit)
    // Creates proving key and verification key
    // In production, use trusted setup ceremony
    
    // 2. Generate witness
    const input = {
        x: 3,      // Secret input
        y: 9       // Public output
    };
    
    // 3. Generate proof
    const { proof, publicSignals } = await snarkjs.groth16.fullProve(
        input,
        'circuit.wasm',
        'circuit_final.zkey'
    );
    
    console.log('Proof:', proof);
    console.log('Public signals:', publicSignals);
    
    // 4. Verify proof
    const vKey = JSON.parse(fs.readFileSync('verification_key.json'));
    const verified = await snarkjs.groth16.verify(vKey, publicSignals, proof);
    
    console.log('Proof verified:', verified);
    
    return { proof, publicSignals };
}

// Solidity verifier (auto-generated)
/*
contract Verifier {
    function verifyProof(
        uint[2] memory a,
        uint[2][2] memory b,
        uint[2] memory c,
        uint[1] memory input
    ) public view returns (bool) {
        // Verify zk-SNARK proof
        // This proves prover knows x such that x^2 = input[0]
    }
}
*/
```

---

## 8. Key Derivation {#key-derivation}

### HD Wallets (BIP32/BIP44)

```javascript
/*
 * Hierarchical Deterministic Wallets
 * Generate infinite addresses from single seed
 */

const { HDNodeWallet } = require('ethers');
const bip39 = require('bip39');

// Generate mnemonic (12 or 24 words)
function generateMnemonic() {
    return bip39.generateMnemonic();  // 12 words
    // Or: bip39.generateMnemonic(256)  // 24 words
}

// Create HD wallet from mnemonic
function createHDWallet(mnemonic) {
    // BIP44 path: m/44'/60'/0'/0/x
    // 44' = BIP44
    // 60' = Ethereum
    // 0'  = Account 0
    // 0   = External chain
    // x   = Address index
    
    const path = "m/44'/60'/0'/0";
    const hdNode = HDNodeWallet.fromPhrase(mnemonic, null, path);
    
    return hdNode;
}

// Derive child addresses
function deriveAddresses(hdNode, count) {
    const addresses = [];
    
    for (let i = 0; i < count; i++) {
        const child = hdNode.deriveChild(i);
        addresses.push({
            index: i,
            address: child.address,
            privateKey: child.privateKey,
            path: `m/44'/60'/0'/0/${i}`
        });
    }
    
    return addresses;
}

// Example usage
const mnemonic = generateMnemonic();
console.log('Mnemonic:', mnemonic);
console.log('⚠️  NEVER share your mnemonic!\n');

const hdWallet = createHDWallet(mnemonic);
const addresses = deriveAddresses(hdWallet, 5);

addresses.forEach(addr => {
    console.log(`Address ${addr.index}:`);
    console.log(`  Path: ${addr.path}`);
    console.log(`  Address: ${addr.address}`);
    console.log(`  Private Key: ${addr.privateKey.slice(0, 10)}...`);
});

// Multi-coin support
function deriveMultiCoin(mnemonic) {
    const coins = {
        ethereum: "m/44'/60'/0'/0/0",
        bitcoin: "m/44'/0'/0'/0/0",
        polygon: "m/44'/60'/0'/0/0",  // Same as ETH
        bsc: "m/44'/60'/0'/0/0"       // Same as ETH
    };
    
    const wallets = {};
    
    for (const [coin, path] of Object.entries(coins)) {
        const hdNode = HDNodeWallet.fromPhrase(mnemonic, null, path);
        wallets[coin] = {
            address: hdNode.address,
            privateKey: hdNode.privateKey
        };
    }
    
    return wallets;
}
```

---

## 9. Practical Implementation {#implementation}

### Complete Wallet Implementation

```javascript
/*
 * Complete cryptocurrency wallet
 */

class CryptoWallet {
    constructor(mnemonic) {
        if (mnemonic) {
            this.mnemonic = mnemonic;
        } else {
            this.mnemonic = bip39.generateMnemonic(256);  // 24 words
        }
        
        this.hdNode = HDNodeWallet.fromPhrase(this.mnemonic);
        this.accounts = [];
        this.currentAccountIndex = 0;
    }
    
    // Get mnemonic (backup)
    getMnemonic() {
        return this.mnemonic;
    }
    
    // Add account
    addAccount() {
        const index = this.accounts.length;
        const path = `m/44'/60'/0'/0/${index}`;
        const account = this.hdNode.derivePath(path);
        
        this.accounts.push({
            index,
            address: account.address,
            privateKey: account.privateKey,
            path,
            balance: 0n
        });
        
        return account.address;
    }
    
    // Get account
    getAccount(index) {
        if (index >= this.accounts.length) {
            throw new Error('Account not found');
        }
        return this.accounts[index];
    }
    
    // Sign transaction
    async signTransaction(accountIndex, tx) {
        const account = this.getAccount(accountIndex);
        const wallet = new ethers.Wallet(account.privateKey);
        return await wallet.signTransaction(tx);
    }
    
    // Sign message
    async signMessage(accountIndex, message) {
        const account = this.getAccount(accountIndex);
        const wallet = new ethers.Wallet(account.privateKey);
        return await wallet.signMessage(message);
    }
    
    // Export account
    exportAccount(accountIndex, password) {
        const account = this.getAccount(accountIndex);
        const wallet = new ethers.Wallet(account.privateKey);
        return wallet.encrypt(password);
    }
    
    // Import account from keystore
    static async importFromKeystore(json, password) {
        const wallet = await ethers.Wallet.fromEncryptedJson(json, password);
        return new CryptoWallet(wallet.mnemonic.phrase);
    }
}

// Usage
const wallet = new CryptoWallet();
console.log('🔐 Wallet created!');
console.log('Mnemonic (SAVE THIS SECURELY):');
console.log(wallet.getMnemonic());

// Create accounts
const addr1 = wallet.addAccount();
const addr2 = wallet.addAccount();

console.log('\nAccount 0:', addr1);
console.log('Account 1:', addr2);

// Sign message
(async () => {
    const message = "I own this address";
    const signature = await wallet.signMessage(0, message);
    console.log('\nSignature:', signature);
    
    // Verify
    const recovered = ethers.verifyMessage(message, signature);
    console.log('Verified:', recovered === addr1);
})();
```

---

## 10. Security Best Practices {#security}

### Key Security

```javascript
/*
 * Security best practices
 */

// ✅ GOOD: Generate secure random keys
function generateSecureKey() {
    return ethers.Wallet.createRandom().privateKey;
}

// ❌ BAD: Weak randomness
function insecureKey() {
    return Math.random().toString();  // NEVER DO THIS!
}

// ✅ GOOD: Store encrypted
async function storeKeySecurely(privateKey, password) {
    const wallet = new ethers.Wallet(privateKey);
    const encrypted = await wallet.encrypt(password);
    // Store encrypted JSON in secure storage
    return encrypted;
}

// ✅ GOOD: Use hardware wallet for large amounts
const { LedgerSigner } = require('@ethersproject/hardware-wallets');

async function useHardwareWallet() {
    const signer = new LedgerSigner(provider, "m/44'/60'/0'/0/0");
    const address = await signer.getAddress();
    console.log('Ledger address:', address);
}

// ✅ GOOD: Multi-signature for critical operations
// Require N of M signatures to execute transaction
```

### Common Pitfalls

```javascript
// ❌ NEVER hardcode private keys
const PRIVATE_KEY = "0x1234...";  // NEVER!

// ✅ Use environment variables
require('dotenv').config();
const PRIVATE_KEY = process.env.PRIVATE_KEY;

// ❌ NEVER log private keys
console.log('Key:', privateKey);  // NEVER!

// ❌ NEVER commit keys to Git
// Add to .gitignore:
// .env
// *.pem
// keystore/

// ✅ Use key management services
const { KMS } = require('@aws-sdk/client-kms');
const kms = new KMS({ region: 'us-east-1' });

// ✅ Implement key rotation
function rotateKeys() {
    // Generate new key
    // Transfer assets
    // Deprecate old key
}
```

---

## Conclusion

Blockchain cryptography fundamentals:

- **Hash Functions**: SHA-256 (Bitcoin), Keccak-256 (Ethereum)
- **Public Key Crypto**: ECDSA on secp256k1 curve
- **Digital Signatures**: Prove ownership without revealing private key
- **Merkle Trees**: Efficient verification of large datasets
- **Zero-Knowledge Proofs**: Prove statements without revealing data

**Key Takeaways:**
- Never implement your own crypto
- Use established libraries (ethers.js, bitcoin-js)
- Secure key storage is critical
- Understand cryptographic assumptions

**Resources:**
- **Ethers.js**: https://docs.ethers.org/
- **BIP Standards**: https://github.com/bitcoin/bips
- **Mastering Bitcoin**: https://github.com/bitcoinbook/bitcoinbook
- **Ethereum Yellow Paper**: https://ethereum.github.io/yellowpaper/

Build secure decentralized applications! 🔒⛓️
