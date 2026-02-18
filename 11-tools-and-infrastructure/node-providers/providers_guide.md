# Node Providers Guide

> Connecting to blockchain networks

## Why Use Node Providers?

Running your own node requires:

- Powerful hardware (1TB+ SSD, 16GB+ RAM)
- Continuous uptime
- Sync time (days to weeks)
- Maintenance

Providers offer instant, scalable access.

## Alchemy

### Setup

```typescript
// Install
// npm install alchemy-sdk

import { Alchemy, Network } from "alchemy-sdk";

const alchemy = new Alchemy({
  apiKey: process.env.ALCHEMY_API_KEY,
  network: Network.ETH_MAINNET,
});

// Get latest block
const block = await alchemy.core.getBlockNumber();
console.log("Latest block:", block);

// Get balance
const balance = await alchemy.core.getBalance("0x...");
console.log("Balance:", balance);

// Get token balances
const balances = await alchemy.core.getTokenBalances("0x...");
console.log("Token balances:", balances);
```

### Enhanced APIs

```typescript
// NFT API
const nfts = await alchemy.nft.getNftsForOwner("0x...");

// Transfers
const transfers = await alchemy.core.getAssetTransfers({
  fromBlock: "0x0",
  toBlock: "latest",
  toAddress: "0x...",
  category: ["erc20", "erc721"],
});

// Webhooks (real-time notifications)
// Configure in dashboard
```

### Pricing

| Plan | Requests/month | Price |
|------|---------------|-------|
| Free | 300M compute units | $0 |
| Growth | 400M+ | $49/mo |
| Scale | Custom | Custom |

## Infura

### Setup

```typescript
import { ethers } from "ethers";

const provider = new ethers.JsonRpcProvider(
  `https://mainnet.infura.io/v3/${process.env.INFURA_API_KEY}`
);

// Get block
const block = await provider.getBlock("latest");

// Send transaction
const wallet = new ethers.Wallet(PRIVATE_KEY, provider);
const tx = await wallet.sendTransaction({
  to: "0x...",
  value: ethers.parseEther("0.1"),
});
```

### Networks

```
Mainnet:   https://mainnet.infura.io/v3/API_KEY
Sepolia:   https://sepolia.infura.io/v3/API_KEY
Polygon:   https://polygon-mainnet.infura.io/v3/API_KEY
Arbitrum:  https://arbitrum-mainnet.infura.io/v3/API_KEY
Optimism:  https://optimism-mainnet.infura.io/v3/API_KEY
```

## QuickNode

### Setup

```typescript
const provider = new ethers.JsonRpcProvider(
  "https://your-endpoint.quiknode.pro/api-key/"
);

// WebSocket support
const wsProvider = new ethers.WebSocketProvider(
  "wss://your-endpoint.quiknode.pro/api-key/"
);

// Subscribe to new blocks
wsProvider.on("block", (blockNumber) => {
  console.log("New block:", blockNumber);
});
```

### Add-ons

- Token API
- NFT API  
- DeFi data
- GraphQL

## Comparison

```
┌────────────────────────────────────────────────────────────────┐
│                   PROVIDER COMPARISON                           │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Provider   │ Free Tier  │ Networks │ Special Features         │
│  ──────────────────────────────────────────────────────────────│
│  Alchemy    │ Generous   │ 40+      │ Enhanced APIs, Webhooks  │
│  Infura     │ Limited    │ 15+      │ IPFS, Palm               │
│  QuickNode  │ Limited    │ 30+      │ Add-ons marketplace      │
│  Ankr       │ Good       │ 40+      │ Multi-chain RPC          │
│  Chainstack │ Limited    │ 20+      │ Dedicated nodes          │
│                                                                 │
│  Recommendation:                                                │
│  • Development: Alchemy (best free tier)                       │
│  • Production: Mix providers for redundancy                    │
│  • High volume: Dedicated nodes                                │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Multi-Provider Setup

```typescript
import { ethers, FallbackProvider } from "ethers";

// Create fallback provider for reliability
const provider = new FallbackProvider([
  {
    provider: new ethers.JsonRpcProvider(ALCHEMY_URL),
    priority: 1,
    weight: 2,
    stallTimeout: 2000,
  },
  {
    provider: new ethers.JsonRpcProvider(INFURA_URL),
    priority: 2,
    weight: 1,
    stallTimeout: 2000,
  },
  {
    provider: new ethers.JsonRpcProvider(QUICKNODE_URL),
    priority: 2,
    weight: 1,
    stallTimeout: 2000,
  },
]);

// Provider will automatically failover
const block = await provider.getBlockNumber();
```

## Rate Limiting & Caching

```typescript
import pLimit from "p-limit";
import NodeCache from "node-cache";

// Rate limit requests
const limit = pLimit(10); // Max 10 concurrent

async function getBalanceRateLimited(address: string) {
  return limit(() => provider.getBalance(address));
}

// Cache responses
const cache = new NodeCache({ stdTTL: 60 }); // 60 second TTL

async function getBalanceCached(address: string) {
  const cached = cache.get(address);
  if (cached) return cached;
  
  const balance = await provider.getBalance(address);
  cache.set(address, balance);
  return balance;
}
```

## Self-Hosted Options

### Geth (Ethereum)

```bash
# Full node
geth --http --http.api eth,web3,net

# Archive node (historical state)
geth --gcmode archive --http
```

### Erigon (Faster)

```bash
# Much faster sync, less storage
erigon --http --http.api eth,web3,net
```

### Reth (Rust)

```bash
# New, very fast
reth node --http
```

## Best Practices

```
┌────────────────────────────────────────────────────────────────┐
│                   BEST PRACTICES                                │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. USE MULTIPLE PROVIDERS                                      │
│     • Fallback for reliability                                 │
│     • Compare responses for security                           │
│                                                                 │
│  2. CACHE AGGRESSIVELY                                          │
│     • Block data (immutable after finality)                    │
│     • Contract code                                             │
│     • Historical state                                          │
│                                                                 │
│  3. BATCH REQUESTS                                              │
│     • Use multicall for multiple reads                         │
│     • Batch RPC calls when possible                            │
│                                                                 │
│  4. HANDLE ERRORS                                               │
│     • Retry with backoff                                       │
│     • Fallback to other providers                              │
│                                                                 │
│  5. MONITOR USAGE                                               │
│     • Set up alerts for quota limits                           │
│     • Track costs                                               │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```
