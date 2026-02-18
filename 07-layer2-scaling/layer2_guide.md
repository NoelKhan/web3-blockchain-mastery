# Layer 2 Scaling Solutions

> Understanding rollups, bridges, and scaling Ethereum

## Why Layer 2?

```
┌────────────────────────────────────────────────────────────────┐
│                 THE SCALABILITY TRILEMMA                        │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│              Decentralization                                   │
│                   /\                                            │
│                  /  \                                           │
│                 /    \                                          │
│                /  ⚡  \     ← Ethereum L1 optimizes for         │
│               /        \       security & decentralization      │
│              /──────────\                                       │
│           Security    Scalability                               │
│                                                                 │
│   Layer 2 solutions inherit L1 security while adding           │
│   scalability through off-chain execution                       │
│                                                                 │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│                      L1 vs L2 COMPARISON                        │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Metric            │ Ethereum L1   │ Optimistic    │ ZK Rollup │
│  ─────────────────────────────────────────────────────────────  │
│  TPS               │ ~15           │ ~2,000        │ ~2,000+   │
│  Tx Cost           │ $5-50         │ $0.10-1.00    │ $0.05-0.50│
│  Finality          │ ~15 min       │ 7 days*       │ ~1 hour   │
│  Security          │ Native        │ Fraud proofs  │ ZK proofs │
│  EVM Compatible    │ ✓             │ ✓             │ Varies    │
│                                                                 │
│  * Optimistic has instant "soft" finality, 7-day challenge     │
│    period only affects L1 withdrawals                           │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## Rollup Architecture

### How Rollups Work

```
┌────────────────────────────────────────────────────────────────┐
│                    ROLLUP ARCHITECTURE                          │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  LAYER 2 (Off-chain)                                            │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐  ┌─────┐           │   │
│  │  │Tx 1 │  │Tx 2 │  │Tx 3 │  │Tx 4 │  │Tx 5 │  ...      │   │
│  │  └──┬──┘  └──┬──┘  └──┬──┘  └──┬──┘  └──┬──┘           │   │
│  │     └────────┴────────┴────────┴────────┘               │   │
│  │                       │                                  │   │
│  │               ┌───────▼───────┐                          │   │
│  │               │   Sequencer   │                          │   │
│  │               │  (orders txs) │                          │   │
│  │               └───────┬───────┘                          │   │
│  │                       │                                  │   │
│  │               ┌───────▼───────┐                          │   │
│  │               │   Compress    │                          │   │
│  │               │ & Batch Txs   │                          │   │
│  │               └───────┬───────┘                          │   │
│  └───────────────────────┼─────────────────────────────────┘   │
│                          │                                      │
│  ════════════════════════╪══════════════════════════════════   │
│                          │                                      │
│  LAYER 1 (Ethereum)      ▼                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Rollup Contract                                         │   │
│  │  ┌──────────────┐  ┌──────────────┐                     │   │
│  │  │ State Root   │  │ Tx Data      │                     │   │
│  │  │ (commitment) │  │ (calldata)   │                     │   │
│  │  └──────────────┘  └──────────────┘                     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Data Availability

All transaction data is posted to L1, ensuring anyone can:
1. Reconstruct the L2 state
2. Verify correctness
3. Exit to L1 if needed

---

## Optimistic Rollups

### How They Work

```
┌────────────────────────────────────────────────────────────────┐
│                  OPTIMISTIC ROLLUP FLOW                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. SUBMIT                                                      │
│     Sequencer posts batch + new state root                      │
│     "I claim this state root is correct"                        │
│                                                                 │
│  2. CHALLENGE PERIOD (7 days)                                   │
│     Anyone can submit fraud proof if state is invalid           │
│                                                                 │
│     ┌─────────────────────────────────────────────────────┐    │
│     │ Day 0          Day 3          Day 7                 │    │
│     │   ├──────────────┼──────────────┤                   │    │
│     │   │              │              │                   │    │
│     │ Submit      Challenge?       Finalized             │    │
│     │              ▼                 ▼                    │    │
│     │         Fraud Proof       Withdrawals              │    │
│     │         → Slash            Enabled                 │    │
│     └─────────────────────────────────────────────────────┘    │
│                                                                 │
│  3. FINALIZE                                                    │
│     If no valid fraud proof, state is accepted                  │
│     Users can withdraw to L1                                    │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Fraud Proofs

```
If sequencer posts invalid state:

1. Challenger identifies invalid state transition
2. Challenger posts fraud proof to L1
3. L1 contract re-executes disputed tx
4. If invalid: sequencer slashed, state rolled back
5. If valid: challenger loses bond
```

### Major Optimistic Rollups

#### Optimism

```bash
# Add Optimism to wallet
Network Name: Optimism
RPC URL: https://mainnet.optimism.io
Chain ID: 10
Symbol: ETH
Block Explorer: https://optimistic.etherscan.io
```

```typescript
// Connect to Optimism
const provider = new ethers.JsonRpcProvider('https://mainnet.optimism.io');

