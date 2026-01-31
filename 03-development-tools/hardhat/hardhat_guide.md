# Hardhat Development Guide

> The professional Ethereum development environment

## Learning Objectives

- Set up Hardhat projects
- Write and run tests
- Deploy contracts
- Debug with console.log
- Use plugins and tasks

---

## 1. Project Setup

### Initialize Project

```bash
# Create project directory
mkdir my-hardhat-project && cd my-hardhat-project

# Initialize npm
npm init -y

# Install Hardhat
npm install --save-dev hardhat

# Initialize Hardhat project
npx hardhat init

# Choose: "Create a TypeScript project"
```

### Project Structure

```
my-hardhat-project/
├── contracts/           # Solidity contracts
│   └── Lock.sol
├── ignition/           # Deployment modules
│   └── modules/
│       └── Lock.ts
├── test/               # Test files
│   └── Lock.ts
├── hardhat.config.ts   # Configuration
├── package.json
└── tsconfig.json
```

### Install Common Dependencies

```bash
# OpenZeppelin contracts
npm install @openzeppelin/contracts

# Additional testing tools
npm install --save-dev @nomicfoundation/hardhat-chai-matchers
npm install --save-dev @nomicfoundation/hardhat-ethers ethers
npm install --save-dev @nomicfoundation/hardhat-verify

# TypeScript types
npm install --save-dev @types/chai @types/mocha
```

---

## 2. Configuration

### hardhat.config.ts

```typescript
import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import "@nomicfoundation/hardhat-verify";
import * as dotenv from "dotenv";

dotenv.config();

const config: HardhatUserConfig = {
  // Solidity compiler settings
  solidity: {
    version: "0.8.20",
    settings: {
      optimizer: {
        enabled: true,
        runs: 200,
      },
      viaIR: true,  // Enable IR-based compilation
    },
  },

  // Network configurations
  networks: {
    // Local development
    hardhat: {
      chainId: 31337,
      forking: {
        url: process.env.MAINNET_RPC_URL || "",
        blockNumber: 18500000,  // Pin to specific block
        enabled: false,  // Enable when needed
      },
    },
    localhost: {
      url: "http://127.0.0.1:8545",
    },

    // Testnets
    sepolia: {
      url: process.env.SEPOLIA_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 11155111,
    },
    goerli: {
      url: process.env.GOERLI_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 5,
    },

    // Mainnets
    mainnet: {
      url: process.env.MAINNET_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 1,
    },
    polygon: {
      url: process.env.POLYGON_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 137,
    },
    arbitrum: {
      url: process.env.ARBITRUM_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 42161,
    },
  },

  // Etherscan verification
  etherscan: {
    apiKey: {
      mainnet: process.env.ETHERSCAN_API_KEY || "",
      sepolia: process.env.ETHERSCAN_API_KEY || "",
      polygon: process.env.POLYGONSCAN_API_KEY || "",
      arbitrumOne: process.env.ARBISCAN_API_KEY || "",
    },
  },

  // Gas reporter
  gasReporter: {
    enabled: process.env.REPORT_GAS === "true",
    currency: "USD",
    coinmarketcap: process.env.COINMARKETCAP_API_KEY,
    excludeContracts: ["mocks/"],
  },

  // Paths
  paths: {
    sources: "./contracts",
    tests: "./test",
    cache: "./cache",
    artifacts: "./artifacts",
  },
};

export default config;
```

### .env file

```bash
# RPC URLs
MAINNET_RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY
SEPOLIA_RPC_URL=https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY
POLYGON_RPC_URL=https://polygon-mainnet.g.alchemy.com/v2/YOUR_KEY
ARBITRUM_RPC_URL=https://arb-mainnet.g.alchemy.com/v2/YOUR_KEY

# Private key (NEVER commit this!)
PRIVATE_KEY=your_private_key_here

# API keys
ETHERSCAN_API_KEY=your_etherscan_key
POLYGONSCAN_API_KEY=your_polygonscan_key
COINMARKETCAP_API_KEY=your_cmc_key

# Options
REPORT_GAS=true
```

---

## 3. Writing Contracts

### Example Contract

