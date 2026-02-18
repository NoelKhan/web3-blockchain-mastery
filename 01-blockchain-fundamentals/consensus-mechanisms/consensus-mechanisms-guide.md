# Consensus Mechanisms: Complete Guide

## Table of Contents

1. [Introduction to Consensus](#introduction)
2. [Proof of Work (PoW)](#pow)
3. [Proof of Stake (PoS)](#pos)
4. [Delegated Proof of Stake (DPoS)](#dpos)
5. [Practical Byzantine Fault Tolerance (PBFT)](#pbft)
6. [Proof of Authority (PoA)](#poa)
7. [Advanced Consensus Mechanisms](#advanced)
8. [Consensus Comparison](#comparison)
9. [Validator Economics](#economics)
10. [Implementation Examples](#implementation)

---

## 1. Introduction to Consensus {#introduction}

### The Byzantine Generals Problem

**Scenario:** Multiple generals must agree on attack time, but some may be traitors.

```
┌─────────────────────────────────────────────────────────┐
│         Byzantine Generals Problem                      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Challenge: Achieve consensus in distributed system    │
│  with potentially malicious actors                     │
│                                                         │
│  Requirements:                                         │
│    • Agreement: All honest nodes decide same value     │
│    • Validity: If all honest, decided value is valid   │
│    • Termination: All honest nodes eventually decide   │
│                                                         │
│  Byzantine Fault Tolerance:                            │
│    Can tolerate up to f faulty nodes if total n > 3f  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Consensus Requirements

**Safety vs Liveness:**
- **Safety**: Nothing bad happens (no double-spend)
- **Liveness**: Something good eventually happens (transactions confirmed)

**CAP Theorem:**

```
Consistency  ←→  Availability  ←→  Partition Tolerance
    ↑                ↑                    ↑
  (Strong)      (Always)           (Network split)
   
Blockchain must choose 2 of 3:
• Bitcoin: C + P (sacrifices availability during partitions)
• Ethereum PoS: C + P (finality over liveness)
```

---

## 2. Proof of Work (PoW) {#pow}

### Bitcoin's Consensus

**Mechanism:** Find nonce such that `hash(block_header + nonce) < target`

```javascript
/*
 * Proof of Work implementation
 * Bitcoin-style mining
 */

const crypto = require('crypto');

class ProofOfWork {
    constructor(difficulty = 4) {
        this.difficulty = difficulty;
        this.target = '0'.repeat(difficulty);
    }
    
    // Calculate difficulty target
    static getDifficultyTarget(bits) {
        // Bitcoin compact format
        const exponent = bits >> 24;
        const mantissa = bits & 0xFFFFFF;
        const target = mantissa * Math.pow(256, exponent - 3);
        return target;
    }
    
    // Mine block
    mine(blockData) {
        const block = {
            ...blockData,
            timestamp: Date.now(),
            nonce: 0,
            hash: null
        };
        
        const startTime = Date.now();
        console.log(`Mining block with difficulty ${this.difficulty}...`);
        
        while (true) {
            block.hash = this.calculateHash(block);
            
            if (block.hash.startsWith(this.target)) {
                const duration = (Date.now() - startTime) / 1000;
                const hashRate = Math.round(block.nonce / duration);
                
                console.log(`✅ Block mined!`);
                console.log(`   Nonce: ${block.nonce}`);
                console.log(`   Hash: ${block.hash}`);
                console.log(`   Attempts: ${block.nonce}`);
                console.log(`   Duration: ${duration.toFixed(2)}s`);
                console.log(`   Hash rate: ${hashRate} H/s`);
                
                return block;
            }
            
            block.nonce++;
            
            if (block.nonce % 100000 === 0) {
                process.stdout.write(`\r  Tried ${block.nonce} nonces...`);
            }
        }
    }
    
    calculateHash(block) {
        const data = `${block.index}${block.previousHash}${block.timestamp}${JSON.stringify(block.transactions)}${block.nonce}`;
        return crypto.createHash('sha256').update(data).digest('hex');
    }
    
    // Verify block
    verify(block) {
        const hash = this.calculateHash(block);
        return hash === block.hash && hash.startsWith(this.target);
    }
    
    // Adjust difficulty (Bitcoin does this every 2016 blocks)
    adjustDifficulty(blocks, targetTime = 600) {
        const recentBlocks = blocks.slice(-2016);
        if (recentBlocks.length < 2) return this.difficulty;
        
        const actualTime = (recentBlocks[recentBlocks.length - 1].timestamp - recentBlocks[0].timestamp) / 1000;
        const expectedTime = targetTime * recentBlocks.length;
        
        if (actualTime < expectedTime / 2) {
            // Too fast, increase difficulty
            this.difficulty++;
        } else if (actualTime > expectedTime * 2) {
            // Too slow, decrease difficulty
            this.difficulty = Math.max(1, this.difficulty - 1);
        }
        
        this.target = '0'.repeat(this.difficulty);
        console.log(`Difficulty adjusted to ${this.difficulty}`);
    }
}

// Bitcoin blockchain simulation
class BitcoinBlockchain {
    constructor() {
        this.chain = [this.createGenesisBlock()];
        this.difficulty = 4;
        this.pow = new ProofOfWork(this.difficulty);
        this.pendingTransactions = [];
        this.miningReward = 6.25;  // BTC per block (current)
    }
    
    createGenesisBlock() {
        return {
            index: 0,
            timestamp: Date.now(),
            transactions: [],
            previousHash: '0',
            nonce: 0,
            hash: '0000000000000000000000000000000000000000000000000000000000000000'
        };
    }
    
    getLatestBlock() {
        return this.chain[this.chain.length - 1];
    }
    
    // Add transaction to mempool
    createTransaction(transaction) {
        this.pendingTransactions.push(transaction);
    }
    
    // Mine pending transactions
    minePendingTransactions(minerAddress) {
        // Add coinbase transaction (block reward)
        const rewardTx = {
            from: null,
            to: minerAddress,
            amount: this.miningReward
        };
        
        const block = {
            index: this.chain.length,
            previousHash: this.getLatestBlock().hash,
            transactions: [rewardTx, ...this.pendingTransactions],
        };
        
        // Mine block
        const minedBlock = this.pow.mine(block);
        
        // Add to chain
        this.chain.push(minedBlock);
        
        // Clear pending transactions
        this.pendingTransactions = [];
        
        // Adjust difficulty every 10 blocks (simplified)
        if (this.chain.length % 10 === 0) {
            this.pow.adjustDifficulty(this.chain);
        }
        
        return minedBlock;
    }
    
    // Validate chain
    isChainValid() {
        for (let i = 1; i < this.chain.length; i++) {
            const currentBlock = this.chain[i];
            const previousBlock = this.chain[i - 1];
            
            // Verify hash
            if (!this.pow.verify(currentBlock)) {
                console.log(`Block ${i} has invalid hash`);
                return false;
            }
            
            // Verify previous hash link
            if (currentBlock.previousHash !== previousBlock.hash) {
                console.log(`Block ${i} has invalid previous hash`);
                return false;
            }
        }
        
        return true;
    }
    
    getBalance(address) {
        let balance = 0;
        
        for (const block of this.chain) {
            for (const tx of block.transactions) {
                if (tx.from === address) {
                    balance -= tx.amount;
                }
                if (tx.to === address) {
                    balance += tx.amount;
                }
            }
        }
        
        return balance;
    }
}

// Example usage
const bitcoin = new BitcoinBlockchain();

// Create transactions
bitcoin.createTransaction({ from: 'Alice', to: 'Bob', amount: 10 });
bitcoin.createTransaction({ from: 'Bob', to: 'Charlie', amount: 5 });

// Mine block
console.log('\n=== Mining Block 1 ===');
bitcoin.minePendingTransactions('Miner1');

// Check balances
console.log('\nBalances:');
console.log('Miner1:', bitcoin.getBalance('Miner1'), 'BTC');
console.log('Bob:', bitcoin.getBalance('Bob'), 'BTC');

// Validate chain
console.log('\nChain valid:', bitcoin.isChainValid());
```

### Mining Pools

```javascript
/*
 * Mining pool simulation
 * Miners share rewards proportional to contributed hash power
 */

class MiningPool {
    constructor(poolAddress, feePercent = 2) {
        this.poolAddress = poolAddress;
        this.feePercent = feePercent;
        this.miners = new Map();
        this.shares = [];
    }
    
    // Miner joins pool
    joinPool(minerAddress, hashRate) {
        this.miners.set(minerAddress, {
            hashRate,
            shares: 0,
            earnings: 0
        });
        console.log(`${minerAddress} joined pool with ${hashRate} H/s`);
    }
    
    // Submit share (partial proof of work)
    submitShare(minerAddress, difficulty) {
        const miner = this.miners.get(minerAddress);
        if (!miner) return;
        
        // Award shares based on difficulty
        miner.shares += difficulty;
        this.shares.push({ minerAddress, difficulty, timestamp: Date.now() });
    }
    
    // Distribute block reward
    distributeReward(blockReward) {
        const totalShares = Array.from(this.miners.values())
            .reduce((sum, miner) => sum + miner.shares, 0);
        
        if (totalShares === 0) return;
        
        // Pool fee
        const poolFee = blockReward * (this.feePercent / 100);
        const minerReward = blockReward - poolFee;
        
        console.log(`\nDistributing ${blockReward} BTC reward:`);
        console.log(`Pool fee (${this.feePercent}%): ${poolFee.toFixed(4)} BTC`);
        console.log(`Miner share: ${minerReward.toFixed(4)} BTC\n`);
        
        // Distribute to miners
        for (const [address, miner] of this.miners.entries()) {
            const share = miner.shares / totalShares;
            const reward = minerReward * share;
            miner.earnings += reward;
            
            console.log(`${address}:`);
            console.log(`  Shares: ${miner.shares} (${(share * 100).toFixed(2)}%)`);
            console.log(`  Reward: ${reward.toFixed(6)} BTC`);
        }
        
        // Reset shares for next round
        this.miners.forEach(miner => miner.shares = 0);
        this.shares = [];
    }
}

// Example
const pool = new MiningPool('PoolAddress', 2);
pool.joinPool('Alice', 1000);
pool.joinPool('Bob', 500);
pool.joinPool('Charlie', 2000);

// Simulate mining shares
pool.submitShare('Alice', 10);
pool.submitShare('Bob', 5);
pool.submitShare('Charlie', 20);
pool.submitShare('Alice', 8);

// Block found, distribute reward
pool.distributeReward(6.25);
```

---

## 3. Proof of Stake (PoS) {#pos}

### Ethereum 2.0 Consensus

**Mechanism:** Validators stake ETH to propose/attest blocks

```javascript
/*
 * Proof of Stake simulation
 * Ethereum-style consensus
 */

class ProofOfStake {
    constructor(minStake = 32) {
        this.minStake = minStake;
        this.validators = new Map();
        this.currentEpoch = 0;
        this.slotDuration = 12;  // seconds
        this.slotsPerEpoch = 32;
    }
    
    // Register validator
    registerValidator(address, stake) {
        if (stake < this.minStake) {
            throw new Error(`Minimum stake is ${this.minStake} ETH`);
        }
        
        this.validators.set(address, {
            stake,
            active: true,
            balance: stake,
            proposedBlocks: 0,
            attestations: 0,
            slashed: false,
            effectiveness: 1.0
        });
        
        console.log(`✅ Validator ${address} registered with ${stake} ETH stake`);
    }
    
    // Select proposer based on stake weight
    selectProposer(slot) {
        const activeValidators = Array.from(this.validators.entries())
            .filter(([_, v]) => v.active && !v.slashed);
        
        if (activeValidators.length === 0) return null;
        
        // Weighted random selection
        const totalStake = activeValidators.reduce((sum, [_, v]) => sum + v.stake, 0);
        
        // Pseudo-random using slot number (in real PoS, uses VRF)
        const seed = this.pseudoRandom(slot);
        let random = seed % totalStake;
        
        for (const [address, validator] of activeValidators) {
            random -= validator.stake;
            if (random <= 0) {
                return address;
            }
        }
        
        return activeValidators[0][0];
    }
    
    pseudoRandom(seed) {
        return Math.abs(Math.sin(seed) * 10000) | 0;
    }
    
    // Propose block
    proposeBlock(slot, proposer, transactions) {
        const validator = this.validators.get(proposer);
        if (!validator || !validator.active) {
            return null;
        }
        
        const block = {
            slot,
            epoch: Math.floor(slot / this.slotsPerEpoch),
            proposer,
            transactions,
            attestations: [],
            timestamp: Date.now()
        };
        
        validator.proposedBlocks++;
        
        // Reward for proposing
        const reward = 0.01;  // ETH
        validator.balance += reward;
        
        console.log(`📦 Block proposed by ${proposer} at slot ${slot}`);
        return block;
    }
    
    // Validators attest to block
    attestBlock(block, attestingValidators) {
        for (const address of attestingValidators) {
            const validator = this.validators.get(address);
            if (!validator || !validator.active) continue;
            
            block.attestations.push({
                validator: address,
                slot: block.slot,
                correct: true
            });
            
            validator.attestations++;
            
            // Reward for attesting
            const reward = 0.005;  // ETH
            validator.balance += reward;
        }
        
        console.log(`  ✓ ${block.attestations.length} attestations`);
    }
    
    // Finalize epoch
    finalizeEpoch() {
        this.currentEpoch++;
        
        console.log(`\n=== Epoch ${this.currentEpoch} Finalized ===`);
        
        // Calculate rewards and penalties
        for (const [address, validator] of this.validators.entries()) {
            if (!validator.active) continue;
            
            // Inactivity penalty
            if (validator.attestations === 0) {
                const penalty = validator.stake * 0.001;  // 0.1%
                validator.balance -= penalty;
                validator.effectiveness *= 0.95;
                console.log(`⚠️  ${address}: Inactivity penalty ${penalty.toFixed(4)} ETH`);
            }
            
            // Reset counters
            validator.attestations = 0;
        }
    }
    
    // Slash validator for misbehavior
    slashValidator(address, reason) {
        const validator = this.validators.get(address);
        if (!validator) return;
        
        const slashAmount = validator.stake * 0.5;  // 50% slash
        validator.balance -= slashAmount;
        validator.slashed = true;
        validator.active = false;
        
        console.log(`\n⚔️  SLASHED: ${address}`);
        console.log(`   Reason: ${reason}`);
        console.log(`   Amount: ${slashAmount} ETH`);
    }
    
    // Get validator info
    getValidatorInfo(address) {
        return this.validators.get(address);
    }
    
    // Calculate APY
    calculateAPY(validator) {
        const baseReward = 0.05;  // 5% base
        const apr = baseReward * validator.effectiveness;
        return apr;
    }
}

// Example usage
const pos = new ProofOfStake(32);

// Register validators
pos.registerValidator('Validator1', 32);
pos.registerValidator('Validator2', 64);
pos.registerValidator('Validator3', 128);

// Simulate epoch
console.log('\n=== Epoch 1 ===');
for (let slot = 0; slot < 32; slot++) {
    const proposer = pos.selectProposer(slot);
    const block = pos.proposeBlock(slot, proposer, [`tx${slot}1`, `tx${slot}2`]);
    
    // Other validators attest
    const attesters = Array.from(pos.validators.keys()).filter(v => v !== proposer);
    pos.attestBlock(block, attesters.slice(0, 2));  // 2 attestations
}

pos.finalizeEpoch();

// Check validator stats
console.log('\n=== Validator Stats ===');
for (const [address, validator] of pos.validators.entries()) {
    console.log(`${address}:`);
    console.log(`  Stake: ${validator.stake} ETH`);
    console.log(`  Balance: ${validator.balance.toFixed(4)} ETH`);
    console.log(`  Blocks proposed: ${validator.proposedBlocks}`);
    console.log(`  APY: ${(pos.calculateAPY(validator) * 100).toFixed(2)}%`);
}
```

### Slashing Conditions

```javascript
/*
 * Slashing detector
 * Penalize validators for malicious behavior
 */

class SlashingDetector {
    constructor(pos) {
        this.pos = pos;
        this.attestations = new Map();
        this.proposals = new Map();
    }
    
    // Detect double voting
    checkDoubleAttestation(validator, attestation1, attestation2) {
        // Same slot, different blocks
        if (attestation1.slot === attestation2.slot &&
            attestation1.blockHash !== attestation2.blockHash) {
            this.pos.slashValidator(validator, 'Double attestation');
            return true;
        }
        
        // Surround vote
        if ((attestation1.source < attestation2.source && 
             attestation1.target > attestation2.target) ||
            (attestation2.source < attestation1.source && 
             attestation2.target > attestation1.target)) {
            this.pos.slashValidator(validator, 'Surround vote');
            return true;
        }
        
        return false;
    }
    
    // Detect double proposal
    checkDoubleProposal(validator, block1, block2) {
        if (block1.slot === block2.slot && 
            block1.hash !== block2.hash) {
            this.pos.slashValidator(validator, 'Double proposal');
            return true;
        }
        return false;
    }
}
```

---

## 4. Delegated Proof of Stake (DPoS) {#dpos}

### EOS-Style DPoS

```javascript
/*
 * Delegated Proof of Stake
 * Token holders vote for block producers
 */

class DelegatedProofOfStake {
    constructor(numProducers = 21) {
        this.numProducers = numProducers;
        this.candidates = new Map();
        this.votes = new Map();
        this.activeProducers = [];
        this.currentRound = 0;
    }
    
    // Register as block producer candidate
    registerCandidate(address, stake) {
        this.candidates.set(address, {
            stake,
            votes: 0,
            blocksProduced: 0,
            missedBlocks: 0,
            rewards: 0
        });
        console.log(`📋 ${address} registered as BP candidate`);
    }
    
    // Token holder votes for candidate
    vote(voterAddress, candidateAddress, votePower) {
        if (!this.candidates.has(candidateAddress)) {
            throw new Error('Candidate not found');
        }
        
        // Remove previous vote
        if (this.votes.has(voterAddress)) {
            const prevCandidate = this.votes.get(voterAddress);
            const candidate = this.candidates.get(prevCandidate.candidate);
            candidate.votes -= prevCandidate.power;
        }
        
        // Cast new vote
        this.votes.set(voterAddress, { candidate: candidateAddress, power: votePower });
        const candidate = this.candidates.get(candidateAddress);
        candidate.votes += votePower;
        
        console.log(`🗳️  ${voterAddress} voted for ${candidateAddress} with ${votePower} tokens`);
    }
    
    // Elect top producers
    electProducers() {
        const sorted = Array.from(this.candidates.entries())
            .sort((a, b) => b[1].votes - a[1].votes);
        
        this.activeProducers = sorted
            .slice(0, this.numProducers)
            .map(([address, _]) => address);
        
        console.log(`\n✅ Elected ${this.activeProducers.length} block producers:`);
        this.activeProducers.forEach((addr, i) => {
            const candidate = this.candidates.get(addr);
            console.log(`  ${i + 1}. ${addr} - ${candidate.votes} votes`);
        });
    }
    
    // Produce block (round-robin)
    produceBlock(slot) {
        const producerIndex = slot % this.activeProducers.length;
        const producer = this.activeProducers[producerIndex];
        const candidate = this.candidates.get(producer);
        
        candidate.blocksProduced++;
        
        // Reward (inflation)
        const reward = 0.5;  // tokens
        candidate.rewards += reward;
        
        console.log(`Block ${slot} produced by ${producer}`);
        
        return {
            slot,
            producer,
            timestamp: Date.now()
        };
    }
    
    // Penalize missed blocks
    penalizeMissedBlock(slot) {
        const producerIndex = slot % this.activeProducers.length;
        const producer = this.activeProducers[producerIndex];
        const candidate = this.candidates.get(producer);
        
        candidate.missedBlocks++;
        
        // Remove if too many misses
        if (candidate.missedBlocks > 10) {
            console.log(`⚠️  ${producer} removed for missing blocks`);
            this.activeProducers = this.activeProducers.filter(p => p !== producer);
        }
    }
    
    // Show statistics
    showStats() {
        console.log('\n=== Block Producer Statistics ===');
        for (const address of this.activeProducers) {
            const candidate = this.candidates.get(address);
            console.log(`${address}:`);
            console.log(`  Votes: ${candidate.votes}`);
            console.log(`  Blocks: ${candidate.blocksProduced}`);
            console.log(`  Missed: ${candidate.missedBlocks}`);
            console.log(`  Rewards: ${candidate.rewards.toFixed(2)} tokens`);
        }
    }
}

// Example usage
const dpos = new DelegatedProofOfStake(21);

// Register candidates
for (let i = 1; i <= 30; i++) {
    dpos.registerCandidate(`BP${i}`, 10000);
}

// Simulate voting
for (let i = 1; i <= 100; i++) {
    const voter = `Voter${i}`;
    const candidate = `BP${Math.floor(Math.random() * 30) + 1}`;
    const power = Math.floor(Math.random() * 1000) + 100;
    dpos.vote(voter, candidate, power);
}

// Elect producers
dpos.electProducers();

// Produce blocks
console.log('\n=== Block Production ===');
for (let slot = 0; slot < 42; slot++) {
    dpos.produceBlock(slot);
}

dpos.showStats();
```

---

## 5. Practical Byzantine Fault Tolerance (PBFT) {#pbft}

### PBFT Algorithm

```javascript
/*
 * PBFT Consensus
 * Used in permissioned blockchains (Hyperledger Fabric)
 */

class PBFT {
    constructor(nodes) {
        this.nodes = nodes;
        this.f = Math.floor((nodes.length - 1) / 3);  // Max faulty nodes
        this.view = 0;
        this.sequenceNumber = 0;
        this.messages = {
            preprepare: [],
            prepare: [],
            commit: []
        };
    }
    
    // Primary node initiates consensus
    prePrepare(request) {
        const primary = this.getPrimary();
        this.sequenceNumber++;
        
        const message = {
            type: 'PRE-PREPARE',
            view: this.view,
            sequence: this.sequenceNumber,
            request,
            primary
        };
        
        this.messages.preprepare.push(message);
        console.log(`1️⃣  PRE-PREPARE from ${primary}: seq=${this.sequenceNumber}`);
        
        return message;
    }
    
    // Replica nodes prepare
    prepare(preprepareMsg, nodeId) {
        const message = {
            type: 'PREPARE',
            view: preprepareMsg.view,
            sequence: preprepareMsg.sequence,
            digest: this.hash(preprepareMsg.request),
            node: nodeId
        };
        
        this.messages.prepare.push(message);
        console.log(`2️⃣  PREPARE from ${nodeId}: seq=${message.sequence}`);
        
        // Check if prepared (received 2f prepares)
        const prepareCount = this.messages.prepare.filter(m =>
            m.sequence === message.sequence &&
            m.digest === message.digest
        ).length;
        
        return prepareCount >= 2 * this.f;
    }
    
    // Commit phase
    commit(sequence, nodeId) {
        const message = {
            type: 'COMMIT',
            view: this.view,
            sequence,
            node: nodeId
        };
        
        this.messages.commit.push(message);
        console.log(`3️⃣  COMMIT from ${nodeId}: seq=${sequence}`);
        
        // Check if committed (received 2f+1 commits)
        const commitCount = this.messages.commit.filter(m =>
            m.sequence === sequence
        ).length;
        
        return commitCount >= 2 * this.f + 1;
    }
    
    // Execute request
    execute(request) {
        console.log(`✅ Request executed: ${JSON.stringify(request)}\n`);
    }
    
    // View change (when primary fails)
    viewChange() {
        this.view++;
        this.messages = {
            preprepare: [],
            prepare: [],
            commit: []
        };
        console.log(`🔄 View change to view ${this.view}`);
    }
    
    getPrimary() {
        return this.nodes[this.view % this.nodes.length];
    }
    
    hash(data) {
        return crypto.createHash('sha256')
            .update(JSON.stringify(data))
            .digest('hex');
    }
    
    // Simulate consensus
    async consensusRound(request) {
        console.log(`\n=== Consensus Round: ${JSON.stringify(request)} ===`);
        
        // 1. Pre-prepare
        const preprepare = this.prePrepare(request);
        
        // 2. Prepare (all replicas)
        let prepared = false;
        for (const node of this.nodes) {
            if (node !== this.getPrimary()) {
                prepared = this.prepare(preprepare, node);
            }
        }
        
        if (!prepared) {
            console.log('❌ Prepare phase failed');
            return false;
        }
        
        // 3. Commit (all nodes)
        let committed = false;
        for (const node of this.nodes) {
            committed = this.commit(this.sequenceNumber, node);
        }
        
        if (!committed) {
            console.log('❌ Commit phase failed');
            return false;
        }
        
        // 4. Execute
        this.execute(request);
        return true;
    }
}

// Example: 4 nodes (can tolerate 1 faulty)
const nodes = ['Node1', 'Node2', 'Node3', 'Node4'];
const pbft = new PBFT(nodes);

console.log(`PBFT with ${nodes.length} nodes (can tolerate ${pbft.f} faulty)`);

// Simulate requests
(async () => {
    await pbft.consensusRound({ type: 'transfer', from: 'Alice', to: 'Bob', amount: 100 });
    await pbft.consensusRound({ type: 'transfer', from: 'Bob', to: 'Charlie', amount: 50 });
})();
```

---

## 6. Proof of Authority (PoA) {#poa}

### PoA Implementation

```javascript
/*
 * Proof of Authority
 * Used in private/consortium blockchains
 */

class ProofOfAuthority {
    constructor() {
        this.authorities = new Set();
        this.chain = [];
        this.blockTime = 5;  // seconds
    }
    
    // Add authority (requires governance)
    addAuthority(address) {
        this.authorities.add(address);
        console.log(`✅ ${address} added as authority`);
    }
    
    // Remove authority
    removeAuthority(address) {
        this.authorities.delete(address);
        console.log(`❌ ${address} removed as authority`);
    }
    
    // Check if address is authority
    isAuthority(address) {
        return this.authorities.has(address);
    }
    
    // Select next authority (round-robin)
    selectAuthority(blockNumber) {
        const authArray = Array.from(this.authorities);
        return authArray[blockNumber % authArray.length];
    }
    
    // Create block (only authorities can)
    createBlock(authority, transactions) {
        if (!this.isAuthority(authority)) {
            throw new Error('Not an authority');
        }
        
        const blockNumber = this.chain.length;
        const expectedAuthority = this.selectAuthority(blockNumber);
        
        if (authority !== expectedAuthority) {
            throw new Error(`Not your turn. Expected: ${expectedAuthority}`);
        }
        
        const block = {
            number: blockNumber,
            timestamp: Date.now(),
            authority,
            transactions,
            previousHash: blockNumber > 0 ? this.chain[blockNumber - 1].hash : '0',
            hash: null
        };
        
        block.hash = this.calculateHash(block);
        this.chain.push(block);
        
        console.log(`📦 Block ${blockNumber} created by ${authority}`);
        return block;
    }
    
    calculateHash(block) {
        const data = `${block.number}${block.timestamp}${block.authority}${JSON.stringify(block.transactions)}${block.previousHash}`;
        return crypto.createHash('sha256').update(data).digest('hex');
    }
    
    // Verify block
    verifyBlock(block) {
        const expectedAuthority = this.selectAuthority(block.number);
        return block.authority === expectedAuthority && 
               this.isAuthority(block.authority);
    }
}

// Example: Consortium blockchain
const poa = new ProofOfAuthority();

// Add authorities (banks, institutions)
poa.addAuthority('BankA');
poa.addAuthority('BankB');
poa.addAuthority('BankC');

// Create blocks
for (let i = 0; i < 9; i++) {
    const authority = poa.selectAuthority(i);
    const txs = [`tx${i}_1`, `tx${i}_2`];
    poa.createBlock(authority, txs);
}

console.log(`\nChain length: ${poa.chain.length}`);
```

---

## 7. Advanced Consensus Mechanisms {#advanced}

### Tendermint (BFT + PoS)

```javascript
/*
 * Tendermint Core consensus
 * Used in Cosmos
 */

class Tendermint {
    constructor(validators) {
        this.validators = validators;
        this.height = 0;
        this.round = 0;
        this.step = 'PROPOSE';  // PROPOSE, PREVOTE, PRECOMMIT
        this.lockedValue = null;
    }
    
    // Consensus steps
    async propose(proposer, value) {
        console.log(`1️⃣  PROPOSE: ${proposer} proposes ${value}`);
        return { proposer, value, height: this.height, round: this.round };
    }
    
    async prevote(proposal, validator) {
        console.log(`2️⃣  PREVOTE: ${validator} prevotes for ${proposal.value}`);
        // Collect prevotes
    }
    
    async precommit(proposal, validator) {
        console.log(`3️⃣  PRECOMMIT: ${validator} precommits ${proposal.value}`);
        // Collect precommits
    }
    
    async commit(proposal) {
        console.log(`✅ COMMIT: Block ${proposal.value} committed at height ${this.height}`);
        this.height++;
        this.round = 0;
    }
}
```

### Avalanche Consensus

```javascript
/*
 * Avalanche consensus
 * DAG-based, high throughput
 */

class Avalanche {
    constructor(nodes, k, alpha, beta) {
        this.nodes = nodes;  // Network nodes
        this.k = k;          // Sample size
        this.alpha = alpha;  // Quorum size
        this.beta = beta;    // Consecutive successful queries
        this.confidence = new Map();
    }
    
    // Query random sample
    async query(transaction, node) {
        // Sample k random nodes
        const sample = this.sampleNodes(this.k);
        
        // Query each node
        let accept = 0;
        for (const n of sample) {
            if (await this.queryNode(n, transaction)) {
                accept++;
            }
        }
        
        return accept >= this.alpha;
    }
    
    // Consensus through repeated sampling
    async consensus(transaction) {
        let confidence = 0;
        let consecutive = 0;
        
        while (consecutive < this.beta) {
            const result = await this.query(transaction, 'node');
            
            if (result) {
                consecutive++;
                confidence++;
            } else {
                consecutive = 0;
            }
        }
        
        console.log(`✅ Transaction finalized with confidence ${confidence}`);
        return true;
    }
    
    sampleNodes(k) {
        // Random sample without replacement
        const shuffled = [...this.nodes].sort(() => 0.5 - Math.random());
        return shuffled.slice(0, k);
    }
    
    async queryNode(node, transaction) {
        // Simulate node response
        return Math.random() > 0.1;  // 90% honest
    }
}
```

---

## 8. Consensus Comparison {#comparison}

### Feature Matrix

```
┌──────────────┬──────┬──────┬──────┬──────┬──────┬──────────┐
│  Mechanism   │ PoW  │ PoS  │ DPoS │ PBFT │ PoA  │Tendermint│
├──────────────┼──────┼──────┼──────┼──────┼──────┼──────────┤
│ Throughput   │ Low  │ Med  │ High │ High │ High │  High    │
│   (TPS)      │ 7    │ 30   │1000+ │1000+ │1000+ │  1000+   │
├──────────────┼──────┼──────┼──────┼──────┼──────┼──────────┤
│ Finality     │Prob. │Abs.  │Abs.  │Inst. │Inst. │  Inst.   │
│              │~1h   │~15m  │~3s   │<1s   │<5s   │  <6s     │
├──────────────┼──────┼──────┼──────┼──────┼──────┼──────────┤
│ Energy       │ Very │ Low  │ Low  │ Low  │ Low  │  Low     │
│              │ High │      │      │      │      │          │
├──────────────┼──────┼──────┼──────┼──────┼──────┼──────────┤
│Decentraliza- │ High │ High │ Med  │ Low  │ Low  │  Med     │
│tion          │      │      │      │      │      │          │
├──────────────┼──────┼──────┼──────┼──────┼──────┼──────────┤
│ Security     │ 51%  │ 51%+ │ 51%  │ 67%  │ 51%  │  67%     │
│ Threshold    │      │ +slsh│ BP   │      │ Auth │          │
├──────────────┼──────┼──────┼──────┼──────┼──────┼──────────┤
│ Permissioned │ No   │ No   │ No   │ Yes  │ Yes  │  No      │
├──────────────┼──────┼──────┼──────┼──────┼──────┼──────────┤
│ Examples     │BTC   │ ETH2 │ EOS  │Fabric│ xDai │  Cosmos  │
│              │      │ ADA  │TRON  │      │Clique│  Terra   │
└──────────────┴──────┴──────┴──────┴──────┴──────┴──────────┘
```

---

## 9. Validator Economics {#economics}

### Staking Economics

```javascript
/*
 * Calculate staking rewards and risks
 */

class StakingEconomics {
    constructor(totalSupply, inflationRate, stakedPercent) {
        this.totalSupply = totalSupply;
        this.inflationRate = inflationRate;
        this.stakedPercent = stakedPercent;
    }
    
    // Calculate staking rewards
    calculateRewards(stake, duration) {
        // Annual rewards
        const annualIssuance = this.totalSupply * this.inflationRate;
        const totalStaked = this.totalSupply * (this.stakedPercent / 100);
        const baseAPR = annualIssuance / totalStaked;
        
        // Validator commission
        const commission = 0.05;  // 5%
        const netAPR = baseAPR * (1 - commission);
        
        // Calculate rewards
        const rewards = stake * netAPR * (duration / 365);
        
        return {
            baseAPR,
            netAPR,
            rewards,
            commission: stake * baseAPR * commission * (duration / 365)
        };
    }
    
    // Calculate optimal staking percentage
    calculateOptimalStaking() {
        // Target 67% for 2/3 security
        return 67;
    }
    
    // Slashing risk
    calculateSlashingRisk(stake, probability, slashPercent) {
        const expectedLoss = stake * (slashPercent / 100) * probability;
        return expectedLoss;
    }
    
    // Compare staking vs holding
    compareStrategies(stake, duration) {
        const staking = this.calculateRewards(stake, duration);
        const holding = 0;  // No rewards
        
        // Factor in risks
        const slashRisk = this.calculateSlashingRisk(stake, 0.01, 5);  // 1% prob, 5% slash
        
        const netProfit = staking.rewards - slashRisk;
        
        console.log(`Staking ${stake} ETH for ${duration} days:`);
        console.log(`  Base APR: ${(staking.baseAPR * 100).toFixed(2)}%`);
        console.log(`  Net APR: ${(staking.netAPR * 100).toFixed(2)}%`);
        console.log(`  Rewards: ${staking.rewards.toFixed(4)} ETH`);
        console.log(`  Commission: ${staking.commission.toFixed(4)} ETH`);
        console.log(`  Slashing risk: ${slashRisk.toFixed(4)} ETH`);
        console.log(`  Net profit: ${netProfit.toFixed(4)} ETH`);
        
        return netProfit;
    }
}

// Example: Ethereum staking
const eth = new StakingEconomics(
    120_000_000,  // Total supply
    0.045,        // 4.5% inflation
    30            // 30% staked
);

eth.compareStrategies(32, 365);  // 32 ETH for 1 year
```

---

## 10. Implementation Examples {#implementation}

### Complete Blockchain

```javascript
/*
 * Complete blockchain with pluggable consensus
 */

class Blockchain {
    constructor(consensus) {
        this.consensus = consensus;
        this.chain = [this.createGenesisBlock()];
        this.pendingTransactions = [];
    }
    
    createGenesisBlock() {
        return {
            index: 0,
            timestamp: Date.now(),
            transactions: [],
            previousHash: '0',
            hash: '0'.repeat(64)
        };
    }
    
    addBlock(minerOrValidator) {
        const block = {
            index: this.chain.length,
            timestamp: Date.now(),
            transactions: [...this.pendingTransactions],
            previousHash: this.chain[this.chain.length - 1].hash
        };
        
        // Use consensus to create block
        const finalizedBlock = this.consensus.createBlock(block, minerOrValidator);
        
        this.chain.push(finalizedBlock);
        this.pendingTransactions = [];
        
        return finalizedBlock;
    }
    
    addTransaction(transaction) {
        this.pendingTransactions.push(transaction);
    }
}

// Use with different consensus
const powBlockchain = new Blockchain(new ProofOfWork(4));
const posBlockchain = new Blockchain(new ProofOfStake(32));
const dposBlockchain = new Blockchain(new DelegatedProofOfStake(21));
```

---

## Conclusion

Consensus mechanisms enable trustless coordination:

- **PoW**: Secure but energy-intensive (Bitcoin)
- **PoS**: Energy-efficient with economic security (Ethereum 2.0)
- **DPoS**: High throughput with elected validators (EOS)
- **PBFT**: Fast finality for permissioned chains (Hyperledger)
- **PoA**: Simple and efficient for consortiums

**Key Tradeoffs:**
- Security ↔ Speed
- Decentralization ↔ Efficiency  
- Energy ↔ Throughput

**Resources:**
- **Bitcoin Whitepaper**: https://bitcoin.org/bitcoin.pdf
- **Ethereum 2.0 Spec**: https://github.com/ethereum/consensus-specs
- **Cosmos Docs**: https://docs.cosmos.network/
- **Tendermint**: https://tendermint.com/

Choose consensus based on your use case! ⛓️🔒
