# NFT Deep Dive: ERC-721 & ERC-1155

> Build, deploy, and understand NFT standards

## What are NFTs?

Non-Fungible Tokens (NFTs) are unique digital assets on the blockchain. Unlike ERC-20 tokens where each token is identical, each NFT has unique properties.

```
┌────────────────────────────────────────────────────────────────┐
│                  FUNGIBLE vs NON-FUNGIBLE                       │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  FUNGIBLE (ERC-20)           NON-FUNGIBLE (ERC-721)            │
│  ─────────────────           ─────────────────────             │
│                                                                 │
│  1 ETH = 1 ETH               NFT #1 ≠ NFT #2                   │
│  ┌───┐ ┌───┐                 ┌───────┐ ┌───────┐               │
│  │ $ │=│ $ │                 │ 🎨    │≠│ 🖼️    │               │
│  └───┘ └───┘                 │ #0001 │ │ #0002 │               │
│                              └───────┘ └───────┘               │
│  Interchangeable             Unique ownership                  │
│  Any 1 USDC = any other      Each token is distinct            │
│                                                                 │
│  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━   │
│                                                                 │
│  SEMI-FUNGIBLE (ERC-1155)                                       │
│  ────────────────────────                                       │
│                                                                 │
│  Token ID 1: Sword (qty: 1000)   ← Fungible within type        │
│  Token ID 2: Shield (qty: 500)                                  │
│  Token ID 3: Legendary Armor (qty: 1)  ← Unique                │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## ERC-721 Standard

### Core Interface

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IERC721 {
    // Events
    event Transfer(address indexed from, address indexed to, uint256 indexed tokenId);
    event Approval(address indexed owner, address indexed approved, uint256 indexed tokenId);
    event ApprovalForAll(address indexed owner, address indexed operator, bool approved);
    
    // Query functions
    function balanceOf(address owner) external view returns (uint256 balance);
    function ownerOf(uint256 tokenId) external view returns (address owner);
    
    // Transfer functions
    function safeTransferFrom(address from, address to, uint256 tokenId, bytes calldata data) external;
    function safeTransferFrom(address from, address to, uint256 tokenId) external;
    function transferFrom(address from, address to, uint256 tokenId) external;
    
    // Approval functions
    function approve(address to, uint256 tokenId) external;
    function setApprovalForAll(address operator, bool approved) external;
    function getApproved(uint256 tokenId) external view returns (address operator);
    function isApprovedForAll(address owner, address operator) external view returns (bool);
}
```

### Complete NFT Implementation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721URIStorage.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721Enumerable.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721Royalty.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

/**
 * @title AdvancedNFT
 * @notice Full-featured NFT with metadata, enumeration, and royalties
 */
