# IPFS & Arweave Guide

> Decentralized storage for Web3

## Why Decentralized Storage?

```
┌────────────────────────────────────────────────────────────────┐
│              STORAGE COMPARISON                                 │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Centralized (S3, Firebase)    Decentralized (IPFS, Arweave)  │
│  ─────────────────────────    ────────────────────────────────│
│  ✗ Single point of failure    ✓ Distributed across nodes      │
│  ✗ Can be censored            ✓ Censorship resistant          │
│  ✗ Company can shut down      ✓ Permanent (Arweave)           │
│  ✗ URLs change                ✓ Content-addressed (IPFS)      │
│  ✓ Fast, reliable             ○ Variable performance          │
│  ✓ Easy to use                ○ More complex                   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## IPFS Basics

### Content Addressing

```
Traditional URL:
https://example.com/images/cat.jpg
(Location-based: points to WHERE file is stored)

IPFS CID:
ipfs://QmXgZAUWd8yo4tvjBETqzUy3wLx5YRzuDwUQnBwRGrAmAo
(Content-based: derived from WHAT the file contains)

Same content = Same CID (anywhere in the world)
```

### Using IPFS

```typescript
// Install: npm install ipfs-http-client

import { create } from 'ipfs-http-client';

// Connect to IPFS
const ipfs = create({ url: 'https://ipfs.infura.io:5001/api/v0' });

// Upload file
async function uploadFile(data: Buffer): Promise<string> {
  const result = await ipfs.add(data);
  return result.cid.toString();
  // Returns: QmXgZAUWd8yo4tvjBETqzUy3wLx5YRzuDwUQnBwRGrAmAo
}

// Upload JSON
async function uploadJSON(data: object): Promise<string> {
  const json = JSON.stringify(data);
  const result = await ipfs.add(json);
  return result.cid.toString();
}

// Upload directory (for NFT collection)
async function uploadDirectory(files: { name: string; content: Buffer }[]) {
  const results = [];
  
  for await (const result of ipfs.addAll(
    files.map(f => ({ path: f.name, content: f.content })),
    { wrapWithDirectory: true }
  )) {
    results.push(result);
  }
  
  // Last item is the directory CID
  return results[results.length - 1].cid.toString();
}
```

### Pinning Services

IPFS doesn't guarantee permanence. Pin files to keep them online.

```typescript
// Pinata
import pinataSDK from '@pinata/sdk';

const pinata = new pinataSDK(PINATA_API_KEY, PINATA_SECRET);

// Upload to Pinata
async function uploadToPinata(data: Buffer, name: string) {
  const stream = Readable.from(data);
  const result = await pinata.pinFileToIPFS(stream, {
    pinataMetadata: { name },
  });
  return result.IpfsHash;
}

// Upload JSON metadata
async function uploadMetadata(metadata: object) {
  const result = await pinata.pinJSONToIPFS(metadata);
  return result.IpfsHash;
}
```

### NFT Metadata on IPFS

```typescript
// Standard NFT metadata
const metadata = {
  name: "Cool NFT #1",
  description: "A very cool NFT",
  image: "ipfs://QmImageCID...",
  attributes: [
    { trait_type: "Background", value: "Blue" },
    { trait_type: "Eyes", value: "Laser" },
    { trait_type: "Rarity", value: 5 },
  ],
};

// Upload process
async function prepareNFT(imageBuffer: Buffer) {
  // 1. Upload image
  const imageCID = await uploadFile(imageBuffer);
  
  // 2. Create metadata
  const metadata = {
    name: "Cool NFT",
    image: `ipfs://${imageCID}`,
    // ...
  };
  
  // 3. Upload metadata
  const metadataCID = await uploadJSON(metadata);
  
  // 4. Use in contract
  // tokenURI = `ipfs://${metadataCID}`
  return metadataCID;
}
```

## Arweave

### Permanent Storage

```
┌────────────────────────────────────────────────────────────────┐
│                    ARWEAVE                                      │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  • Pay once, store forever                                     │
│  • Endowment model (like university)                          │
│  • ~$0.005 per MB (one-time)                                   │
│  • Data replicated across network                              │
│                                                                 │
│  Perfect for:                                                   │
│  • NFT images/metadata                                          │
│  • Legal documents                                              │
│  • Historical records                                           │
│  • Immutable logs                                               │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### Using Arweave

