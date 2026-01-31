# Ethereum Deep Dive

> Understanding the world's programmable blockchain

## Learning Objectives

- Understand Ethereum's architecture
- Master the Ethereum Virtual Machine (EVM)
- Learn account types and state
- Understand gas and transactions
- Grasp the execution environment

---

## 1. Ethereum Architecture

### High-Level Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    ETHEREUM ARCHITECTURE                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                     CONSENSUS LAYER                      │    │
│  │              (Beacon Chain - Proof of Stake)             │    │
│  │  • Validator management                                  │    │
│  │  • Block proposal & attestation                          │    │
│  │  • Finality                                              │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            │                                     │
│                            ▼                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    EXECUTION LAYER                       │    │
│  │                (EVM - Transaction Processing)            │    │
│  │  • Transaction execution                                 │    │
│  │  • State management                                      │    │
│  │  • Smart contracts                                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                            │                                     │
│                            ▼                                     │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                      DATA LAYER                          │    │
│  │  • World State (accounts, balances, storage)             │    │
│  │  • Transaction history                                   │    │
│  │  • Receipts & logs                                       │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### World State

```
┌─────────────────────────────────────────────────────────────────┐
│                    ETHEREUM WORLD STATE                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  The World State is a mapping:                                   │
│  Address (20 bytes) → Account State                              │
│                                                                  │
│  ┌─────────────────┐      ┌──────────────────────────────┐      │
│  │                 │      │        ACCOUNT STATE          │      │
│  │  0xf39F...2266  │─────▶│  • nonce: 42                  │      │
│  │                 │      │  • balance: 1.5 ETH           │      │
│  └─────────────────┘      │  • storageRoot: 0x...         │      │
│                           │  • codeHash: 0x...            │      │
│  ┌─────────────────┐      └──────────────────────────────┘      │
│  │                 │      ┌──────────────────────────────┐      │
│  │  0x7099...79C8  │─────▶│  • nonce: 0                   │      │
│  │                 │      │  • balance: 100 ETH           │      │
│  └─────────────────┘      │  • storageRoot: EMPTY         │      │
│                           │  • codeHash: EMPTY            │      │
│                           └──────────────────────────────┘      │
│                                                                  │
│  Stored as: Modified Merkle Patricia Trie                        │
│  State Root: Single hash representing entire state               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Account Types

### EOA vs Contract Accounts

```
┌─────────────────────────────────────────────────────────────────┐
│                    ACCOUNT TYPES                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  EOA (Externally Owned Account)         CONTRACT ACCOUNT         │
│  ──────────────────────────────         ────────────────         │
│                                                                  │
│  ┌─────────────────────┐                ┌─────────────────────┐ │
│  │ Controlled by       │                │ Controlled by       │ │
│  │ PRIVATE KEY         │                │ CODE                │ │
│  └─────────────────────┘                └─────────────────────┘ │
│                                                                  │
│  • Has private key                      • No private key        │
│  • Can initiate txs                     • Cannot initiate txs   │
│  • No code                              • Has code (immutable)  │
│  • No storage                           • Has storage (mutable) │
│                                                                  │
│  ACCOUNT STATE:                         ACCOUNT STATE:          │
│  ┌─────────────────────┐                ┌─────────────────────┐ │
│  │ nonce: 5            │                │ nonce: 1            │ │
│  │ balance: 2.5 ETH    │                │ balance: 100 ETH    │ │
│  │ storageRoot: EMPTY  │                │ storageRoot: 0x...  │ │
│  │ codeHash: EMPTY     │                │ codeHash: 0x...     │ │
│  └─────────────────────┘                └─────────────────────┘ │
│                                                                  │
│  nonce = number of txs sent             nonce = contracts       │
│                                         created by this contract│
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Contract Storage