contract AdvancedNFT is 
    ERC721, 
    ERC721URIStorage, 
    ERC721Enumerable, 
    ERC721Royalty,
    Ownable 
{
    using Strings for uint256;
    
    // ═══════════════════════════════════════════════════════════════
    // STATE
    // ═══════════════════════════════════════════════════════════════
    
    uint256 private _tokenIdCounter;
    
    string public baseURI;
    string public contractURI; // OpenSea collection metadata
    
    uint256 public maxSupply = 10000;
    uint256 public mintPrice = 0.08 ether;
    
    bool public paused = true;
    bool public revealed;
    
    string public hiddenMetadataUri;
    
    // ═══════════════════════════════════════════════════════════════
    // CONSTRUCTOR
    // ═══════════════════════════════════════════════════════════════
    
    constructor(
        string memory name_,
        string memory symbol_,
        string memory hiddenUri_,
        address royaltyReceiver_,
        uint96 royaltyBps_  // 500 = 5%
    ) ERC721(name_, symbol_) Ownable(msg.sender) {
        hiddenMetadataUri = hiddenUri_;
        _setDefaultRoyalty(royaltyReceiver_, royaltyBps_);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // MINTING
    // ═══════════════════════════════════════════════════════════════
    
    function mint(uint256 quantity) external payable {
        require(!paused, "Minting paused");
        require(quantity > 0 && quantity <= 10, "Invalid quantity");
        require(_tokenIdCounter + quantity <= maxSupply, "Max supply exceeded");
        require(msg.value >= mintPrice * quantity, "Insufficient payment");
        
        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(msg.sender, _tokenIdCounter);
            _tokenIdCounter++;
        }
    }
    
    function ownerMint(address to, uint256 quantity) external onlyOwner {
        require(_tokenIdCounter + quantity <= maxSupply, "Max supply exceeded");
        
        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(to, _tokenIdCounter);
            _tokenIdCounter++;
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // METADATA
    // ═══════════════════════════════════════════════════════════════
    
    function tokenURI(uint256 tokenId) 
        public 
        view 
        override(ERC721, ERC721URIStorage) 
        returns (string memory) 
    {
        _requireOwned(tokenId);
        
        if (!revealed) {
            return hiddenMetadataUri;
        }
        
        return string(abi.encodePacked(baseURI, tokenId.toString(), ".json"));
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ADMIN
    // ═══════════════════════════════════════════════════════════════
    
    function reveal(string memory newBaseURI) external onlyOwner {
        baseURI = newBaseURI;
        revealed = true;
    }
    
    function setPaused(bool paused_) external onlyOwner {
        paused = paused_;
    }
    
    function setMintPrice(uint256 price_) external onlyOwner {
        mintPrice = price_;
    }
    
    function setContractURI(string memory uri_) external onlyOwner {
        contractURI = uri_;
    }
    
    function withdraw() external onlyOwner {
        (bool success,) = owner().call{value: address(this).balance}("");
        require(success, "Withdraw failed");
    }
    
    // ═══════════════════════════════════════════════════════════════
    // VIEW FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    function totalMinted() external view returns (uint256) {
        return _tokenIdCounter;
    }
    
    function tokensOfOwner(address owner_) external view returns (uint256[] memory) {
        uint256 balance = balanceOf(owner_);
        uint256[] memory tokens = new uint256[](balance);
        
        for (uint256 i = 0; i < balance; i++) {
            tokens[i] = tokenOfOwnerByIndex(owner_, i);
        }
        
        return tokens;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // REQUIRED OVERRIDES
    // ═══════════════════════════════════════════════════════════════
    
    function _update(address to, uint256 tokenId, address auth)
        internal
        override(ERC721, ERC721Enumerable)
        returns (address)
    {
        return super._update(to, tokenId, auth);
    }

    function _increaseBalance(address account, uint128 value)
        internal
        override(ERC721, ERC721Enumerable)
    {
        super._increaseBalance(account, value);
    }

    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, ERC721Enumerable, ERC721URIStorage, ERC721Royalty)
        returns (bool)
    {
        return super.supportsInterface(interfaceId);
    }
}
```

---

## ERC-1155 Multi-Token Standard

### Why ERC-1155?

```
┌────────────────────────────────────────────────────────────────┐
│                    ERC-1155 BENEFITS                            │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. BATCH OPERATIONS                                            │
│     Transfer multiple tokens in one transaction                 │
│     ┌─────────────────────────────────────────────────┐        │
│     │  ERC-721: Transfer A, Transfer B, Transfer C    │        │
│     │           (3 transactions)                      │        │
│     │                                                  │        │
│     │  ERC-1155: BatchTransfer([A, B, C])             │        │
│     │           (1 transaction)                       │        │
│     └─────────────────────────────────────────────────┘        │
│                                                                 │
│  2. MIXED FUNGIBILITY                                           │
│     Same contract for fungible AND non-fungible tokens          │
│                                                                 │
│  3. GAS EFFICIENCY                                              │
│     ~50% cheaper for batch operations                           │
│                                                                 │
│  4. ATOMIC SWAPS                                                │
│     Trade multiple items atomically                             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

### ERC-1155 Implementation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC1155/ERC1155.sol";
import "@openzeppelin/contracts/token/ERC1155/extensions/ERC1155Supply.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

/**
 * @title GameItems
 * @notice ERC-1155 for game items with fungible and non-fungible tokens
 */
contract GameItems is ERC1155, ERC1155Supply, Ownable {
    using Strings for uint256;
    
    // Token type definitions
    uint256 public constant GOLD = 0;      // Fungible
    uint256 public constant SILVER = 1;    // Fungible
    uint256 public constant SWORD = 2;     // Semi-fungible
    uint256 public constant SHIELD = 3;    // Semi-fungible
    
    // For truly unique items (legendary)
    uint256 private _legendaryCounter = 1000;
    
    string public name;
    string public symbol;
    string public baseURI;
    
    // Max supply per token type (0 = unlimited)
    mapping(uint256 => uint256) public maxSupply;
    
    // Price per token type
    mapping(uint256 => uint256) public mintPrice;
    
    constructor(
        string memory name_,
        string memory symbol_,
        string memory baseURI_
    ) ERC1155(baseURI_) Ownable(msg.sender) {
        name = name_;
        symbol = symbol_;
        baseURI = baseURI_;
        
        // Set max supplies
        maxSupply[SWORD] = 10000;
        maxSupply[SHIELD] = 5000;
        
        // Set prices
        mintPrice[SWORD] = 0.01 ether;
        mintPrice[SHIELD] = 0.02 ether;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // MINTING
    // ═══════════════════════════════════════════════════════════════
    
    function mint(uint256 id, uint256 amount) external payable {
        require(amount > 0, "Amount must be > 0");
        
        uint256 max = maxSupply[id];
        if (max > 0) {
            require(totalSupply(id) + amount <= max, "Max supply exceeded");
        }
        
        uint256 price = mintPrice[id];
        if (price > 0) {
            require(msg.value >= price * amount, "Insufficient payment");
        }
        
        _mint(msg.sender, id, amount, "");
    }
    
    function mintBatch(
        uint256[] calldata ids,
        uint256[] calldata amounts
    ) external payable {
        require(ids.length == amounts.length, "Length mismatch");
        
        uint256 totalCost;
        
        for (uint256 i = 0; i < ids.length; i++) {
            uint256 max = maxSupply[ids[i]];
            if (max > 0) {
                require(
                    totalSupply(ids[i]) + amounts[i] <= max,
                    "Max supply exceeded"
                );
            }
            
            totalCost += mintPrice[ids[i]] * amounts[i];
        }
        
        require(msg.value >= totalCost, "Insufficient payment");
        
        _mintBatch(msg.sender, ids, amounts, "");
    }
    
    // Mint unique legendary item
    function mintLegendary(address to) external onlyOwner returns (uint256) {
        uint256 legendaryId = _legendaryCounter++;
        _mint(to, legendaryId, 1, "");
        return legendaryId;
    }
    
    // ═══════════════════════════════════════════════════════════════
    // METADATA
    // ═══════════════════════════════════════════════════════════════
    
    function uri(uint256 tokenId) public view override returns (string memory) {
        return string(abi.encodePacked(baseURI, tokenId.toString(), ".json"));
    }
    
    function setURI(string memory newuri) external onlyOwner {
        baseURI = newuri;
        _setURI(newuri);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ADMIN
    // ═══════════════════════════════════════════════════════════════
    
    function setMaxSupply(uint256 id, uint256 max) external onlyOwner {
        maxSupply[id] = max;
    }
    
    function setMintPrice(uint256 id, uint256 price) external onlyOwner {
        mintPrice[id] = price;
    }
    
    function airdrop(
        address[] calldata recipients,
        uint256 id,
        uint256 amount
    ) external onlyOwner {
        for (uint256 i = 0; i < recipients.length; i++) {
            _mint(recipients[i], id, amount, "");
        }
    }
    
    function withdraw() external onlyOwner {
        (bool success,) = owner().call{value: address(this).balance}("");
        require(success, "Withdraw failed");
    }
    
    // ═══════════════════════════════════════════════════════════════
    // REQUIRED OVERRIDES
    // ═══════════════════════════════════════════════════════════════
    
    function _update(
        address from,
        address to,
        uint256[] memory ids,
        uint256[] memory values
    ) internal override(ERC1155, ERC1155Supply) {
        super._update(from, to, ids, values);
    }
}
```

---

## NFT Metadata Standard

### JSON Schema

```json
{
  "name": "Awesome NFT #123",
  "description": "A unique digital collectible",
  "image": "ipfs://QmXxx.../123.png",
  "animation_url": "ipfs://QmXxx.../123.mp4",
  "external_url": "https://myproject.com/nft/123",
  "attributes": [
    {
      "trait_type": "Background",
      "value": "Blue"
    },
    {
      "trait_type": "Rarity",
      "value": "Legendary"
    },
    {
      "trait_type": "Power Level",
      "value": 95,
      "display_type": "number"
    },
    {
      "trait_type": "Birthday",
      "value": 1672531200,
      "display_type": "date"
    },
    {
      "trait_type": "Stamina",
      "value": 80,
      "max_value": 100,
      "display_type": "boost_percentage"
    }
  ]
}
```

### IPFS Metadata Script

```typescript
// scripts/uploadMetadata.ts
import { create } from 'ipfs-http-client';
import fs from 'fs';
import path from 'path';

const ipfs = create({ url: 'https://ipfs.infura.io:5001/api/v0' });

interface NFTMetadata {
  name: string;
  description: string;
  image: string;
  attributes: Array<{
    trait_type: string;
    value: string | number;
  }>;
}

async function uploadToIPFS() {
  const COLLECTION_SIZE = 100;
  const metadataList: NFTMetadata[] = [];
  
  // Upload images first
  console.log('Uploading images...');
  const imagesDir = './images';
  const imageHashes: string[] = [];
  
  for (let i = 0; i < COLLECTION_SIZE; i++) {
    const imagePath = path.join(imagesDir, `${i}.png`);
    const imageData = fs.readFileSync(imagePath);
    const result = await ipfs.add(imageData);
    imageHashes.push(result.cid.toString());
    console.log(`Image ${i}: ipfs://${result.cid}`);
  }
  
  // Create metadata
  console.log('Creating metadata...');
  for (let i = 0; i < COLLECTION_SIZE; i++) {
    const metadata: NFTMetadata = {
      name: `My NFT #${i}`,
      description: 'An awesome NFT from my collection',
      image: `ipfs://${imageHashes[i]}`,
      attributes: [
        { trait_type: 'Background', value: getRandomBackground() },
        { trait_type: 'Rarity', value: getRarity(i) },
        { trait_type: 'Edition', value: i },
      ],
    };
    metadataList.push(metadata);
  }
  
  // Upload metadata
  console.log('Uploading metadata...');
  const metadataHashes: string[] = [];
  
  for (let i = 0; i < COLLECTION_SIZE; i++) {
    const result = await ipfs.add(JSON.stringify(metadataList[i]));
    metadataHashes.push(result.cid.toString());
    console.log(`Metadata ${i}: ipfs://${result.cid}`);
  }
  
  // Create folder with all metadata files
  const folderFiles = metadataList.map((metadata, i) => ({
    path: `${i}.json`,
    content: JSON.stringify(metadata),
  }));
  
  let folderCid = '';
  for await (const result of ipfs.addAll(folderFiles, { wrapWithDirectory: true })) {
    if (result.path === '') {
      folderCid = result.cid.toString();
    }
  }
  
  console.log(`\nBase URI: ipfs://${folderCid}/`);
  
  return folderCid;
}

function getRandomBackground(): string {
  const backgrounds = ['Red', 'Blue', 'Green', 'Yellow', 'Purple'];
  return backgrounds[Math.floor(Math.random() * backgrounds.length)];
}

function getRarity(index: number): string {
  if (index < 5) return 'Legendary';
  if (index < 20) return 'Epic';
  if (index < 50) return 'Rare';
  return 'Common';
}

uploadToIPFS().catch(console.error);
```

---

## Marketplace Integration

### OpenSea Standards

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/interfaces/IERC2981.sol";

/**
 * @title OpenSeaCompatible
 * @notice NFT with OpenSea compatibility features
 */
contract OpenSeaCompatible is ERC721, IERC2981 {
    // OpenSea Proxy Registry addresses
    address public constant OPENSEA_PROXY_MAINNET = 
        0xa5409ec958C83C3f309868babACA7c86DCB077c1;
    address public constant OPENSEA_PROXY_GOERLI = 
        0x58807baD0B376efc12F5AD86aAc70E78ed67deaE;
    
    string private _contractURI;
    address public royaltyReceiver;
    uint256 public royaltyBps = 500; // 5%
    
    constructor() ERC721("OpenSea Compatible", "OSC") {
        royaltyReceiver = msg.sender;
    }
    
    /**
     * @notice Contract-level metadata for OpenSea
     * @dev Return URL to JSON with name, description, image, etc.
     */
    function contractURI() external view returns (string memory) {
        return _contractURI;
    }
    
    function setContractURI(string memory uri_) external {
        _contractURI = uri_;
    }
    
    /**
     * @notice EIP-2981 royalty info
     */
    function royaltyInfo(uint256, uint256 salePrice)
        external
        view
        override
        returns (address receiver, uint256 royaltyAmount)
    {
        return (royaltyReceiver, (salePrice * royaltyBps) / 10000);
    }
    
    /**
     * @notice Override isApprovedForAll for OpenSea gas-free listings
     * @dev Allow OpenSea proxy to transfer without explicit approval
     */
    function isApprovedForAll(address owner, address operator)
        public
        view
        override
        returns (bool)
    {
        // Approve OpenSea proxy
        if (operator == OPENSEA_PROXY_MAINNET) {
            return true;
        }
        
        return super.isApprovedForAll(owner, operator);
    }
    
    function supportsInterface(bytes4 interfaceId)
        public
        view
        override(ERC721, IERC165)
        returns (bool)
    {
        return
            interfaceId == type(IERC2981).interfaceId ||
            super.supportsInterface(interfaceId);
    }
}
```

### Contract URI JSON

```json
{
  "name": "My NFT Collection",
  "description": "An amazing collection of unique digital art",
  "image": "ipfs://QmXxx.../collection-image.png",
  "banner_image": "ipfs://QmXxx.../banner.png",
  "external_link": "https://myproject.com",
  "seller_fee_basis_points": 500,
  "fee_recipient": "0x..."
}
```

---

## Best Practices

### Security Checklist

```solidity
// ✅ Use OpenZeppelin base contracts
// ✅ Implement proper access control
// ✅ Check for reentrancy on mint functions
// ✅ Validate all inputs
// ✅ Use pull payments for withdrawals
// ✅ Emit events for all state changes

contract SecureNFT is ERC721, ReentrancyGuard, Ownable {
    // ✅ Limit mints per transaction
    uint256 public constant MAX_PER_TX = 10;
    
    // ✅ Limit total supply
    uint256 public constant MAX_SUPPLY = 10000;
    
    function mint(uint256 quantity) external payable nonReentrant {
        // ✅ Input validation
        require(quantity > 0 && quantity <= MAX_PER_TX, "Invalid quantity");
        require(totalSupply() + quantity <= MAX_SUPPLY, "Sold out");
        require(msg.value >= price * quantity, "Underpaid");
        
        // ✅ Effects before interactions
        for (uint256 i = 0; i < quantity; i++) {
            _safeMint(msg.sender, totalSupply() + i);
        }
        
        // ✅ Emit event
        emit Minted(msg.sender, quantity);
    }
}
```

---

## Next Steps

1. **Build an NFT project** - [NFT Minting Tutorial](../../10-projects/intermediate/nft-minting/README.md)
2. **Learn about marketplaces** - Building your own marketplace
3. **Explore dynamic NFTs** - On-chain SVG generation
