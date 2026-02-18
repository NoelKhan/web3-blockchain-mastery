# Beginner Project: Create Your First Token

> Deploy your own ERC-20 token in under 30 minutes

## Project Overview

In this project, you'll create and deploy a fully functional ERC-20 token on a test network. You'll learn:

- Setting up a development environment
- Writing a basic token contract
- Deploying to a testnet
- Verifying on Etherscan
- Interacting with your token

**Time Required:** 30-45 minutes  
**Difficulty:** Beginner  
**Prerequisites:** Basic JavaScript knowledge

---

## Step 1: Environment Setup

### Install Prerequisites

```bash
# Check Node.js version (need 18+)
node --version

# Create project directory
mkdir my-first-token && cd my-first-token

# Initialize npm project
npm init -y

# Install Hardhat
npm install --save-dev hardhat

# Initialize Hardhat
npx hardhat init
# Select: "Create a TypeScript project"
# Accept all defaults

# Install OpenZeppelin contracts
npm install @openzeppelin/contracts

# Install dotenv for secrets
npm install dotenv
```

### Configure Environment

Create `.env` file:

```bash
# Get free API keys from:
# - Alchemy: https://alchemy.com
# - Etherscan: https://etherscan.io/apis

SEPOLIA_RPC_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY
PRIVATE_KEY=your_wallet_private_key
ETHERSCAN_API_KEY=your_etherscan_key
```

Update `hardhat.config.ts`:

```typescript
import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import * as dotenv from "dotenv";

dotenv.config();

const config: HardhatUserConfig = {
  solidity: "0.8.20",
  networks: {
    sepolia: {
      url: process.env.SEPOLIA_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
    },
  },
  etherscan: {
    apiKey: process.env.ETHERSCAN_API_KEY,
  },
};

export default config;
```

---

## Step 2: Write the Token Contract

Create `contracts/MyToken.sol`:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Burnable.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title MyToken
 * @notice Your first ERC-20 token!
 */
contract MyToken is ERC20, ERC20Burnable, Ownable {
    /**
     * @notice Deploy token with initial supply to deployer
     * @param name Token name (e.g., "My First Token")
     * @param symbol Token symbol (e.g., "MFT")
     * @param initialSupply Initial supply in whole tokens
     */
    constructor(
        string memory name,
        string memory symbol,
        uint256 initialSupply
    ) ERC20(name, symbol) Ownable(msg.sender) {
        // Mint initial supply to deployer
        // Note: ERC-20 tokens have 18 decimals by default
        _mint(msg.sender, initialSupply * 10**decimals());
    }
    
    /**
     * @notice Mint new tokens (only owner)
     * @param to Recipient address
     * @param amount Amount in wei (with decimals)
     */
    function mint(address to, uint256 amount) external onlyOwner {
        _mint(to, amount);
    }
}
```

### Compile

```bash
npx hardhat compile
```

---

## Step 3: Write Tests

Create `test/MyToken.test.ts`:

```typescript
import { expect } from "chai";
import { ethers } from "hardhat";
import { MyToken } from "../typechain-types";
import { SignerWithAddress } from "@nomicfoundation/hardhat-ethers/signers";