```
┌─────────────────────────────────────────────────────────────────┐
│                    CONTRACT STORAGE                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Storage is a key-value mapping:                                 │
│  uint256 (slot) → uint256 (value)                                │
│                                                                  │
│  contract Example {                                              │
│      uint256 public value;        // Slot 0                      │
│      address public owner;        // Slot 1                      │
│      mapping(address => uint)     // Slot 2 (base)               │
│          public balances;                                        │
│  }                                                               │
│                                                                  │
│  STORAGE LAYOUT:                                                 │
│  ───────────────                                                 │
│  ┌──────────┬────────────────────────────────────────┐          │
│  │  Slot 0  │  value (uint256)                       │          │
│  ├──────────┼────────────────────────────────────────┤          │
│  │  Slot 1  │  owner (address, 20 bytes, right-pad)  │          │
│  ├──────────┼────────────────────────────────────────┤          │
│  │  Slot 2  │  balances mapping base slot            │          │
│  └──────────┴────────────────────────────────────────┘          │
│                                                                  │
│  MAPPING STORAGE:                                                │
│  ────────────────                                                │
│  balances[addr] stored at: keccak256(addr . slot)                │
│                                                                  │
│  Example:                                                        │
│  balances[0xf39F...] at keccak256(0xf39F... || 2)                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 3. Ethereum Virtual Machine (EVM)

### EVM Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    EVM ARCHITECTURE                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                      EVM INSTANCE                        │    │
│  │                                                          │    │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐      │    │
│  │  │    STACK    │  │   MEMORY    │  │   STORAGE   │      │    │
│  │  │ (1024 items)│  │ (volatile)  │  │(persistent) │      │    │
│  │  │   256-bit   │  │  byte array │  │ key-value   │      │    │
│  │  └─────────────┘  └─────────────┘  └─────────────┘      │    │
│  │         │                │                │              │    │
│  │         └────────────────┼────────────────┘              │    │
│  │                          │                               │    │
│  │                          ▼                               │    │
│  │              ┌───────────────────────┐                   │    │
│  │              │    PROGRAM COUNTER    │                   │    │
│  │              │    (current opcode)   │                   │    │
│  │              └───────────────────────┘                   │    │
│  │                          │                               │    │
│  │                          ▼                               │    │
│  │              ┌───────────────────────┐                   │    │
│  │              │       BYTECODE        │                   │    │
│  │              │   (contract code)     │                   │    │
│  │              └───────────────────────┘                   │    │
│  │                                                          │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  CHARACTERISTICS:                                                │
│  • Stack-based (not register-based)                              │
│  • 256-bit word size (optimized for crypto)                      │
│  • Deterministic execution                                       │
│  • Isolated (sandboxed)                                          │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Stack, Memory, and Storage

```
┌─────────────────────────────────────────────────────────────────┐
│              STACK vs MEMORY vs STORAGE                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  STACK                    MEMORY                  STORAGE        │
│  ─────                    ──────                  ───────        │
│                                                                  │
│  ┌─────────┐             ┌─────────┐            ┌─────────┐     │
│  │   TOP   │             │ 0x00    │            │ Slot 0  │     │
│  ├─────────┤             ├─────────┤            ├─────────┤     │
│  │  Item 1 │             │ 0x20    │            │ Slot 1  │     │
│  ├─────────┤             ├─────────┤            ├─────────┤     │
│  │  Item 2 │             │ 0x40    │            │ Slot 2  │     │
│  ├─────────┤             │   ...   │            │   ...   │     │
│  │   ...   │             │ Expands │            │ 2^256   │     │
│  ├─────────┤             │ as      │            │ slots   │     │
│  │Item 1024│             │ needed  │            │possible │     │
│  └─────────┘             └─────────┘            └─────────┘     │
│                                                                  │
│  Lifetime:                Lifetime:              Lifetime:       │
│  Single opcode           Call context           Permanent        │
│                                                                  │
│  Cost:                    Cost:                  Cost:           │
│  FREE                     3 gas/word             20,000 gas      │
│  (operations cost)        (linear expansion)     (cold write)    │
│                                                                  │
│  Access:                  Access:                Access:         │
│  PUSH, POP, DUP          MLOAD, MSTORE          SLOAD, SSTORE   │
│  SWAP                     MSTORE8                                │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Common Opcodes