// Bridge ETH to Optimism (official bridge)
// https://app.optimism.io/bridge
```

#### Arbitrum

```bash
# Add Arbitrum to wallet
Network Name: Arbitrum One
RPC URL: https://arb1.arbitrum.io/rpc
Chain ID: 42161
Symbol: ETH
Block Explorer: https://arbiscan.io
```

```typescript
// Connect to Arbitrum
const provider = new ethers.JsonRpcProvider('https://arb1.arbitrum.io/rpc');

// Arbitrum has Nitro upgrade with better compression
// Lower fees than original Arbitrum
```

---

## ZK Rollups

### How They Work

```
┌────────────────────────────────────────────────────────────────┐
│                     ZK ROLLUP FLOW                              │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. EXECUTE                                                     │
│     Execute transactions off-chain                              │
│     ┌─────────────────────────────────────────────┐            │
│     │  Tx 1, Tx 2, Tx 3, ... Tx N                 │            │
│     │            │                                 │            │
│     │     Execute all txs                          │            │
│     │            │                                 │            │
│     │     New State Root                           │            │
│     └─────────────────────────────────────────────┘            │
│                                                                 │
│  2. PROVE                                                       │
│     Generate cryptographic proof of valid execution             │
│     ┌─────────────────────────────────────────────┐            │
│     │                                              │            │
│     │  ZK Circuit (Prover)                         │            │
│     │       │                                      │            │
│     │       ▼                                      │            │
│     │  Validity Proof (small, ~256 bytes)          │            │
│     │                                              │            │
│     └─────────────────────────────────────────────┘            │
│                                                                 │
│  3. VERIFY                                                      │
│     L1 contract verifies proof (cheap: ~200k gas)               │
│     ┌─────────────────────────────────────────────┐            │
│     │                                              │            │
│     │  verifyProof(proof, publicInputs) → true     │            │
│     │                                              │            │
│     │  If valid: Accept new state immediately      │            │
│     │                                              │            │
│     └─────────────────────────────────────────────┘            │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### ZK Proof Types

```
┌────────────────────────────────────────────────────────────────┐
│                    ZK PROOF COMPARISON                          │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Type        │ Proof Size │ Verify Time │ Trusted Setup         │
│  ──────────────────────────────────────────────────────────────│
│  SNARKs      │ ~288 bytes │ Fast        │ Yes (ceremony)        │
│  STARKs      │ ~50 KB     │ Medium      │ No                    │
│  PLONKs      │ ~400 bytes │ Fast        │ Universal             │
│                                                                 │
│  SNARKs: Used by zkSync, Polygon zkEVM                         │
│  STARKs: Used by StarkNet (quantum-resistant)                  │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Major ZK Rollups

#### zkSync Era

```bash
# Add zkSync Era to wallet
Network Name: zkSync Era Mainnet
RPC URL: https://mainnet.era.zksync.io
Chain ID: 324
Symbol: ETH
Block Explorer: https://explorer.zksync.io
```

```typescript
// zkSync specific imports
import { Provider, Wallet } from 'zksync-ethers';

// Connect to zkSync
const provider = new Provider('https://mainnet.era.zksync.io');
const wallet = new Wallet('private_key', provider);

// zkSync has native account abstraction
// Paymaster can pay gas fees in any token
```

#### StarkNet

```bash
# StarkNet uses different address format
# Account abstraction is native
# Cairo language (not Solidity)
```

```typescript
// StarkNet uses starknet.js
import { Provider, Account } from 'starknet';

const provider = new Provider({ 
  sequencer: { network: 'mainnet-alpha' } 
});

// StarkNet contracts are written in Cairo
// Different ABI format
```

#### Polygon zkEVM

```bash
# Add Polygon zkEVM to wallet
Network Name: Polygon zkEVM
RPC URL: https://zkevm-rpc.com
Chain ID: 1101
Symbol: ETH
Block Explorer: https://zkevm.polygonscan.com
```

---

## Bridges

### How Bridges Work

```
┌────────────────────────────────────────────────────────────────┐
│                     BRIDGE ARCHITECTURE                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  LOCK & MINT (Native Bridge)                                    │
│  ─────────────────────────────                                  │
│                                                                 │
│  L1 (Ethereum)                L2 (Rollup)                       │
│  ┌──────────────┐            ┌──────────────┐                  │
│  │              │            │              │                  │
│  │  Lock ETH    │───────────►│  Mint wETH   │                  │
│  │  in Bridge   │            │  to user     │                  │
│  │              │            │              │                  │
│  └──────────────┘            └──────────────┘                  │
│                                                                 │
│  To withdraw (L2 → L1):                                         │
│  1. Burn wETH on L2                                             │
│  2. Wait for finality (challenge period / proof)                │
│  3. Unlock ETH on L1                                            │
│                                                                 │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━   │
│                                                                 │
│  LIQUIDITY BRIDGE (Fast Bridge)                                 │
│  ──────────────────────────────                                 │
│                                                                 │
│  L1 (Ethereum)                L2 (Rollup)                       │
│  ┌──────────────┐            ┌──────────────┐                  │
│  │              │            │              │                  │
│  │  Send ETH to │───────────►│  LP sends    │                  │
│  │  LP address  │            │  ETH to user │                  │
│  │              │            │  immediately │                  │
│  └──────────────┘            └──────────────┘                  │
│                                                                 │
│  LP takes finality risk for a fee                              │
│  Examples: Hop, Across, Stargate                               │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Bridge Code Example

