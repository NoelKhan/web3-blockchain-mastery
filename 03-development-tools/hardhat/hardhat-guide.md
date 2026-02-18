# Hardhat Development Environment: Complete Guide

## Table of Contents

1. [Introduction to Hardhat](#introduction)
2. [Project Setup](#setup)
3. [Smart Contract Development](#development)
4. [Testing Framework](#testing)
5. [Deployment & Networks](#deployment)
6. [Hardhat Console & Tasks](#console-tasks)
7. [Debugging & Tracing](#debugging)
8. [Essential Plugins](#plugins)
9. [Mainnet Forking](#forking)
10. [Advanced Configuration](#advanced-config)
11. [Complete Project Example](#complete-example)

---

## 1. Introduction to Hardhat {#introduction}

Hardhat is a development environment for Ethereum that helps developers compile, deploy, test, and debug smart contracts. It provides a flexible and extensible framework with powerful tooling.

### Key Features

- **Built-in Local Blockchain**: Hardhat Network for testing
- **Console Logging**: `console.log()` in Solidity
- **Stack Traces**: Detailed error messages
- **Mainnet Forking**: Test against production state
- **TypeScript Support**: First-class TypeScript integration
- **Plugin System**: Extensive ecosystem of plugins
- **Gas Reporting**: Detailed gas usage analysis
- **Test Coverage**: Code coverage reports
- **Flexible Tasks**: Custom automation scripts

### Prerequisites

```bash
# Node.js 18+ required
node --version

# npm or yarn
npm --version
```

---

## 2. Project Setup {#setup}

### Initialize New Project

```bash
# Create project directory
mkdir my-hardhat-project
cd my-hardhat-project

# Initialize npm project
npm init -y

# Install Hardhat
npm install --save-dev hardhat

# Initialize Hardhat project
npx hardhat init
# Choose: Create a TypeScript project
```

### Project Structure

```
my-hardhat-project/
├── contracts/           # Solidity contracts
├── scripts/            # Deployment scripts
├── test/               # Test files
├── hardhat.config.ts   # Configuration
├── .env               # Environment variables
├── package.json
└── tsconfig.json
```

### Install Essential Dependencies

```bash
# Core dependencies
npm install --save-dev @nomicfoundation/hardhat-toolbox
npm install --save-dev @nomicfoundation/hardhat-ethers
npm install --save-dev @typechain/hardhat
npm install --save-dev ethers

# Testing
npm install --save-dev chai
npm install --save-dev @nomicfoundation/hardhat-chai-matchers

# Additional tools
npm install --save-dev dotenv
npm install --save-dev hardhat-gas-reporter
npm install --save-dev solidity-coverage
```

### Basic Configuration

```typescript
// hardhat.config.ts
import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import "dotenv/config";

const config: HardhatUserConfig = {
  solidity: {
    version: "0.8.20",
    settings: {
      optimizer: {
        enabled: true,
        runs: 200,
      },
    },
  },
  networks: {
    hardhat: {
      chainId: 31337,
    },
    localhost: {
      url: "http://127.0.0.1:8545",
    },
  },
  paths: {
    sources: "./contracts",
    tests: "./test",
    cache: "./cache",
    artifacts: "./artifacts",
  },
};

export default config;
```

### Environment Variables

```bash
# .env
PRIVATE_KEY=your_private_key_here
INFURA_API_KEY=your_infura_key
ETHERSCAN_API_KEY=your_etherscan_key
ALCHEMY_API_KEY=your_alchemy_key

# Mainnet
MAINNET_RPC_URL=https://mainnet.infura.io/v3/${INFURA_API_KEY}

# Testnets
SEPOLIA_RPC_URL=https://sepolia.infura.io/v3/${INFURA_API_KEY}
GOERLI_RPC_URL=https://goerli.infura.io/v3/${INFURA_API_KEY}
```

```bash
# .gitignore
node_modules
.env
coverage
coverage.json
typechain-types
cache
artifacts
```

---

## 3. Smart Contract Development {#development}

### Sample Contract

```solidity
// contracts/Token.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "hardhat/console.sol";

contract Token {
    string public name;
    string public symbol;
    uint256 public totalSupply;
    
    mapping(address => uint256) public balanceOf;
    mapping(address => mapping(address => uint256)) public allowance;
    
    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);
    
    constructor(string memory _name, string memory _symbol, uint256 _initialSupply) {
        name = _name;
        symbol = _symbol;
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
        
        console.log("Deploying Token:", _name);
        console.log("Initial supply:", _initialSupply);
    }
    
    function transfer(address _to, uint256 _value) public returns (bool) {
        require(balanceOf[msg.sender] >= _value, "Insufficient balance");
        require(_to != address(0), "Invalid address");
        
        console.log("Transfer from %s to %s: %s", msg.sender, _to, _value);
        
        balanceOf[msg.sender] -= _value;
        balanceOf[_to] += _value;
        
        emit Transfer(msg.sender, _to, _value);
        return true;
    }
    
    function approve(address _spender, uint256 _value) public returns (bool) {
        allowance[msg.sender][_spender] = _value;
        emit Approval(msg.sender, _spender, _value);
        return true;
    }
    
    function transferFrom(address _from, address _to, uint256 _value) public returns (bool) {
        require(balanceOf[_from] >= _value, "Insufficient balance");
        require(allowance[_from][msg.sender] >= _value, "Insufficient allowance");
        require(_to != address(0), "Invalid address");
        
        balanceOf[_from] -= _value;
        balanceOf[_to] += _value;
        allowance[_from][msg.sender] -= _value;
        
        emit Transfer(_from, _to, _value);
        return true;
    }
}
```

### Compile Contracts

```bash
# Compile all contracts
npx hardhat compile

# Clean and recompile
npx hardhat clean
npx hardhat compile

# Check for compilation errors
npx hardhat compile --force
```

### Console Logging in Solidity

```solidity
import "hardhat/console.sol";

contract Debug {
    function example() public {
        console.log("String message");
        console.log("Number:", 42);
        console.log("Address:", msg.sender);
        console.log("Multiple values:", 100, 200);
        console.logBytes32(keccak256("test"));
    }
}
```

---

## 4. Testing Framework {#testing}

### Basic Test Structure

```typescript
// test/Token.test.ts
import { expect } from "chai";
import { ethers } from "hardhat";
import { Token } from "../typechain-types";
import { SignerWithAddress } from "@nomicfoundation/hardhat-ethers/signers";

describe("Token", function () {
  let token: Token;
  let owner: SignerWithAddress;
  let addr1: SignerWithAddress;
  let addr2: SignerWithAddress;

  beforeEach(async function () {
    // Get signers
    [owner, addr1, addr2] = await ethers.getSigners();

    // Deploy contract
    const Token = await ethers.getContractFactory("Token");
    token = await Token.deploy("MyToken", "MTK", ethers.parseEther("1000"));
    await token.waitForDeployment();
  });

  describe("Deployment", function () {
    it("Should set the right name and symbol", async function () {
      expect(await token.name()).to.equal("MyToken");
      expect(await token.symbol()).to.equal("MTK");
    });

    it("Should assign total supply to owner", async function () {
      const ownerBalance = await token.balanceOf(owner.address);
      expect(await token.totalSupply()).to.equal(ownerBalance);
    });
  });

  describe("Transfers", function () {
    it("Should transfer tokens between accounts", async function () {
      // Transfer 50 tokens from owner to addr1
      await token.transfer(addr1.address, ethers.parseEther("50"));
      expect(await token.balanceOf(addr1.address)).to.equal(ethers.parseEther("50"));

      // Transfer 50 tokens from addr1 to addr2
      await token.connect(addr1).transfer(addr2.address, ethers.parseEther("50"));
      expect(await token.balanceOf(addr2.address)).to.equal(ethers.parseEther("50"));
    });

    it("Should fail if sender doesn't have enough tokens", async function () {
      const initialOwnerBalance = await token.balanceOf(owner.address);

      // Try to send more tokens than available
      await expect(
        token.connect(addr1).transfer(owner.address, ethers.parseEther("1"))
      ).to.be.revertedWith("Insufficient balance");

      // Owner balance shouldn't change
      expect(await token.balanceOf(owner.address)).to.equal(initialOwnerBalance);
    });

    it("Should emit Transfer event", async function () {
      await expect(token.transfer(addr1.address, ethers.parseEther("50")))
        .to.emit(token, "Transfer")
        .withArgs(owner.address, addr1.address, ethers.parseEther("50"));
    });
  });

  describe("Allowances", function () {
    it("Should approve tokens for delegated transfer", async function () {
      await token.approve(addr1.address, ethers.parseEther("100"));
      expect(await token.allowance(owner.address, addr1.address)).to.equal(
        ethers.parseEther("100")
      );
    });

    it("Should transfer tokens using transferFrom", async function () {
      // Approve addr1 to spend 100 tokens
      await token.approve(addr1.address, ethers.parseEther("100"));

      // addr1 transfers from owner to addr2
      await token.connect(addr1).transferFrom(
        owner.address,
        addr2.address,
        ethers.parseEther("50")
      );

      expect(await token.balanceOf(addr2.address)).to.equal(ethers.parseEther("50"));
      expect(await token.allowance(owner.address, addr1.address)).to.equal(
        ethers.parseEther("50")
      );
    });
  });
});
```

### Advanced Testing Patterns

```typescript
// test/AdvancedToken.test.ts
import { time, loadFixture } from "@nomicfoundation/hardhat-toolbox/network-helpers";

describe("Advanced Token Tests", function () {
  // Fixture for reusable setup
  async function deployTokenFixture() {
    const [owner, addr1, addr2] = await ethers.getSigners();
    const Token = await ethers.getContractFactory("Token");
    const token = await Token.deploy("MyToken", "MTK", ethers.parseEther("1000"));
    await token.waitForDeployment();
    
    return { token, owner, addr1, addr2 };
  }

  describe("Time-based tests", function () {
    it("Should handle time-locked operations", async function () {
      const { token } = await loadFixture(deployTokenFixture);

      // Increase time by 1 day
      await time.increase(86400);

      // Time-dependent logic here
    });
  });

  describe("Snapshot tests", function () {
    it("Should revert state changes", async function () {
      const { token, owner, addr1 } = await loadFixture(deployTokenFixture);

      const snapshot = await ethers.provider.send("evm_snapshot", []);

      await token.transfer(addr1.address, ethers.parseEther("100"));
      expect(await token.balanceOf(addr1.address)).to.equal(ethers.parseEther("100"));

      // Revert to snapshot
      await ethers.provider.send("evm_revert", [snapshot]);

      // State should be restored
      expect(await token.balanceOf(addr1.address)).to.equal(0);
    });
  });

  describe("Gas estimation", function () {
    it("Should estimate gas for transfer", async function () {
      const { token, addr1 } = await loadFixture(deployTokenFixture);

      const gasEstimate = await token.transfer.estimateGas(
        addr1.address,
        ethers.parseEther("100")
      );

      console.log("Estimated gas:", gasEstimate.toString());
      expect(gasEstimate).to.be.lessThan(100000);
    });
  });

  describe("Error handling", function () {
    it("Should revert with custom error", async function () {
      const { token, addr1 } = await loadFixture(deployTokenFixture);

      await expect(
        token.connect(addr1).transfer(addr1.address, ethers.parseEther("1"))
      ).to.be.revertedWith("Insufficient balance");
    });

    it("Should handle reverts with reason", async function () {
      const { token } = await loadFixture(deployTokenFixture);

      await expect(
        token.transfer(ethers.ZeroAddress, ethers.parseEther("10"))
      ).to.be.revertedWith("Invalid address");
    });
  });
});
```

### Running Tests

```bash
# Run all tests
npx hardhat test

# Run specific test file
npx hardhat test test/Token.test.ts

# Run with gas reporting
REPORT_GAS=true npx hardhat test

# Run with coverage
npx hardhat coverage

# Run tests in parallel
npx hardhat test --parallel

# Verbose output
npx hardhat test --verbose
```

---

## 5. Deployment & Networks {#deployment}

### Deployment Script

```typescript
// scripts/deploy.ts
import { ethers } from "hardhat";

async function main() {
  console.log("Starting deployment...");

  // Get deployer account
  const [deployer] = await ethers.getSigners();
  console.log("Deploying with account:", deployer.address);

  // Get account balance
  const balance = await ethers.provider.getBalance(deployer.address);
  console.log("Account balance:", ethers.formatEther(balance), "ETH");

  // Deploy Token
  console.log("\nDeploying Token...");
  const Token = await ethers.getContractFactory("Token");
  const token = await Token.deploy("MyToken", "MTK", ethers.parseEther("1000000"));

  await token.waitForDeployment();
  const tokenAddress = await token.getAddress();

  console.log("Token deployed to:", tokenAddress);
  console.log("Transaction hash:", token.deploymentTransaction()?.hash);

  // Verify initial state
  console.log("\nVerifying deployment...");
  const name = await token.name();
  const symbol = await token.symbol();
  const totalSupply = await token.totalSupply();

  console.log("Name:", name);
  console.log("Symbol:", symbol);
  console.log("Total Supply:", ethers.formatEther(totalSupply));

  // Save deployment info
  const deploymentInfo = {
    network: (await ethers.provider.getNetwork()).name,
    token: tokenAddress,
    deployer: deployer.address,
    timestamp: new Date().toISOString(),
  };

  console.log("\nDeployment info:", JSON.stringify(deploymentInfo, null, 2));
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

### Network Configuration

```typescript
// hardhat.config.ts
import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import "dotenv/config";

const config: HardhatUserConfig = {
  solidity: "0.8.20",
  networks: {
    // Local network
    hardhat: {
      chainId: 31337,
      mining: {
        auto: true,
        interval: 0,
      },
    },
    
    localhost: {
      url: "http://127.0.0.1:8545",
    },

    // Ethereum Mainnet
    mainnet: {
      url: process.env.MAINNET_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 1,
    },

    // Sepolia Testnet
    sepolia: {
      url: process.env.SEPOLIA_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 11155111,
    },

    // Polygon
    polygon: {
      url: "https://polygon-rpc.com",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 137,
    },

    // Arbitrum
    arbitrum: {
      url: "https://arb1.arbitrum.io/rpc",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 42161,
    },

    // Optimism
    optimism: {
      url: "https://mainnet.optimism.io",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 10,
    },
  },
  
  etherscan: {
    apiKey: {
      mainnet: process.env.ETHERSCAN_API_KEY || "",
      sepolia: process.env.ETHERSCAN_API_KEY || "",
      polygon: process.env.POLYGONSCAN_API_KEY || "",
      arbitrumOne: process.env.ARBISCAN_API_KEY || "",
      optimisticEthereum: process.env.OPTIMISTIC_ETHERSCAN_API_KEY || "",
    },
  },
};

export default config;
```

### Deploy to Network

```bash
# Deploy to local network
npx hardhat run scripts/deploy.ts --network localhost

# Deploy to Sepolia testnet
npx hardhat run scripts/deploy.ts --network sepolia

# Deploy to mainnet (be careful!)
npx hardhat run scripts/deploy.ts --network mainnet

# Verify contract on Etherscan
npx hardhat verify --network sepolia CONTRACT_ADDRESS "Constructor" "Arguments" "Here"
```

---

## 6. Hardhat Console & Tasks {#console-tasks}

### Hardhat Console

```bash
# Start console
npx hardhat console --network localhost

# In console:
> const Token = await ethers.getContractFactory("Token")
> const token = await Token.deploy("Test", "TST", 1000)
> await token.waitForDeployment()
> await token.getAddress()
> const [owner, addr1] = await ethers.getSigners()
> await token.transfer(addr1.address, 100)
> await token.balanceOf(addr1.address)
```

### Custom Tasks

```typescript
// hardhat.config.ts
import { task } from "hardhat/config";

// Simple task
task("accounts", "Prints the list of accounts", async (taskArgs, hre) => {
  const accounts = await hre.ethers.getSigners();
  for (const account of accounts) {
    console.log(account.address);
  }
});

// Task with parameters
task("balance", "Prints an account's balance")
  .addParam("account", "The account's address")
  .setAction(async (taskArgs, hre) => {
    const balance = await hre.ethers.provider.getBalance(taskArgs.account);
    console.log(hre.ethers.formatEther(balance), "ETH");
  });

// Task with optional parameters
task("deploy-token", "Deploy Token contract")
  .addParam("name", "Token name")
  .addParam("symbol", "Token symbol")
  .addOptionalParam("supply", "Initial supply", "1000000")
  .setAction(async (taskArgs, hre) => {
    const Token = await hre.ethers.getContractFactory("Token");
    const token = await Token.deploy(
      taskArgs.name,
      taskArgs.symbol,
      hre.ethers.parseEther(taskArgs.supply)
    );
    await token.waitForDeployment();
    console.log("Token deployed to:", await token.getAddress());
  });
```

```bash
# Run custom tasks
npx hardhat accounts
npx hardhat balance --account 0x1234...
npx hardhat deploy-token --name "MyToken" --symbol "MTK" --supply "1000000"
```

---

## 7. Debugging & Tracing {#debugging}

### Stack Traces

Hardhat automatically provides detailed stack traces:

```typescript
// When test fails, you get:
Error: VM Exception while processing transaction: reverted with reason string 'Insufficient balance'
    at Token.transfer (contracts/Token.sol:25)
    at processTicksAndRejections (node:internal/process/task_queues:95:5)
    at async Context.<anonymous> (test/Token.test.ts:45:7)
```

### Console Logging

```solidity
import "hardhat/console.sol";

contract Debug {
    function complexOperation(uint256 amount) public {
        console.log("Starting operation with amount:", amount);
        
        uint256 result = amount * 2;
        console.log("After multiplication:", result);
        
        require(result > 100, "Result too small");
        console.log("Passed require check");
        
        // More logic...
    }
}
```

### Hardhat Network Helpers

```typescript
import { mine, time, setBalance } from "@nomicfoundation/hardhat-toolbox/network-helpers";

describe("Debug helpers", function () {
  it("Should manipulate blockchain state", async function () {
    // Mine blocks
    await mine(100);

    // Increase time
    await time.increase(3600); // 1 hour

    // Set specific timestamp
    await time.increaseTo(1893456000);

    // Set account balance
    await setBalance(addr1.address, ethers.parseEther("100"));

    // Get latest block
    const block = await time.latestBlock();
    console.log("Latest block:", block);
  });
});
```

### Transaction Tracing

```typescript
// Get transaction receipt with logs
const tx = await token.transfer(addr1.address, ethers.parseEther("100"));
const receipt = await tx.wait();

console.log("Transaction hash:", receipt.hash);
console.log("Block number:", receipt.blockNumber);
console.log("Gas used:", receipt.gasUsed.toString());
console.log("Events:", receipt.logs);

// Decode events
for (const log of receipt.logs) {
  const parsedLog = token.interface.parseLog({
    topics: log.topics,
    data: log.data,
  });
  console.log("Event:", parsedLog?.name);
  console.log("Args:", parsedLog?.args);
}
```

---

## 8. Essential Plugins {#plugins}

### Gas Reporter

```typescript
// hardhat.config.ts
import "hardhat-gas-reporter";

const config: HardhatUserConfig = {
  gasReporter: {
    enabled: process.env.REPORT_GAS === "true",
    currency: "USD",
    coinmarketcap: process.env.COINMARKETCAP_API_KEY,
    outputFile: "gas-report.txt",
    noColors: true,
  },
};
```

```bash
REPORT_GAS=true npx hardhat test
```

### Contract Sizer

```bash
npm install --save-dev hardhat-contract-sizer
```

```typescript
// hardhat.config.ts
import "hardhat-contract-sizer";

const config: HardhatUserConfig = {
  contractSizer: {
    alphaSort: true,
    disambiguatePaths: false,
    runOnCompile: true,
    strict: true,
  },
};
```

### Coverage

```bash
npx hardhat coverage
```

Generates coverage report:

```
File            |  % Stmts | % Branch |  % Funcs |  % Lines |
----------------|----------|----------|----------|----------|
contracts/      |      100 |      100 |      100 |      100 |
 Token.sol      |      100 |      100 |      100 |      100 |
----------------|----------|----------|----------|----------|
All files       |      100 |      100 |      100 |      100 |
```

### ABI Exporter

```bash
npm install --save-dev hardhat-abi-exporter
```

```typescript
// hardhat.config.ts
import "hardhat-abi-exporter";

const config: HardhatUserConfig = {
  abiExporter: {
    path: "./abi",
    clear: true,
    flat: true,
    spacing: 2,
  },
};
```

---

## 9. Mainnet Forking {#forking}

### Basic Forking

```typescript
// hardhat.config.ts
const config: HardhatUserConfig = {
  networks: {
    hardhat: {
      forking: {
        url: process.env.MAINNET_RPC_URL || "",
        blockNumber: 18500000, // Optional: pin to specific block
      },
    },
  },
};
```

### Testing with Forked Mainnet

```typescript
// test/Fork.test.ts
import { ethers } from "hardhat";

describe("Mainnet Fork Tests", function () {
  it("Should interact with live Uniswap", async function () {
    // Uniswap V2 Router address
    const UNISWAP_ROUTER = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D";
    
    // Get router contract
    const router = await ethers.getContractAt(
      "IUniswapV2Router02",
      UNISWAP_ROUTER
    );

    // Interact with live contract
    const factory = await router.factory();
    console.log("Uniswap factory:", factory);
  });

  it("Should impersonate whale account", async function () {
    // Whale address with large USDC balance
    const WHALE = "0x47ac0Fb4F2D84898e4D9E7b4DaB3C24507a6D503";

    // Impersonate account
    await ethers.provider.send("hardhat_impersonateAccount", [WHALE]);
    const whale = await ethers.getSigner(WHALE);

    // Fund whale with ETH for gas
    await ethers.provider.send("hardhat_setBalance", [
      WHALE,
      "0x56BC75E2D63100000", // 100 ETH
    ]);

    // Use whale's tokens
    const USDC = await ethers.getContractAt(
      "IERC20",
      "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
    );

    const balance = await USDC.balanceOf(WHALE);
    console.log("Whale USDC balance:", ethers.formatUnits(balance, 6));

    // Transfer tokens
    await USDC.connect(whale).transfer(
      "0x1234567890123456789012345678901234567890",
      ethers.parseUnits("1000", 6)
    );
  });
});
```

### Reset Fork

```typescript
// Reset to latest block
await ethers.provider.send("hardhat_reset", [{
  forking: {
    url: process.env.MAINNET_RPC_URL,
  },
}]);

// Reset to specific block
await ethers.provider.send("hardhat_reset", [{
  forking: {
    url: process.env.MAINNET_RPC_URL,
    blockNumber: 18500000,
  },
}]);
```

---

## 10. Advanced Configuration {#advanced-config}

### Multiple Solidity Versions

```typescript
const config: HardhatUserConfig = {
  solidity: {
    compilers: [
      {
        version: "0.8.20",
        settings: {
          optimizer: {
            enabled: true,
            runs: 200,
          },
        },
      },
      {
        version: "0.7.6",
        settings: {
          optimizer: {
            enabled: true,
            runs: 200,
          },
        },
      },
    ],
  },
};
```

### Custom Paths

```typescript
const config: HardhatUserConfig = {
  paths: {
    sources: "./contracts",
    tests: "./test",
    cache: "./cache",
    artifacts: "./artifacts",
    root: "./",
  },
};
```

### TypeChain Configuration

```typescript
const config: HardhatUserConfig = {
  typechain: {
    outDir: "typechain-types",
    target: "ethers-v6",
  },
};
```

### Mocha Configuration

```typescript
const config: HardhatUserConfig = {
  mocha: {
    timeout: 100000,
    retries: 2,
    bail: true,
  },
};
```

---

## 11. Complete Project Example {#complete-example}

### Full Hardhat Configuration

```typescript
// hardhat.config.ts
import { HardhatUserConfig } from "hardhat/config";
import "@nomicfoundation/hardhat-toolbox";
import "@typechain/hardhat";
import "hardhat-gas-reporter";
import "solidity-coverage";
import "hardhat-contract-sizer";
import "dotenv/config";

const config: HardhatUserConfig = {
  solidity: {
    version: "0.8.20",
    settings: {
      optimizer: {
        enabled: true,
        runs: 200,
      },
      viaIR: true,
    },
  },

  networks: {
    hardhat: {
      chainId: 31337,
      forking: process.env.FORK_MAINNET === "true" ? {
        url: process.env.MAINNET_RPC_URL || "",
        blockNumber: 18500000,
      } : undefined,
    },
    localhost: {
      url: "http://127.0.0.1:8545",
    },
    sepolia: {
      url: process.env.SEPOLIA_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 11155111,
    },
    mainnet: {
      url: process.env.MAINNET_RPC_URL || "",
      accounts: process.env.PRIVATE_KEY ? [process.env.PRIVATE_KEY] : [],
      chainId: 1,
    },
  },

  gasReporter: {
    enabled: process.env.REPORT_GAS === "true",
    currency: "USD",
    coinmarketcap: process.env.COINMARKETCAP_API_KEY,
    outputFile: "gas-report.txt",
    noColors: true,
  },

  contractSizer: {
    alphaSort: true,
    disambiguatePaths: false,
    runOnCompile: true,
    strict: true,
  },

  etherscan: {
    apiKey: process.env.ETHERSCAN_API_KEY,
  },

  typechain: {
    outDir: "typechain-types",
    target: "ethers-v6",
  },

  paths: {
    sources: "./contracts",
    tests: "./test",
    cache: "./cache",
    artifacts: "./artifacts",
  },

  mocha: {
    timeout: 100000,
  },
};

export default config;
```

### Package.json Scripts

```json
{
  "name": "hardhat-project",
  "version": "1.0.0",
  "scripts": {
    "compile": "hardhat compile",
    "test": "hardhat test",
    "test:gas": "REPORT_GAS=true hardhat test",
    "coverage": "hardhat coverage",
    "deploy:local": "hardhat run scripts/deploy.ts --network localhost",
    "deploy:sepolia": "hardhat run scripts/deploy.ts --network sepolia",
    "deploy:mainnet": "hardhat run scripts/deploy.ts --network mainnet",
    "verify": "hardhat verify",
    "node": "hardhat node",
    "console": "hardhat console",
    "clean": "hardhat clean",
    "size": "hardhat size-contracts",
    "fork": "FORK_MAINNET=true hardhat node"
  },
  "devDependencies": {
    "@nomicfoundation/hardhat-toolbox": "^4.0.0",
    "@nomicfoundation/hardhat-ethers": "^3.0.0",
    "@typechain/hardhat": "^9.0.0",
    "hardhat": "^2.19.0",
    "hardhat-gas-reporter": "^1.0.9",
    "hardhat-contract-sizer": "^2.10.0",
    "solidity-coverage": "^0.8.5",
    "dotenv": "^16.3.1",
    "ethers": "^6.9.0"
  }
}
```

---

## Summary

This guide covered:

1. **Introduction**: Hardhat features and capabilities
2. **Setup**: Project initialization and configuration
3. **Development**: Smart contract development with console.log
4. **Testing**: Comprehensive testing framework with Chai
5. **Deployment**: Multi-network deployment strategies
6. **Console & Tasks**: Interactive console and custom automation
7. **Debugging**: Stack traces, logging, and transaction tracing
8. **Plugins**: Gas reporting, coverage, contract sizing
9. **Forking**: Mainnet forking for testing against live state
10. **Advanced Config**: Multiple compilers, custom paths, optimization
11. **Complete Example**: Production-ready project setup

### Best Practices

1. **Always test thoroughly** before deploying to mainnet
2. **Use fixtures** for reusable test setup
3. **Enable gas reporting** to optimize contracts
4. **Fork mainnet** to test integrations
5. **Use TypeScript** for type safety
6. **Version control** your .env.example but not .env
7. **Document deployment** addresses and transactions
8. **Verify contracts** on Etherscan after deployment
9. **Use custom tasks** for repetitive operations
10. **Keep dependencies updated** for security patches

### Common Commands

```bash
# Development
npx hardhat compile
npx hardhat test
npx hardhat node
npx hardhat console

# Deployment
npx hardhat run scripts/deploy.ts --network sepolia
npx hardhat verify --network sepolia DEPLOYED_CONTRACT_ADDRESS

# Testing
REPORT_GAS=true npx hardhat test
npx hardhat coverage

# Utilities
npx hardhat clean
npx hardhat size-contracts
npx hardhat accounts
```

### Next Steps

1. **Build DApps**: Integrate with frontend using ethers.js
2. **Advanced Testing**: Learn Foundry for fuzzing and invariant tests
3. **Security**: Use Slither, Mythril for static analysis
4. **Gas Optimization**: Profile and optimize gas usage
5. **Upgradeable Contracts**: Implement proxy patterns
6. **CI/CD**: Automate testing and deployment
