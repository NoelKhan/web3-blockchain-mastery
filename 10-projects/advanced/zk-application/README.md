# Project: ZK Application

> Build a zero-knowledge proof application

## Overview

Build a ZK app that:

- Proves membership without revealing identity
- Uses Circom for circuits
- Generates & verifies proofs on-chain
- Implements a private voting system

**Time:** 8-12 hours  
**Difficulty:** Advanced

## What is Zero Knowledge?

```
┌────────────────────────────────────────────────────────────────┐
│              ZERO KNOWLEDGE PROOFS                              │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Prover: "I know the secret"                                   │
│  Verifier: "Prove it without revealing the secret"             │
│                                                                 │
│  Properties:                                                    │
│  ─────────────────────────────────────────────────────────────│
│  Completeness: Valid proofs always verify                      │
│  Soundness: Invalid proofs never verify                        │
│  Zero-knowledge: Verifier learns nothing except validity       │
│                                                                 │
│  Example - Age Verification:                                   │
│  • Without ZK: "I'm 25 years old" (reveals age)               │
│  • With ZK: "I'm over 18" (proves fact, hides age)            │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Setup

```bash
# Install circom
curl --proto '=https' --tlsv1.2 https://sh.rustup.rs -sSf | sh
git clone https://github.com/iden3/circom.git
cd circom
cargo build --release
cargo install --path circom

# Install snarkjs
npm install -g snarkjs

# Project setup
mkdir zk-voting && cd zk-voting
npm init -y
npm install circomlib snarkjs hardhat ethers
```

## Circuit: Merkle Membership

```circom
// circuits/membership.circom
pragma circom 2.1.6;

include "node_modules/circomlib/circuits/poseidon.circom";
include "node_modules/circomlib/circuits/mux1.circom";

// Verify leaf is in merkle tree without revealing which leaf
template MerkleProof(levels) {
    signal input leaf;
    signal input pathElements[levels];
    signal input pathIndices[levels];
    signal output root;
    
    component hashers[levels];
    component mux[levels];
    
    signal hashes[levels + 1];
    hashes[0] <== leaf;
    
    for (var i = 0; i < levels; i++) {
        pathIndices[i] * (1 - pathIndices[i]) === 0;
        
        hashers[i] = Poseidon(2);
        mux[i] = MultiMux1(2);
        
        mux[i].c[0][0] <== hashes[i];
        mux[i].c[0][1] <== pathElements[i];
        mux[i].c[1][0] <== pathElements[i];
        mux[i].c[1][1] <== hashes[i];
        mux[i].s <== pathIndices[i];
        
        hashers[i].inputs[0] <== mux[i].out[0];
        hashers[i].inputs[1] <== mux[i].out[1];
        
        hashes[i + 1] <== hashers[i].out;
    }
    
    root <== hashes[levels];
}

// Private voting circuit
template PrivateVote(levels) {
    // Public inputs
    signal input merkleRoot;
    signal input nullifierHash;
    signal input voteOption; // 0 or 1
    
    // Private inputs
    signal input secret;
    signal input nullifier;
    signal input pathElements[levels];
    signal input pathIndices[levels];
    
    // Compute leaf = hash(secret, nullifier)
    component leafHasher = Poseidon(2);
    leafHasher.inputs[0] <== secret;
    leafHasher.inputs[1] <== nullifier;
    
    // Verify merkle proof
    component merkleProof = MerkleProof(levels);
    merkleProof.leaf <== leafHasher.out;
    for (var i = 0; i < levels; i++) {
        merkleProof.pathElements[i] <== pathElements[i];
        merkleProof.pathIndices[i] <== pathIndices[i];
    }
    
    // Check merkle root matches
    merkleRoot === merkleProof.root;
    
    // Verify nullifier hash
    component nullifierHasher = Poseidon(1);
    nullifierHasher.inputs[0] <== nullifier;
    nullifierHash === nullifierHasher.out;
    
    // Constrain vote option to 0 or 1
    voteOption * (1 - voteOption) === 0;
}

component main {public [merkleRoot, nullifierHash, voteOption]} = PrivateVote(20);
```

## Compile Circuit

```bash
# Compile
circom circuits/membership.circom --r1cs --wasm --sym -o build

# Powers of tau ceremony (for trusted setup)
snarkjs powersoftau new bn128 14 pot14_0000.ptau
snarkjs powersoftau contribute pot14_0000.ptau pot14_0001.ptau --name="First contribution"
snarkjs powersoftau prepare phase2 pot14_0001.ptau pot14_final.ptau