describe("MyToken", function () {
  let token: MyToken;
  let owner: SignerWithAddress;
  let alice: SignerWithAddress;
  
  const TOKEN_NAME = "My First Token";
  const TOKEN_SYMBOL = "MFT";
  const INITIAL_SUPPLY = 1000000; // 1 million tokens
  
  beforeEach(async function () {
    [owner, alice] = await ethers.getSigners();
    
    const MyToken = await ethers.getContractFactory("MyToken");
    token = await MyToken.deploy(TOKEN_NAME, TOKEN_SYMBOL, INITIAL_SUPPLY);
  });
  
  describe("Deployment", function () {
    it("Should have correct name and symbol", async function () {
      expect(await token.name()).to.equal(TOKEN_NAME);
      expect(await token.symbol()).to.equal(TOKEN_SYMBOL);
    });
    
    it("Should mint initial supply to owner", async function () {
      const expectedSupply = ethers.parseEther(INITIAL_SUPPLY.toString());
      expect(await token.balanceOf(owner.address)).to.equal(expectedSupply);
      expect(await token.totalSupply()).to.equal(expectedSupply);
    });
    
    it("Should set owner correctly", async function () {
      expect(await token.owner()).to.equal(owner.address);
    });
  });
  
  describe("Transfers", function () {
    it("Should transfer tokens", async function () {
      const amount = ethers.parseEther("100");
      
      await token.transfer(alice.address, amount);
      
      expect(await token.balanceOf(alice.address)).to.equal(amount);
    });
  });
  
  describe("Minting", function () {
    it("Should allow owner to mint", async function () {
      const amount = ethers.parseEther("1000");
      
      await token.mint(alice.address, amount);
      
      expect(await token.balanceOf(alice.address)).to.equal(amount);
    });
    
    it("Should reject minting from non-owner", async function () {
      await expect(
        token.connect(alice).mint(alice.address, 1000)
      ).to.be.revertedWithCustomError(token, "OwnableUnauthorizedAccount");
    });
  });
  
  describe("Burning", function () {
    it("Should allow burning tokens", async function () {
      const burnAmount = ethers.parseEther("100");
      const initialBalance = await token.balanceOf(owner.address);
      
      await token.burn(burnAmount);
      
      expect(await token.balanceOf(owner.address)).to.equal(
        initialBalance - burnAmount
      );
    });
  });
});
```

### Run Tests

```bash
npx hardhat test
```

---

## Step 4: Deploy to Testnet

### Get Test ETH

1. Go to [Sepolia Faucet](https://sepoliafaucet.com/)
2. Enter your wallet address
3. Receive free test ETH

### Create Deployment Script

Create `scripts/deploy.ts`:

```typescript
import { ethers } from "hardhat";

async function main() {
  const [deployer] = await ethers.getSigners();
  
  console.log("Deploying with account:", deployer.address);
  
  const balance = await ethers.provider.getBalance(deployer.address);
  console.log("Account balance:", ethers.formatEther(balance), "ETH");
  
  // Token parameters
  const name = "My First Token";
  const symbol = "MFT";
  const initialSupply = 1000000; // 1 million tokens
  
  console.log("\nDeploying MyToken...");
  
  const MyToken = await ethers.getContractFactory("MyToken");
  const token = await MyToken.deploy(name, symbol, initialSupply);
  
  await token.waitForDeployment();
  
  const address = await token.getAddress();
  console.log("MyToken deployed to:", address);
  
  console.log("\nToken Details:");
  console.log("  Name:", await token.name());
  console.log("  Symbol:", await token.symbol());
  console.log("  Total Supply:", ethers.formatEther(await token.totalSupply()));
  
  console.log("\n✅ Deployment complete!");
  console.log(`\nView on Etherscan: https://sepolia.etherscan.io/address/${address}`);
  
  // Verification instructions
  console.log("\nTo verify contract, run:");
  console.log(`npx hardhat verify --network sepolia ${address} "${name}" "${symbol}" ${initialSupply}`);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

### Deploy

```bash
npx hardhat run scripts/deploy.ts --network sepolia
```

---

## Step 5: Verify on Etherscan

```bash
npx hardhat verify --network sepolia YOUR_CONTRACT_ADDRESS "My First Token" "MFT" 1000000
```

---

## Step 6: Interact with Your Token

### Using Hardhat Console

```bash
npx hardhat console --network sepolia
```

```javascript
// In console
const Token = await ethers.getContractFactory("MyToken");
const token = Token.attach("YOUR_CONTRACT_ADDRESS");

// Check balance
const balance = await token.balanceOf("YOUR_ADDRESS");
console.log("Balance:", ethers.formatEther(balance));

// Transfer tokens
const tx = await token.transfer("RECIPIENT_ADDRESS", ethers.parseEther("100"));
await tx.wait();
console.log("Transfer complete!");
```

### Add Token to MetaMask

1. Open MetaMask
2. Click "Import tokens"
3. Paste your contract address
4. Token symbol and decimals should auto-fill
5. Click "Add Custom Token"

---

## 🎉 Congratulations!

You've successfully:

- ✅ Set up a development environment
- ✅ Written an ERC-20 token contract
- ✅ Written and passed tests
- ✅ Deployed to Sepolia testnet
- ✅ Verified on Etherscan
- ✅ Interacted with your token

---

## Next Steps

1. **Add more features:**

   - Token cap (maximum supply)
   - Pausable transfers
   - Permit (gasless approvals)

2. **Try the next project:**

   - [NFT Minting](../nft-minting/README.md)

3. **Learn more:**

   - [Solidity Advanced](../../../02-smart-contracts/solidity-advanced/solidity_advanced_guide.md)
   - [Security Patterns](../../../02-smart-contracts/security-patterns/security_patterns_guide.md)