```solidity
// contracts/SimpleToken.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "hardhat/console.sol";  // Debug logging

contract SimpleToken is ERC20, Ownable {
    uint256 public constant MAX_SUPPLY = 1_000_000 * 10**18;
    
    event TokensMinted(address indexed to, uint256 amount);
    
    constructor(
        string memory name,
        string memory symbol,
        uint256 initialSupply
    ) ERC20(name, symbol) Ownable(msg.sender) {
        require(initialSupply <= MAX_SUPPLY, "Exceeds max supply");
        
        // Debug logging (only works in Hardhat network)
        console.log("Deploying SimpleToken:");
        console.log("  Name:", name);
        console.log("  Symbol:", symbol);
        console.log("  Initial Supply:", initialSupply);
        
        _mint(msg.sender, initialSupply);
    }
    
    function mint(address to, uint256 amount) external onlyOwner {
        require(totalSupply() + amount <= MAX_SUPPLY, "Exceeds max supply");
        
        console.log("Minting %s tokens to %s", amount, to);
        
        _mint(to, amount);
        emit TokensMinted(to, amount);
    }
    
    function burn(uint256 amount) external {
        _burn(msg.sender, amount);
    }
}
```

---

## 4. Testing

### Test Structure

```typescript
// test/SimpleToken.test.ts
import { expect } from "chai";
import { ethers } from "hardhat";
import { SimpleToken } from "../typechain-types";
import { SignerWithAddress } from "@nomicfoundation/hardhat-ethers/signers";
import { loadFixture } from "@nomicfoundation/hardhat-network-helpers";

describe("SimpleToken", function () {
  // Fixture for consistent test state
  async function deployTokenFixture() {
    const [owner, alice, bob] = await ethers.getSigners();
    
    const initialSupply = ethers.parseEther("100000");
    
    const SimpleToken = await ethers.getContractFactory("SimpleToken");
    const token = await SimpleToken.deploy("MyToken", "MTK", initialSupply);
    
    return { token, owner, alice, bob, initialSupply };
  }

  describe("Deployment", function () {
    it("Should set the right name and symbol", async function () {
      const { token } = await loadFixture(deployTokenFixture);
      
      expect(await token.name()).to.equal("MyToken");
      expect(await token.symbol()).to.equal("MTK");
    });

    it("Should assign initial supply to owner", async function () {
      const { token, owner, initialSupply } = await loadFixture(deployTokenFixture);
      
      expect(await token.balanceOf(owner.address)).to.equal(initialSupply);
      expect(await token.totalSupply()).to.equal(initialSupply);
    });

    it("Should set the right owner", async function () {
      const { token, owner } = await loadFixture(deployTokenFixture);
      
      expect(await token.owner()).to.equal(owner.address);
    });
  });

  describe("Minting", function () {
    it("Should allow owner to mint", async function () {
      const { token, alice } = await loadFixture(deployTokenFixture);
      
      const mintAmount = ethers.parseEther("1000");
      await token.mint(alice.address, mintAmount);
      
      expect(await token.balanceOf(alice.address)).to.equal(mintAmount);
    });

    it("Should emit TokensMinted event", async function () {
      const { token, alice } = await loadFixture(deployTokenFixture);
      
      const mintAmount = ethers.parseEther("1000");
      
      await expect(token.mint(alice.address, mintAmount))
        .to.emit(token, "TokensMinted")
        .withArgs(alice.address, mintAmount);
    });

    it("Should reject minting beyond max supply", async function () {
      const { token, alice } = await loadFixture(deployTokenFixture);
      
      const tooMuch = ethers.parseEther("1000001");
      
      await expect(token.mint(alice.address, tooMuch))
        .to.be.revertedWith("Exceeds max supply");
    });

    it("Should reject minting from non-owner", async function () {
      const { token, alice, bob } = await loadFixture(deployTokenFixture);
      
      await expect(token.connect(alice).mint(bob.address, 100))
        .to.be.revertedWithCustomError(token, "OwnableUnauthorizedAccount");
    });
  });

  describe("Transfers", function () {
    it("Should transfer tokens between accounts", async function () {
      const { token, owner, alice, bob } = await loadFixture(deployTokenFixture);
      
      // Transfer from owner to alice
      await token.transfer(alice.address, 100);
      expect(await token.balanceOf(alice.address)).to.equal(100);
      
      // Transfer from alice to bob
      await token.connect(alice).transfer(bob.address, 50);
      expect(await token.balanceOf(bob.address)).to.equal(50);
      expect(await token.balanceOf(alice.address)).to.equal(50);
    });

    it("Should fail if sender doesn't have enough tokens", async function () {
      const { token, owner, alice } = await loadFixture(deployTokenFixture);
      
      const ownerBalance = await token.balanceOf(owner.address);
      
      await expect(token.connect(alice).transfer(owner.address, 1))
        .to.be.revertedWithCustomError(token, "ERC20InsufficientBalance");
    });
  });
});
```

### Running Tests

```bash
# Run all tests
npx hardhat test

# Run specific test file
npx hardhat test test/SimpleToken.test.ts

# Run with gas reporting
REPORT_GAS=true npx hardhat test

# Run with coverage
npx hardhat coverage

# Run in parallel
npx hardhat test --parallel

# Run with specific network
npx hardhat test --network hardhat
```

