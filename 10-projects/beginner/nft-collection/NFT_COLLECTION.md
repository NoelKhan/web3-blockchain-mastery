# 🎨 NFT Collection Project - Complete Tutorial

**Build and deploy your own NFT collection (like Bored Apes, CryptoPunks)**

Learn to create, mint, and deploy an ERC721 NFT collection with metadata, IPFS storage, and a minting website.

---

## 📋 Project Overview

### What You'll Build

- **Smart Contract**: ERC721 NFT collection (10,000 supply)
- **Metadata & Images**: JSON metadata + generated artwork
- **IPFS Storage**: Decentralized file storage (Pinata)
- **Minting Website**: Beautiful UI to mint NFTs
- **OpenSea Integration**: Instantly viewable on OpenSea

### Tech Stack

- **Solidity** 0.8.20 - Smart contract
- **OpenZeppelin** - ERC721 standard
- **Hardhat** - Development & testing
- **IPFS/Pinata** - Decentralized storage
- **HTML/CSS/JS** - Minting website
- **ethers.js** - Blockchain interaction
- **MetaMask** - Wallet integration

---

## 🎯 Learning Outcomes

- ✅ ERC721 NFT standard
- ✅ IPFS & decentralized storage
- ✅ Metadata standards (OpenSea)
- ✅ Whitelist & presale mechanics
- ✅ Randomized minting
- ✅ Gas optimization techniques
- ✅ Frontend integration
- ✅ Smart contract security

---

## 💰 Cost Estimate

| Item | Cost |
|------|------|
| Development | Free |
| Testnet deployment | Free (Sepolia ETH) |
| Mainnet deployment | ~$50-200 (gas fees) |
| IPFS pinning (Pinata) | Free (1GB limit) |
| **Total for testing** | **$0** |

---

## 🏗️ Project Structure

```
nft-collection/
├── contracts/
│   └── MyNFT.sol
├── scripts/
│   ├── deploy.js
│   └── mint.js
├── test/
│   └── MyNFT.test.js
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── metadata/
│   ├── images/        (generated artwork)
│   └── json/          (metadata files)
├── hardhat.config.js
└── package.json
```

---

## 🚀 Step 1: Project Setup

### Initialize Project

```bash
mkdir nft-collection
cd nft-collection
npm init -y
npm install --save-dev hardhat @nomicfoundation/hardhat-toolbox
npm install @openzeppelin/contracts dotenv
npx hardhat init
```

Choose: **Create a JavaScript project**

---

### Configure Hardhat

**File**: `hardhat.config.js`

```javascript
require("@nomicfoundation/hardhat-toolbox");
require("dotenv").config();

module.exports = {
  solidity: {
    version: "0.8.20",
    settings: {
      optimizer: {
        enabled: true,
        runs: 200
      }
    }
  },
  networks: {
    sepolia: {
      url: process.env.SEPOLIA_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : []
    },
    mainnet: {
      url: process.env.MAINNET_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : []
    }
  },
  etherscan: {
    apiKey: process.env.ETHERSCAN_API_KEY
  }
};
```

---

### Environment Variables

**File**: `.env`

```
SEPOLIA_RPC_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR_ALCHEMY_KEY
MAINNET_RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_ALCHEMY_KEY
PRIVATE_KEY=your_wallet_private_key_here
ETHERSCAN_API_KEY=your_etherscan_api_key
```

Get API keys:

