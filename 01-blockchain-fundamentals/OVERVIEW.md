# Blockchain Fundamentals - Complete Overview

**Master the foundation of all blockchain technology**

Before writing any code, you need to deeply understand how blockchains work. This module covers everything from cryptographic primitives to consensus algorithms.

---

## 🎯 Learning Objectives

By the end of this module, you'll be able to:

- ✅ Explain how Bitcoin and Ethereum work at a technical level
- ✅ Understand cryptographic hash functions and digital signatures
- ✅ Compare different consensus mechanisms (PoW, PoS, BFT)
- ✅ Read and understand blockchain explorers
- ✅ Explain gas, transactions, and the EVM
- ✅ Run your own Ethereum node

**Time required**: 60-80 hours
**Difficulty**: ⭐⭐⭐ Beginner-Intermediate

---

## 📚 Topics Covered

### 1. Cryptography (12-15 hours)

**Hash Functions**:
- SHA-256, Keccak-256 (used in Ethereum)
- Properties: Deterministic, one-way, collision-resistant
- Merkle trees for efficient verification
- Use cases: Block linking, data integrity, commitments

**Digital Signatures**:
- ECDSA (Elliptic Curve Digital Signature Algorithm)
- Public/private key pairs
- How transactions are signed and verified
- Address generation from public keys

**Key Concepts**:

```
Private Key → Public Key → Address
(secret)     (derived)    (hash of public key)
```

**Hands-on**:
- Generate Bitcoin/Ethereum addresses from scratch
- Sign and verify messages
- Build a simple Merkle tree

**Resources**: `cryptography/`

---

### 2. Consensus Mechanisms (15-20 hours)

**Proof of Work (PoW)**:
- Mining process: Finding nonce to satisfy difficulty target
- How Bitcoin's difficulty adjustment works
- Energy consumption and security trade-offs
- 51% attack scenarios

**Proof of Stake (PoS)**:
- Validators instead of miners
- Ethereum's transition: The Merge
- Slashing conditions for malicious behavior
- Advantages: Energy efficiency, economic security

**Byzantine Fault Tolerance (BFT)**:
- How nodes reach consensus with malicious actors
- PBFT (Practical Byzantine Fault Tolerance)
- Tendermint, HotStuff, and modern BFT variants
- Used in enterprise blockchains and some Layer 2s

**Comparison**:

| Mechanism | Security | Speed | Energy | Decentralization |
|-----------|----------|-------|--------|------------------|
| PoW | ⭐⭐⭐⭐⭐ | ⭐⭐ | ❌ High | ⭐⭐⭐⭐⭐ |
| PoS | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ✅ Low | ⭐⭐⭐⭐ |
| BFT | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ✅ Low | ⭐⭐⭐ |

**Resources**: `consensus-mechanisms/`

---

### 3. Blockchain Architecture (10-15 hours)

**Blocks**:
- Block header: Parent hash, timestamp, nonce, Merkle root
- Block body: List of transactions
- How blocks are chained together

**Transactions**:
- UTXO model (Bitcoin) vs Account model (Ethereum)
- Transaction structure: from, to, value, data, signature
- Transaction pool (mempool)
- Transaction finality and confirmations

**State Management**:
- How blockchain stores state (accounts, balances, contracts)
- State trie in Ethereum (Modified Merkle Patricia Trie)
- Historical state vs current state
- State bloat and solutions

**Network Propagation**:
- P2P network architecture
- Block propagation and gossip protocols
- Network partitions and forks

**Resources**: `blockchain-architecture/`

---

### 4. Bitcoin Deep Dive (12-16 hours)

**UTXO Model**:
- Unspent Transaction Outputs
- No accounts - only coins
- How wallets track UTXOs
- Privacy implications

**Script Language**:
- Stack-based, not Turing-complete
- Common script types: P2PKH, P2SH, P2WPKH
- How multisig works
- Time-locked transactions

**Lightning Network**:
- Payment channels for instant Bitcoin
- How to route payments through channels
- Trade-offs: Speed vs decentralization

**Bitcoin Node**:
- Full nodes vs SPV (Simple Payment Verification)
- How to run Bitcoin Core
- Syncing the blockchain (400+ GB)

**Resources**: `bitcoin-deep-dive/`

---

### 5. Ethereum Deep Dive (15-20 hours)

**Account Model**:
- Externally Owned Accounts (EOAs) vs Contract Accounts
- Nonce, balance, storage, code
- Simpler than UTXO but less private

