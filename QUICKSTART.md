# ⚡ Quick Start Guide - Web3 & Blockchain Mastery

**Get up and running in 24 hours**

This guide will take you from zero to deploying your first smart contract and dApp in one day.

---

## 🎯 What You'll Build Today

By the end of today (8-10 hours), you'll have:

- ✅ MetaMask wallet set up
- ✅ Free testnet ETH
- ✅ Your first smart contract deployed
- ✅ A simple dApp with wallet connection
- ✅ Understanding of how it all works

---

## Hour 1: Environment Setup

### 1.1 Install MetaMask (10 minutes)

**MetaMask** is your gateway to Web3 - a browser wallet for Ethereum.

1. Go to [metamask.io](https://metamask.io)
2. Click "Download" → Install browser extension
3. Create new wallet:

   - Create strong password
   - **CRITICAL**: Write down your 12-word seed phrase on paper
   - Store it safely - **NEVER share it with anyone!**
   - This is your money - if you lose it, it's gone forever

4. Complete setup and you'll see your wallet!

**What you have now**:
- Ethereum address (like a bank account number)
- Private keys (like your password - MetaMask stores this)
- Access to Ethereum mainnet and testnets

---

### 1.2 Get Free Testnet ETH (15 minutes)

We'll use **Sepolia testnet** - it's free and perfect for learning.

1. **Switch to Sepolia network**:

   - Click network dropdown (top left, says "Ethereum Mainnet")
   - Enable "Show test networks" in settings if needed
   - Select "Sepolia test network"

2. **Get your address**:

   - Click your account name at top
   - Click to copy your address (starts with 0x...)

3. **Get free testnet ETH from faucet**:

   - Go to: [sepoliafaucet.com](https://sepoliafaucet.com)
   - Or: [faucets.chain.link/sepolia](https://faucets.chain.link/sepolia)
   - Paste your address
   - Complete captcha
   - Click "Send me ETH"
   - Wait 30 seconds, refresh MetaMask

**You should now see 0.5 ETH in your wallet!** 🎉

This is free testnet ETH - worth $0, but works exactly like real ETH for learning.

---

### 1.3 Make Your First Transaction (15 minutes)

Let's send some ETH to experience how blockchain works.

1. **Send to another address**:

   - Click "Send" in MetaMask
   - Paste this test address: `0x000000000000000000000000000000000000dEaD`
   - Amount: 0.001 ETH
   - Click "Next" → "Confirm"

2. **Watch it happen**:

   - Transaction appears "Pending" (being mined)
   - Wait 15-30 seconds
   - Status changes to "Confirmed" ✅

3. **Explore on Etherscan**:

   - Click the transaction in MetaMask
   - Click "View on block explorer"
   - You'll see: Block number, timestamp, gas used, transaction hash
   - **This is public blockchain!** Anyone can see this transaction

**What just happened**:
- Your transaction was broadcast to Ethereum network
- Miners/validators included it in a block
- It's now permanently on the blockchain
- You paid a small "gas fee" to the network

---

### 1.4 Install Development Tools (20 minutes)

Now let's set up for coding smart contracts.

1. **Install Node.js** (if not already installed):

   ```bash
   # Check if installed
   node --version  # Should show v18+ or v20+
   
   # If not installed:
   # macOS: Download from nodejs.org or use:
   brew install node
   
   # Verify
   node --version
   npm --version
   ```

2. **Install VS Code** (if not already installed):

   - Download from [code.visualstudio.com](https://code.visualstudio.com)
   - Install it

3. **Install Solidity extension for VS Code**:

   - Open VS Code
   - Click Extensions (left sidebar)
   - Search "Solidity"
   - Install "Solidity" by Juan Blanco
   - This gives you syntax highlighting and IntelliSense

**Environment ready!** ✅

---

## Hour 2-3: First Smart Contract

### 2.1 Create Project (10 minutes)

```bash
# Create project folder
mkdir my-first-dapp
cd my-first-dapp

# Initialize Node.js project
npm init -y

# Install Hardhat (Ethereum development environment)
npm install --save-dev hardhat

# Initialize Hardhat project
npx hardhat init
# Select: "Create a JavaScript project"
# Press Enter for all options (accept defaults)
```

**What you have now**:
- `contracts/` - Your smart contracts go here
- `scripts/` - Deployment scripts
- `test/` - Test files
- `hardhat.config.js` - Configuration

---

### 2.2 Write Your First Smart Contract (30 minutes)

Delete the default contract and create a new one:

```bash
# Remove default contract
rm contracts/Lock.sol

# Create new contract
touch contracts/SimpleStorage.sol
```

Open `contracts/SimpleStorage.sol` in VS Code and paste:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SimpleStorage {
    // State variable - stored permanently on blockchain
    uint256 private favoriteNumber;
    
    // Event - logs for frontend to listen to
    event NumberUpdated(uint256 newNumber, address updatedBy);
    
    // Function to store a number
    function store(uint256 _favoriteNumber) public {
        favoriteNumber = _favoriteNumber;
        emit NumberUpdated(_favoriteNumber, msg.sender);
    }
    
    // Function to retrieve the number (view = read-only, no gas)
    function retrieve() public view returns (uint256) {
        return favoriteNumber;
    }
}
```

**Let's understand this**:

```solidity
pragma solidity ^0.8.20;  // Solidity version
```

- Like saying "I need Python 3.8+"
- Ensures compatibility

```solidity
uint256 private favoriteNumber;
```

- `uint256` = unsigned integer (0 to 2^256-1)
- `private` = only accessible within this contract
- Stored permanently on blockchain (costs gas to modify!)

```solidity
function store(uint256 _favoriteNumber) public
```

- `public` = anyone can call this function
- Takes a number as input
- Modifies state (costs gas to execute)

```solidity
function retrieve() public view returns (uint256)
```

- `view` = read-only, doesn't modify state
- No gas cost! (reading is free)
- Returns the stored number

```solidity
event NumberUpdated(...)
```

- Events are blockchain logs
- Frontend applications can listen to these
- Useful for notifications and tracking

---

### 2.3 Compile the Contract (10 minutes)

```bash
# Compile smart contract
npx hardhat compile
```

**What happens**:
- Solidity code → Bytecode (what EVM understands)
- Creates `artifacts/` folder with compiled files
- Generates ABI (Application Binary Interface) - tells frontend how to interact

**If you see "Compiled 1 Solidity file successfully" → You're good!** ✅

---

### 2.4 Test the Contract (30 minutes)

Good developers test everything! Let's write tests.

Create `test/SimpleStorage.test.js`:

```javascript
const { expect } = require("chai");

describe("SimpleStorage", function () {
  let simpleStorage;
  let owner, addr1;

  // Runs before each test
  beforeEach(async function () {
    // Get signers (accounts)
    [owner, addr1] = await ethers.getSigners();

    // Deploy contract
    const SimpleStorage = await ethers.getContractFactory("SimpleStorage");
    simpleStorage = await SimpleStorage.deploy();
    await simpleStorage.waitForDeployment();
  });

  it("Should start with favorite number as 0", async function () {
    expect(await simpleStorage.retrieve()).to.equal(0);
  });

  it("Should store a new favorite number", async function () {
    // Store number 42
    await simpleStorage.store(42);
    
    // Check if it was stored
    expect(await simpleStorage.retrieve()).to.equal(42);
  });

  it("Should emit NumberUpdated event", async function () {
    // Check that storing emits correct event
    await expect(simpleStorage.store(123))
      .to.emit(simpleStorage, "NumberUpdated")
      .withArgs(123, owner.address);
  });

  it("Should update the number multiple times", async function () {
    await simpleStorage.store(10);
    expect(await simpleStorage.retrieve()).to.equal(10);

    await simpleStorage.store(20);
    expect(await simpleStorage.retrieve()).to.equal(20);

    await simpleStorage.store(30);
    expect(await simpleStorage.retrieve()).to.equal(30);
  });
});
```

**Run the tests**:

```bash
npx hardhat test
```

**You should see**:

```
SimpleStorage
  ✔ Should start with favorite number as 0
  ✔ Should store a new favorite number
  ✔ Should emit NumberUpdated event
  ✔ Should update the number multiple times

4 passing (1s)
```

**Congratulations! Your contract works!** 🎉

---

### 2.5 Deploy to Testnet (40 minutes)

Now let's deploy to Sepolia so the world can use it!

**Step 1: Get Alchemy API key** (free)

1. Go to [alchemy.com](https://www.alchemy.com)
2. Sign up (free)
3. Create new app:

   - Name: "My First DApp"
   - Chain: Ethereum
   - Network: Sepolia

4. Click "View Key" → Copy "HTTPS" URL

**Step 2: Configure Hardhat**

Edit `hardhat.config.js`:

```javascript
require("@nomicfoundation/hardhat-toolbox");

module.exports = {
  solidity: "0.8.20",
  networks: {
    sepolia: {
      url: "YOUR_ALCHEMY_URL_HERE",  // Paste your Alchemy URL
      accounts: ["YOUR_PRIVATE_KEY_HERE"]  // We'll add this next
    }
  },
  etherscan: {
    apiKey: "YOUR_ETHERSCAN_KEY"  // Optional, for verification
  }
};
```

**Step 3: Get your private key** (⚠️ BE CAREFUL!)

1. Open MetaMask
2. Click three dots → Account details
3. Click "Show private key"
4. Enter password
5. Copy private key

**⚠️ SECURITY WARNING**:
- NEVER commit private keys to GitHub!
- NEVER share your private key!
- Use a test account with only testnet ETH, never your real money account!

**Better way** (use environment variables):

```bash
# Install dotenv
npm install --save-dev dotenv

# Create .env file (this won't be committed)
touch .env

# Add to .env:
ALCHEMY_URL=your_alchemy_url_here
PRIVATE_KEY=your_private_key_here
```

Update `hardhat.config.js`:

```javascript
require("@nomicfoundation/hardhat-toolbox");
require("dotenv").config();

module.exports = {
  solidity: "0.8.20",
  networks: {
    sepolia: {
      url: process.env.ALCHEMY_URL,
      accounts: [process.env.PRIVATE_KEY]
    }
  }
};
```

Create `.gitignore`:

```
node_modules/
.env
artifacts/
cache/
```

**Step 4: Create deployment script**

Create `scripts/deploy.js`:

```javascript
async function main() {
  console.log("Deploying SimpleStorage contract...");

  // Get contract factory
  const SimpleStorage = await ethers.getContractFactory("SimpleStorage");
  
  // Deploy
  const simpleStorage = await SimpleStorage.deploy();
  await simpleStorage.waitForDeployment();

  const address = await simpleStorage.getAddress();
  console.log("SimpleStorage deployed to:", address);
  console.log("View on Etherscan: https://sepolia.etherscan.io/address/" + address);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

**Step 5: Deploy!**

```bash
npx hardhat run scripts/deploy.js --network sepolia
```

**You'll see**:

```
Deploying SimpleStorage contract...
SimpleStorage deployed to: 0x1234567890abcdef...
View on Etherscan: https://sepolia.etherscan.io/address/0x1234...
```

**Click that Etherscan link!** You'll see your contract on the blockchain! 🚀

---

## Hour 4-5: Build a Frontend

Now let's build a website to interact with your contract!

### 4.1 Create Next.js App (15 minutes)

```bash
# Go back to parent directory
cd ..

# Create Next.js app
npx create-next-app@latest my-dapp-frontend
# Choose: Yes to TypeScript, Yes to Tailwind, Yes to App Router

cd my-dapp-frontend
```

---

### 4.2 Install Web3 Libraries (10 minutes)

```bash
npm install wagmi viem @rainbow-me/rainbowkit
npm install @tanstack/react-query
```

**What these do**:
- **wagmi**: React hooks for Ethereum (useAccount, useContract, etc.)
- **viem**: Ethereum library (replacement for ethers.js)
- **RainbowKit**: Beautiful wallet connection UI
- **react-query**: State management (required by wagmi)

---

### 4.3 Configure RainbowKit (20 minutes)

Create `src/providers.tsx`:

```typescript
'use client';

import '@rainbow-me/rainbowkit/styles.css';
import { getDefaultConfig, RainbowKitProvider } from '@rainbow-me/rainbowkit';
import { WagmiProvider } from 'wagmi';
import { sepolia } from 'wagmi/chains';
import { QueryClientProvider, QueryClient } from '@tanstack/react-query';

const config = getDefaultConfig({
  appName: 'My First DApp',
  projectId: 'YOUR_WALLETCONNECT_PROJECT_ID', // Get free from cloud.walletconnect.com
  chains: [sepolia],
});

const queryClient = new QueryClient();

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <WagmiProvider config={config}>
      <QueryClientProvider client={queryClient}>
        <RainbowKitProvider>
          {children}
        </RainbowKitProvider>
      </QueryClientProvider>
    </WagmiProvider>
  );
}
```

Update `src/app/layout.tsx`:

```typescript
import './globals.css';
import { Providers } from '../providers';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
```

---

### 4.4 Build the UI (60 minutes)

Create `src/app/page.tsx`:

```typescript
'use client';

import { ConnectButton } from '@rainbow-me/rainbowkit';
import { useAccount, useReadContract, useWriteContract, useWaitForTransactionReceipt } from 'wagmi';
import { useState } from 'react';

// Your contract ABI (from artifacts after compilation)
const contractABI = [
  {
    "inputs": [],
    "name": "retrieve",
    "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
    "stateMutability": "view",
    "type": "function"
  },
  {
    "inputs": [{"internalType": "uint256", "name": "_favoriteNumber", "type": "uint256"}],
    "name": "store",
    "outputs": [],
    "stateMutability": "nonpayable",
    "type": "function"
  },
  {
    "anonymous": false,
    "inputs": [
      {"indexed": false, "internalType": "uint256", "name": "newNumber", "type": "uint256"},
      {"indexed": false, "internalType": "address", "name": "updatedBy", "type": "address"}
    ],
    "name": "NumberUpdated",
    "type": "event"
  }
];

const contractAddress = '0xYOUR_CONTRACT_ADDRESS_HERE'; // Paste your deployed contract address

export default function Home() {
  const { isConnected } = useAccount();
  const [inputValue, setInputValue] = useState('');

  // Read favorite number from contract
  const { data: favoriteNumber, refetch } = useReadContract({
    address: contractAddress as `0x${string}`,
    abi: contractABI,
    functionName: 'retrieve',
  });

  // Write to contract
  const { writeContract, data: hash } = useWriteContract();

  // Wait for transaction confirmation
  const { isLoading: isConfirming, isSuccess } = useWaitForTransactionReceipt({
    hash,
  });

  // Handle store button click
  const handleStore = () => {
    const number = parseInt(inputValue);
    if (isNaN(number)) {
      alert('Please enter a valid number');
      return;
    }

    writeContract({
      address: contractAddress as `0x${string}`,
      abi: contractABI,
      functionName: 'store',
      args: [BigInt(number)],
    });
  };

  // Refetch when transaction confirms
  if (isSuccess) {
    setTimeout(() => refetch(), 1000);
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-black text-white">
      <div className="container mx-auto px-4 py-8">
        <div className="flex justify-between items-center mb-12">
          <h1 className="text-4xl font-bold">My First DApp 🚀</h1>
          <ConnectButton />
        </div>

        {!isConnected ? (
          <div className="text-center mt-20">
            <h2 className="text-2xl mb-4">Connect your wallet to get started!</h2>
            <p className="text-gray-400">Click the button above to connect MetaMask</p>
          </div>
        ) : (
          <div className="max-w-md mx-auto bg-white/10 backdrop-blur-lg rounded-2xl p-8 shadow-2xl">
            <h2 className="text-2xl font-bold mb-6">Simple Storage Contract</h2>

            <div className="mb-8">
              <label className="block text-sm font-medium mb-2">Current Favorite Number</label>
              <div className="bg-purple-600 rounded-lg p-4 text-center">
                <p className="text-4xl font-bold">{favoriteNumber?.toString() || '0'}</p>
              </div>
            </div>

            <div className="mb-6">
              <label className="block text-sm font-medium mb-2">Store New Number</label>
              <input
                type="number"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                className="w-full px-4 py-3 rounded-lg bg-white/20 border border-white/30 focus:outline-none focus:ring-2 focus:ring-purple-500"
                placeholder="Enter a number..."
              />
            </div>

            <button
              onClick={handleStore}
              disabled={isConfirming}
              className="w-full bg-gradient-to-r from-purple-600 to-blue-600 hover:from-purple-700 hover:to-blue-700 disabled:opacity-50 disabled:cursor-not-allowed py-3 rounded-lg font-semibold transition-all"
            >
              {isConfirming ? 'Confirming...' : 'Store Number'}
            </button>

            {isConfirming && (
              <p className="mt-4 text-center text-sm text-yellow-300">
                ⏳ Transaction pending... Check MetaMask!
              </p>
            )}

            {isSuccess && (
              <p className="mt-4 text-center text-sm text-green-300">
                ✅ Transaction confirmed! Number updated on blockchain!
              </p>
            )}
          </div>
        )}

        <div className="mt-12 text-center text-sm text-gray-400">
          <p>Contract: <a href={`https://sepolia.etherscan.io/address/${contractAddress}`} target="_blank" className="text-blue-400 hover:underline">{contractAddress}</a></p>
        </div>
      </div>
    </div>
  );
}
```

---

### 4.5 Run Your DApp! (5 minutes)

```bash
npm run dev
```

Open http://localhost:3000

**You should see**:
- Beautiful gradient background
- "Connect Wallet" button
- After connecting: Input to store numbers
- Display of current number on blockchain

**Try it**:

1. Click "Connect Wallet"
2. Choose MetaMask
3. Approve connection
4. Enter a number (e.g., 42)
5. Click "Store Number"
6. Approve transaction in MetaMask
7. Wait for confirmation
8. See your number update! 🎉

---

## 🎓 What You've Learned

In just one day, you've:

✅ **Set up complete Web3 environment**

- MetaMask wallet
- Development tools (Node, Hardhat, VS Code)
- Testnet ETH for free

✅ **Written and deployed a smart contract**

- Understood Solidity basics
- Compiled contract to bytecode
- Tested thoroughly
- Deployed to public testnet

✅ **Built a full-stack dApp**

- Next.js + TypeScript frontend
- RainbowKit for wallet connection
- Read from blockchain (free!)
- Write to blockchain (with transactions)
- Handle transaction states

✅ **Understood key concepts**

- How blockchain transactions work
- What gas fees are
- Events and logs
- Smart contract interactions
- Web3 frontend architecture

---

## 🚀 Next Steps

### Today/Tomorrow (Easy Wins)

1. **Modify the contract**:

   - Add a function to increment the number
   - Add a function to reset to zero
   - Add a mapping to store different numbers for different users
   
2. **Improve the frontend**:

   - Add transaction history
   - Show gas estimates
   - Add more styling
   - Display connected wallet address

3. **Deploy to multiple testnets**:

   - Try deploying to Goerli or Mumbai
   - Update hardhat.config.js with new networks

### This Week (Build Skills)

1. **Build a token**:

   - Follow: `10-projects/beginner/simple-token/`
   - Create ERC20 token
   - Add minting and burning
   - Build UI to transfer tokens

2. **Create an NFT**:

   - Follow: `10-projects/beginner/nft-minting/`
   - ERC721 contract
   - Upload images to IPFS
   - Build minting website

3. **Learn more Solidity**:

   - Read: `02-smart-contracts/solidity-basics/`
   - Understand mappings, structs, modifiers
   - Practice with CryptoZombies

### This Month (Get Job-Ready)

1. **Build 3-5 portfolio projects**:

   - Token, NFT, Simple DeFi protocol, Unique idea
   - Polish UI, write great READMEs
   - Deploy everything to testnet

2. **Learn DeFi protocols**:

   - Study Uniswap V2 code
   - Build DEX clone
   - Understand liquidity pools

3. **Start job search**:

   - Update LinkedIn "Learning Web3 Development"
   - Engage with Web3 Twitter
   - Apply to junior roles

---

## 💡 Pro Tips

### Development Workflow

```bash
# Always work in this order:
1. Write contract in Solidity
2. Compile: npx hardhat compile
3. Test: npx hardhat test
4. Deploy to testnet: npx hardhat run scripts/deploy.js --network sepolia
5. Build frontend
6. Test with real wallet
7. Fix issues, iterate
```

### Debugging

- **Contract not deploying?** Check:
  - Enough testnet ETH in wallet?
  - Private key correct in .env?
  - Alchemy URL correct?
  - Network in hardhat.config.js matches?

- **Frontend not working?** Check:
  - Contract address correct?
  - ABI matches deployed contract?
  - Connected to right network (Sepolia)?
  - Wallet approved connection?

### Security

- ⚠️ NEVER commit `.env` to GitHub
- ⚠️ Use separate wallet for testing (not your real money)
- ⚠️ Test on testnet extensively before mainnet
- ⚠️ Get audits for contracts handling real value

---

## 📚 Resources

### Continue Learning

- **Next lesson**: `01-blockchain-fundamentals/ethereum-deep-dive/`
- **Solidity tutorial**: `02-smart-contracts/solidity-basics/`
- **More projects**: `10-projects/beginner/`

### Documentation

- [Solidity Docs](https://docs.soliditylang.org)
- [Hardhat Docs](https://hardhat.org/docs)
- [Wagmi Docs](https://wagmi.sh)
- [RainbowKit Docs](https://rainbowkit.com)

### Communities

- [r/ethdev](https://reddit.com/r/ethdev) - Ethereum developers
- [Buildspace Discord](https://buildspace.so) - Project feedback
- [Developer DAO](https://developerdao.com) - Web3 community

---

## 🎉 Congratulations!

You've built and deployed your first smart contract and dApp to a public blockchain! 

Most people never get this far. You're now ahead of 99% of people who say they want to learn Web3.

**Keep building. Keep learning. The future is onchain.**

---

*Questions? Stuck? Check the detailed guides in each folder or ask in Web3 communities!*