```typescript
// Install: npm install arweave

import Arweave from 'arweave';

const arweave = Arweave.init({
  host: 'arweave.net',
  port: 443,
  protocol: 'https',
});

// Load wallet
const wallet = JSON.parse(fs.readFileSync('wallet.json', 'utf-8'));

// Upload data
async function uploadToArweave(data: Buffer): Promise<string> {
  const transaction = await arweave.createTransaction({ data }, wallet);
  
  // Add tags (for querying)
  transaction.addTag('Content-Type', 'image/png');
  transaction.addTag('App-Name', 'MyDApp');
  
  // Sign and upload
  await arweave.transactions.sign(transaction, wallet);
  await arweave.transactions.post(transaction);
  
  return transaction.id;
  // Access: https://arweave.net/{id}
}
```

### Bundlr (Easier & Cheaper)

```typescript
// Install: npm install @bundlr-network/client

import Bundlr from '@bundlr-network/client';

const bundlr = new Bundlr(
  'https://node1.bundlr.network',
  'arweave',
  ARWEAVE_KEY
);

// Check balance
const balance = await bundlr.getLoadedBalance();
console.log('Balance:', bundlr.utils.fromAtomic(balance));

// Fund account
await bundlr.fund(bundlr.utils.toAtomic(0.1)); // 0.1 AR

// Upload
async function upload(data: Buffer, type: string) {
  const tags = [{ name: 'Content-Type', value: type }];
  
  const response = await bundlr.upload(data, { tags });
  return response.id;
  // Access: https://arweave.net/{id}
}

// Upload folder
async function uploadFolder(folderPath: string) {
  const response = await bundlr.uploadFolder(folderPath, {
    indexFile: 'index.html',
  });
  return response.id;
}
```

## Comparison

```
┌────────────────────────────────────────────────────────────────┐
│                   IPFS vs ARWEAVE                               │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Feature        │ IPFS              │ Arweave                   │
│  ──────────────────────────────────────────────────────────────│
│  Permanence     │ Not guaranteed    │ Permanent                 │
│  Cost           │ Pinning fees      │ One-time                  │
│  Speed          │ Faster            │ Slower                    │
│  Addressing     │ CID (content)     │ TX ID                     │
│  Mutable        │ IPNS available    │ No                        │
│  Ecosystem      │ Larger            │ Growing                   │
│                                                                 │
│  Recommendation:                                                │
│  • Dynamic content: IPFS                                       │
│  • Permanent records: Arweave                                  │
│  • NFTs: Either (Arweave preferred)                            │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Smart Contract Integration

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";

contract NFTWithIPFS is ERC721 {
    // Base URI points to IPFS directory
    string private _baseTokenURI;
    
    constructor(string memory baseURI) ERC721("My NFT", "MNFT") {
        _baseTokenURI = baseURI;
        // e.g., "ipfs://QmDirectoryCID/"
    }
    
    function _baseURI() internal view override returns (string memory) {
        return _baseTokenURI;
    }
    
    // tokenURI(1) returns: ipfs://QmDirectoryCID/1.json
}
```

## Gateways

```typescript
// IPFS Gateways
const gateways = [
  'https://ipfs.io/ipfs/',
  'https://cloudflare-ipfs.com/ipfs/',
  'https://gateway.pinata.cloud/ipfs/',
  'https://dweb.link/ipfs/',
];

// Arweave Gateway
const arweaveGateway = 'https://arweave.net/';

// Convert IPFS URI to HTTP URL
function ipfsToHttp(uri: string): string {
  if (uri.startsWith('ipfs://')) {
    const cid = uri.replace('ipfs://', '');
    return `https://ipfs.io/ipfs/${cid}`;
  }
  return uri;
}
```
