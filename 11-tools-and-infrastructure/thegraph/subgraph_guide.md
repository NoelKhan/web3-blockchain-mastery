# The Graph: Indexing Blockchain Data

> Query blockchain data like a database

## Why The Graph?

Reading blockchain data directly is slow and expensive. The Graph indexes events and makes them queryable via GraphQL.

```
┌────────────────────────────────────────────────────────────────┐
│                    THE GRAPH FLOW                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Blockchain                                                     │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Event: Transfer(from, to, value)                        │   │
│  │  Event: Approval(owner, spender, value)                  │   │
│  │  Event: Swap(sender, amount0In, amount1Out, ...)        │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                      │
│                          ▼                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  SUBGRAPH                                                │   │
│  │  • Listens for events                                    │   │
│  │  • Transforms data                                       │   │
│  │  • Stores in database                                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                          │                                      │
│                          ▼                                      │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  GRAPHQL API                                             │   │
│  │  query { transfers(first: 10) { from to value } }       │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Create a Subgraph

### 1. Install Graph CLI

```bash
npm install -g @graphprotocol/graph-cli
```

### 2. Initialize Subgraph

```bash
graph init my-subgraph
# Select: ethereum
# Enter contract address
# Select network
```

### 3. Schema (schema.graphql)

```graphql
# Define entities (like database tables)

type Token @entity {
  id: ID!  # Contract address
  name: String!
  symbol: String!
  decimals: Int!
  totalSupply: BigInt!
  holders: [TokenHolder!]! @derivedFrom(field: "token")
  transfers: [Transfer!]! @derivedFrom(field: "token")
}

type TokenHolder @entity {
  id: ID!  # address-tokenAddress
  address: Bytes!
  token: Token!
  balance: BigInt!
  transferCount: Int!
}

type Transfer @entity {
  id: ID!  # txHash-logIndex
  token: Token!
  from: Bytes!
  to: Bytes!
  value: BigInt!
  timestamp: BigInt!
  blockNumber: BigInt!
  transactionHash: Bytes!
}

type DailyVolume @entity {
  id: ID!  # date string
  token: Token!
  date: Int!
  volume: BigInt!
  txCount: Int!
}
```

### 4. Subgraph Manifest (subgraph.yaml)

```yaml
specVersion: 0.0.5
schema:
  file: ./schema.graphql
dataSources:
  - kind: ethereum
    name: MyToken
    network: mainnet
    source:
      address: "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
      abi: ERC20
      startBlock: 6082465
    mapping:
      kind: ethereum/events
      apiVersion: 0.0.7
      language: wasm/assemblyscript
      entities:
        - Token
        - Transfer
        - TokenHolder
      abis:
        - name: ERC20
          file: ./abis/ERC20.json
      eventHandlers:
        - event: Transfer(indexed address,indexed address,uint256)
          handler: handleTransfer
        - event: Approval(indexed address,indexed address,uint256)
          handler: handleApproval
      file: ./src/mapping.ts
```

### 5. Mappings (src/mapping.ts)

```typescript
import { 
  Transfer as TransferEvent,
  Approval as ApprovalEvent 
} from "../generated/ERC20/ERC20";
import { 
  Token, 
  Transfer, 
  TokenHolder,
  DailyVolume 
} from "../generated/schema";
import { BigInt, Address, Bytes } from "@graphprotocol/graph-ts";

// Constants
let ZERO_BI = BigInt.fromI32(0);
let ONE_BI = BigInt.fromI32(1);

export function handleTransfer(event: TransferEvent): void {
  // Get or create token
  let token = Token.load(event.address.toHexString());
  if (token == null) {
    token = new Token(event.address.toHexString());
    token.name = "USDC";  // Could call contract for this
    token.symbol = "USDC";
    token.decimals = 6;
    token.totalSupply = ZERO_BI;
  }
  
  // Create transfer entity
  let transferId = event.transaction.hash.toHexString() + "-" + event.logIndex.toString();
  let transfer = new Transfer(transferId);
  transfer.token = token.id;
  transfer.from = event.params.from;
  transfer.to = event.params.to;
  transfer.value = event.params.value;
  transfer.timestamp = event.block.timestamp;
  transfer.blockNumber = event.block.number;
  transfer.transactionHash = event.transaction.hash;
  transfer.save();
  
  // Update sender balance
  if (event.params.from.toHexString() != "0x0000000000000000000000000000000000000000") {
    let fromHolder = getOrCreateHolder(event.params.from, event.address);
    fromHolder.balance = fromHolder.balance.minus(event.params.value);
    fromHolder.transferCount = fromHolder.transferCount + 1;
    fromHolder.save();
  }
  
  // Update recipient balance
  let toHolder = getOrCreateHolder(event.params.to, event.address);
  toHolder.balance = toHolder.balance.plus(event.params.value);
  toHolder.transferCount = toHolder.transferCount + 1;
  toHolder.save();
  
  // Update daily volume
  let dayId = event.block.timestamp.toI32() / 86400;
  let dailyVolumeId = token.id + "-" + dayId.toString();
  let dailyVolume = DailyVolume.load(dailyVolumeId);
  if (dailyVolume == null) {
    dailyVolume = new DailyVolume(dailyVolumeId);
    dailyVolume.token = token.id;
    dailyVolume.date = dayId;
    dailyVolume.volume = ZERO_BI;
    dailyVolume.txCount = 0;
  }
  dailyVolume.volume = dailyVolume.volume.plus(event.params.value);
  dailyVolume.txCount = dailyVolume.txCount + 1;
  dailyVolume.save();
  
  token.save();
}