**Ethereum Virtual Machine (EVM)**:
- Stack-based virtual machine
- Opcodes: ADD, MUL, SSTORE, CALL, etc.
- How smart contracts execute
- EVM as the "world computer"

**Gas System**:
- Why gas exists: Prevent infinite loops, spam
- Gas limit per block (currently 30M)
- Gas price and priority fees (EIP-1559)
- How to estimate gas for transactions

**Gas Calculation**:

```
Transaction Cost = Gas Used × Gas Price
Example: 21,000 gas × 50 gwei = 0.00105 ETH
```

**State Storage**:
- Storage trie: Persistent contract data
- Memory: Temporary during execution
- Calldata: Transaction input data
- Gas costs: Storage >> Memory >> Calldata

**Transaction Lifecycle**:

1. User signs transaction with private key
2. Broadcasts to network (RPC node or wallet)
3. Transaction enters mempool
4. Validator selects transactions (by gas price)
5. Transaction executed in EVM
6. State updated, receipt generated
7. Block propagated to network

**Ethereum Node Types**:
- **Full Node**: Validates all blocks and transactions
- **Archive Node**: Full node + keeps all historical state
- **Light Node**: Only downloads block headers

**Running a Node**:
- Execution clients: Geth, Nethermind, Besu, Erigon
- Consensus clients: Prysm, Lighthouse, Teku, Nimbus
- Hardware: 2TB SSD, 16GB RAM, good internet
- Sync time: 1-3 days for full node

**Resources**: `ethereum-deep-dive/`

---

## 🛠️ Hands-On Projects

### Project 1: Blockchain from Scratch (Python)

**Time**: 6-8 hours

Build a simple blockchain to understand core concepts:

```python
# Features to implement:
- Block class with hash, previous_hash, data
- Proof of Work (simple difficulty)
- Chain validation
- Peer-to-peer basics (optional)
```

**What you'll learn**:
- How blocks are linked
- What mining really does
- Why PoW provides security

---

### Project 2: Run an Ethereum Node

**Time**: 4-6 hours

Set up your own Ethereum node:

```bash
# Install Geth (Go Ethereum)
# Sync Sepolia testnet (faster than mainnet)
# Connect to your node with MetaMask
# Run some RPC commands
```

**What you'll learn**:
- How nodes sync the blockchain
- RPC methods (eth_getBalance, eth_sendTransaction, etc.)
- Why decentralization matters

---

### Project 3: Bitcoin Transaction Explorer

**Time**: 3-4 hours

Build a simple tool to decode Bitcoin transactions:

- Fetch raw transaction from blockchain
- Parse inputs and outputs
- Calculate fees
- Identify transaction type (P2PKH, multisig, etc.)

**What you'll learn**:
- Bitcoin transaction structure
- How fees work
- UTXO model in practice

---

### Project 4: Ethereum Transaction Analyzer

**Time**: 4-5 hours

Analyze Ethereum transactions using Etherscan API:

- Fetch transactions for an address
- Calculate total gas spent
- Identify contract interactions
- Visualize transaction flow

**What you'll learn**:
- Ethereum account model
- Gas mechanics
- How to use block explorers

---

## 📖 Study Guide

### Week 1: Cryptography & Hashing

**Day 1-2**: Hash functions
- Read about SHA-256, properties of hash functions
- Try hashing data online (sha256.com)
- Understand Merkle trees

**Day 3-4**: Digital signatures
- Learn ECDSA
- Generate Bitcoin/Ethereum addresses
- Sign and verify messages

**Day 5**: Hands-on project
- Build Merkle tree in Python
- Verify Merkle proofs

**Resources**:
- Khan Academy: Cryptography course
- 3Blue1Brown: Bitcoin explanation (YouTube)
- Andreas Antonopoulos: "Mastering Bitcoin" (Chapter 4)

---

### Week 2: Blockchain Architecture

**Day 1-2**: Blocks and chains
- Block structure
- How blocks link together
- Forks and reorganizations

**Day 3-4**: Transactions
- Bitcoin vs Ethereum transaction models
- Transaction lifecycle
- Mempool and fee markets

**Day 5**: Explorer practice
- Explore 10 transactions on Etherscan
- Identify patterns (token transfers, contract calls, etc.)
- Calculate fees and gas usage

---

### Week 3: Consensus Mechanisms

**Day 1-2**: Proof of Work
- How Bitcoin mining works
- Difficulty adjustment
- 51% attacks and security

**Day 3-4**: Proof of Stake
- Validator selection
- Slashing conditions
- Ethereum's Beacon Chain

