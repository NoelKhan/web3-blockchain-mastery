# NFT Development: ERC721 & ERC1155 Complete Guide

## Table of Contents

- [Introduction to NFTs](#introduction-to-nfts)
- [ERC721 Standard](#erc721-standard)
- [ERC721 Implementation](#erc721-implementation)
- [ERC721 Extensions](#erc721-extensions)
- [Metadata Standards](#metadata-standards)
- [IPFS Integration](#ipfs-integration)
- [Minting Mechanisms](#minting-mechanisms)
- [Dutch Auction](#dutch-auction)
- [Whitelist & Merkle Trees](#whitelist--merkle-trees)
- [ERC1155 Multi-Token Standard](#erc1155-multi-token-standard)
- [Royalty Standards (EIP-2981)](#royalty-standards-eip-2981)
- [NFT Marketplace](#nft-marketplace)
- [OpenSea Integration](#opensea-integration)
- [Complete NFT Collection](#complete-nft-collection)
- [Gas Optimization](#gas-optimization)
- [Security Best Practices](#security-best-practices)

---

## Introduction to NFTs

### What are NFTs?

Non-Fungible Tokens (NFTs) are unique digital assets that represent ownership of specific items or content on the blockchain.

**Key Characteristics:**
- **Unique**: Each token has a distinct identifier
- **Indivisible**: Cannot be divided into smaller units
- **Verifiable**: Ownership and authenticity provable on-chain
- **Transferable**: Can be bought, sold, and traded
- **Programmable**: Can contain logic and royalties

### NFT Use Cases

```
1. Digital Art & Collectibles
   - Art pieces, profile pictures (PFPs)
   - Trading cards, virtual collectibles

2. Gaming Assets
   - In-game items, characters, land
   - Cross-game compatibility

3. Real-World Assets
   - Property deeds, certificates
   - Physical item authentication

4. Membership & Access
   - Event tickets, club memberships
   - Gated content access

5. Identity & Credentials
   - Digital identity, achievements
   - Educational certificates
```

### ERC721 vs ERC1155

| Feature | ERC721 | ERC1155 |
|---------|--------|---------|
| Token Type | Single NFT per contract | Multiple token types |
| Fungibility | Non-fungible only | Mixed (fungible + non-fungible) |
| Gas Efficiency | Higher per-token cost | Batch operations |
| Metadata | One per token | Shared or individual |
| Use Case | Unique collectibles | Gaming, multi-edition art |

---

## ERC721 Standard

### Interface

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IERC721 {
    // Events
    event Transfer(address indexed from, address indexed to, uint256 indexed tokenId);
    event Approval(address indexed owner, address indexed approved, uint256 indexed tokenId);
    event ApprovalForAll(address indexed owner, address indexed operator, bool approved);

    // Required functions
    function balanceOf(address owner) external view returns (uint256 balance);
    function ownerOf(uint256 tokenId) external view returns (address owner);
    function safeTransferFrom(address from, address to, uint256 tokenId, bytes calldata data) external;
    function safeTransferFrom(address from, address to, uint256 tokenId) external;
    function transferFrom(address from, address to, uint256 tokenId) external;
    function approve(address to, uint256 tokenId) external;
    function setApprovalForAll(address operator, bool approved) external;
    function getApproved(uint256 tokenId) external view returns (address operator);
    function isApprovedForAll(address owner, address operator) external view returns (bool);
}

interface IERC721Metadata {
    function name() external view returns (string memory);
    function symbol() external view returns (string memory);
    function tokenURI(uint256 tokenId) external view returns (string memory);
}

interface IERC721Receiver {
    function onERC721Received(
        address operator,
        address from,
        uint256 tokenId,
        bytes calldata data
    ) external returns (bytes4);
}
```

---

## ERC721 Implementation

### Basic NFT Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract BasicNFT is ERC721, Ownable {
    uint256 private _nextTokenId;
    string private _baseTokenURI;

    constructor(
        string memory name,
        string memory symbol,
        string memory baseURI
    ) ERC721(name, symbol) Ownable(msg.sender) {
        _baseTokenURI = baseURI;
    }

    // Mint function
    function mint(address to) public onlyOwner {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);
    }

    // Batch mint
    function mintBatch(address to, uint256 quantity) public onlyOwner {
        for (uint256 i = 0; i < quantity; i++) {
            uint256 tokenId = _nextTokenId++;
            _safeMint(to, tokenId);
        }
    }

    // Base URI
    function _baseURI() internal view override returns (string memory) {
        return _baseTokenURI;
    }

    function setBaseURI(string memory baseURI) external onlyOwner {
        _baseTokenURI = baseURI;
    }

    // Token URI
    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        require(ownerOf(tokenId) != address(0), "Token does not exist");
        
        string memory baseURI = _baseURI();
        return bytes(baseURI).length > 0
            ? string(abi.encodePacked(baseURI, Strings.toString(tokenId), ".json"))
            : "";
    }

    // Total supply
    function totalSupply() public view returns (uint256) {
        return _nextTokenId;
    }
}
```

---

## ERC721 Extensions

### Enumerable Extension

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/extensions/ERC721Enumerable.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract EnumerableNFT is ERC721Enumerable, Ownable {
    uint256 private _nextTokenId;

    constructor(string memory name, string memory symbol) 
        ERC721(name, symbol) 
        Ownable(msg.sender) 
    {}

    function mint(address to) public onlyOwner {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);
    }

    // Get all tokens owned by an address
    function tokensOfOwner(address owner) external view returns (uint256[] memory) {
        uint256 tokenCount = balanceOf(owner);
        uint256[] memory tokens = new uint256[](tokenCount);
        
        for (uint256 i = 0; i < tokenCount; i++) {
            tokens[i] = tokenOfOwnerByIndex(owner, i);
        }
        
        return tokens;
    }

    // Check if token exists
    function exists(uint256 tokenId) external view returns (bool) {
        return ownerOf(tokenId) != address(0);
    }
}
```

### Burnable Extension

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/extensions/ERC721Burnable.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract BurnableNFT is ERC721Burnable, Ownable {
    uint256 private _nextTokenId;
    mapping(uint256 => bool) private _burned;

    constructor(string memory name, string memory symbol) 
        ERC721(name, symbol) 
        Ownable(msg.sender) 
    {}

    function mint(address to) public onlyOwner {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);
    }

    // Override burn to track burned tokens
    function burn(uint256 tokenId) public override {
        require(_isAuthorized(ownerOf(tokenId), msg.sender, tokenId), "Not authorized");
        _burned[tokenId] = true;
        super.burn(tokenId);
    }

    // Check if token was burned
    function isBurned(uint256 tokenId) external view returns (bool) {
        return _burned[tokenId];
    }
}
```

---

## Metadata Standards

### On-Chain Metadata

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/utils/Base64.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

contract OnChainNFT is ERC721 {
    using Strings for uint256;

    struct Metadata {
        string name;
        string description;
        string imageURI;
        Attribute[] attributes;
    }

    struct Attribute {
        string trait_type;
        string value;
    }

    mapping(uint256 => Metadata) private _metadata;
    uint256 private _nextTokenId;

    constructor() ERC721("OnChain NFT", "ONCHN") {}

    function mint(
        address to,
        string memory name,
        string memory description,
        string memory imageURI,
        Attribute[] memory attributes
    ) public {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);

        Metadata storage metadata = _metadata[tokenId];
        metadata.name = name;
        metadata.description = description;
        metadata.imageURI = imageURI;

        for (uint256 i = 0; i < attributes.length; i++) {
            metadata.attributes.push(attributes[i]);
        }
    }

    // Generate JSON metadata on-chain
    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        require(ownerOf(tokenId) != address(0), "Token does not exist");

        Metadata memory metadata = _metadata[tokenId];

        // Build attributes JSON array
        string memory attributesJson = "[";
        for (uint256 i = 0; i < metadata.attributes.length; i++) {
            attributesJson = string(abi.encodePacked(
                attributesJson,
                '{"trait_type":"', metadata.attributes[i].trait_type, '",',
                '"value":"', metadata.attributes[i].value, '"}'
            ));
            if (i < metadata.attributes.length - 1) {
                attributesJson = string(abi.encodePacked(attributesJson, ","));
            }
        }
        attributesJson = string(abi.encodePacked(attributesJson, "]"));

        // Build full JSON
        string memory json = string(abi.encodePacked(
            '{"name":"', metadata.name, '",',
            '"description":"', metadata.description, '",',
            '"image":"', metadata.imageURI, '",',
            '"attributes":', attributesJson, '}'
        ));

        // Encode to base64
        return string(abi.encodePacked(
            "data:application/json;base64,",
            Base64.encode(bytes(json))
        ));
    }
}
```

### Off-Chain Metadata (IPFS)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract IPFSMetadataNFT is ERC721, Ownable {
    using Strings for uint256;

    string private _baseTokenURI;
    uint256 private _nextTokenId;

    // Optional: Individual token URI override
    mapping(uint256 => string) private _tokenURIs;

    constructor(string memory baseURI) ERC721("IPFS NFT", "IPFS") Ownable(msg.sender) {
        _baseTokenURI = baseURI;
    }

    function mint(address to) public onlyOwner {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);
    }

    // Set base URI (e.g., ipfs://QmHash/)
    function setBaseURI(string memory baseURI) external onlyOwner {
        _baseTokenURI = baseURI;
    }

    // Set individual token URI
    function setTokenURI(uint256 tokenId, string memory tokenURI_) external onlyOwner {
        require(ownerOf(tokenId) != address(0), "Token does not exist");
        _tokenURIs[tokenId] = tokenURI_;
    }

    function _baseURI() internal view override returns (string memory) {
        return _baseTokenURI;
    }

    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        require(ownerOf(tokenId) != address(0), "Token does not exist");

        string memory _tokenURI = _tokenURIs[tokenId];
        string memory base = _baseURI();

        // If individual URI is set, return it
        if (bytes(_tokenURI).length > 0) {
            return _tokenURI;
        }

        // Otherwise, concatenate base + tokenId
        return bytes(base).length > 0
            ? string(abi.encodePacked(base, tokenId.toString(), ".json"))
            : "";
    }
}
```

**IPFS Metadata JSON Format:**

```json
{
  "name": "Cool NFT #1",
  "description": "A very cool NFT",
  "image": "ipfs://QmImageHash",
  "external_url": "https://example.com/nft/1",
  "attributes": [
    {
      "trait_type": "Background",
      "value": "Blue"
    },
    {
      "trait_type": "Rarity",
      "value": "Common"
    },
    {
      "trait_type": "Power",
      "value": 85,
      "display_type": "number"
    }
  ]
}
```

---

## IPFS Integration

### Upload to IPFS (JavaScript)

```javascript
import { create } from 'ipfs-http-client';
import fs from 'fs';

// Connect to IPFS
const ipfs = create({ url: 'https://ipfs.infura.io:5001/api/v0' });

// Upload image
async function uploadImage(filePath) {
    const file = fs.readFileSync(filePath);
    const result = await ipfs.add(file);
    return `ipfs://${result.path}`;
}

// Upload metadata
async function uploadMetadata(metadata) {
    const result = await ipfs.add(JSON.stringify(metadata));
    return `ipfs://${result.path}`;
}

// Generate and upload collection
async function uploadCollection() {
    const metadata = [];

    for (let i = 0; i < 100; i++) {
        // Upload image
        const imageURI = await uploadImage(`./images/${i}.png`);

        // Create metadata
        const meta = {
            name: `NFT #${i}`,
            description: `A unique NFT #${i}`,
            image: imageURI,
            attributes: [
                { trait_type: "Background", value: "Blue" },
                { trait_type: "Edition", value: i.toString() }
            ]
        };

        // Upload metadata
        const metadataURI = await uploadMetadata(meta);
        metadata.push(metadataURI);

        console.log(`Uploaded #${i}: ${metadataURI}`);
    }

    // Upload base metadata directory
    const baseURI = await ipfs.add(JSON.stringify(metadata));
    console.log(`Base URI: ipfs://${baseURI.path}/`);
}
```

### Pinata Integration

```javascript
import axios from 'axios';
import FormData from 'form-data';
import fs from 'fs';

const PINATA_API_KEY = process.env.PINATA_API_KEY;
const PINATA_SECRET_KEY = process.env.PINATA_SECRET_KEY;

async function pinFileToIPFS(filePath) {
    const url = 'https://api.pinata.cloud/pinning/pinFileToIPFS';
    const data = new FormData();
    data.append('file', fs.createReadStream(filePath));

    const response = await axios.post(url, data, {
        headers: {
            'Content-Type': `multipart/form-data; boundary=${data._boundary}`,
            'pinata_api_key': PINATA_API_KEY,
            'pinata_secret_api_key': PINATA_SECRET_KEY
        }
    });

    return `ipfs://${response.data.IpfsHash}`;
}

async function pinJSONToIPFS(json) {
    const url = 'https://api.pinata.cloud/pinning/pinJSONToIPFS';

    const response = await axios.post(url, json, {
        headers: {
            'Content-Type': 'application/json',
            'pinata_api_key': PINATA_API_KEY,
            'pinata_secret_api_key': PINATA_SECRET_KEY
        }
    });

    return `ipfs://${response.data.IpfsHash}`;
}
```

---

## Minting Mechanisms

### Public Minting

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract PublicMintNFT is ERC721, Ownable {
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public constant MINT_PRICE = 0.05 ether;
    uint256 public constant MAX_PER_WALLET = 5;

    uint256 private _nextTokenId;
    bool public mintActive = false;

    mapping(address => uint256) public mintedPerWallet;

    constructor(string memory baseURI) 
        ERC721("Public Mint NFT", "PMN") 
        Ownable(msg.sender) 
    {}

    function mint(uint256 quantity) external payable {
        require(mintActive, "Minting not active");
        require(quantity > 0, "Quantity must be > 0");
        require(_nextTokenId + quantity <= MAX_SUPPLY, "Exceeds max supply");
        require(msg.value >= MINT_PRICE * quantity, "Insufficient payment");
        require(
            mintedPerWallet[msg.sender] + quantity <= MAX_PER_WALLET,
            "Exceeds max per wallet"
        );

        mintedPerWallet[msg.sender] += quantity;

        for (uint256 i = 0; i < quantity; i++) {
            uint256 tokenId = _nextTokenId++;
            _safeMint(msg.sender, tokenId);
        }
    }

    function toggleMint() external onlyOwner {
        mintActive = !mintActive;
    }

    function withdraw() external onlyOwner {
        uint256 balance = address(this).balance;
        payable(owner()).transfer(balance);
    }

    function totalSupply() public view returns (uint256) {
        return _nextTokenId;
    }
}
```

### Presale with Whitelist

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract PresaleNFT is ERC721, Ownable {
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public constant PRESALE_PRICE = 0.03 ether;
    uint256 public constant PUBLIC_PRICE = 0.05 ether;
    uint256 public constant MAX_PER_WALLET = 5;

    uint256 private _nextTokenId;

    enum SalePhase { Closed, Presale, Public }
    SalePhase public salePhase = SalePhase.Closed;

    mapping(address => bool) public whitelist;
    mapping(address => uint256) public mintedPerWallet;

    constructor() ERC721("Presale NFT", "PSN") Ownable(msg.sender) {}

    // Whitelist management
    function addToWhitelist(address[] calldata addresses) external onlyOwner {
        for (uint256 i = 0; i < addresses.length; i++) {
            whitelist[addresses[i]] = true;
        }
    }

    function removeFromWhitelist(address[] calldata addresses) external onlyOwner {
        for (uint256 i = 0; i < addresses.length; i++) {
            whitelist[addresses[i]] = false;
        }
    }

    // Minting
    function mint(uint256 quantity) external payable {
        require(salePhase != SalePhase.Closed, "Sale not active");
        require(quantity > 0, "Quantity must be > 0");
        require(_nextTokenId + quantity <= MAX_SUPPLY, "Exceeds max supply");
        require(
            mintedPerWallet[msg.sender] + quantity <= MAX_PER_WALLET,
            "Exceeds max per wallet"
        );

        if (salePhase == SalePhase.Presale) {
            require(whitelist[msg.sender], "Not whitelisted");
            require(msg.value >= PRESALE_PRICE * quantity, "Insufficient payment");
        } else {
            require(msg.value >= PUBLIC_PRICE * quantity, "Insufficient payment");
        }

        mintedPerWallet[msg.sender] += quantity;

        for (uint256 i = 0; i < quantity; i++) {
            uint256 tokenId = _nextTokenId++;
            _safeMint(msg.sender, tokenId);
        }
    }

    // Sale phase management
    function setSalePhase(SalePhase phase) external onlyOwner {
        salePhase = phase;
    }

    function withdraw() external onlyOwner {
        payable(owner()).transfer(address(this).balance);
    }

    function totalSupply() public view returns (uint256) {
        return _nextTokenId;
    }
}
```

---

## Dutch Auction

### Dutch Auction NFT

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract DutchAuctionNFT is ERC721, Ownable {
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public constant AUCTION_START_PRICE = 1 ether;
    uint256 public constant AUCTION_END_PRICE = 0.1 ether;
    uint256 public constant AUCTION_PRICE_CURVE_LENGTH = 10 minutes;
    uint256 public constant AUCTION_DROP_INTERVAL = 1 minutes;
    uint256 public constant AUCTION_DROP_PER_STEP = 
        (AUCTION_START_PRICE - AUCTION_END_PRICE) / 
        (AUCTION_PRICE_CURVE_LENGTH / AUCTION_DROP_INTERVAL);

    uint256 private _nextTokenId;
    uint256 public auctionStartTime;
    bool public auctionActive = false;

    constructor() ERC721("Dutch Auction NFT", "DAN") Ownable(msg.sender) {}

    function startAuction() external onlyOwner {
        require(!auctionActive, "Auction already active");
        auctionStartTime = block.timestamp;
        auctionActive = true;
    }

    function getAuctionPrice() public view returns (uint256) {
        if (!auctionActive) return AUCTION_START_PRICE;
        
        uint256 elapsed = block.timestamp - auctionStartTime;
        
        if (elapsed >= AUCTION_PRICE_CURVE_LENGTH) {
            return AUCTION_END_PRICE;
        }
        
        uint256 discount = (elapsed / AUCTION_DROP_INTERVAL) * AUCTION_DROP_PER_STEP;
        return AUCTION_START_PRICE - discount;
    }

    function mint(uint256 quantity) external payable {
        require(auctionActive, "Auction not active");
        require(quantity > 0, "Quantity must be > 0");
        require(_nextTokenId + quantity <= MAX_SUPPLY, "Exceeds max supply");

        uint256 totalCost = getAuctionPrice() * quantity;
        require(msg.value >= totalCost, "Insufficient payment");

        for (uint256 i = 0; i < quantity; i++) {
            uint256 tokenId = _nextTokenId++;
            _safeMint(msg.sender, tokenId);
        }

        // Refund excess payment
        if (msg.value > totalCost) {
            payable(msg.sender).transfer(msg.value - totalCost);
        }
    }

    function endAuction() external onlyOwner {
        auctionActive = false;
    }

    function withdraw() external onlyOwner {
        payable(owner()).transfer(address(this).balance);
    }

    function totalSupply() public view returns (uint256) {
        return _nextTokenId;
    }
}
```

---

## Whitelist & Merkle Trees

### Merkle Tree Whitelist

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";

contract MerkleWhitelistNFT is ERC721, Ownable {
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public constant WHITELIST_PRICE = 0.03 ether;
    uint256 public constant PUBLIC_PRICE = 0.05 ether;

    uint256 private _nextTokenId;
    bytes32 public merkleRoot;
    bool public whitelistActive = false;
    bool public publicActive = false;

    mapping(address => uint256) public whitelistMinted;

    constructor(bytes32 _merkleRoot) 
        ERC721("Merkle Whitelist NFT", "MWN") 
        Ownable(msg.sender) 
    {
        merkleRoot = _merkleRoot;
    }

    // Whitelist mint with Merkle proof
    function whitelistMint(
        uint256 quantity,
        uint256 maxAllowance,
        bytes32[] calldata proof
    ) external payable {
        require(whitelistActive, "Whitelist not active");
        require(_nextTokenId + quantity <= MAX_SUPPLY, "Exceeds max supply");
        require(msg.value >= WHITELIST_PRICE * quantity, "Insufficient payment");

        // Verify Merkle proof
        bytes32 leaf = keccak256(abi.encodePacked(msg.sender, maxAllowance));
        require(MerkleProof.verify(proof, merkleRoot, leaf), "Invalid proof");

        require(
            whitelistMinted[msg.sender] + quantity <= maxAllowance,
            "Exceeds whitelist allowance"
        );

        whitelistMinted[msg.sender] += quantity;

        for (uint256 i = 0; i < quantity; i++) {
            uint256 tokenId = _nextTokenId++;
            _safeMint(msg.sender, tokenId);
        }
    }

    // Public mint
    function publicMint(uint256 quantity) external payable {
        require(publicActive, "Public sale not active");
        require(_nextTokenId + quantity <= MAX_SUPPLY, "Exceeds max supply");
        require(msg.value >= PUBLIC_PRICE * quantity, "Insufficient payment");

        for (uint256 i = 0; i < quantity; i++) {
            uint256 tokenId = _nextTokenId++;
            _safeMint(msg.sender, tokenId);
        }
    }

    function setMerkleRoot(bytes32 _merkleRoot) external onlyOwner {
        merkleRoot = _merkleRoot;
    }

    function setWhitelistActive(bool active) external onlyOwner {
        whitelistActive = active;
    }

    function setPublicActive(bool active) external onlyOwner {
        publicActive = active;
    }

    function withdraw() external onlyOwner {
        payable(owner()).transfer(address(this).balance);
    }

    function totalSupply() public view returns (uint256) {
        return _nextTokenId;
    }
}
```

### Generate Merkle Tree (JavaScript)

```javascript
import { MerkleTree } from 'merkletreejs';
import keccak256 from 'keccak256';
import { ethers } from 'ethers';

// Whitelist data: address => max allowance
const whitelist = {
    '0x1234...': 5,
    '0x5678...': 3,
    '0xabcd...': 2,
};

// Generate leaves
const leaves = Object.entries(whitelist).map(([address, allowance]) => {
    return ethers.solidityPackedKeccak256(
        ['address', 'uint256'],
        [address, allowance]
    );
});

// Create Merkle tree
const tree = new MerkleTree(leaves, keccak256, { sortPairs: true });
const root = tree.getHexRoot();

console.log('Merkle Root:', root);

// Generate proof for specific address
function getProof(address, allowance) {
    const leaf = ethers.solidityPackedKeccak256(
        ['address', 'uint256'],
        [address, allowance]
    );
    const proof = tree.getHexProof(leaf);
    return proof;
}

// Example usage
const userAddress = '0x1234...';
const userAllowance = 5;
const proof = getProof(userAddress, userAllowance);

console.log('Proof for', userAddress, ':', proof);

// Verify proof
const leaf = ethers.solidityPackedKeccak256(
    ['address', 'uint256'],
    [userAddress, userAllowance]
);
console.log('Verified:', tree.verify(proof, leaf, root));
```

---

## ERC1155 Multi-Token Standard

### ERC1155 Implementation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC1155/ERC1155.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

contract GameItems is ERC1155, Ownable {
    using Strings for uint256;

    uint256 public constant SWORD = 0;
    uint256 public constant SHIELD = 1;
    uint256 public constant POTION = 2;
    uint256 public constant LEGENDARY_SWORD = 3;

    mapping(uint256 => uint256) public tokenSupply;
    mapping(uint256 => uint256) public maxSupply;
    mapping(uint256 => bool) public isFungible;

    constructor() ERC1155("ipfs://QmBaseURI/") Ownable(msg.sender) {
        // Configure tokens
        maxSupply[SWORD] = 1000;
        maxSupply[SHIELD] = 1000;
        maxSupply[POTION] = 10000;
        maxSupply[LEGENDARY_SWORD] = 1; // Unique NFT

        isFungible[SWORD] = true;
        isFungible[SHIELD] = true;
        isFungible[POTION] = true;
        isFungible[LEGENDARY_SWORD] = false; // NFT
    }

    // Mint single token
    function mint(
        address to,
        uint256 id,
        uint256 amount,
        bytes memory data
    ) public onlyOwner {
        require(tokenSupply[id] + amount <= maxSupply[id], "Exceeds max supply");
        tokenSupply[id] += amount;
        _mint(to, id, amount, data);
    }

    // Mint batch
    function mintBatch(
        address to,
        uint256[] memory ids,
        uint256[] memory amounts,
        bytes memory data
    ) public onlyOwner {
        for (uint256 i = 0; i < ids.length; i++) {
            require(
                tokenSupply[ids[i]] + amounts[i] <= maxSupply[ids[i]],
                "Exceeds max supply"
            );
            tokenSupply[ids[i]] += amounts[i];
        }
        _mintBatch(to, ids, amounts, data);
    }

    // Burn tokens
    function burn(address from, uint256 id, uint256 amount) public {
        require(from == msg.sender || isApprovedForAll(from, msg.sender), "Not authorized");
        _burn(from, id, amount);
        tokenSupply[id] -= amount;
    }

    // Token URI with individual metadata
    function uri(uint256 tokenId) public view override returns (string memory) {
        return string(abi.encodePacked(super.uri(tokenId), tokenId.toString(), ".json"));
    }

    // Check token existence
    function exists(uint256 id) public view returns (bool) {
        return tokenSupply[id] > 0;
    }

    // Get total supply of token
    function totalSupply(uint256 id) public view returns (uint256) {
        return tokenSupply[id];
    }
}
```

### ERC1155 Mixed Collection

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC1155/ERC1155.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC1155/extensions/ERC1155Supply.sol";

contract MixedCollection is ERC1155Supply, Ownable {
    uint256 private _currentNFTId = 10000; // NFTs start at 10000

    // Fungible token IDs
    uint256 public constant GOLD = 0;
    uint256 public constant SILVER = 1;

    // Track NFT ownership
    mapping(uint256 => address) public nftOwners;

    constructor() ERC1155("ipfs://QmBaseURI/") Ownable(msg.sender) {}

    // Mint fungible tokens
    function mintFungible(address to, uint256 id, uint256 amount) public onlyOwner {
        require(id < 10000, "Use mintNFT for NFTs");
        _mint(to, id, amount, "");
    }

    // Mint unique NFT
    function mintNFT(address to, string memory tokenURI) public onlyOwner {
        uint256 tokenId = _currentNFTId++;
        _mint(to, tokenId, 1, "");
        nftOwners[tokenId] = to;
    }

    // Check if token is NFT
    function isNFT(uint256 id) public pure returns (bool) {
        return id >= 10000;
    }

    // Override transfer to update NFT owner
    function _update(
        address from,
        address to,
        uint256[] memory ids,
        uint256[] memory values
    ) internal virtual override {
        super._update(from, to, ids, values);

        for (uint256 i = 0; i < ids.length; i++) {
            if (isNFT(ids[i]) && values[i] > 0) {
                nftOwners[ids[i]] = to;
            }
        }
    }

    // Get NFT owner
    function ownerOf(uint256 tokenId) public view returns (address) {
        require(isNFT(tokenId), "Not an NFT");
        require(exists(tokenId), "Token does not exist");
        return nftOwners[tokenId];
    }
}
```

---

## Royalty Standards (EIP-2981)

### ERC721 with Royalties

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/common/ERC2981.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract RoyaltyNFT is ERC721, ERC2981, Ownable {
    uint256 private _nextTokenId;
    string private _baseTokenURI;

    constructor(
        string memory name,
        string memory symbol,
        string memory baseURI,
        address royaltyReceiver,
        uint96 royaltyFeeNumerator // e.g., 250 for 2.5%
    ) ERC721(name, symbol) Ownable(msg.sender) {
        _baseTokenURI = baseURI;
        _setDefaultRoyalty(royaltyReceiver, royaltyFeeNumerator);
    }

    function mint(address to) public onlyOwner {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);
    }

    // Set default royalty for all tokens
    function setDefaultRoyalty(address receiver, uint96 feeNumerator) external onlyOwner {
        _setDefaultRoyalty(receiver, feeNumerator);
    }

    // Set royalty for specific token
    function setTokenRoyalty(
        uint256 tokenId,
        address receiver,
        uint96 feeNumerator
    ) external onlyOwner {
        _setTokenRoyalty(tokenId, receiver, feeNumerator);
    }

    function _baseURI() internal view override returns (string memory) {
        return _baseTokenURI;
    }

    // Required override for multiple inheritance
    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC2981)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}
```

### Calculate Royalty

```javascript
import { ethers } from 'ethers';

// Royalty interface ID
const ERC2981_INTERFACE_ID = '0x2a55205a';

async function getRoyaltyInfo(contract, tokenId, salePrice) {
    // Check if contract supports ERC2981
    const supportsRoyalty = await contract.supportsInterface(ERC2981_INTERFACE_ID);
    
    if (!supportsRoyalty) {
        return { receiver: ethers.ZeroAddress, royaltyAmount: 0n };
    }

    // Get royalty info
    const [receiver, royaltyAmount] = await contract.royaltyInfo(tokenId, salePrice);

    return {
        receiver,
        royaltyAmount,
        royaltyPercentage: Number(royaltyAmount * 10000n / salePrice) / 100
    };
}

// Example usage
const salePrice = ethers.parseEther('1.0');
const royaltyInfo = await getRoyaltyInfo(nftContract, tokenId, salePrice);

console.log('Receiver:', royaltyInfo.receiver);
console.log('Amount:', ethers.formatEther(royaltyInfo.royaltyAmount), 'ETH');
console.log('Percentage:', royaltyInfo.royaltyPercentage, '%');
```

---

## NFT Marketplace

### Simple Marketplace

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/IERC721.sol";
import "@openzeppelin/contracts/token/common/ERC2981.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract NFTMarketplace is ReentrancyGuard, Ownable {
    struct Listing {
        address seller;
        uint256 price;
        bool active;
    }

    // Marketplace fee (2.5%)
    uint256 public constant MARKETPLACE_FEE = 250; // 2.5% in basis points
    uint256 public constant FEE_DENOMINATOR = 10000;

    // nftContract => tokenId => Listing
    mapping(address => mapping(uint256 => Listing)) public listings;

    event Listed(
        address indexed nftContract,
        uint256 indexed tokenId,
        address indexed seller,
        uint256 price
    );

    event Sale(
        address indexed nftContract,
        uint256 indexed tokenId,
        address indexed seller,
        address buyer,
        uint256 price
    );

    event ListingCancelled(
        address indexed nftContract,
        uint256 indexed tokenId,
        address indexed seller
    );

    constructor() Ownable(msg.sender) {}

    // List NFT for sale
    function listItem(
        address nftContract,
        uint256 tokenId,
        uint256 price
    ) external nonReentrant {
        require(price > 0, "Price must be > 0");

        IERC721 nft = IERC721(nftContract);
        require(nft.ownerOf(tokenId) == msg.sender, "Not token owner");
        require(
            nft.getApproved(tokenId) == address(this) ||
            nft.isApprovedForAll(msg.sender, address(this)),
            "Marketplace not approved"
        );

        listings[nftContract][tokenId] = Listing({
            seller: msg.sender,
            price: price,
            active: true
        });

        emit Listed(nftContract, tokenId, msg.sender, price);
    }

    // Buy NFT
    function buyItem(address nftContract, uint256 tokenId) 
        external 
        payable 
        nonReentrant 
    {
        Listing memory listing = listings[nftContract][tokenId];
        require(listing.active, "Not listed");
        require(msg.value >= listing.price, "Insufficient payment");

        // Mark as inactive
        listings[nftContract][tokenId].active = false;

        // Calculate fees
        uint256 marketplaceFee = (listing.price * MARKETPLACE_FEE) / FEE_DENOMINATOR;
        uint256 royaltyAmount = 0;
        address royaltyReceiver = address(0);

        // Check for royalties
        try IERC2981(nftContract).royaltyInfo(tokenId, listing.price) 
            returns (address receiver, uint256 royalty) 
        {
            royaltyAmount = royalty;
            royaltyReceiver = receiver;
        } catch {}

        // Calculate seller proceeds
        uint256 sellerProceeds = listing.price - marketplaceFee - royaltyAmount;

        // Transfer NFT
        IERC721(nftContract).safeTransferFrom(listing.seller, msg.sender, tokenId);

        // Pay seller
        payable(listing.seller).transfer(sellerProceeds);

        // Pay marketplace fee
        payable(owner()).transfer(marketplaceFee);

        // Pay royalty
        if (royaltyAmount > 0 && royaltyReceiver != address(0)) {
            payable(royaltyReceiver).transfer(royaltyAmount);
        }

        // Refund excess
        if (msg.value > listing.price) {
            payable(msg.sender).transfer(msg.value - listing.price);
        }

        emit Sale(nftContract, tokenId, listing.seller, msg.sender, listing.price);
    }

    // Cancel listing
    function cancelListing(address nftContract, uint256 tokenId) external {
        Listing memory listing = listings[nftContract][tokenId];
        require(listing.seller == msg.sender, "Not seller");
        require(listing.active, "Not listed");

        listings[nftContract][tokenId].active = false;

        emit ListingCancelled(nftContract, tokenId, msg.sender);
    }

    // Update listing price
    function updateListing(
        address nftContract,
        uint256 tokenId,
        uint256 newPrice
    ) external {
        Listing storage listing = listings[nftContract][tokenId];
        require(listing.seller == msg.sender, "Not seller");
        require(listing.active, "Not listed");
        require(newPrice > 0, "Price must be > 0");

        listing.price = newPrice;

        emit Listed(nftContract, tokenId, msg.sender, newPrice);
    }

    // Get listing
    function getListing(address nftContract, uint256 tokenId)
        external
        view
        returns (Listing memory)
    {
        return listings[nftContract][tokenId];
    }
}
```

### Auction Marketplace

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/IERC721.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";

contract NFTAuction is ReentrancyGuard {
    struct Auction {
        address seller;
        uint256 startingPrice;
        uint256 endTime;
        address highestBidder;
        uint256 highestBid;
        bool active;
    }

    mapping(address => mapping(uint256 => Auction)) public auctions;

    event AuctionCreated(
        address indexed nftContract,
        uint256 indexed tokenId,
        address indexed seller,
        uint256 startingPrice,
        uint256 duration
    );

    event BidPlaced(
        address indexed nftContract,
        uint256 indexed tokenId,
        address indexed bidder,
        uint256 amount
    );

    event AuctionEnded(
        address indexed nftContract,
        uint256 indexed tokenId,
        address winner,
        uint256 amount
    );

    // Create auction
    function createAuction(
        address nftContract,
        uint256 tokenId,
        uint256 startingPrice,
        uint256 duration
    ) external nonReentrant {
        require(startingPrice > 0, "Starting price must be > 0");
        require(duration >= 1 hours, "Duration must be >= 1 hour");

        IERC721 nft = IERC721(nftContract);
        require(nft.ownerOf(tokenId) == msg.sender, "Not token owner");
        require(
            nft.getApproved(tokenId) == address(this) ||
            nft.isApprovedForAll(msg.sender, address(this)),
            "Marketplace not approved"
        );

        auctions[nftContract][tokenId] = Auction({
            seller: msg.sender,
            startingPrice: startingPrice,
            endTime: block.timestamp + duration,
            highestBidder: address(0),
            highestBid: 0,
            active: true
        });

        emit AuctionCreated(nftContract, tokenId, msg.sender, startingPrice, duration);
    }

    // Place bid
    function placeBid(address nftContract, uint256 tokenId) 
        external 
        payable 
        nonReentrant 
    {
        Auction storage auction = auctions[nftContract][tokenId];
        require(auction.active, "Auction not active");
        require(block.timestamp < auction.endTime, "Auction ended");
        require(msg.value >= auction.startingPrice, "Bid below starting price");
        require(msg.value > auction.highestBid, "Bid not high enough");

        // Refund previous bidder
        if (auction.highestBidder != address(0)) {
            payable(auction.highestBidder).transfer(auction.highestBid);
        }

        auction.highestBidder = msg.sender;
        auction.highestBid = msg.value;

        emit BidPlaced(nftContract, tokenId, msg.sender, msg.value);
    }

    // End auction
    function endAuction(address nftContract, uint256 tokenId) 
        external 
        nonReentrant 
    {
        Auction storage auction = auctions[nftContract][tokenId];
        require(auction.active, "Auction not active");
        require(block.timestamp >= auction.endTime, "Auction not ended");

        auction.active = false;

        if (auction.highestBidder != address(0)) {
            // Transfer NFT to winner
            IERC721(nftContract).safeTransferFrom(
                auction.seller,
                auction.highestBidder,
                tokenId
            );

            // Pay seller
            payable(auction.seller).transfer(auction.highestBid);

            emit AuctionEnded(nftContract, tokenId, auction.highestBidder, auction.highestBid);
        } else {
            emit AuctionEnded(nftContract, tokenId, address(0), 0);
        }
    }

    // Cancel auction (only if no bids)
    function cancelAuction(address nftContract, uint256 tokenId) external {
        Auction storage auction = auctions[nftContract][tokenId];
        require(auction.seller == msg.sender, "Not seller");
        require(auction.active, "Auction not active");
        require(auction.highestBidder == address(0), "Auction has bids");

        auction.active = false;
    }
}
```

---

## OpenSea Integration

### OpenSea Compatible Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import "@openzeppelin/contracts/token/common/ERC2981.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract OpenSeaNFT is ERC721URIStorage, ERC2981, Ownable {
    uint256 private _nextTokenId;
    string private _contractURI;

    constructor(
        string memory name,
        string memory symbol,
        string memory contractURI_
    ) ERC721(name, symbol) Ownable(msg.sender) {
        _contractURI = contractURI_;
        // Set 5% royalty
        _setDefaultRoyalty(msg.sender, 500);
    }

    function mint(address to, string memory tokenURI_) public onlyOwner {
        uint256 tokenId = _nextTokenId++;
        _safeMint(to, tokenId);
        _setTokenURI(tokenId, tokenURI_);
    }

    // Contract-level metadata for OpenSea
    function contractURI() public view returns (string memory) {
        return _contractURI;
    }

    function setContractURI(string memory contractURI_) external onlyOwner {
        _contractURI = contractURI_;
    }

    // Required overrides
    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721URIStorage, ERC2981)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }

    function tokenURI(uint256 tokenId)
        public
        view
        override(ERC721URIStorage)
        returns (string memory)
    {
        return super.tokenURI(tokenId);
    }
}
```

**Contract Metadata (contractURI):**

```json
{
  "name": "My NFT Collection",
  "description": "A collection of unique NFTs",
  "image": "ipfs://QmCollectionImage",
  "external_link": "https://example.com",
  "seller_fee_basis_points": 500,
  "fee_recipient": "0xYourAddress"
}
```

### OpenSea API Integration

```javascript
import { ethers } from 'ethers';

const OPENSEA_API = 'https://api.opensea.io/api/v2';
const API_KEY = process.env.OPENSEA_API_KEY;

// Get asset
async function getAsset(contractAddress, tokenId) {
    const response = await fetch(
        `${OPENSEA_API}/chain/ethereum/contract/${contractAddress}/nfts/${tokenId}`,
        {
            headers: {
                'X-API-KEY': API_KEY
            }
        }
    );
    return await response.json();
}

// Get collection stats
async function getCollectionStats(collectionSlug) {
    const response = await fetch(
        `${OPENSEA_API}/collections/${collectionSlug}/stats`,
        {
            headers: {
                'X-API-KEY': API_KEY
            }
        }
    );
    return await response.json();
}

// Create listing
async function createListing(signer, nftContract, tokenId, price) {
    // First, approve OpenSea's Seaport contract
    const seaportAddress = '0x00000000000000ADc04C56Bf30aC9d3c0aAF14dC';
    
    const nft = new ethers.Contract(nftContract, [
        'function approve(address to, uint256 tokenId) external'
    ], signer);
    
    const tx = await nft.approve(seaportAddress, tokenId);
    await tx.wait();
    
    console.log('Approved OpenSea Seaport');
    console.log('Complete listing on OpenSea website');
}
```

---

## Complete NFT Collection

### Full-Featured NFT

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/extensions/ERC721Enumerable.sol";
import "@openzeppelin/contracts/token/common/ERC2981.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/utils/cryptography/MerkleProof.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

contract CompleteNFTCollection is 
    ERC721Enumerable, 
    ERC2981, 
    Ownable, 
    ReentrancyGuard 
{
    using Strings for uint256;

    // Collection settings
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public constant MAX_PER_WALLET = 5;
    uint256 public constant RESERVED_TOKENS = 100;

    // Pricing
    uint256 public constant PRESALE_PRICE = 0.03 ether;
    uint256 public constant PUBLIC_PRICE = 0.05 ether;

    // Sale state
    enum SalePhase { Closed, Presale, Public }
    SalePhase public salePhase = SalePhase.Closed;

    // Metadata
    string private _baseTokenURI;
    string private _contractURI;
    bool public metadataFrozen = false;

    // Whitelist
    bytes32 public merkleRoot;
    mapping(address => uint256) public presaleMinted;
    mapping(address => uint256) public publicMinted;

    // Team wallets
    address private constant TEAM_WALLET = 0x1234567890123456789012345678901234567890;
    address private constant DEV_WALLET = 0xABCDEF123456789012345678901234567890ABCD;

    uint256 private _nextTokenId;
    uint256 private _reservedMinted;

    event MetadataFrozen();
    event SalePhaseChanged(SalePhase phase);

    constructor(
        string memory name,
        string memory symbol,
        string memory baseURI,
        string memory contractURI_,
        bytes32 _merkleRoot
    ) ERC721(name, symbol) Ownable(msg.sender) {
        _baseTokenURI = baseURI;
        _contractURI = contractURI_;
        merkleRoot = _merkleRoot;
        
        // 5% royalty to owner
        _setDefaultRoyalty(msg.sender, 500);
    }

    // Presale mint with Merkle proof
    function presaleMint(
        uint256 quantity,
        uint256 maxAllowance,
        bytes32[] calldata proof
    ) external payable nonReentrant {
        require(salePhase == SalePhase.Presale, "Presale not active");
        require(quantity > 0, "Quantity must be > 0");
        require(
            _nextTokenId + quantity <= MAX_SUPPLY - (RESERVED_TOKENS - _reservedMinted),
            "Exceeds max supply"
        );
        require(msg.value >= PRESALE_PRICE * quantity, "Insufficient payment");

        // Verify Merkle proof
        bytes32 leaf = keccak256(abi.encodePacked(msg.sender, maxAllowance));
        require(MerkleProof.verify(proof, merkleRoot, leaf), "Invalid proof");

        require(
            presaleMinted[msg.sender] + quantity <= maxAllowance,
            "Exceeds presale allowance"
        );

        presaleMinted[msg.sender] += quantity;

        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(msg.sender, _nextTokenId++);
        }
    }

    // Public mint
    function publicMint(uint256 quantity) external payable nonReentrant {
        require(salePhase == SalePhase.Public, "Public sale not active");
        require(quantity > 0, "Quantity must be > 0");
        require(
            _nextTokenId + quantity <= MAX_SUPPLY - (RESERVED_TOKENS - _reservedMinted),
            "Exceeds max supply"
        );
        require(msg.value >= PUBLIC_PRICE * quantity, "Insufficient payment");
        require(
            publicMinted[msg.sender] + quantity <= MAX_PER_WALLET,
            "Exceeds max per wallet"
        );

        publicMinted[msg.sender] += quantity;

        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(msg.sender, _nextTokenId++);
        }
    }

    // Reserved mint for team
    function reservedMint(address to, uint256 quantity) external onlyOwner {
        require(
            _reservedMinted + quantity <= RESERVED_TOKENS,
            "Exceeds reserved supply"
        );

        _reservedMinted += quantity;

        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(to, _nextTokenId++);
        }
    }

    // Sale phase management
    function setSalePhase(SalePhase phase) external onlyOwner {
        salePhase = phase;
        emit SalePhaseChanged(phase);
    }

    function setMerkleRoot(bytes32 _merkleRoot) external onlyOwner {
        merkleRoot = _merkleRoot;
    }

    // Metadata
    function _baseURI() internal view override returns (string memory) {
        return _baseTokenURI;
    }

    function setBaseURI(string memory baseURI) external onlyOwner {
        require(!metadataFrozen, "Metadata is frozen");
        _baseTokenURI = baseURI;
    }

    function freezeMetadata() external onlyOwner {
        metadataFrozen = true;
        emit MetadataFrozen();
    }

    function tokenURI(uint256 tokenId) 
        public 
        view 
        override 
        returns (string memory) 
    {
        require(ownerOf(tokenId) != address(0), "Token does not exist");
        
        string memory baseURI = _baseURI();
        return bytes(baseURI).length > 0
            ? string(abi.encodePacked(baseURI, tokenId.toString(), ".json"))
            : "";
    }

    function contractURI() public view returns (string memory) {
        return _contractURI;
    }

    function setContractURI(string memory contractURI_) external onlyOwner {
        _contractURI = contractURI_;
    }

    // Royalty
    function setDefaultRoyalty(address receiver, uint96 feeNumerator) 
        external 
        onlyOwner 
    {
        _setDefaultRoyalty(receiver, feeNumerator);
    }

    // Withdraw funds
    function withdraw() external onlyOwner {
        uint256 balance = address(this).balance;
        uint256 teamShare = (balance * 80) / 100;
        uint256 devShare = balance - teamShare;

        payable(TEAM_WALLET).transfer(teamShare);
        payable(DEV_WALLET).transfer(devShare);
    }

    // Get tokens owned by address
    function tokensOfOwner(address owner) 
        external 
        view 
        returns (uint256[] memory) 
    {
        uint256 tokenCount = balanceOf(owner);
        uint256[] memory tokens = new uint256[](tokenCount);
        
        for (uint256 i = 0; i < tokenCount; i++) {
            tokens[i] = tokenOfOwnerByIndex(owner, i);
        }
        
        return tokens;
    }

    // Required overrides
    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721Enumerable, ERC2981)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}
```

---

## Gas Optimization

### Optimization Techniques

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";

contract OptimizedNFT is ERC721 {
    // ❌ BAD: Using uint256 for token counter
    // uint256 private _nextTokenId;
    
    // ✅ GOOD: Using uint64 (enough for 18 quintillion tokens)
    uint64 private _nextTokenId;
    
    // ✅ GOOD: Pack state variables in same slot
    uint64 public constant MAX_SUPPLY = 10000;
    uint64 public mintPrice = 0.05 ether;
    bool public mintActive = false;
    
    // ❌ BAD: Individual variables
    // mapping(address => uint256) public presaleMinted;
    // mapping(address => uint256) public publicMinted;
    
    // ✅ GOOD: Packed struct
    struct MintData {
        uint128 presaleMinted;
        uint128 publicMinted;
    }
    mapping(address => MintData) public mintData;
    
    constructor() ERC721("Optimized", "OPT") {}
    
    // ✅ Use unchecked for counters that can't overflow
    function mint(uint256 quantity) external payable {
        require(mintActive, "Not active");
        require(msg.value >= mintPrice * quantity, "Insufficient");
        
        unchecked {
            for (uint256 i = 0; i < quantity; i++) {
                _safeMint(msg.sender, _nextTokenId++);
            }
        }
    }
    
    // ✅ Use calldata instead of memory for external functions
    function mintBatch(address[] calldata recipients) external {
        uint256 length = recipients.length;
        
        unchecked {
            for (uint256 i = 0; i < length; i++) {
                _safeMint(recipients[i], _nextTokenId++);
            }
        }
    }
}
```

### ERC721A (Gas-Efficient Batch Minting)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "erc721a/contracts/ERC721A.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract GasEfficientNFT is ERC721A, Ownable {
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public constant MINT_PRICE = 0.05 ether;
    uint256 public constant MAX_PER_TX = 10;

    string private _baseTokenURI;

    constructor(string memory baseURI) 
        ERC721A("Gas Efficient NFT", "GENFT") 
        Ownable(msg.sender) 
    {
        _baseTokenURI = baseURI;
    }

    // ERC721A makes batch minting extremely gas efficient
    function mint(uint256 quantity) external payable {
        require(quantity <= MAX_PER_TX, "Exceeds max per tx");
        require(_totalMinted() + quantity <= MAX_SUPPLY, "Exceeds max supply");
        require(msg.value >= MINT_PRICE * quantity, "Insufficient payment");

        _mint(msg.sender, quantity);
    }

    function _baseURI() internal view override returns (string memory) {
        return _baseTokenURI;
    }

    function setBaseURI(string memory baseURI) external onlyOwner {
        _baseTokenURI = baseURI;
    }

    function withdraw() external onlyOwner {
        payable(owner()).transfer(address(this).balance);
    }
}
```

---

## Security Best Practices

### Security Checklist

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";
import "@openzeppelin/contracts/security/Pausable.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract SecureNFT is ERC721, ReentrancyGuard, Pausable, Ownable {
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public mintPrice = 0.05 ether;
    uint256 private _nextTokenId;

    constructor() ERC721("Secure NFT", "SNFT") Ownable(msg.sender) {}

    // ✅ Use nonReentrant for all payable functions
    // ✅ Use whenNotPaused for mint functions
    function mint(uint256 quantity) 
        external 
        payable 
        nonReentrant 
        whenNotPaused 
    {
        require(quantity > 0, "Quantity must be > 0");
        require(_nextTokenId + quantity <= MAX_SUPPLY, "Exceeds max supply");
        require(msg.value >= mintPrice * quantity, "Insufficient payment");
        
        // ✅ Effects before interactions
        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(msg.sender, _nextTokenId++);
        }
        
        // ✅ Refund excess (interaction at end)
        if (msg.value > mintPrice * quantity) {
            payable(msg.sender).transfer(msg.value - mintPrice * quantity);
        }
    }

    // ✅ Use pull pattern for withdrawals
    function withdraw() external onlyOwner {
        uint256 balance = address(this).balance;
        require(balance > 0, "No balance");
        
        (bool success, ) = payable(owner()).call{value: balance}("");
        require(success, "Transfer failed");
    }

    // ✅ Emergency pause
    function pause() external onlyOwner {
        _pause();
    }

    function unpause() external onlyOwner {
        _unpause();
    }

    // ✅ Input validation
    function setMintPrice(uint256 newPrice) external onlyOwner {
        require(newPrice > 0, "Price must be > 0");
        require(newPrice <= 1 ether, "Price too high");
        mintPrice = newPrice;
    }

    // ✅ Owner cannot mint beyond max supply
    function ownerMint(address to, uint256 quantity) external onlyOwner {
        require(_nextTokenId + quantity <= MAX_SUPPLY, "Exceeds max supply");
        
        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(to, _nextTokenId++);
        }
    }
}
```

### Common Vulnerabilities

```solidity
// ❌ VULNERABLE EXAMPLES - DO NOT USE

// 1. Reentrancy
function vulnerableMint() external payable {
    // ❌ BAD: External call before state change
    _safeMint(msg.sender, _nextTokenId);
    _nextTokenId++; // State change after external call
}

// 2. Integer overflow (Solidity < 0.8.0)
function vulnerableCounter() external {
    // ❌ BAD: No overflow check in old versions
    _nextTokenId++;
}

// 3. Unprotected withdraw
function vulnerableWithdraw() external {
    // ❌ BAD: No access control
    payable(msg.sender).transfer(address(this).balance);
}

// 4. Front-running
function vulnerablePresale(address user) external {
    // ❌ BAD: Can be front-run to add addresses
    whitelist[user] = true;
}

// 5. Denial of Service
function vulnerableBatchMint(address[] memory recipients) external {
    // ❌ BAD: Unbounded loop
    for (uint256 i = 0; i < recipients.length; i++) {
        _safeMint(recipients[i], _nextTokenId++);
    }
}
```

---

## Summary

### Key Takeaways

1. **ERC721**: Standard for unique NFTs
2. **ERC1155**: Multi-token standard (fungible + non-fungible)
3. **Metadata**: On-chain vs IPFS storage
4. **Minting**: Public, presale, whitelist, Dutch auction
5. **Merkle Trees**: Gas-efficient whitelisting
6. **Royalties**: EIP-2981 for creator fees
7. **Marketplace**: Fixed price and auction implementations
8. **OpenSea**: Contract metadata and API integration
9. **Gas Optimization**: ERC721A, packing, unchecked
10. **Security**: Reentrancy, access control, input validation

### Development Workflow

```
1. Design
   - Token type (ERC721 vs ERC1155)
   - Supply, pricing, mint mechanism
   - Metadata storage strategy

2. Implementation
   - Smart contract development
   - Metadata generation
   - IPFS upload

3. Testing
   - Unit tests for all functions
   - Security audits
   - Gas optimization

4. Deployment
   - Deploy to testnet
   - Verify on Etherscan
   - Test minting flow

5. Launch
   - Deploy to mainnet
   - List on OpenSea
   - Marketing and community
```

### Resources

- **OpenZeppelin Contracts**: https://docs.openzeppelin.com/contracts/
- **ERC721A**: https://www.erc721a.org/
- **EIP-721**: https://eips.ethereum.org/EIPS/eip-721
- **EIP-1155**: https://eips.ethereum.org/EIPS/eip-1155
- **EIP-2981**: https://eips.ethereum.org/EIPS/eip-2981
- **IPFS**: https://docs.ipfs.tech/
- **Pinata**: https://docs.pinata.cloud/
- **OpenSea Docs**: https://docs.opensea.io/

---

*This guide covers complete NFT development from basic ERC721 to production-ready collections with marketplace integration.*