```
┌─────────────────────────────────────────────────────────────────┐
│                    COMMON EVM OPCODES                            │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  STACK OPERATIONS:                                               │
│  ─────────────────                                               │
│  PUSH1-PUSH32  │ Push N bytes onto stack                         │
│  POP           │ Remove top stack item                           │
│  DUP1-DUP16    │ Duplicate Nth stack item                        │
│  SWAP1-SWAP16  │ Swap top with Nth item                          │
│                                                                  │
│  ARITHMETIC:                                                     │
│  ───────────                                                     │
│  ADD, SUB      │ Addition, subtraction                           │
│  MUL, DIV      │ Multiplication, division                        │
│  MOD, EXP      │ Modulo, exponentiation                          │
│  ADDMOD, MULMOD│ Modular arithmetic                              │
│                                                                  │
│  COMPARISON:                                                     │
│  ───────────                                                     │
│  LT, GT, EQ    │ Less than, greater than, equal                  │
│  ISZERO        │ Check if zero                                   │
│                                                                  │
│  MEMORY:                                                         │
│  ───────                                                         │
│  MLOAD         │ Load 32 bytes from memory                       │
│  MSTORE        │ Store 32 bytes to memory                        │
│  MSTORE8       │ Store 1 byte to memory                          │
│                                                                  │
│  STORAGE:                                                        │
│  ────────                                                        │
│  SLOAD         │ Load from storage                               │
│  SSTORE        │ Store to storage                                │
│                                                                  │
│  CONTROL FLOW:                                                   │
│  ─────────────                                                   │
│  JUMP          │ Jump to position                                │
│  JUMPI         │ Conditional jump                                │
│  JUMPDEST      │ Valid jump destination                          │
│                                                                  │
│  CALLS:                                                          │
│  ──────                                                          │
│  CALL          │ Call another contract                           │
│  DELEGATECALL  │ Call with caller's context                      │
│  STATICCALL    │ Read-only call                                  │
│                                                                  │
│  CONTRACT:                                                       │
│  ─────────                                                       │
│  CREATE        │ Deploy new contract                             │
│  CREATE2       │ Deploy with deterministic address               │
│  SELFDESTRUCT  │ Destroy contract (deprecated)                   │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. Transactions and Gas

### Transaction Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                ETHEREUM TRANSACTION (EIP-1559)                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  {                                                               │
│    type: 2,                    // EIP-1559 transaction           │
│    chainId: 1,                 // Mainnet                        │
│    nonce: 42,                  // Sender's tx count              │
│    maxPriorityFeePerGas: 2e9,  // Tip to validator (2 gwei)      │
│    maxFeePerGas: 100e9,        // Max total fee (100 gwei)       │
│    gasLimit: 21000,            // Max gas units                  │
│    to: "0x...",                // Recipient                      │
│    value: 1e18,                // 1 ETH in wei                   │
│    data: "0x...",              // Calldata (for contracts)       │
│    accessList: [],             // EIP-2930 (optional)            │
│    v, r, s                     // Signature                      │
│  }                                                               │
│                                                                  │
│                                                                  │
│  GAS CALCULATION (EIP-1559):                                     │
│  ───────────────────────────                                     │
│                                                                  │
│  Base Fee: Set by protocol, burned                               │
│  Priority Fee: Tip to validator                                  │
│  Max Fee: Maximum you're willing to pay                          │
│                                                                  │
│  Effective Gas Price = min(maxFeePerGas, baseFee + priorityFee)  │
│  Total Cost = gasUsed × effectiveGasPrice                        │
│  Refund = (gasLimit - gasUsed) × effectiveGasPrice               │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Gas Costs

```
┌─────────────────────────────────────────────────────────────────┐
│                    GAS COSTS                                     │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  OPERATION                          GAS COST                     │
│  ─────────                          ────────                     │
│                                                                  │
│  TRANSACTION BASE:                                               │
│  • Simple ETH transfer              21,000                       │
│  • Contract creation                32,000 + deployment          │
│  • Calldata (zero byte)             4                            │
│  • Calldata (non-zero byte)         16                           │
│                                                                  │
│  STORAGE:                                                        │
│  • SSTORE (zero → non-zero)         20,000 (cold)                │
│  • SSTORE (non-zero → non-zero)     2,900 (warm)                 │
│  • SSTORE (non-zero → zero)         Refund: 4,800                │
│  • SLOAD (cold)                     2,100                        │
│  • SLOAD (warm)                     100                          │
│                                                                  │
│  MEMORY:                                                         │
│  • MLOAD / MSTORE                   3                            │
│  • Memory expansion                 3 per word + quadratic       │
│                                                                  │
│  COMPUTATION:                                                    │
│  • ADD, SUB, NOT, etc.              3                            │
│  • MUL, DIV                         5                            │
│  • KECCAK256                        30 + 6 per word              │
│                                                                  │
│  CALLS:                                                          │
│  • CALL (cold address)              2,600                        │
│  • CALL (warm address)              100                          │
│  • CALL with value                  +9,000                       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Transaction Lifecycle

