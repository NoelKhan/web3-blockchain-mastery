# Ethers.js & Web3 Frontend Integration

## Table of Contents

1. [Introduction to Ethers.js](#introduction)
2. [Setup & Installation](#setup)
3. [Providers & Signers](#providers-signers)
4. [Wallet Integration](#wallet-integration)
5. [Contract Interaction](#contract-interaction)
6. [Transaction Management](#transactions)
7. [Event Listening](#events)
8. [React Integration](#react-integration)
9. [State Management](#state-management)
10. [Complete DApp Example](#complete-example)

---

## 1. Introduction to Ethers.js {#introduction}

Ethers.js is a complete, lightweight library for interacting with Ethereum and other EVM-compatible blockchains. It provides a simple, intuitive API for wallet management, contract interaction, and blockchain queries.

### Key Features

- **Lightweight**: Small bundle size (~100KB minified)
- **Type-Safe**: Full TypeScript support
- **Provider Abstraction**: Works with any provider (MetaMask, Infura, Alchemy)
- **ENS Support**: Built-in Ethereum Name Service resolution
- **Human-Readable ABIs**: Easy contract interface definition
- **Comprehensive**: Utilities for encoding, hashing, signing
- **Well-Documented**: Extensive documentation and examples

### Ethers.js vs Web3.js

| Feature | Ethers.js | Web3.js |
|---------|-----------|---------|
| Bundle Size | ~100KB | ~300KB |
| TypeScript | Excellent | Good |
| Documentation | Excellent | Good |
| API Design | Intuitive | Complex |
| Provider Support | Unified | Mixed |
| Maintenance | Active | Active |

---

## 2. Setup & Installation {#setup}

### Installation

```bash
# Using npm
npm install ethers

# Using yarn
yarn add ethers

# Using pnpm
pnpm add ethers

# For React projects
npm install ethers react react-dom
npm install --save-dev @types/react @types/react-dom
```

### Basic Import

```typescript
// ES6 import
import { ethers } from 'ethers';

// CommonJS
const { ethers } = require('ethers');

// Specific imports
import { 
  BrowserProvider, 
  Contract, 
  parseEther, 
  formatEther 
} from 'ethers';
```

### Version Check

```typescript
console.log('Ethers.js version:', ethers.version);
// Output: 6.9.0
```

---

## 3. Providers & Signers {#providers-signers}

### Providers

Providers are read-only connections to the blockchain.

```typescript
// Browser provider (MetaMask)
const provider = new ethers.BrowserProvider(window.ethereum);

// JSON-RPC provider (Infura, Alchemy)
const infuraProvider = new ethers.JsonRpcProvider(
  'https://mainnet.infura.io/v3/YOUR_INFURA_KEY'
);

// WebSocket provider (real-time events)
const wsProvider = new ethers.WebSocketProvider(
  'wss://mainnet.infura.io/ws/v3/YOUR_INFURA_KEY'
);

// Alchemy provider
const alchemyProvider = new ethers.AlchemyProvider(
  'mainnet',
  'YOUR_ALCHEMY_KEY'
);

// Fallback provider (multiple providers)
const fallbackProvider = new ethers.FallbackProvider([
  new ethers.AlchemyProvider('mainnet', 'KEY1'),
  new ethers.InfuraProvider('mainnet', 'KEY2'),
]);
```

### Provider Methods

```typescript
// Get network information
const network = await provider.getNetwork();
console.log('Chain ID:', network.chainId);
console.log('Network name:', network.name);

// Get block number
const blockNumber = await provider.getBlockNumber();
console.log('Current block:', blockNumber);

// Get block details
const block = await provider.getBlock(blockNumber);
console.log('Block timestamp:', block?.timestamp);
console.log('Block hash:', block?.hash);

// Get gas price
const gasPrice = await provider.getFeeData();
console.log('Gas price:', gasPrice.gasPrice);
console.log('Max fee:', gasPrice.maxFeePerGas);
console.log('Max priority fee:', gasPrice.maxPriorityFeePerGas);

// Get account balance
const balance = await provider.getBalance('0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb');
console.log('Balance:', ethers.formatEther(balance), 'ETH');

// Get transaction count (nonce)
const nonce = await provider.getTransactionCount('0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb');
console.log('Transaction count:', nonce);

// Get transaction receipt
const receipt = await provider.getTransactionReceipt('0x...');
console.log('Status:', receipt?.status); // 1 = success, 0 = failed
console.log('Gas used:', receipt?.gasUsed);

// Get code (check if address is contract)
const code = await provider.getCode('0x...');
const isContract = code !== '0x';
console.log('Is contract:', isContract);

// Resolve ENS name
const address = await provider.resolveName('vitalik.eth');
console.log('Address:', address);

// Lookup ENS name
const ensName = await provider.lookupAddress('0x...');
console.log('ENS name:', ensName);
```

### Signers

Signers are write-capable connections with a wallet.

```typescript
// Get signer from browser provider
const provider = new ethers.BrowserProvider(window.ethereum);
const signer = await provider.getSigner();

// Get signer address
const address = await signer.getAddress();
console.log('Signer address:', address);

// Create wallet from private key
const privateKey = '0x...';
const wallet = new ethers.Wallet(privateKey, provider);

// Create wallet from mnemonic
const mnemonic = 'abandon abandon abandon ... art';
const hdWallet = ethers.Wallet.fromPhrase(mnemonic);

// Connect wallet to provider
const connectedWallet = hdWallet.connect(provider);

// Sign message
const message = 'Hello, Ethereum!';
const signature = await signer.signMessage(message);
console.log('Signature:', signature);

// Verify signature
const recoveredAddress = ethers.verifyMessage(message, signature);
console.log('Recovered address:', recoveredAddress);
console.log('Verified:', recoveredAddress === address);

// Sign transaction
const tx = {
  to: '0x...',
  value: ethers.parseEther('0.1'),
};
const signedTx = await signer.signTransaction(tx);
console.log('Signed tx:', signedTx);
```

---

## 4. Wallet Integration {#wallet-integration}

### MetaMask Connection

```typescript
// Check if MetaMask is installed
function isMetaMaskInstalled(): boolean {
  return typeof window.ethereum !== 'undefined';
}

// Request account access
async function connectMetaMask() {
  if (!isMetaMaskInstalled()) {
    alert('Please install MetaMask!');
    return null;
  }

  try {
    // Request account access
    await window.ethereum.request({ method: 'eth_requestAccounts' });

    // Create provider
    const provider = new ethers.BrowserProvider(window.ethereum);
    
    // Get signer
    const signer = await provider.getSigner();
    const address = await signer.getAddress();

    console.log('Connected account:', address);
    return { provider, signer, address };
  } catch (error) {
    console.error('User rejected connection:', error);
    return null;
  }
}

// Listen for account changes
if (window.ethereum) {
  window.ethereum.on('accountsChanged', (accounts: string[]) => {
    console.log('Accounts changed:', accounts);
    if (accounts.length === 0) {
      // User disconnected
      console.log('Please connect to MetaMask');
    } else {
      // Account changed
      console.log('New account:', accounts[0]);
    }
  });

  // Listen for chain changes
  window.ethereum.on('chainChanged', (chainId: string) => {
    console.log('Chain changed:', chainId);
    // Reload page on chain change (recommended by MetaMask)
    window.location.reload();
  });
}

// Switch network
async function switchNetwork(chainId: number) {
  try {
    await window.ethereum.request({
      method: 'wallet_switchEthereumChain',
      params: [{ chainId: `0x${chainId.toString(16)}` }],
    });
  } catch (error: any) {
    // Chain not added to MetaMask
    if (error.code === 4902) {
      await addNetwork(chainId);
    } else {
      throw error;
    }
  }
}

// Add network to MetaMask
async function addNetwork(chainId: number) {
  const networks: Record<number, any> = {
    137: {
      chainId: '0x89',
      chainName: 'Polygon Mainnet',
      nativeCurrency: { name: 'MATIC', symbol: 'MATIC', decimals: 18 },
      rpcUrls: ['https://polygon-rpc.com'],
      blockExplorerUrls: ['https://polygonscan.com'],
    },
    42161: {
      chainId: '0xa4b1',
      chainName: 'Arbitrum One',
      nativeCurrency: { name: 'Ether', symbol: 'ETH', decimals: 18 },
      rpcUrls: ['https://arb1.arbitrum.io/rpc'],
      blockExplorerUrls: ['https://arbiscan.io'],
    },
  };

  await window.ethereum.request({
    method: 'wallet_addEthereumChain',
    params: [networks[chainId]],
  });
}
```

### WalletConnect Integration

```typescript
import { WalletConnectConnector } from '@web3-react/walletconnect-connector';

const walletConnect = new WalletConnectConnector({
  rpc: {
    1: 'https://mainnet.infura.io/v3/YOUR_INFURA_KEY',
    137: 'https://polygon-rpc.com',
  },
  qrcode: true,
});

// Activate WalletConnect
async function connectWalletConnect() {
  await walletConnect.activate();
  const provider = await walletConnect.getProvider();
  const ethersProvider = new ethers.BrowserProvider(provider);
  const signer = await ethersProvider.getSigner();
  return { provider: ethersProvider, signer };
}
```

---

## 5. Contract Interaction {#contract-interaction}

### Contract ABI

```typescript
// Simple ERC20 ABI
const ERC20_ABI = [
  'function name() view returns (string)',
  'function symbol() view returns (string)',
  'function decimals() view returns (uint8)',
  'function totalSupply() view returns (uint256)',
  'function balanceOf(address) view returns (uint256)',
  'function transfer(address to, uint256 amount) returns (bool)',
  'function allowance(address owner, address spender) view returns (uint256)',
  'function approve(address spender, uint256 amount) returns (bool)',
  'function transferFrom(address from, address to, uint256 amount) returns (bool)',
  'event Transfer(address indexed from, address indexed to, uint256 value)',
  'event Approval(address indexed owner, address indexed spender, uint256 value)',
];
```

### Read-Only Contract Interaction

```typescript
// Create contract instance (read-only)
const tokenAddress = '0x6B175474E89094C44Da98b954EedeAC495271d0F'; // DAI
const contract = new ethers.Contract(tokenAddress, ERC20_ABI, provider);

// Call view functions
const name = await contract.name();
console.log('Token name:', name);

const symbol = await contract.symbol();
console.log('Token symbol:', symbol);

const decimals = await contract.decimals();
console.log('Decimals:', decimals);

const totalSupply = await contract.totalSupply();
console.log('Total supply:', ethers.formatUnits(totalSupply, decimals));

const userAddress = '0x...';
const balance = await contract.balanceOf(userAddress);
console.log('Balance:', ethers.formatUnits(balance, decimals));

// Check allowance
const spenderAddress = '0x...';
const allowance = await contract.allowance(userAddress, spenderAddress);
console.log('Allowance:', ethers.formatUnits(allowance, decimals));
```

### Write Operations

```typescript
// Create contract instance with signer
const contractWithSigner = new ethers.Contract(tokenAddress, ERC20_ABI, signer);

// Approve tokens
async function approveTokens(spender: string, amount: string) {
  try {
    const decimals = await contractWithSigner.decimals();
    const amountToApprove = ethers.parseUnits(amount, decimals);
    
    const tx = await contractWithSigner.approve(spender, amountToApprove);
    console.log('Transaction hash:', tx.hash);
    
    // Wait for confirmation
    const receipt = await tx.wait();
    console.log('Transaction confirmed in block:', receipt.blockNumber);
    console.log('Gas used:', receipt.gasUsed.toString());
    
    return receipt;
  } catch (error) {
    console.error('Approval failed:', error);
    throw error;
  }
}

// Transfer tokens
async function transferTokens(to: string, amount: string) {
  try {
    const decimals = await contractWithSigner.decimals();
    const amountToTransfer = ethers.parseUnits(amount, decimals);
    
    // Estimate gas
    const gasEstimate = await contractWithSigner.transfer.estimateGas(to, amountToTransfer);
    console.log('Estimated gas:', gasEstimate.toString());
    
    // Send transaction with gas limit
    const tx = await contractWithSigner.transfer(to, amountToTransfer, {
      gasLimit: gasEstimate * 120n / 100n, // Add 20% buffer
    });
    
    console.log('Transaction sent:', tx.hash);
    
    // Wait for confirmation
    const receipt = await tx.wait();
    console.log('Transfer confirmed:', receipt.hash);
    
    return receipt;
  } catch (error) {
    console.error('Transfer failed:', error);
    throw error;
  }
}

// TransferFrom (requires prior approval)
async function transferFrom(from: string, to: string, amount: string) {
  const decimals = await contractWithSigner.decimals();
  const amountToTransfer = ethers.parseUnits(amount, decimals);
  
  const tx = await contractWithSigner.transferFrom(from, to, amountToTransfer);
  const receipt = await tx.wait();
  return receipt;
}
```

### Contract Deployment

```typescript
// Contract bytecode and ABI
const bytecode = '0x...'; // Compiled contract bytecode
const abi = [...]; // Contract ABI

// Create contract factory
const ContractFactory = new ethers.ContractFactory(abi, bytecode, signer);

// Deploy contract
async function deployContract(name: string, symbol: string, initialSupply: string) {
  try {
    console.log('Deploying contract...');
    
    const contract = await ContractFactory.deploy(
      name,
      symbol,
      ethers.parseEther(initialSupply)
    );
    
    console.log('Deployment transaction:', contract.deploymentTransaction()?.hash);
    
    // Wait for deployment
    await contract.waitForDeployment();
    
    const address = await contract.getAddress();
    console.log('Contract deployed to:', address);
    
    return contract;
  } catch (error) {
    console.error('Deployment failed:', error);
    throw error;
  }
}
```

---

## 6. Transaction Management {#transactions}

### Send ETH

```typescript
async function sendEther(to: string, amount: string) {
  try {
    const tx = await signer.sendTransaction({
      to: to,
      value: ethers.parseEther(amount),
    });
    
    console.log('Transaction hash:', tx.hash);
    
    const receipt = await tx.wait();
    console.log('Transaction confirmed');
    
    return receipt;
  } catch (error) {
    console.error('Transaction failed:', error);
    throw error;
  }
}
```

### Advanced Transaction Options

```typescript
async function sendTransactionWithOptions() {
  // Get current gas price
  const feeData = await provider.getFeeData();
  
  const tx = await signer.sendTransaction({
    to: '0x...',
    value: ethers.parseEther('0.1'),
    
    // EIP-1559 (London fork)
    maxFeePerGas: feeData.maxFeePerGas,
    maxPriorityFeePerGas: feeData.maxPriorityFeePerGas,
    
    // Gas limit
    gasLimit: 21000,
    
    // Nonce (optional, auto-calculated if not provided)
    nonce: await signer.getNonce(),
    
    // Chain ID (optional)
    chainId: (await provider.getNetwork()).chainId,
    
    // Custom data
    data: '0x',
  });
  
  return await tx.wait();
}
```

### Transaction Monitoring

```typescript
async function monitorTransaction(txHash: string) {
  console.log('Monitoring transaction:', txHash);
  
  // Get transaction
  const tx = await provider.getTransaction(txHash);
  if (!tx) {
    console.log('Transaction not found');
    return;
  }
  
  console.log('From:', tx.from);
  console.log('To:', tx.to);
  console.log('Value:', ethers.formatEther(tx.value), 'ETH');
  console.log('Gas limit:', tx.gasLimit.toString());
  console.log('Gas price:', ethers.formatUnits(tx.gasPrice || 0n, 'gwei'), 'gwei');
  
  // Wait for confirmations
  const confirmations = 3;
  const receipt = await tx.wait(confirmations);
  
  console.log('Confirmed in block:', receipt?.blockNumber);
  console.log('Gas used:', receipt?.gasUsed.toString());
  console.log('Status:', receipt?.status === 1 ? 'Success' : 'Failed');
  
  return receipt;
}
```

### Batch Transactions

```typescript
async function batchTransfers(recipients: string[], amounts: string[]) {
  const transactions = [];
  
  for (let i = 0; i < recipients.length; i++) {
    const tx = await signer.sendTransaction({
      to: recipients[i],
      value: ethers.parseEther(amounts[i]),
      nonce: await signer.getNonce() + i, // Increment nonce
    });
    transactions.push(tx);
    console.log(`Transaction ${i + 1} sent:`, tx.hash);
  }
  
  // Wait for all transactions
  const receipts = await Promise.all(transactions.map(tx => tx.wait()));
  console.log('All transactions confirmed');
  
  return receipts;
}
```

---

## 7. Event Listening {#events}

### Listen to Contract Events

```typescript
// Listen to Transfer events
contract.on('Transfer', (from, to, value, event) => {
  console.log('Transfer event:');
  console.log('From:', from);
  console.log('To:', to);
  console.log('Value:', ethers.formatEther(value));
  console.log('Block:', event.log.blockNumber);
  console.log('Transaction:', event.log.transactionHash);
});

// Listen to Approval events
contract.on('Approval', (owner, spender, value) => {
  console.log(`Approval: ${owner} approved ${spender} for ${ethers.formatEther(value)}`);
});

// Listen to specific address transfers
const filter = contract.filters.Transfer(null, '0x...'); // Transfers to specific address
contract.on(filter, (from, to, value) => {
  console.log(`Received ${ethers.formatEther(value)} from ${from}`);
});

// Remove listeners
contract.removeAllListeners('Transfer');
contract.removeAllListeners(); // Remove all event listeners
```

### Query Historical Events

```typescript
async function getHistoricalEvents() {
  // Get Transfer events from last 1000 blocks
  const currentBlock = await provider.getBlockNumber();
  const fromBlock = currentBlock - 1000;
  
  const filter = contract.filters.Transfer();
  const events = await contract.queryFilter(filter, fromBlock, currentBlock);
  
  console.log(`Found ${events.length} Transfer events`);
  
  for (const event of events) {
    console.log('Block:', event.blockNumber);
    console.log('From:', event.args[0]);
    console.log('To:', event.args[1]);
    console.log('Value:', ethers.formatEther(event.args[2]));
    console.log('---');
  }
  
  return events;
}

// Query events with specific parameters
async function getTransfersToAddress(address: string) {
  const filter = contract.filters.Transfer(null, address);
  const events = await contract.queryFilter(filter, -10000); // Last 10000 blocks
  
  return events.map(event => ({
    from: event.args[0],
    to: event.args[1],
    value: ethers.formatEther(event.args[2]),
    blockNumber: event.blockNumber,
    transactionHash: event.transactionHash,
  }));
}
```

### WebSocket Event Streaming

```typescript
// Create WebSocket provider for real-time events
const wsProvider = new ethers.WebSocketProvider(
  'wss://mainnet.infura.io/ws/v3/YOUR_INFURA_KEY'
);

const wsContract = new ethers.Contract(tokenAddress, ERC20_ABI, wsProvider);

// Listen to new blocks
wsProvider.on('block', (blockNumber) => {
  console.log('New block:', blockNumber);
});

// Listen to pending transactions (mempool)
wsProvider.on('pending', (txHash) => {
  console.log('Pending transaction:', txHash);
});

// Real-time Transfer events
wsContract.on('Transfer', (from, to, value) => {
  console.log('Real-time transfer:', {
    from,
    to,
    value: ethers.formatEther(value),
    timestamp: new Date().toISOString(),
  });
});

// Clean up WebSocket connection
function cleanup() {
  wsContract.removeAllListeners();
  wsProvider.destroy();
}
```

---

## 8. React Integration {#react-integration}

### Custom Hook for Web3

```typescript
// hooks/useWeb3.ts
import { useState, useEffect } from 'react';
import { ethers, BrowserProvider, Signer } from 'ethers';

interface Web3State {
  provider: BrowserProvider | null;
  signer: Signer | null;
  address: string | null;
  chainId: number | null;
  isConnected: boolean;
  error: string | null;
}

export function useWeb3() {
  const [state, setState] = useState<Web3State>({
    provider: null,
    signer: null,
    address: null,
    chainId: null,
    isConnected: false,
    error: null,
  });

  const connect = async () => {
    try {
      if (typeof window.ethereum === 'undefined') {
        throw new Error('MetaMask is not installed');
      }

      await window.ethereum.request({ method: 'eth_requestAccounts' });

      const provider = new ethers.BrowserProvider(window.ethereum);
      const signer = await provider.getSigner();
      const address = await signer.getAddress();
      const network = await provider.getNetwork();

      setState({
        provider,
        signer,
        address,
        chainId: Number(network.chainId),
        isConnected: true,
        error: null,
      });
    } catch (error: any) {
      setState(prev => ({
        ...prev,
        error: error.message,
      }));
    }
  };

  const disconnect = () => {
    setState({
      provider: null,
      signer: null,
      address: null,
      chainId: null,
      isConnected: false,
      error: null,
    });
  };

  useEffect(() => {
    if (window.ethereum) {
      window.ethereum.on('accountsChanged', (accounts: string[]) => {
        if (accounts.length === 0) {
          disconnect();
        } else {
          connect();
        }
      });

      window.ethereum.on('chainChanged', () => {
        window.location.reload();
      });
    }

    return () => {
      if (window.ethereum) {
        window.ethereum.removeAllListeners();
      }
    };
  }, []);

  return { ...state, connect, disconnect };
}
```

### Token Balance Hook

```typescript
// hooks/useTokenBalance.ts
import { useState, useEffect } from 'react';
import { ethers, Contract, Provider } from 'ethers';

const ERC20_ABI = [
  'function balanceOf(address) view returns (uint256)',
  'function decimals() view returns (uint8)',
  'function symbol() view returns (string)',
];

export function useTokenBalance(
  tokenAddress: string | null,
  userAddress: string | null,
  provider: Provider | null
) {
  const [balance, setBalance] = useState<string>('0');
  const [symbol, setSymbol] = useState<string>('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!tokenAddress || !userAddress || !provider) return;

    const fetchBalance = async () => {
      setLoading(true);
      try {
        const contract = new Contract(tokenAddress, ERC20_ABI, provider);
        
        const [balanceWei, decimals, tokenSymbol] = await Promise.all([
          contract.balanceOf(userAddress),
          contract.decimals(),
          contract.symbol(),
        ]);

        setBalance(ethers.formatUnits(balanceWei, decimals));
        setSymbol(tokenSymbol);
      } catch (error) {
        console.error('Error fetching balance:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchBalance();

    // Poll every 10 seconds
    const interval = setInterval(fetchBalance, 10000);
    return () => clearInterval(interval);
  }, [tokenAddress, userAddress, provider]);

  return { balance, symbol, loading };
}
```

### React Component Example

```typescript
// components/WalletConnect.tsx
import React from 'react';
import { useWeb3 } from '../hooks/useWeb3';

export function WalletConnect() {
  const { address, chainId, isConnected, error, connect, disconnect } = useWeb3();

  const formatAddress = (addr: string) => {
    return `${addr.slice(0, 6)}...${addr.slice(-4)}`;
  };

  return (
    <div className="wallet-connect">
      {!isConnected ? (
        <button onClick={connect} className="connect-button">
          Connect Wallet
        </button>
      ) : (
        <div className="wallet-info">
          <p>Connected: {formatAddress(address!)}</p>
          <p>Chain ID: {chainId}</p>
          <button onClick={disconnect} className="disconnect-button">
            Disconnect
          </button>
        </div>
      )}
      
      {error && <p className="error">{error}</p>}
    </div>
  );
}
```

```typescript
// components/TokenTransfer.tsx
import React, { useState } from 'react';
import { ethers, Contract } from 'ethers';
import { useWeb3 } from '../hooks/useWeb3';

const ERC20_ABI = [
  'function transfer(address to, uint256 amount) returns (bool)',
  'function balanceOf(address) view returns (uint256)',
  'function decimals() view returns (uint8)',
];

export function TokenTransfer({ tokenAddress }: { tokenAddress: string }) {
  const { signer } = useWeb3();
  const [recipient, setRecipient] = useState('');
  const [amount, setAmount] = useState('');
  const [loading, setLoading] = useState(false);
  const [txHash, setTxHash] = useState('');

  const handleTransfer = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!signer) return;

    setLoading(true);
    setTxHash('');

    try {
      const contract = new Contract(tokenAddress, ERC20_ABI, signer);
      const decimals = await contract.decimals();
      const amountWei = ethers.parseUnits(amount, decimals);

      const tx = await contract.transfer(recipient, amountWei);
      setTxHash(tx.hash);

      await tx.wait();
      alert('Transfer successful!');
      
      setRecipient('');
      setAmount('');
    } catch (error: any) {
      alert(`Transfer failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleTransfer} className="transfer-form">
      <h3>Transfer Tokens</h3>
      
      <input
        type="text"
        placeholder="Recipient address"
        value={recipient}
        onChange={(e) => setRecipient(e.target.value)}
        required
      />
      
      <input
        type="number"
        placeholder="Amount"
        value={amount}
        onChange={(e) => setAmount(e.target.value)}
        step="0.000001"
        required
      />
      
      <button type="submit" disabled={loading || !signer}>
        {loading ? 'Transferring...' : 'Transfer'}
      </button>
      
      {txHash && (
        <p>
          Transaction: <a href={`https://etherscan.io/tx/${txHash}`} target="_blank" rel="noopener noreferrer">
            {txHash.slice(0, 10)}...
          </a>
        </p>
      )}
    </form>
  );
}
```

---

## 9. State Management {#state-management}

### Context Provider

```typescript
// context/Web3Context.tsx
import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { ethers, BrowserProvider, Signer } from 'ethers';

interface Web3ContextType {
  provider: BrowserProvider | null;
  signer: Signer | null;
  address: string | null;
  chainId: number | null;
  balance: string;
  isConnected: boolean;
  connect: () => Promise<void>;
  disconnect: () => void;
}

const Web3Context = createContext<Web3ContextType | undefined>(undefined);

export function Web3Provider({ children }: { children: ReactNode }) {
  const [provider, setProvider] = useState<BrowserProvider | null>(null);
  const [signer, setSigner] = useState<Signer | null>(null);
  const [address, setAddress] = useState<string | null>(null);
  const [chainId, setChainId] = useState<number | null>(null);
  const [balance, setBalance] = useState<string>('0');

  const connect = async () => {
    if (typeof window.ethereum === 'undefined') {
      alert('Please install MetaMask');
      return;
    }

    try {
      await window.ethereum.request({ method: 'eth_requestAccounts' });

      const newProvider = new ethers.BrowserProvider(window.ethereum);
      const newSigner = await newProvider.getSigner();
      const newAddress = await newSigner.getAddress();
      const network = await newProvider.getNetwork();
      const newBalance = await newProvider.getBalance(newAddress);

      setProvider(newProvider);
      setSigner(newSigner);
      setAddress(newAddress);
      setChainId(Number(network.chainId));
      setBalance(ethers.formatEther(newBalance));
    } catch (error) {
      console.error('Connection failed:', error);
    }
  };

  const disconnect = () => {
    setProvider(null);
    setSigner(null);
    setAddress(null);
    setChainId(null);
    setBalance('0');
  };

  useEffect(() => {
    if (window.ethereum) {
      window.ethereum.on('accountsChanged', (accounts: string[]) => {
        if (accounts.length === 0) {
          disconnect();
        } else {
          connect();
        }
      });

      window.ethereum.on('chainChanged', () => {
        window.location.reload();
      });
    }
  }, []);

  const value = {
    provider,
    signer,
    address,
    chainId,
    balance,
    isConnected: !!address,
    connect,
    disconnect,
  };

  return <Web3Context.Provider value={value}>{children}</Web3Context.Provider>;
}

export function useWeb3Context() {
  const context = useContext(Web3Context);
  if (!context) {
    throw new Error('useWeb3Context must be used within Web3Provider');
  }
  return context;
}
```

---

## 10. Complete DApp Example {#complete-example}

### Simple Token Swap DApp

```typescript
// App.tsx
import React from 'react';
import { Web3Provider } from './context/Web3Context';
import { WalletConnect } from './components/WalletConnect';
import { TokenSwap } from './components/TokenSwap';
import './App.css';

function App() {
  return (
    <Web3Provider>
      <div className="App">
        <header>
          <h1>Token Swap DApp</h1>
          <WalletConnect />
        </header>
        <main>
          <TokenSwap />
        </main>
      </div>
    </Web3Provider>
  );
}

export default App;
```

```typescript
// components/TokenSwap.tsx
import React, { useState, useEffect } from 'react';
import { ethers, Contract } from 'ethers';
import { useWeb3Context } from '../context/Web3Context';

const ROUTER_ADDRESS = '0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D'; // Uniswap V2 Router
const ROUTER_ABI = [
  'function swapExactETHForTokens(uint amountOutMin, address[] calldata path, address to, uint deadline) external payable returns (uint[] memory amounts)',
  'function swapExactTokensForETH(uint amountIn, uint amountOutMin, address[] calldata path, address to, uint deadline) external returns (uint[] memory amounts)',
  'function getAmountsOut(uint amountIn, address[] memory path) public view returns (uint[] memory amounts)',
];

const WETH_ADDRESS = '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2';
const DAI_ADDRESS = '0x6B175474E89094C44Da98b954EedeAC495271d0F';

export function TokenSwap() {
  const { provider, signer, isConnected } = useWeb3Context();
  const [ethAmount, setEthAmount] = useState('');
  const [tokenAmount, setTokenAmount] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (ethAmount && provider) {
      getQuote();
    }
  }, [ethAmount, provider]);

  const getQuote = async () => {
    if (!provider || !ethAmount) return;

    try {
      const router = new Contract(ROUTER_ADDRESS, ROUTER_ABI, provider);
      const amountIn = ethers.parseEther(ethAmount);
      const path = [WETH_ADDRESS, DAI_ADDRESS];

      const amounts = await router.getAmountsOut(amountIn, path);
      setTokenAmount(ethers.formatUnits(amounts[1], 18));
    } catch (error) {
      console.error('Quote failed:', error);
    }
  };

  const handleSwap = async () => {
    if (!signer) return;

    setLoading(true);
    try {
      const router = new Contract(ROUTER_ADDRESS, ROUTER_ABI, signer);
      const amountIn = ethers.parseEther(ethAmount);
      const amountOutMin = ethers.parseUnits(tokenAmount, 18) * 95n / 100n; // 5% slippage
      const path = [WETH_ADDRESS, DAI_ADDRESS];
      const deadline = Math.floor(Date.now() / 1000) + 60 * 20; // 20 minutes

      const tx = await router.swapExactETHForTokens(
        amountOutMin,
        path,
        await signer.getAddress(),
        deadline,
        { value: amountIn }
      );

      await tx.wait();
      alert('Swap successful!');
      setEthAmount('');
      setTokenAmount('');
    } catch (error: any) {
      alert(`Swap failed: ${error.message}`);
    } finally {
      setLoading(false);
    }
  };

  if (!isConnected) {
    return <p>Please connect your wallet to start swapping</p>;
  }

  return (
    <div className="token-swap">
      <h2>Swap ETH for DAI</h2>
      
      <div className="swap-input">
        <label>You pay</label>
        <input
          type="number"
          value={ethAmount}
          onChange={(e) => setEthAmount(e.target.value)}
          placeholder="0.0"
          step="0.01"
        />
        <span>ETH</span>
      </div>

      <div className="swap-output">
        <label>You receive (estimated)</label>
        <input
          type="text"
          value={tokenAmount}
          readOnly
          placeholder="0.0"
        />
        <span>DAI</span>
      </div>

      <button
        onClick={handleSwap}
        disabled={loading || !ethAmount || !tokenAmount}
        className="swap-button"
      >
        {loading ? 'Swapping...' : 'Swap'}
      </button>
    </div>
  );
}
```

---

## Summary

This guide covered:

1. **Introduction**: Ethers.js features and advantages
2. **Setup**: Installation and basic configuration
3. **Providers & Signers**: Blockchain connections and wallet management
4. **Wallet Integration**: MetaMask and WalletConnect setup
5. **Contract Interaction**: Reading and writing smart contracts
6. **Transactions**: Sending ETH and managing transactions
7. **Events**: Real-time and historical event listening
8. **React Integration**: Custom hooks and components
9. **State Management**: Context API for Web3 state
10. **Complete Example**: Full DApp with token swapping

### Best Practices

1. **Error Handling**: Always wrap transactions in try-catch
2. **Gas Estimation**: Estimate gas before sending transactions
3. **User Feedback**: Show loading states and transaction progress
4. **Network Validation**: Check chain ID before transactions
5. **Event Cleanup**: Remove event listeners when unmounting
6. **Security**: Never expose private keys in frontend code
7. **Optimization**: Cache provider instances, use React.memo
8. **Testing**: Test with testnets before mainnet deployment

### Next Steps

1. **Advanced DApps**: Build DEX, NFT marketplace, DAO
2. **Web3 Libraries**: Explore wagmi, RainbowKit, Web3Modal
3. **State Management**: Integrate with Redux, Zustand
4. **Testing**: Use Cypress, Jest for DApp testing
5. **Performance**: Optimize with React Query, SWR
6. **Multi-Chain**: Support multiple networks and bridges