# Generate proving key
snarkjs groth16 setup build/membership.r1cs pot14_final.ptau circuit_0000.zkey
snarkjs zkey contribute circuit_0000.zkey circuit_final.zkey --name="Contributor"
snarkjs zkey export verificationkey circuit_final.zkey verification_key.json

# Export Solidity verifier
snarkjs zkey export solidityverifier circuit_final.zkey contracts/Verifier.sol
```

## Verifier Contract

```solidity
// contracts/PrivateVoting.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IVerifier {
    function verifyProof(
        uint256[2] calldata _pA,
        uint256[2][2] calldata _pB,
        uint256[2] calldata _pC,
        uint256[3] calldata _pubSignals
    ) external view returns (bool);
}

contract PrivateVoting {
    IVerifier public verifier;
    
    bytes32 public merkleRoot;
    mapping(bytes32 => bool) public nullifierHashes;
    mapping(bytes32 => bool) public commitments;
    
    uint256 public votesFor;
    uint256 public votesAgainst;
    
    uint256 public votingEndTime;
    
    event VoteCast(bytes32 indexed nullifierHash, uint256 voteOption);
    event VoterRegistered(bytes32 indexed commitment);
    
    constructor(address _verifier, uint256 _votingDuration) {
        verifier = IVerifier(_verifier);
        votingEndTime = block.timestamp + _votingDuration;
    }
    
    /**
     * @notice Register as eligible voter
     * @param commitment Hash of (secret, nullifier)
     */
    function register(bytes32 commitment) external {
        require(!commitments[commitment], "Already registered");
        commitments[commitment] = true;
        emit VoterRegistered(commitment);
        // In production: update merkle tree
    }
    
    /**
     * @notice Set merkle root after registration period
     */
    function setMerkleRoot(bytes32 _root) external {
        // In production: add access control
        merkleRoot = _root;
    }
    
    /**
     * @notice Cast vote with ZK proof
     */
    function vote(
        uint256[2] calldata _pA,
        uint256[2][2] calldata _pB,
        uint256[2] calldata _pC,
        bytes32 _nullifierHash,
        uint256 _voteOption
    ) external {
        require(block.timestamp < votingEndTime, "Voting ended");
        require(!nullifierHashes[_nullifierHash], "Already voted");
        require(_voteOption <= 1, "Invalid vote option");
        
        // Verify ZK proof
        uint256[3] memory pubSignals = [
            uint256(merkleRoot),
            uint256(_nullifierHash),
            _voteOption
        ];
        
        require(
            verifier.verifyProof(_pA, _pB, _pC, pubSignals),
            "Invalid proof"
        );
        
        // Record vote
        nullifierHashes[_nullifierHash] = true;
        
        if (_voteOption == 1) {
            votesFor++;
        } else {
            votesAgainst++;
        }
        
        emit VoteCast(_nullifierHash, _voteOption);
    }
    
    function getResults() external view returns (uint256 forVotes, uint256 againstVotes) {
        require(block.timestamp >= votingEndTime, "Voting not ended");
        return (votesFor, votesAgainst);
    }
}
```

## Generate Proof (JavaScript)

```typescript
// scripts/generateProof.ts
import { groth16 } from "snarkjs";
import { buildPoseidon } from "circomlibjs";
import * as fs from "fs";

async function generateVoteProof(
  secret: bigint,
  nullifier: bigint,
  pathElements: bigint[],
  pathIndices: number[],
  voteOption: number
) {
  const poseidon = await buildPoseidon();
  
  // Compute commitment (leaf)
  const commitment = poseidon.F.toObject(
    poseidon([secret, nullifier])
  );
  
  // Compute nullifier hash
  const nullifierHash = poseidon.F.toObject(
    poseidon([nullifier])
  );
  
  // Compute merkle root
  let currentHash = commitment;
  for (let i = 0; i < pathElements.length; i++) {
    const left = pathIndices[i] === 0 ? currentHash : pathElements[i];
    const right = pathIndices[i] === 0 ? pathElements[i] : currentHash;
    currentHash = poseidon.F.toObject(poseidon([left, right]));
  }
  const merkleRoot = currentHash;
  
  // Prepare input
  const input = {
    merkleRoot: merkleRoot.toString(),
    nullifierHash: nullifierHash.toString(),
    voteOption: voteOption,
    secret: secret.toString(),
    nullifier: nullifier.toString(),
    pathElements: pathElements.map(e => e.toString()),
    pathIndices: pathIndices,
  };
  
  // Generate proof
  const { proof, publicSignals } = await groth16.fullProve(
    input,
    "build/membership_js/membership.wasm",
    "circuit_final.zkey"
  );
  
  // Format for Solidity
  const calldata = await groth16.exportSolidityCallData(proof, publicSignals);
  
  return {
    proof,
    publicSignals,
    calldata,
    nullifierHash,
  };
}