```typescript
// Using official Optimism bridge
import { CrossChainMessenger, MessageStatus } from '@eth-optimism/sdk';

const messenger = new CrossChainMessenger({
  l1ChainId: 1,
  l2ChainId: 10,
  l1SignerOrProvider: l1Signer,
  l2SignerOrProvider: l2Signer,
});

// Deposit ETH to L2
const depositTx = await messenger.depositETH(ethers.parseEther('0.1'));
await depositTx.wait();

// Wait for L2 confirmation
await messenger.waitForMessageStatus(
  depositTx.hash,
  MessageStatus.RELAYED
);

// Withdraw from L2 to L1
const withdrawTx = await messenger.withdrawETH(ethers.parseEther('0.1'));
await withdrawTx.wait();

// Wait 7 days, then finalize
await messenger.finalizeMessage(withdrawTx);
```

---

## Developing for L2

### Multi-chain Setup

```typescript
// hardhat.config.ts
const config: HardhatUserConfig = {
  networks: {
    // L1
    mainnet: {
      url: process.env.MAINNET_RPC,
      accounts: [process.env.PRIVATE_KEY!],
    },
    // Optimistic Rollups
    optimism: {
      url: 'https://mainnet.optimism.io',
      accounts: [process.env.PRIVATE_KEY!],
    },
    arbitrum: {
      url: 'https://arb1.arbitrum.io/rpc',
      accounts: [process.env.PRIVATE_KEY!],
    },
    // ZK Rollups
    zksync: {
      url: 'https://mainnet.era.zksync.io',
      accounts: [process.env.PRIVATE_KEY!],
    },
    polygonZkEvm: {
      url: 'https://zkevm-rpc.com',
      accounts: [process.env.PRIVATE_KEY!],
    },
  },
};
```

### L2 Considerations

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract L2Aware {
    // block.number behaves differently on L2s
    // Arbitrum: L2 block number (faster than L1)
    // Optimism: L1 block number
    
    // Use block.timestamp for time-based logic
    // It's consistent across L1 and L2
    
    // Gas is cheaper on L2, but storage still expensive
    // Calldata is very cheap on L2 (key optimization target)
    
    // Some opcodes behave differently:
    // - DIFFICULTY/PREVRANDAO might not be available
    // - BLOCKHASH limited history
    
    function getTimestamp() external view returns (uint256) {
        return block.timestamp; // Works everywhere
    }
}
```

---

## Comparison Table

```
┌────────────────────────────────────────────────────────────────┐
│                    L2 COMPARISON (2024)                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Chain         │ Type       │ TVL      │ TPS    │ Avg Tx Cost  │
│  ──────────────────────────────────────────────────────────────│
│  Arbitrum One  │ Optimistic │ ~$3B     │ ~1,000 │ $0.10-0.50   │
│  Optimism      │ Optimistic │ ~$800M   │ ~500   │ $0.10-0.50   │
│  Base          │ Optimistic │ ~$500M   │ ~500   │ $0.05-0.20   │
│  zkSync Era    │ ZK-SNARK   │ ~$150M   │ ~200   │ $0.10-0.30   │
│  Polygon zkEVM │ ZK-SNARK   │ ~$40M    │ ~100   │ $0.02-0.10   │
│  StarkNet      │ ZK-STARK   │ ~$100M   │ ~50    │ $0.05-0.20   │
│                                                                 │
│  Notes:                                                         │
│  • Arbitrum: Most TVL, largest ecosystem                       │
│  • Optimism: OP Stack, Superchain vision                       │
│  • Base: Coinbase L2, consumer focused                         │
│  • zkSync: Native AA, paymaster support                        │
│  • StarkNet: Cairo lang, STARK proofs                          │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## Resources

### Official Docs

- [Optimism Docs](https://docs.optimism.io/)
- [Arbitrum Docs](https://docs.arbitrum.io/)
- [zkSync Docs](https://docs.zksync.io/)
- [StarkNet Docs](https://docs.starknet.io/)

### Tools

- [L2Beat](https://l2beat.com/) - L2 TVL and risk analysis
- [l2fees.info](https://l2fees.info/) - Compare L2 fees
- [Chainlist](https://chainlist.org/) - Add networks to wallet

---

## Self-Check Questions

1. What's the main difference between optimistic and ZK rollups?
2. Why do optimistic rollups have a 7-day withdrawal period?
3. How do rollups inherit Ethereum's security?
4. What is the role of the sequencer?
5. Why is calldata cheaper on L2 than L1?