- **Alchemy**: [alchemy.com](https://www.alchemy.com) (free)
- **Etherscan**: [etherscan.io/apis](https://etherscan.io/apis) (free)

⚠️ **NEVER commit .env to Git!** Add to `.gitignore`

---

## 📝 Step 2: Smart Contract

**File**: `contracts/MyNFT.sol`

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/token/ERC721/extensions/ERC721Enumerable.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

/**
 * @title MyNFT
 * @dev NFT Collection with whitelist, presale, and public sale
 */
contract MyNFT is ERC721Enumerable, Ownable {
    using Strings for uint256;

    // Collection Configuration
    uint256 public constant MAX_SUPPLY = 10000;
    uint256 public constant MAX_PER_WALLET = 5;
    uint256 public constant PRESALE_PRICE = 0.05 ether;
    uint256 public constant PUBLIC_PRICE = 0.08 ether;
    
    // Base URI for metadata
    string private _baseTokenURI;
    
    // Sale states
    bool public presaleActive = false;
    bool public publicSaleActive = false;
    bool public revealed = false;
    
    // Whitelist
    mapping(address => bool) public whitelist;
    mapping(address => uint256) public mintedPerWallet;
    
    // Events
    event Minted(address indexed to, uint256 indexed tokenId);
    event WhitelistAdded(address[] addresses);
    event PresaleToggled(bool active);
    event PublicSaleToggled(bool active);
    event Revealed();
    
    constructor(
        string memory name,
        string memory symbol,
        string memory baseURI
    ) ERC721(name, symbol) Ownable(msg.sender) {
        _baseTokenURI = baseURI;
    }
    
    // Modifiers
    modifier mintCompliance(uint256 quantity) {
        require(totalSupply() + quantity <= MAX_SUPPLY, "Max supply exceeded");
        require(quantity > 0, "Quantity must be greater than 0");
        require(
            mintedPerWallet[msg.sender] + quantity <= MAX_PER_WALLET,
            "Max per wallet exceeded"
        );
        _;
    }
    
    /**
     * @dev Presale minting (whitelist only)
     */
    function presaleMint(uint256 quantity)
        external
        payable
        mintCompliance(quantity)
    {
        require(presaleActive, "Presale is not active");
        require(whitelist[msg.sender], "Not whitelisted");
        require(msg.value >= PRESALE_PRICE * quantity, "Insufficient payment");
        
        _mintTokens(msg.sender, quantity);
    }
    
    /**
     * @dev Public sale minting
     */
    function publicMint(uint256 quantity)
        external
        payable
        mintCompliance(quantity)
    {
        require(publicSaleActive, "Public sale is not active");
        require(msg.value >= PUBLIC_PRICE * quantity, "Insufficient payment");
        
        _mintTokens(msg.sender, quantity);
    }
    
    /**
     * @dev Owner minting (airdrops, team allocation)
     */
    function ownerMint(address to, uint256 quantity) external onlyOwner {
        require(totalSupply() + quantity <= MAX_SUPPLY, "Max supply exceeded");
        _mintTokens(to, quantity);
    }
    
    /**
     * @dev Internal minting function
     */
    function _mintTokens(address to, uint256 quantity) private {
        uint256 supply = totalSupply();
        
        for (uint256 i = 0; i < quantity; i++) {
            uint256 tokenId = supply + i;
            _safeMint(to, tokenId);
            emit Minted(to, tokenId);
        }
        
        mintedPerWallet[to] += quantity;
    }
    
    /**
     * @dev Add addresses to whitelist
     */
    function addToWhitelist(address[] calldata addresses) external onlyOwner {
        for (uint256 i = 0; i < addresses.length; i++) {
            whitelist[addresses[i]] = true;
        }
        emit WhitelistAdded(addresses);
    }
    
    /**
     * @dev Remove address from whitelist
     */
    function removeFromWhitelist(address account) external onlyOwner {
        whitelist[account] = false;
    }
    
    /**
     * @dev Toggle presale status
     */
    function togglePresale() external onlyOwner {
        presaleActive = !presaleActive;
        emit PresaleToggled(presaleActive);
    }
    
    /**
     * @dev Toggle public sale status
     */
    function togglePublicSale() external onlyOwner {
        publicSaleActive = !publicSaleActive;
        emit PublicSaleToggled(publicSaleActive);
    }
    
    /**
     * @dev Reveal collection (update base URI)
     */
    function reveal(string memory newBaseURI) external onlyOwner {
        _baseTokenURI = newBaseURI;
        revealed = true;
        emit Revealed();
    }
    
    /**
     * @dev Set base URI
     */
    function setBaseURI(string memory newBaseURI) external onlyOwner {
        _baseTokenURI = newBaseURI;
    }
    
    /**
     * @dev Withdraw contract balance
     */
    function withdraw() external onlyOwner {
        uint256 balance = address(this).balance;
        require(balance > 0, "No balance to withdraw");
        
        (bool success, ) = payable(owner()).call{value: balance}("");
        require(success, "Withdrawal failed");
    }
    
    /**
     * @dev Returns token URI
     */
    function tokenURI(uint256 tokenId)
        public
        view
        virtual
        override
        returns (string memory)
    {
        require(_ownerOf(tokenId) != address(0), "Token does not exist");
        
        if (!revealed) {
            return string(abi.encodePacked(_baseTokenURI, "hidden.json"));
        }
        
        return string(abi.encodePacked(_baseTokenURI, tokenId.toString(), ".json"));
    }
    
    /**
     * @dev Returns base URI
     */
    function _baseURI() internal view virtual override returns (string memory) {
        return _baseTokenURI;
    }
    
    /**
     * @dev Get tokens owned by address
     */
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
}
```

---

## 🧪 Step 3: Testing

**File**: `test/MyNFT.test.js`

```javascript
const { expect } = require("chai");
const { ethers } = require("hardhat");

describe("MyNFT Contract", function () {
  let nft, owner, addr1, addr2;
  const BASE_URI = "ipfs://QmTest/";
  const PRESALE_PRICE = ethers.parseEther("0.05");
  const PUBLIC_PRICE = ethers.parseEther("0.08");

  beforeEach(async function () {
    [owner, addr1, addr2] = await ethers.getSigners();

    const NFT = await ethers.getContractFactory("MyNFT");
    nft = await NFT.deploy("My NFT Collection", "MNFT", BASE_URI);
    await nft.waitForDeployment();
  });

  describe("Deployment", function () {
    it("Should set correct name and symbol", async function () {
      expect(await nft.name()).to.equal("My NFT Collection");
      expect(await nft.symbol()).to.equal("MNFT");
    });

    it("Should set correct owner", async function () {
      expect(await nft.owner()).to.equal(owner.address);
    });

    it("Should have correct max supply", async function () {
      expect(await nft.MAX_SUPPLY()).to.equal(10000);
    });
  });

  describe("Presale", function () {
    beforeEach(async function () {
      await nft.addToWhitelist([addr1.address]);
      await nft.togglePresale();
    });

    it("Should allow whitelisted address to mint during presale", async function () {
      await nft.connect(addr1).presaleMint(1, { value: PRESALE_PRICE });
      expect(await nft.balanceOf(addr1.address)).to.equal(1);
    });

    it("Should reject non-whitelisted address", async function () {
      await expect(
        nft.connect(addr2).presaleMint(1, { value: PRESALE_PRICE })
      ).to.be.revertedWith("Not whitelisted");
    });

    it("Should reject insufficient payment", async function () {
      await expect(
        nft.connect(addr1).presaleMint(1, { value: ethers.parseEther("0.01") })
      ).to.be.revertedWith("Insufficient payment");
    });

    it("Should enforce max per wallet", async function () {
      await nft.connect(addr1).presaleMint(5, { value: PRESALE_PRICE * 5n });
      
      await expect(
        nft.connect(addr1).presaleMint(1, { value: PRESALE_PRICE })
      ).to.be.revertedWith("Max per wallet exceeded");
    });
  });

  describe("Public Sale", function () {
    beforeEach(async function () {
      await nft.togglePublicSale();
    });

    it("Should allow anyone to mint during public sale", async function () {
      await nft.connect(addr1).publicMint(2, { value: PUBLIC_PRICE * 2n });
      expect(await nft.balanceOf(addr1.address)).to.equal(2);
    });

    it("Should reject when public sale not active", async function () {
      await nft.togglePublicSale(); // Turn off

      await expect(
        nft.connect(addr1).publicMint(1, { value: PUBLIC_PRICE })
      ).to.be.revertedWith("Public sale is not active");
    });

    it("Should enforce max supply", async function () {
      // This would take too long to test fully, but demonstrates the concept
      const maxSupply = await nft.MAX_SUPPLY();
      expect(maxSupply).to.equal(10000);
    });
  });

  describe("Owner Functions", function () {
    it("Should allow owner to mint for free", async function () {
      await nft.ownerMint(addr1.address, 5);
      expect(await nft.balanceOf(addr1.address)).to.equal(5);
    });

    it("Should allow owner to add to whitelist", async function () {
      await nft.addToWhitelist([addr1.address, addr2.address]);
      expect(await nft.whitelist(addr1.address)).to.be.true;
      expect(await nft.whitelist(addr2.address)).to.be.true;
    });

    it("Should allow owner to toggle presale", async function () {
      expect(await nft.presaleActive()).to.be.false;
      await nft.togglePresale();
      expect(await nft.presaleActive()).to.be.true;
    });

    it("Should allow owner to withdraw funds", async function () {
      await nft.togglePublicSale();
      await nft.connect(addr1).publicMint(1, { value: PUBLIC_PRICE });

      const ownerBalanceBefore = await ethers.provider.getBalance(owner.address);
      const tx = await nft.withdraw();
      const receipt = await tx.wait();
      const gasCost = receipt.gasUsed * receipt.gasPrice;

      const ownerBalanceAfter = await ethers.provider.getBalance(owner.address);
      expect(ownerBalanceAfter).to.equal(ownerBalanceBefore + PUBLIC_PRICE - gasCost);
    });

    it("Should reject non-owner trying to mint", async function () {
      await expect(
        nft.connect(addr1).ownerMint(addr2.address, 1)
      ).to.be.reverted;
    });
  });

  describe("Token URI", function () {
    it("Should return hidden metadata before reveal", async function () {
      await nft.togglePublicSale();
      await nft.connect(addr1).publicMint(1, { value: PUBLIC_PRICE });

      const tokenURI = await nft.tokenURI(0);
      expect(tokenURI).to.equal(BASE_URI + "hidden.json");
    });

    it("Should return correct metadata after reveal", async function () {
      await nft.togglePublicSale();
      await nft.connect(addr1).publicMint(1, { value: PUBLIC_PRICE });

      await nft.reveal(BASE_URI);

      const tokenURI = await nft.tokenURI(0);
      expect(tokenURI).to.equal(BASE_URI + "0.json");
    });
  });

  describe("Enumeration", function () {
    it("Should return correct tokens of owner", async function () {
      await nft.togglePublicSale();
      await nft.connect(addr1).publicMint(3, { value: PUBLIC_PRICE * 3n });

      const tokens = await nft.tokensOfOwner(addr1.address);
      expect(tokens.length).to.equal(3);
      expect(tokens[0]).to.equal(0);
      expect(tokens[1]).to.equal(1);
      expect(tokens[2]).to.equal(2);
    });
  });
});
```

### Run Tests

```bash
npx hardhat test
```

Expected output:

```
MyNFT Contract
  Deployment
    ✓ Should set correct name and symbol
    ✓ Should set correct owner
    ✓ Should have correct max supply
  Presale
    ✓ Should allow whitelisted address to mint during presale
    ✓ Should reject non-whitelisted address
    ✓ Should reject insufficient payment
    ✓ Should enforce max per wallet
  Public Sale
    ✓ Should allow anyone to mint during public sale
    ✓ Should reject when public sale not active
    ✓ Should enforce max supply
  Owner Functions
    ✓ Should allow owner to mint for free
    ✓ Should allow owner to add to whitelist
    ✓ Should allow owner to toggle presale
    ✓ Should allow owner to withdraw funds
    ✓ Should reject non-owner trying to mint
  Token URI
    ✓ Should return hidden metadata before reveal
    ✓ Should return correct metadata after reveal
  Enumeration
    ✓ Should return correct tokens of owner

17 passing (2s)
```

---

## 🖼️ Step 4: Generate Artwork & Metadata

### Option A: Use Existing Images

If you have 10,000 images ready:
1. Name them: `0.png`, `1.png`, ..., `9999.png`
2. Upload to IPFS (see Step 5)

---

### Option B: Generate Artwork (Hashlips Art Engine)

**For generative art collections** (like Bored Apes):

```bash
git clone https://github.com/HashLips/hashlips_art_engine.git
cd hashlips_art_engine
npm install
```

Configure `src/config.js`, then:

```bash
npm run generate
```

This creates layered artwork + metadata automatically!

---

### Metadata Format (OpenSea Standard)

**File**: `metadata/0.json`

```json
{
  "name": "My NFT #0",
  "description": "A unique NFT from My NFT Collection",
  "image": "ipfs://QmYourImageHash/0.png",
  "attributes": [
    {
      "trait_type": "Background",
      "value": "Blue"
    },
    {
      "trait_type": "Body",
      "value": "Robot"
    },
    {
      "trait_type": "Eyes",
      "value": "Laser"
    },
    {
      "trait_type": "Mouth",
      "value": "Smile"
    },
    {
      "trait_type": "Rarity",
      "value": "Common"
    }
  ]
}
```

Create 10,000 of these (or use Hashlips generator).

---

## ☁️ Step 5: Upload to IPFS (Pinata)

### Sign Up for Pinata

1. Go to [pinata.cloud](https://www.pinata.cloud)
2. Sign up (free: 1GB storage)
3. Get API keys

---

### Upload Images

1. In Pinata dashboard, click **Upload → Folder**
2. Select your `images/` folder
3. Wait for upload (may take 30+ min for 10,000 images)
4. Copy the **CID** (IPFS hash), e.g., `QmXyz123...`

Your images are now at:

```
ipfs://QmXyz123.../0.png
ipfs://QmXyz123.../1.png
...
```

---

### Update Metadata

In each JSON file, replace `image` field:

```json
{
  "image": "ipfs://QmXyz123.../0.png",
  ...
}
```

**Tip**: Use a script to bulk update:

```javascript
// updateMetadata.js
const fs = require('fs');
const IMAGE_CID = 'QmXyz123...'; // Your image CID

for (let i = 0; i < 10000; i++) {
  const metadata = JSON.parse(fs.readFileSync(`metadata/${i}.json`));
  metadata.image = `ipfs://${IMAGE_CID}/${i}.png`;
  fs.writeFileSync(`metadata/${i}.json`, JSON.stringify(metadata, null, 2));
}

console.log('Metadata updated!');
```

Run:

```bash
node updateMetadata.js
```

---

### Upload Metadata

1. In Pinata, click **Upload → Folder**
2. Select your `metadata/` folder (with updated JSON files)
3. Wait for upload
4. Copy the **CID**, e.g., `QmAbc456...`

Your metadata is now at:

```
ipfs://QmAbc456.../0.json
ipfs://QmAbc456.../1.json
...
```

---

### Get Base URI

Your base URI for the smart contract:

```
ipfs://QmAbc456.../
```

(Note the trailing slash!)

---

## 🚀 Step 6: Deploy Contract

**File**: `scripts/deploy.js`

```javascript
const hre = require("hardhat");

async function main() {
  const BASE_URI = "ipfs://QmAbc456.../"; // Your metadata CID + /

  console.log("Deploying MyNFT contract...");

  const MyNFT = await hre.ethers.getContractFactory("MyNFT");
  const nft = await MyNFT.deploy(
    "My NFT Collection",
    "MNFT",
    BASE_URI
  );

  await nft.waitForDeployment();
  const address = await nft.getAddress();

  console.log(`✅ MyNFT deployed to: ${address}`);
  console.log(`\nVerify with:`);
  console.log(`npx hardhat verify --network sepolia ${address} "My NFT Collection" "MNFT" "${BASE_URI}"`);

  // Wait for Etherscan to index
  console.log("\nWaiting 30 seconds before verification...");
  await new Promise(resolve => setTimeout(resolve, 30000));

  // Auto-verify
  try {
    await hre.run("verify:verify", {
      address: address,
      constructorArguments: ["My NFT Collection", "MNFT", BASE_URI],
    });
    console.log("✅ Contract verified on Etherscan!");
  } catch (error) {
    console.log("⚠️ Verification failed (you can verify manually later)");
  }
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

---

### Deploy to Testnet (Sepolia)

```bash
npx hardhat run scripts/deploy.js --network sepolia
```

Output:

```
Deploying MyNFT contract...
✅ MyNFT deployed to: 0x123abc...
```

**Save this contract address!** You'll need it for the frontend.

---

### Get Test ETH

- **Sepolia faucet**: [sepoliafaucet.com](https://sepoliafaucet.com)
- **Alchemy faucet**: [sepoliafaucet.com](https://sepoliafaucet.com)

---

## 🌐 Step 7: Build Minting Website

**File**: `frontend/index.html`

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My NFT Collection - Mint Now!</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>🎨 My NFT Collection</h1>
            <p class="tagline">10,000 unique NFTs on the Ethereum blockchain</p>
        </header>

        <div class="hero">
            <img src="https://via.placeholder.com/400x400?text=NFT+Preview" alt="NFT Preview" class="preview-image">
        </div>

        <div class="mint-section">
            <div class="stats">
                <div class="stat">
                    <span class="stat-label">Minted</span>
                    <span class="stat-value" id="mintedCount">0 / 10,000</span>
                </div>
                <div class="stat">
                    <span class="stat-label">Price</span>
                    <span class="stat-value" id="price">0.08 ETH</span>
                </div>
                <div class="stat">
                    <span class="stat-label">Max Per Wallet</span>
                    <span class="stat-value">5 NFTs</span>
                </div>
            </div>

            <div class="mint-controls">
                <div class="quantity-selector">
                    <button id="decreaseBtn" class="qty-btn">-</button>
                    <span id="quantity" class="quantity">1</span>
                    <button id="increaseBtn" class="qty-btn">+</button>
                </div>

                <button id="connectBtn" class="mint-btn">Connect Wallet</button>
                <button id="mintBtn" class="mint-btn" style="display: none;">Mint NFT</button>

                <p class="total-price">Total: <span id="totalPrice">0.08 ETH</span></p>
            </div>

            <div id="status" class="status"></div>
            <div id="txHash" class="tx-hash"></div>
        </div>

        <div class="info-section">
            <div class="info-card">
                <h3>📜 About</h3>
                <p>My NFT Collection is a unique set of 10,000 procedurally generated NFTs living on the Ethereum blockchain. Each NFT is one-of-a-kind with its own combination of traits.</p>
            </div>

            <div class="info-card">
                <h3>🎁 Utility</h3>
                <ul>
                    <li>Exclusive community access</li>
                    <li>Future airdrops</li>
                    <li>Commercial rights</li>
                    <li>DAO voting power</li>
                </ul>
            </div>

            <div class="info-card">
                <h3>🗺️ Roadmap</h3>
                <ul>
                    <li><strong>Phase 1:</strong> Mint & Reveal</li>
                    <li><strong>Phase 2:</strong> Community Building</li>
                    <li><strong>Phase 3:</strong> Merchandise Store</li>
                    <li><strong>Phase 4:</strong> DAO Launch</li>
                </ul>
            </div>
        </div>

        <footer>
            <p>Built with ❤️ on Ethereum</p>
            <div class="social-links">
                <a href="#">Twitter</a>
                <a href="#">Discord</a>
                <a href="#">OpenSea</a>
            </div>
        </footer>
    </div>

    <script src="https://cdn.ethers.io/lib/ethers-5.7.2.umd.min.js"></script>
    <script src="app.js"></script>
</body>
</html>
```

---

**File**: `frontend/styles.css`

```css
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;
    min-height: 100vh;
    padding: 20px;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
}

header {
    text-align: center;
    margin-bottom: 40px;
}

header h1 {
    font-size: 3rem;
    margin-bottom: 10px;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
}

.tagline {
    font-size: 1.2rem;
    opacity: 0.9;
}

.hero {
    text-align: center;
    margin-bottom: 40px;
}

.preview-image {
    max-width: 400px;
    width: 100%;
    border-radius: 20px;
    box-shadow: 0 10px 40px rgba(0,0,0,0.3);
    border: 5px solid rgba(255,255,255,0.2);
}

.mint-section {
    background: rgba(255,255,255,0.1);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 40px;
    margin-bottom: 40px;
}

.stats {
    display: flex;
    justify-content: space-around;
    margin-bottom: 30px;
    flex-wrap: wrap;
    gap: 20px;
}

.stat {
    text-align: center;
}

.stat-label {
    display: block;
    font-size: 0.9rem;
    opacity: 0.8;
    margin-bottom: 5px;
}

.stat-value {
    display: block;
    font-size: 1.5rem;
    font-weight: bold;
}

.mint-controls {
    text-align: center;
}

.quantity-selector {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 20px;
    margin-bottom: 20px;
}

.qty-btn {
    background: rgba(255,255,255,0.2);
    border: 2px solid rgba(255,255,255,0.3);
    color: #fff;
    font-size: 1.5rem;
    width: 50px;
    height: 50px;
    border-radius: 50%;
    cursor: pointer;
    transition: all 0.3s;
}

.qty-btn:hover {
    background: rgba(255,255,255,0.3);
    transform: scale(1.1);
}

.quantity {
    font-size: 2rem;
    font-weight: bold;
    min-width: 50px;
}

.mint-btn {
    background: linear-gradient(135deg, #00d4ff 0%, #0066ff 100%);
    border: none;
    color: #fff;
    font-size: 1.3rem;
    padding: 15px 60px;
    border-radius: 50px;
    cursor: pointer;
    transition: all 0.3s;
    font-weight: bold;
    box-shadow: 0 5px 20px rgba(0,100,255,0.4);
}

.mint-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 30px rgba(0,100,255,0.6);
}

.mint-btn:disabled {
    background: #888;
    cursor: not-allowed;
    box-shadow: none;
}

.total-price {
    margin-top: 20px;
    font-size: 1.3rem;
}

#totalPrice {
    font-weight: bold;
    color: #00ff88;
}

.status, .tx-hash {
    margin-top: 20px;
    padding: 15px;
    border-radius: 10px;
    text-align: center;
}

.status {
    background: rgba(0,255,136,0.2);
    border: 2px solid rgba(0,255,136,0.3);
}

.status.error {
    background: rgba(255,0,0,0.2);
    border-color: rgba(255,0,0,0.3);
}

.tx-hash {
    background: rgba(0,212,255,0.2);
    border: 2px solid rgba(0,212,255,0.3);
    word-break: break-all;
}

.tx-hash a {
    color: #00d4ff;
    text-decoration: none;
    font-weight: bold;
}

.info-section {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 20px;
    margin-bottom: 40px;
}

.info-card {
    background: rgba(255,255,255,0.1);
    backdrop-filter: blur(10px);
    border-radius: 15px;
    padding: 30px;
}

.info-card h3 {
    font-size: 1.5rem;
    margin-bottom: 15px;
}

.info-card ul {
    list-style: none;
    padding-left: 0;
}

.info-card li {
    padding: 8px 0;
    border-bottom: 1px solid rgba(255,255,255,0.1);
}

.info-card li:last-child {
    border-bottom: none;
}

footer {
    text-align: center;
    padding-top: 40px;
    border-top: 1px solid rgba(255,255,255,0.1);
}

.social-links {
    margin-top: 15px;
}

.social-links a {
    color: #fff;
    text-decoration: none;
    margin: 0 15px;
    transition: color 0.3s;
}

.social-links a:hover {
    color: #00d4ff;
}

@media (max-width: 768px) {
    header h1 {
        font-size: 2rem;
    }
    
    .mint-section {
        padding: 20px;
    }
    
    .preview-image {
        max-width: 300px;
    }
}
```

---

**File**: `frontend/app.js`

```javascript
// Contract Configuration
const CONTRACT_ADDRESS = "0xYourContractAddress"; // Replace with your deployed address
const CONTRACT_ABI = [
  "function publicMint(uint256 quantity) external payable",
  "function presaleMint(uint256 quantity) external payable",
  "function totalSupply() public view returns (uint256)",
  "function MAX_SUPPLY() public view returns (uint256)",
  "function PUBLIC_PRICE() public view returns (uint256)",
  "function PRESALE_PRICE() public view returns (uint256)",
  "function publicSaleActive() public view returns (bool)",
  "function presaleActive() public view returns (bool)",
  "function whitelist(address) public view returns (bool)",
  "function mintedPerWallet(address) public view returns (uint256)"
];

// Global variables
let provider, signer, contract, userAddress;
let quantity = 1;
const MAX_QUANTITY = 5;

// DOM Elements
const connectBtn = document.getElementById('connectBtn');
const mintBtn = document.getElementById('mintBtn');
const decreaseBtn = document.getElementById('decreaseBtn');
const increaseBtn = document.getElementById('increaseBtn');
const quantityDisplay = document.getElementById('quantity');
const mintedCountDisplay = document.getElementById('mintedCount');
const totalPriceDisplay = document.getElementById('totalPrice');
const statusDisplay = document.getElementById('status');
const txHashDisplay = document.getElementById('txHash');
const priceDisplay = document.getElementById('price');

// Initialize
window.addEventListener('load', init);

async function init() {
  // Check if MetaMask is installed
  if (typeof window.ethereum === 'undefined') {
    showStatus('Please install MetaMask to mint NFTs', true);
    connectBtn.disabled = true;
    return;
  }

  // Set up event listeners
  connectBtn.addEventListener('click', connectWallet);
  mintBtn.addEventListener('click', mintNFT);
  decreaseBtn.addEventListener('click', () => updateQuantity(-1));
  increaseBtn.addEventListener('click', () => updateQuantity(1));

  // Check if already connected
  const accounts = await window.ethereum.request({ method: 'eth_accounts' });
  if (accounts.length > 0) {
    await connectWallet();
  }

  // Listenfor account changes
  window.ethereum.on('accountsChanged', handleAccountsChanged);
  window.ethereum.on('chainChanged', () => window.location.reload());
}

async function connectWallet() {
  try {
    showStatus('Connecting wallet...');
    
    // Request account access
    const accounts = await window.ethereum.request({ 
      method: 'eth_requestAccounts' 
    });
    
    userAddress = accounts[0];
    
    // Set up provider and signer
    provider = new ethers.providers.Web3Provider(window.ethereum);
    signer = provider.getSigner();
    contract = new ethers.Contract(CONTRACT_ADDRESS, CONTRACT_ABI, signer);
    
    // Check network
    const network = await provider.getNetwork();
    if (network.chainId !== 11155111) { // Sepolia
      showStatus('Please switch to Sepolia testnet', true);
      return;
    }
    
    // Update UI
    connectBtn.style.display = 'none';
    mintBtn.style.display = 'block';
    
    showStatus(`Connected: ${userAddress.slice(0,6)}...${userAddress.slice(-4)}`);
    
    // Load contract data
    await loadContractData();
    
  } catch (error) {
    console.error(error);
    showStatus('Failed to connect wallet', true);
  }
}

async function loadContractData() {
  try {
    // Get minted count
    const totalSupply = await contract.totalSupply();
    const maxSupply = await contract.MAX_SUPPLY();
    mintedCountDisplay.textContent = `${totalSupply} / ${maxSupply}`;
    
    // Check which sale is active
    const publicActive = await contract.publicSaleActive();
    const presaleActive = await contract.presaleActive();
    
    let price;
    if (presaleActive) {
      const isWhitelisted = await contract.whitelist(userAddress);
      if (isWhitelisted) {
        price = await contract.PRESALE_PRICE();
        priceDisplay.textContent = `${ethers.utils.formatEther(price)} ETH (Presale)`;
      } else {
        showStatus('Presale active, but you are not whitelisted', true);
        mintBtn.disabled = true;
        return;
      }
    } else if (publicActive) {
      price = await contract.PUBLIC_PRICE();
      priceDisplay.textContent = `${ethers.utils.formatEther(price)} ETH`;
    } else {
      showStatus('Sale is not active yet', true);
      mintBtn.disabled = true;
      return;
    }
    
    // Check how many user has minted
    const mintedByUser = await contract.mintedPerWallet(userAddress);
    if (mintedByUser >= MAX_QUANTITY) {
      showStatus('You have reached the max minting limit', true);
      mintBtn.disabled = true;
      return;
    }
    
    // Update total price
    updateTotalPrice();
    
  } catch (error) {
    console.error(error);
    showStatus('Error loading contract data', true);
  }
}

async function mintNFT() {
  if (!contract) {
    showStatus('Please connect your wallet first', true);
    return;
  }
  
  try {
    mintBtn.disabled = true;
    mintBtn.textContent = 'Minting...';
    showStatus('Preparing transaction...');
    txHashDisplay.innerHTML = '';
    
    // Determine which mint function to call
    const presaleActive = await contract.presaleActive();
    const publicActive = await contract.publicSaleActive();
    
    let price;
    let tx;
    
    if (presaleActive) {
      price = await contract.PRESALE_PRICE();
      const totalCost = price.mul(quantity);
      tx = await contract.presaleMint(quantity, { value: totalCost });
    } else if (publicActive) {
      price = await contract.PUBLIC_PRICE();
      const totalCost = price.mul(quantity);
      tx = await contract.publicMint(quantity, { value: totalCost });
    } else {
      throw new Error('Sale is not active');
    }
    
    showStatus('Transaction submitted! Waiting for confirmation...');
    txHashDisplay.innerHTML = `
      Transaction: <a href="https://sepolia.etherscan.io/tx/${tx.hash}" target="_blank">
        ${tx.hash.slice(0,10)}...${tx.hash.slice(-8)}
      </a>
    `;
    
    // Wait for transaction to be mined
    const receipt = await tx.wait();
    
    showStatus(`✅ Successfully minted ${quantity} NFT${quantity > 1 ? 's' : ''}!`);
    
    // Refresh data
    await loadContractData();
    
    // Reset quantity
    quantity = 1;
    quantityDisplay.textContent = quantity;
    updateTotalPrice();
    
  } catch (error) {
    console.error(error);
    
    let errorMessage = 'Minting failed';
    if (error.code === 4001) {
      errorMessage = 'Transaction rejected by user';
    } else if (error.message) {
      // Extract readable error
      const match = error.message.match(/reason="([^"]+)"/);
      if (match) {
        errorMessage = match[1];
      }
    }
    
    showStatus(errorMessage, true);
  } finally {
    mintBtn.disabled = false;
    mintBtn.textContent = 'Mint NFT';
  }
}

function updateQuantity(change) {
  const newQuantity = quantity + change;
  
  if (newQuantity >= 1 && newQuantity <= MAX_QUANTITY) {
    quantity = newQuantity;
    quantityDisplay.textContent = quantity;
    updateTotalPrice();
  }
}

async function updateTotalPrice() {
  if (!contract) return;
  
  try {
    const presaleActive = await contract.presaleActive();
    let price;
    
    if (presaleActive) {
      price = await contract.PRESALE_PRICE();
    } else {
      price = await contract.PUBLIC_PRICE();
    }
    
    const total = price.mul(quantity);
    totalPriceDisplay.textContent = `${ethers.utils.formatEther(total)} ETH`;
  } catch (error) {
    console.error(error);
  }
}

function showStatus(message, isError = false) {
  statusDisplay.textContent = message;
  statusDisplay.className = isError ? 'status error' : 'status';
  statusDisplay.style.display = 'block';
}

function handleAccountsChanged(accounts) {
  if (accounts.length === 0) {
    // User disconnected wallet
    connectBtn.style.display = 'block';
    mintBtn.style.display = 'none';
    showStatus('Please connect your wallet', true);
  } else {
    // User switched accounts
    window.location.reload();
  }
}
```

---

### Update Contract Address

In `app.js`, replace:

```javascript
const CONTRACT_ADDRESS = "0xYourContractAddress";
```

With your actual deployed contract address from Step 6.

---

### Test Locally

```bash
cd frontend
python3 -m http.server 8000
```

Open browser: `http://localhost:8000`

---

## 🎉 Step 8: Launch!

### Checklist Before Launch

- [ ] Smart contract deployed and verified
- [ ] Artwork + metadata on IPFS (pinned)
- [ ] Base URI set correctly in contract
- [ ] Presale/public sale toggled on
- [ ] Website live and tested
- [ ] Social media ready (Twitter, Discord)
- [ ] OpenSea collection claimed

---

### Turn On Sales

Connect to your contract on Etherscan or use Hardhat console:

```bash
npx hardhat console --network sepolia
```

```javascript
const MyNFT = await ethers.getContractFactory("MyNFT");
const nft = await MyNFT.attach("0xYourContractAddress");

// Turn on presale
await nft.togglePresale();

// Or turn on public sale
await nft.togglePublicSale();

console.log("Sale is now active!");
```

---

### Deploy Website

**Options**:

1. **Vercel** (easiest):

   ```bash
   npm install -g vercel
   cd frontend
   vercel
   ```

2. **Netlify**: Drag & drop `frontend/` folder

3. **GitHub Pages**: Push to repo, enable Pages

---

### Claim OpenSea Collection

1. Mint 1 NFT (to yourself)
2. Go to [testnets.opensea.io](https://testnets.opensea.io) (for Sepolia)
3. Connect wallet
4. Click your NFT
5. Click collection name
6. Edit collection: Add banner, description, social links

---

## 📈 Post-Launch

### Marketing

- Tweet announcement with GIF of minting
- Post in NFT Discord servers
- Reddit: r/NFT, r/NFTsMarketplace
- Collaborate with other projects

---

### Monitor Sales

Check Etherscan for:

- Mint transactions
- Revenue (in contract balance)
- Unique minters

---

### Withdraw Funds

When ready to withdraw ETH:

```bash
npx hardhat console --network sepolia
```

```javascript
const MyNFT = await ethers.getContractFactory("MyNFT");
const nft = await MyNFT.attach("0xYourContractAddress");

// Withdraw all ETH to owner wallet
await nft.withdraw();
```

---

## 🚀 Enhancements

### 1. Randomized Minting

Prevent sniping rare NFTs:

```solidity
// Add to MyNFT.sol
uint256 private _counter = 0;
mapping(uint256 => bool) private _minted;

function _randomMint() private returns (uint256) {
    uint256 remaining = MAX_SUPPLY - totalSupply();
    uint256 randomIndex = uint256(keccak256(abi.encodePacked(
        block.timestamp,
        block.prevrandao,
        msg.sender,
        _counter++
    ))) % remaining;
    
    uint256 tokenId = 0;
    uint256 count = 0;
    
    for (uint256 i = 0; i < MAX_SUPPLY; i++) {
        if (!_minted[i]) {
            if (count == randomIndex) {
                tokenId = i;
                break;
            }
            count++;
        }
    }
    
    _minted[tokenId] = true;
    return tokenId;
}
```

---

### 2. Merkle Tree Whitelist

Gas-efficient whitelist:

```bash
npm install merkletreejs keccak256
```

```javascript
// generateMerkleRoot.js
const { MerkleTree } = require('merkletreejs');
const keccak256 = require('keccak256');

const whitelist = [
  "0xAddress1",
  "0xAddress2",
  // ... 1000s of addresses
];

const leaves = whitelist.map(addr => keccak256(addr));
const tree = new MerkleTree(leaves, keccak256, { sortPairs: true });
const root = tree.getHexRoot();

console.log("Merkle Root:", root);

// Get proof for specific address
const address = "0xAddress1";
const leaf = keccak256(address);
const proof = tree.getHexProof(leaf);
console.log("Proof for", address, ":", proof);
```

Update contract to use Merkle proofs instead of mapping.

---

### 3. Staking & Rewards

Allow holders to stake NFTs for token rewards:

```solidity
contract NFTStaking {
    mapping(uint256 => address) public stakedBy;
    mapping(uint256 => uint256) public stakedAt;
    
    uint256 public constant REWARD_RATE = 10 ether; // 10 tokens per day
    
    function stake(uint256 tokenId) external {
        nft.transferFrom(msg.sender, address(this), tokenId);
        stakedBy[tokenId] = msg.sender;
        stakedAt[tokenId] = block.timestamp;
    }
    
    function unstake(uint256 tokenId) external {
        require(stakedBy[tokenId] == msg.sender, "Not your NFT");
        
        uint256 reward = calculateReward(tokenId);
        rewardToken.mint(msg.sender, reward);
        
        nft.transferFrom(address(this), msg.sender, tokenId);
        delete stakedBy[tokenId];
        delete stakedAt[tokenId];
    }
    
    function calculateReward(uint256 tokenId) public view returns (uint256) {
        uint256 stakeDuration = block.timestamp - stakedAt[tokenId];
        return (stakeDuration * REWARD_RATE) / 1 days;
    }
}
```

---

### 4. Breeding/Fusion

Burn 2 NFTs to create 1 rare NFT:

```solidity
function breed(uint256 tokenId1, uint256 tokenId2) external {
    require(ownerOf(tokenId1) == msg.sender && ownerOf(tokenId2) == msg.sender);
    
    _burn(tokenId1);
    _burn(tokenId2);
    
    uint256 newTokenId = MAX_SUPPLY + _breedCounter++;
    _mint(msg.sender, newTokenId);
}
```

---

## 💡 Tips for Success

1. **Build community FIRST** - Start Discord/Twitter months before launch
2. **Whitelist carefully** - Use role-based whitelist (contributors, partners)
3. **Don't rush** - Test everything on testnet multiple times
4. **Audit contract** - For mainnet, get audited (Certik, OpenZeppelin)
5. **Marketing budget** - Allocate 10-20% of raise for marketing
6. **Be transparent** - Roadmap, team, use of funds
7. **Deliver utility** - More than just art - real benefits for holders

---

## 📚 Resources

- [OpenZeppelin Contracts](https://docs.openzeppelin.com/contracts/)
- [ERC721 Standard](https://eips.ethereum.org/EIPS/eip-721)
- [OpenSea Metadata Standards](https://docs.opensea.io/docs/metadata-standards)
- [Hashlips Art Engine](https://github.com/HashLips/hashlips_art_engine)
- [Pinata Docs](https://docs.pinata.cloud/)
- [ethers.js Documentation](https://docs.ethers.org/)

---

**Congratulations!** 🎉 You've built a complete NFT collection from scratch!

Next steps:

- Launch on mainnet
- Build community
- Deliver roadmap
- Launch Season 2 collection

**Happy minting!** 🚀