function getOrCreateHolder(address: Address, tokenAddress: Address): TokenHolder {
  let id = address.toHexString() + "-" + tokenAddress.toHexString();
  let holder = TokenHolder.load(id);
  
  if (holder == null) {
    holder = new TokenHolder(id);
    holder.address = address;
    holder.token = tokenAddress.toHexString();
    holder.balance = ZERO_BI;
    holder.transferCount = 0;
  }
  
  return holder;
}

export function handleApproval(event: ApprovalEvent): void {
  // Handle approval events
}
```

### 6. Deploy

```bash
# Build
graph codegen
graph build

# Deploy to Subgraph Studio
graph auth --studio YOUR_DEPLOY_KEY
graph deploy --studio my-subgraph
```

## Query Subgraph

```typescript
import { request, gql } from 'graphql-request';

const SUBGRAPH_URL = 'https://api.thegraph.com/subgraphs/name/username/my-subgraph';

// Get recent transfers
const GET_TRANSFERS = gql`
  query GetTransfers($first: Int!, $skip: Int!) {
    transfers(
      first: $first
      skip: $skip
      orderBy: timestamp
      orderDirection: desc
    ) {
      id
      from
      to
      value
      timestamp
      transactionHash
    }
  }
`;

// Get top holders
const GET_TOP_HOLDERS = gql`
  query GetTopHolders($token: String!, $first: Int!) {
    tokenHolders(
      where: { token: $token }
      orderBy: balance
      orderDirection: desc
      first: $first
    ) {
      address
      balance
      transferCount
    }
  }
`;

// Get daily volumes
const GET_DAILY_VOLUMES = gql`
  query GetDailyVolumes($token: String!, $days: Int!) {
    dailyVolumes(
      where: { token: $token }
      orderBy: date
      orderDirection: desc
      first: $days
    ) {
      date
      volume
      txCount
    }
  }
`;

// Usage
async function fetchTransfers() {
  const data = await request(SUBGRAPH_URL, GET_TRANSFERS, {
    first: 100,
    skip: 0,
  });
  
  return data.transfers;
}

async function fetchTopHolders(tokenAddress: string) {
  const data = await request(SUBGRAPH_URL, GET_TOP_HOLDERS, {
    token: tokenAddress.toLowerCase(),
    first: 50,
  });
  
  return data.tokenHolders;
}
```

## React Hook

```tsx
import useSWR from 'swr';
import { request } from 'graphql-request';

const fetcher = (query: string, variables: any) => 
  request(SUBGRAPH_URL, query, variables);

export function useTransfers(first = 10) {
  const { data, error, isLoading } = useSWR(
    [GET_TRANSFERS, { first, skip: 0 }],
    ([query, variables]) => fetcher(query, variables),
    { refreshInterval: 10000 }
  );
  
  return {
    transfers: data?.transfers,
    isLoading,
    error,
  };
}

// In component
function TransferList() {
  const { transfers, isLoading, error } = useTransfers(20);
  
  if (isLoading) return <div>Loading...</div>;
  if (error) return <div>Error: {error.message}</div>;
  
  return (
    <ul>
      {transfers.map((t) => (
        <li key={t.id}>
          {t.from.slice(0, 8)} → {t.to.slice(0, 8)}: {t.value}
        </li>
      ))}
    </ul>
  );
}
```

## Popular Subgraphs

- **Uniswap**: Swaps, pools, positions
- **Aave**: Deposits, borrows, liquidations
- **ENS**: Domain registrations
- **OpenSea**: NFT sales

## Resources

- [The Graph Docs](https://thegraph.com/docs/)
- [Subgraph Explorer](https://thegraph.com/explorer)
- [Graph Protocol GitHub](https://github.com/graphprotocol)