```
┌─────────────────────────────────────────────────────────────────┐
│              TRANSACTION LIFECYCLE                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  1. CREATION                                                     │
│     User creates and signs transaction                           │
│     ────────────────────────────────                             │
│     └──▶ Transaction enters MEMPOOL                              │
│                                                                  │
│  2. MEMPOOL                                                      │
│     Transaction waits in public mempool                          │
│     ─────────────────────────────────                            │
│     └──▶ Validators select transactions                          │
│     └──▶ (MEV searchers watching 👀)                             │
│                                                                  │
│  3. BLOCK INCLUSION                                              │
│     Validator includes tx in block                               │
│     ───────────────────────────────                              │
│     └──▶ Block proposed to network                               │
│                                                                  │
│  4. EXECUTION                                                    │
│     All nodes execute transaction                                │
│     ─────────────────────────────                                │
│     └──▶ State changes applied                                   │
│     └──▶ Gas consumed                                            │
│     └──▶ Events emitted                                          │
│                                                                  │
│  5. CONFIRMATION                                                 │
│     Block added to chain                                         │
│     ────────────────────                                         │
│     └──▶ 1 confirmation (included)                               │
│     └──▶ 12 confirmations (safe)                                 │
│     └──▶ 64 confirmations (finalized)                            │
│                                                                  │
│                                                                  │
│  POSSIBLE OUTCOMES:                                              │
│  ─────────────────                                               │
│  ✓ Success: State changed, gas used                              │
│  ✗ Revert: State unchanged, gas used up to revert                │
│  ✗ Out of gas: State unchanged, all gas consumed                 │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Block Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                    ETHEREUM BLOCK                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    BLOCK HEADER                          │    │
│  ├─────────────────────────────────────────────────────────┤    │
│  │  parentHash        │ Hash of parent block                │    │
│  │  stateRoot         │ Root of state trie                  │    │
│  │  transactionsRoot  │ Root of transactions trie           │    │
│  │  receiptsRoot      │ Root of receipts trie               │    │
│  │  logsBloom         │ Bloom filter for logs               │    │
│  │  number            │ Block height                        │    │
│  │  gasLimit          │ Max gas for block                   │    │
│  │  gasUsed           │ Actual gas consumed                 │    │
│  │  timestamp         │ Unix timestamp                      │    │
│  │  baseFeePerGas     │ EIP-1559 base fee                   │    │
│  │  withdrawalsRoot   │ Validator withdrawals (post-merge)  │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    BLOCK BODY                            │    │
│  ├─────────────────────────────────────────────────────────┤    │
│  │  transactions[]    │ List of transactions                │    │
│  │  withdrawals[]     │ Validator withdrawals               │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                  │
│  BLOCK PARAMETERS:                                               │
│  ─────────────────                                               │
│  • Target: 15 million gas                                        │
│  • Max: 30 million gas                                           │
│  • Time: ~12 seconds                                             │
│  • Size: ~100-200 KB typical                                     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 6. Code Examples

### Reading Blockchain Data

```javascript
const { ethers } = require('ethers');

async function exploreEthereum() {
    const provider = new ethers.JsonRpcProvider("https://eth.llamarpc.com");
    
    // Get latest block
    const block = await provider.getBlock("latest");
    console.log("Block Number:", block.number);
    console.log("Block Hash:", block.hash);
    console.log("Gas Used:", block.gasUsed.toString());
    console.log("Base Fee:", ethers.formatUnits(block.baseFeePerGas, "gwei"), "gwei");
    console.log("Transactions:", block.transactions.length);
    
    // Get account state
    const address = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"; // vitalik.eth
    const balance = await provider.getBalance(address);
    console.log("\nBalance:", ethers.formatEther(balance), "ETH");
    
    const nonce = await provider.getTransactionCount(address);
    console.log("Nonce:", nonce);
    
    const code = await provider.getCode(address);
    console.log("Is Contract:", code !== "0x");
    
    // Get transaction
    const tx = await provider.getTransaction(block.transactions[0]);
    console.log("\nFirst Transaction:");
    console.log("From:", tx.from);
    console.log("To:", tx.to);
    console.log("Value:", ethers.formatEther(tx.value), "ETH");
    
    // Get receipt
    const receipt = await provider.getTransactionReceipt(tx.hash);
    console.log("Status:", receipt.status === 1 ? "Success" : "Failed");
    console.log("Gas Used:", receipt.gasUsed.toString());
}

exploreEthereum();
```

### Reading Contract Storage

```javascript
const { ethers } = require('ethers');

async function readStorage() {
    const provider = new ethers.JsonRpcProvider("https://eth.llamarpc.com");
    
    // USDC contract
    const usdcAddress = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48";
    
    // Read storage slot 0 (usually owner or important state)
    const slot0 = await provider.getStorage(usdcAddress, 0);
    console.log("Slot 0:", slot0);
    
    // Read mapping value
    // balances mapping at slot 9 for USDC
    // balances[address] at keccak256(address || slot)
    const userAddress = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045";
    const mappingSlot = 9;
    
    const storageKey = ethers.keccak256(
        ethers.AbiCoder.defaultAbiCoder().encode(
            ["address", "uint256"],
            [userAddress, mappingSlot]
        )
    );
    
    const balance = await provider.getStorage(usdcAddress, storageKey);
    console.log("Balance (raw):", balance);
    console.log("Balance:", parseInt(balance, 16) / 1e6, "USDC");
}
```

---

## Self-Check Questions

1. What are the differences between EOA and contract accounts?
2. How is contract storage organized and accessed?
3. What is the EVM stack depth limit?
4. How does EIP-1559 change gas pricing?
5. What's the difference between CALL and DELEGATECALL?
6. How is a contract's address determined?

---

**Next: [Solidity Basics](../../02-smart-contracts/solidity-basics/solidity_basics_guide.md)**