---

## 5. Deployment

### Using Hardhat Ignition

```typescript
// ignition/modules/SimpleToken.ts
import { buildModule } from "@nomicfoundation/hardhat-ignition/modules";
import { parseEther } from "ethers";

const SimpleTokenModule = buildModule("SimpleToken", (m) => {
  // Parameters with defaults
  const name = m.getParameter("name", "MyToken");
  const symbol = m.getParameter("symbol", "MTK");
  const initialSupply = m.getParameter("initialSupply", parseEther("100000"));

  // Deploy contract
  const token = m.contract("SimpleToken", [name, symbol, initialSupply]);

  return { token };
});

export default SimpleTokenModule;
```

### Deploy Commands

```bash
# Deploy to local network
npx hardhat ignition deploy ignition/modules/SimpleToken.ts

# Deploy to testnet
npx hardhat ignition deploy ignition/modules/SimpleToken.ts --network sepolia

# Deploy with parameters
npx hardhat ignition deploy ignition/modules/SimpleToken.ts \
  --network sepolia \
  --parameters '{"name": "CustomToken", "symbol": "CTK"}'

# Verify after deployment
npx hardhat ignition deploy ignition/modules/SimpleToken.ts \
  --network sepolia \
  --verify
```

### Traditional Deployment Script

```typescript
// scripts/deploy.ts
import { ethers } from "hardhat";

async function main() {
  const [deployer] = await ethers.getSigners();
  
  console.log("Deploying contracts with account:", deployer.address);
  console.log("Account balance:", (await ethers.provider.getBalance(deployer.address)).toString());

  // Deploy
  const SimpleToken = await ethers.getContractFactory("SimpleToken");
  const token = await SimpleToken.deploy(
    "MyToken",
    "MTK",
    ethers.parseEther("100000")
  );
  
  await token.waitForDeployment();
  
  console.log("SimpleToken deployed to:", await token.getAddress());
  
  // Verify on Etherscan
  if (process.env.ETHERSCAN_API_KEY) {
    console.log("Waiting for block confirmations...");
    await token.deploymentTransaction()?.wait(5);
    
    await hre.run("verify:verify", {
      address: await token.getAddress(),
      constructorArguments: ["MyToken", "MTK", ethers.parseEther("100000")],
    });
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

## 6. Forking Mainnet

```typescript
// hardhat.config.ts - enable forking
hardhat: {
  forking: {
    url: process.env.MAINNET_RPC_URL || "",
    blockNumber: 18500000,
    enabled: true,
  },
},
```

```typescript
// test/fork.test.ts
import { expect } from "chai";
import { ethers } from "hardhat";

describe("Mainnet Fork Tests", function () {
  it("Should interact with Uniswap", async function () {
    const UNISWAP_ROUTER = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D";
    const WETH = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2";
    const USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48";

    // Get interface
    const router = await ethers.getContractAt(
      "IUniswapV2Router02",
      UNISWAP_ROUTER
    );

    // Impersonate a whale
    const whaleAddress = "0x47ac0Fb4F2D84898e4D9E7b4DaB3C24507a6D503";
    await ethers.provider.send("hardhat_impersonateAccount", [whaleAddress]);
    const whale = await ethers.getSigner(whaleAddress);

    // Check WETH balance
    const weth = await ethers.getContractAt("IERC20", WETH);
    const balance = await weth.balanceOf(whaleAddress);
    console.log("Whale WETH balance:", ethers.formatEther(balance));
  });
});
```

---

## 7. Custom Tasks

```typescript
// tasks/accounts.ts
import { task } from "hardhat/config";

task("accounts", "Prints the list of accounts")
  .setAction(async (taskArgs, hre) => {
    const accounts = await hre.ethers.getSigners();
    
    for (const account of accounts) {
      const balance = await hre.ethers.provider.getBalance(account.address);
      console.log(account.address, ethers.formatEther(balance), "ETH");
    }
  });

task("balance", "Prints an account's balance")
  .addParam("account", "The account's address")
  .setAction(async (taskArgs, hre) => {
    const balance = await hre.ethers.provider.getBalance(taskArgs.account);
    console.log(hre.ethers.formatEther(balance), "ETH");
  });
```

```bash
# Run custom tasks
npx hardhat accounts
npx hardhat balance --account 0x...
```

---

## Self-Check Questions

1. How do you configure multiple networks in Hardhat?
2. What is `loadFixture` and why use it?
3. How do you test for reverts with custom errors?
4. What is mainnet forking useful for?
5. How do you verify contracts on Etherscan?

---

**Next: [Foundry](../foundry/foundry_guide.md)**