**Day 5**: BFT variants
- PBFT algorithm
- Use in Cosmos, Hyperledger
- Comparison with PoW/PoS

---

### Week 4: Deep Dives

**Day 1-2**: Bitcoin internals
- UTXO model deep dive
- Script language
- Lightning Network basics

**Day 3-5**: Ethereum internals
- EVM architecture
- Gas system deep dive
- State management

---

## 🎯 Learning Checkpoints

After each section, test yourself:

### Cryptography Quiz

- [ ] Can you explain what a hash function does?
- [ ] How does ECDSA work for signatures?
- [ ] What is a Merkle tree and why is it useful?
- [ ] How are Ethereum addresses generated?

### Consensus Quiz

- [ ] What problem does consensus solve?
- [ ] How does Bitcoin's PoW work?
- [ ] What are the advantages of PoS over PoW?
- [ ] What is a 51% attack?

### Architecture Quiz

- [ ] What's in a block header?
- [ ] UTXO vs Account model differences?
- [ ] What is the mempool?
- [ ] How do blocks propagate?

### Ethereum Quiz

- [ ] What is gas and why does it exist?
- [ ] Difference between EOA and Contract Account?
- [ ] How does the EVM execute code?
- [ ] What's the difference between storage and memory?

**If you can answer all these, you're ready for smart contracts!** 🎉

---

## 📚 Recommended Resources

### Books

1. **"Mastering Bitcoin"** by Andreas Antonopoulos

   - Deep technical dive into Bitcoin
   - Free online: github.com/bitcoinbook/bitcoinbook

2. **"Mastering Ethereum"** by Andreas Antonopoulos & Gavin Wood

   - Comprehensive Ethereum guide
   - Free online: github.com/ethereumbook/ethereumbook

3. **"The Bitcoin Standard"** by Saifedean Ammous

   - Economic perspective
   - Why Bitcoin matters

### Online Courses

1. **Coursera: Bitcoin and Cryptocurrency Technologies (Princeton)**

   - Excellent fundamentals
   - Free to audit

2. **Ethereum.org Documentation**

   - Official and comprehensive
   - ethereum.org/learn

### YouTube Channels

1. **3Blue1Brown** - "But how does bitcoin actually work?"

   - Best visual explanation

2. **Finematics** - DeFi and protocol explanations

   - Clear animations

3. **Whiteboard Crypto** - Beginner-friendly

   - Great for visual learners

### Practice

1. **Etherscan.io** - Explore mainnet transactions
2. **Blockchain.com** - Bitcoin explorer
3. **Ethereum.org/studio** - Try Solidity in browser

---

## 🚀 Next Steps

Once you've completed this module:

1. **Test Your Knowledge**:

   - Take the quizzes in each subfolder
   - Explain concepts to someone else
   - Write a blog post about what you learned

2. **Move to Smart Contracts**:

   - You're now ready for `02-smart-contracts/`
   - Start with Solidity basics
   - Build your first contract

3. **Stay Engaged**:

   - Follow @VitalikButerin, @ethereumJoseph on Twitter
   - Join r/ethereum and r/ethdev on Reddit
   - Attend local blockchain meetups

---

## ⚡ Quick Reference

### Common Terms

- **Block Height**: Number of blocks since genesis
- **Nonce**: Number used once (in PoW and transactions)
- **Wei**: Smallest unit of Ether (1 ETH = 10^18 wei)
- **Gwei**: 1 billion wei (10^9 wei), used for gas prices
- **Finality**: Point when transaction can't be reversed
- **Fork**: Divergence in blockchain (intentional or accidental)

### Ethereum Units

```
1 Wei = 1 wei
1 Gwei = 1,000,000,000 wei (10^9)
1 Ether = 1,000,000,000 Gwei (10^18 wei)
```

### Gas Benchmarks (Approximate)

```
Simple ETH transfer: 21,000 gas
ERC20 transfer: 65,000 gas
Uniswap swap: 100,000-150,000 gas
NFT mint: 80,000-150,000 gas
Complex DeFi: 200,000-500,000+ gas
```

### RPC Methods to Know

```javascript
eth_blockNumber()           // Get latest block
eth_getBalance(address)     // Get ETH balance
eth_getTransactionReceipt() // Get TX result
eth_call()                  // Read contract (no gas)
eth_sendTransaction()       // Write to blockchain (costs gas)
```

---

*Ready to build on these foundations? Head to `02-smart-contracts/` to start coding!*
