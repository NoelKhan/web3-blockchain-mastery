# Consensus Mechanisms

> How blockchains agree on truth

## Why Consensus?

Without a central authority, distributed nodes need a way to agree on:

- Which transactions are valid
- The order of transactions
- The current state

## Proof of Work (PoW)

```
┌────────────────────────────────────────────────────────────────┐
│                    PROOF OF WORK                                │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Miners compete to find valid block hash                       │
│                                                                 │
│  Block Data:                                                    │
│  ┌────────────────────────────────────────────────────────┐    │
│  │ Previous Hash: 0x000abc...                              │    │
│  │ Transactions: [tx1, tx2, tx3...]                       │    │
│  │ Timestamp: 1704067200                                   │    │
│  │ Nonce: ???                                              │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                 │
│  Goal: Find nonce where:                                        │
│  hash(block + nonce) < target                                  │
│                                                                 │
│  Example (simplified):                                          │
│  Target: 0x0000ffff...  (leading zeros required)               │
│                                                                 │
│  Nonce 1: hash = 0x7a3f... ❌ (too high)                       │
│  Nonce 2: hash = 0x9b2e... ❌ (too high)                       │
│  ...                                                            │
│  Nonce 47382: hash = 0x0000a3f... ✅ (below target!)           │
│                                                                 │
│  First miner to find valid nonce wins block reward             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### PoW Properties

| Property | Description |
|----------|-------------|
| **Security** | 51% attack requires controlling majority of hashpower |
| **Energy** | Very high (Bitcoin: ~100 TWh/year) |
| **Decentralization** | Anyone can mine, but pools dominate |
| **Finality** | Probabilistic (6 confirmations ≈ 1 hour) |
| **Examples** | Bitcoin, Litecoin, Dogecoin |

## Proof of Stake (PoS)

```
┌────────────────────────────────────────────────────────────────┐
│                    PROOF OF STAKE                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Validators stake tokens as collateral                         │
│                                                                 │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐           │
│  │Validator│  │Validator│  │Validator│  │Validator│           │
│  │  32 ETH │  │  32 ETH │  │  64 ETH │  │ 128 ETH │           │
│  │   3.1%  │  │   3.1%  │  │   6.2%  │  │  12.5%  │           │
│  └────┬────┘  └────┬────┘  └────┬────┘  └────┬────┘           │
│       │            │            │            │                  │
│       └────────────┴────────────┴────────────┘                  │
│                         │                                       │
│                         ▼                                       │
│              ┌─────────────────────┐                           │
│              │  Random Selection   │                           │
│              │  (weighted by stake)│                           │
│              └─────────────────────┘                           │
│                         │                                       │
│                         ▼                                       │
│              Proposer creates block                            │
│              Attesters vote on validity                        │
│              2/3 agreement = finalized                         │
│                                                                 │
│  Slashing: Malicious validators lose stake                     │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Ethereum PoS (Casper)

```
┌────────────────────────────────────────────────────────────────┐
│                   ETHEREUM POS TIMELINE                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  SLOT (12 seconds)                                              │
│  └── 1 block proposed                                          │
│                                                                 │
│  EPOCH (32 slots = 6.4 minutes)                                │
│  └── All validators attest once                                │
│  └── Finality checkpoint                                       │
│                                                                 │
│  Slot 0  │ Slot 1  │ Slot 2  │ ... │ Slot 31  │                │
│  Block   │ Block   │ Block   │     │ Block    │                │
│  Propose │ Propose │ Propose │     │ Propose  │                │
│  Attest  │ Attest  │ Attest  │     │ Attest   │                │
│                                     │                           │
│  ◄──────────── 1 Epoch ────────────►│                          │
│                                                                 │
│  Finality: 2 epochs (12.8 minutes)                             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### PoS Properties

| Property | Description |
|----------|-------------|
| **Security** | 51% attack requires controlling 51% of staked tokens |
| **Energy** | Very low (~99.95% less than PoW) |
| **Decentralization** | Easier to participate (32 ETH minimum) |
| **Finality** | Deterministic (~13 minutes) |
| **Examples** | Ethereum, Solana, Cardano, Polkadot |

## Other Consensus Mechanisms

### Delegated Proof of Stake (DPoS)

```
Users vote for delegates → Top N delegates produce blocks
Examples: EOS, TRON, BitShares

Pros: Fast, scalable
Cons: More centralized
```

### Proof of Authority (PoA)

```
Known validators (companies/organizations)
Examples: VeChain, private Ethereum networks

Pros: Very fast, efficient
Cons: Centralized, requires trust
```

### Proof of History (Solana)

```
Cryptographic clock for ordering
Combined with PoS for consensus
Example: Solana

Pros: Very high throughput
Cons: Hardware requirements
```

## Comparison

```
┌────────────────────────────────────────────────────────────────┐
│                  CONSENSUS COMPARISON                           │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Mechanism    │ TPS      │ Finality  │ Energy │ Decentral.     │
│  ──────────────────────────────────────────────────────────────│
│  PoW (BTC)    │ 7        │ ~60 min   │ High   │ High           │
│  PoS (ETH)    │ 15-30    │ ~13 min   │ Low    │ High           │
│  DPoS (EOS)   │ 4000     │ ~3 sec    │ Low    │ Medium         │
│  PoA          │ 1000+    │ ~5 sec    │ Low    │ Low            │
│  Solana       │ 65000    │ ~0.4 sec  │ Medium │ Medium         │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Attack Vectors

### 51% Attack

- Control majority of hashpower (PoW) or stake (PoS)
- Can double-spend, censor transactions
- Very expensive on large networks

### Long-Range Attack (PoS)

- Attacker creates alternative history from genesis
- Mitigated by checkpoints, weak subjectivity

### Nothing-at-Stake (PoS)

- Validators vote on multiple forks (free)
- Mitigated by slashing conditions

### Selfish Mining (PoW)

- Withhold blocks to gain advantage
- Partially mitigated by protocol rules

## Resources

- [Ethereum Consensus Spec](https://github.com/ethereum/consensus-specs)
- [Bitcoin Whitepaper](https://bitcoin.org/bitcoin.pdf)
- [Casper FFG Paper](https://arxiv.org/abs/1710.09437)