// Usage
async function main() {
  const secret = 123456789n;
  const nullifier = 987654321n;
  
  // Mock merkle path (in production: fetch from tree)
  const pathElements = new Array(20).fill(0n);
  const pathIndices = new Array(20).fill(0);
  
  const result = await generateVoteProof(
    secret,
    nullifier,
    pathElements,
    pathIndices,
    1 // Vote "for"
  );
  
  console.log("Proof generated!");
  console.log("Calldata:", result.calldata);
}

main().catch(console.error);
```

## Merkle Tree Implementation

```typescript
// utils/MerkleTree.ts
import { buildPoseidon } from "circomlibjs";

export class MerkleTree {
  private levels: number;
  private poseidon: any;
  private zeros: bigint[];
  private layers: Map<number, Map<number, bigint>>;
  
  constructor(levels: number) {
    this.levels = levels;
    this.layers = new Map();
    
    for (let i = 0; i <= levels; i++) {
      this.layers.set(i, new Map());
    }
  }
  
  async init() {
    this.poseidon = await buildPoseidon();
    
    // Compute zero values for each level
    this.zeros = [0n];
    for (let i = 1; i <= this.levels; i++) {
      const prev = this.zeros[i - 1];
      this.zeros[i] = this.hash(prev, prev);
    }
  }
  
  private hash(left: bigint, right: bigint): bigint {
    return this.poseidon.F.toObject(this.poseidon([left, right]));
  }
  
  insert(index: number, leaf: bigint) {
    this.layers.get(0)!.set(index, leaf);
    
    let currentIndex = index;
    for (let level = 0; level < this.levels; level++) {
      const isRight = currentIndex % 2;
      const siblingIndex = isRight ? currentIndex - 1 : currentIndex + 1;
      
      const current = this.layers.get(level)!.get(currentIndex) ?? this.zeros[level];
      const sibling = this.layers.get(level)!.get(siblingIndex) ?? this.zeros[level];
      
      const parentIndex = Math.floor(currentIndex / 2);
      const parentHash = isRight 
        ? this.hash(sibling, current)
        : this.hash(current, sibling);
      
      this.layers.get(level + 1)!.set(parentIndex, parentHash);
      currentIndex = parentIndex;
    }
  }
  
  getRoot(): bigint {
    return this.layers.get(this.levels)!.get(0) ?? this.zeros[this.levels];
  }
  
  getProof(index: number): { pathElements: bigint[], pathIndices: number[] } {
    const pathElements: bigint[] = [];
    const pathIndices: number[] = [];
    
    let currentIndex = index;
    for (let level = 0; level < this.levels; level++) {
      const isRight = currentIndex % 2;
      const siblingIndex = isRight ? currentIndex - 1 : currentIndex + 1;
      
      pathIndices.push(isRight);
      pathElements.push(
        this.layers.get(level)!.get(siblingIndex) ?? this.zeros[level]
      );
      
      currentIndex = Math.floor(currentIndex / 2);
    }
    
    return { pathElements, pathIndices };
  }
}
```

## ZK Libraries Comparison

```
┌────────────────────────────────────────────────────────────────┐
│                   ZK LIBRARY COMPARISON                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Library      │ Language  │ Proof System │ Use Case            │
│  ──────────────────────────────────────────────────────────────│
│  Circom       │ DSL       │ Groth16/PLONK│ General circuits   │
│  SnarkJS      │ JS        │ Groth16      │ Browser proofs     │
│  ZoKrates     │ DSL       │ Multiple     │ Learning           │
│  Noir         │ Rust-like │ Barretenberg │ Complex logic      │
│  Cairo        │ DSL       │ STARKs       │ StarkNet           │
│  Halo2        │ Rust      │ PLONK        │ Advanced/Zcash     │
│                                                                 │
│  Recommendation:                                                │
│  • Beginners: Circom + SnarkJS                                 │
│  • Production: Noir or Halo2                                   │
│  • StarkNet: Cairo                                             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Resources

- [Circom Documentation](https://docs.circom.io/)
- [ZK Learning Resources](https://github.com/matter-labs/awesome-zero-knowledge-proofs)
- [Tornado Cash (reference)](https://github.com/tornadocash)
