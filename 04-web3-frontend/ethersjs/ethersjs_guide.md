# Ethers.js Complete Guide

> The most popular JavaScript library for Ethereum interaction

## What is Ethers.js?

Ethers.js is a lightweight, complete library for interacting with Ethereum. It provides:

- Wallet management and signing
- Contract interaction
- ENS resolution
- Network utilities
- TypeScript support

```
┌────────────────────────────────────────────────────────────────┐
│                    ETHERS.JS v6 ARCHITECTURE                    │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐         │
│  │   Provider  │    │   Signer    │    │  Contract   │         │
│  │             │    │             │    │             │         │
│  │ Read-only   │◄───│ Signs txns  │───►│ Interact    │         │
│  │ blockchain  │    │ Has address │    │ with ABI    │         │
│  │ connection  │    │             │    │             │         │
│  └─────────────┘    └─────────────┘    └─────────────┘         │
│        │                  │                  │                  │
│        └──────────────────┴──────────────────┘                  │
│                           │                                     │
│                    ┌──────▼──────┐                              │
│                    │  Network    │                              │
│                    │  (RPC)      │                              │
│                    └─────────────┘                              │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

---

## Installation & Setup

### Installation

```bash
npm install ethers
```

### Basic Setup

```typescript
import { ethers } from 'ethers';

// Connect to a network
// Browser (MetaMask)
const browserProvider = new ethers.BrowserProvider(window.ethereum);

// Node.js (RPC URL)
const jsonRpcProvider = new ethers.JsonRpcProvider('https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY');

// Default providers (uses Ethers public nodes - rate limited)
const defaultProvider = ethers.getDefaultProvider('mainnet');
```

---

## Providers

Providers are read-only connections to the blockchain.

### Provider Types

```typescript
import { ethers } from 'ethers';

// 1. JSON-RPC Provider (most common)
const provider = new ethers.JsonRpcProvider(
  'https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY'
);

// 2. Browser Provider (MetaMask, etc.)
const browserProvider = new ethers.BrowserProvider(window.ethereum);

// 3. Infura Provider
const infuraProvider = new ethers.InfuraProvider(
  'mainnet',
  'YOUR_PROJECT_ID'
);

// 4. Alchemy Provider
const alchemyProvider = new ethers.AlchemyProvider(
  'mainnet',
  'YOUR_API_KEY'
);

// 5. WebSocket Provider (for subscriptions)
const wsProvider = new ethers.WebSocketProvider(
  'wss://eth-mainnet.g.alchemy.com/v2/YOUR_KEY'
);
```

### Provider Methods

```typescript
// Get network info
const network = await provider.getNetwork();
console.log('Chain ID:', network.chainId);

// Get current block number
const blockNumber = await provider.getBlockNumber();

// Get block details
const block = await provider.getBlock(blockNumber);
console.log('Block hash:', block.hash);
console.log('Timestamp:', block.timestamp);
console.log('Transactions:', block.transactions.length);

// Get block with full transactions
const blockWithTxs = await provider.getBlock(blockNumber, true);

// Get account balance
const balance = await provider.getBalance('vitalik.eth');
console.log('Balance:', ethers.formatEther(balance), 'ETH');

// Get transaction count (nonce)
const nonce = await provider.getTransactionCount('0x...');

// Get transaction details
const tx = await provider.getTransaction('0xtxhash...');
console.log('From:', tx.from);
console.log('To:', tx.to);
console.log('Value:', ethers.formatEther(tx.value));

// Get transaction receipt
const receipt = await provider.getTransactionReceipt('0xtxhash...');
console.log('Status:', receipt.status); // 1 = success, 0 = fail
console.log('Gas used:', receipt.gasUsed.toString());

// Get code at address (check if contract)
const code = await provider.getCode('0xcontract...');
const isContract = code !== '0x';

// Get storage at slot
const storage = await provider.getStorage('0xcontract...', 0);

// Estimate gas
const gasEstimate = await provider.estimateGas({
  to: '0xrecipient...',
  value: ethers.parseEther('1.0'),
});

// Get fee data
const feeData = await provider.getFeeData();
console.log('Gas price:', ethers.formatUnits(feeData.gasPrice, 'gwei'), 'gwei');
console.log('Max fee:', ethers.formatUnits(feeData.maxFeePerGas, 'gwei'), 'gwei');
```

---

## Signers & Wallets

Signers can sign transactions and messages.

### Creating Wallets

```typescript
import { ethers } from 'ethers';

// 1. Create random wallet
const randomWallet = ethers.Wallet.createRandom();
console.log('Address:', randomWallet.address);
console.log('Mnemonic:', randomWallet.mnemonic.phrase);
console.log('Private Key:', randomWallet.privateKey);

// 2. From private key
const wallet = new ethers.Wallet('0xprivatekey...', provider);

// 3. From mnemonic
const mnemonicWallet = ethers.Wallet.fromPhrase(
  'word1 word2 word3 ... word12',
  provider
);

// 4. Connect wallet to provider
const connectedWallet = randomWallet.connect(provider);

// 5. Browser wallet (MetaMask)
const browserProvider = new ethers.BrowserProvider(window.ethereum);
const signer = await browserProvider.getSigner();
const address = await signer.getAddress();
```

### Signing Messages

```typescript
// Sign a message (EIP-191)
const message = 'Hello, Ethereum!';
const signature = await wallet.signMessage(message);

// Recover signer address from signature
const recoveredAddress = ethers.verifyMessage(message, signature);
console.log('Signer:', recoveredAddress);

// Sign typed data (EIP-712)
const domain = {
  name: 'MyApp',
  version: '1',
  chainId: 1,
  verifyingContract: '0xcontract...',
};

const types = {
  Permit: [
    { name: 'owner', type: 'address' },
    { name: 'spender', type: 'address' },
    { name: 'value', type: 'uint256' },
    { name: 'nonce', type: 'uint256' },
    { name: 'deadline', type: 'uint256' },
  ],
};

const value = {
  owner: wallet.address,
  spender: '0xspender...',
  value: ethers.parseEther('100'),
  nonce: 0,
  deadline: Math.floor(Date.now() / 1000) + 3600,
};

const typedSignature = await wallet.signTypedData(domain, types, value);
```

---

## Sending Transactions

```typescript
// Simple ETH transfer
const tx = await wallet.sendTransaction({
  to: '0xrecipient...',
  value: ethers.parseEther('0.1'),
});

console.log('Tx hash:', tx.hash);

// Wait for confirmation
const receipt = await tx.wait();
console.log('Confirmed in block:', receipt.blockNumber);

// With custom gas settings (EIP-1559)
const tx2 = await wallet.sendTransaction({
  to: '0xrecipient...',
  value: ethers.parseEther('0.1'),
  maxFeePerGas: ethers.parseUnits('50', 'gwei'),
  maxPriorityFeePerGas: ethers.parseUnits('2', 'gwei'),
  gasLimit: 21000n,
});

// Legacy gas price
const tx3 = await wallet.sendTransaction({
  to: '0xrecipient...',
  value: ethers.parseEther('0.1'),
  gasPrice: ethers.parseUnits('30', 'gwei'),
});
```

---

## Contract Interaction

### Reading Contracts

```typescript
// ERC-20 ABI (just what we need)
const ERC20_ABI = [
  'function name() view returns (string)',
  'function symbol() view returns (string)',
  'function decimals() view returns (uint8)',
  'function totalSupply() view returns (uint256)',
  'function balanceOf(address account) view returns (uint256)',
  'function transfer(address to, uint256 amount) returns (bool)',
  'function approve(address spender, uint256 amount) returns (bool)',
  'function allowance(address owner, address spender) view returns (uint256)',
  'event Transfer(address indexed from, address indexed to, uint256 value)',
  'event Approval(address indexed owner, address indexed spender, uint256 value)',
];

// Create contract instance (read-only)
const contract = new ethers.Contract(
  '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48', // USDC
  ERC20_ABI,
  provider
);

// Read functions
const name = await contract.name();
const symbol = await contract.symbol();
const decimals = await contract.decimals();
const totalSupply = await contract.totalSupply();

console.log(`${name} (${symbol})`);
console.log('Decimals:', decimals);
console.log('Total Supply:', ethers.formatUnits(totalSupply, decimals));

// Get balance
const balance = await contract.balanceOf('0xholder...');
console.log('Balance:', ethers.formatUnits(balance, decimals));

// Check allowance
const allowance = await contract.allowance('0xowner...', '0xspender...');
```

### Writing to Contracts

```typescript
// Connect contract to signer
const contractWithSigner = contract.connect(wallet);

// Or create with signer directly
const writableContract = new ethers.Contract(
  '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
  ERC20_ABI,
  wallet // wallet instead of provider
);

// Transfer tokens
const amount = ethers.parseUnits('100', 6); // 100 USDC (6 decimals)
const tx = await writableContract.transfer('0xrecipient...', amount);
const receipt = await tx.wait();

console.log('Transfer successful!');
console.log('Gas used:', receipt.gasUsed.toString());

// Approve tokens
const approveTx = await writableContract.approve(
  '0xspender...',
  ethers.MaxUint256 // Unlimited approval
);
await approveTx.wait();

// With custom gas
const txWithGas = await writableContract.transfer(
  '0xrecipient...',
  amount,
  {
    gasLimit: 100000n,
    maxFeePerGas: ethers.parseUnits('50', 'gwei'),
  }
);
```

### Listening to Events

```typescript
// Listen for Transfer events
contract.on('Transfer', (from, to, value, event) => {
  console.log(`Transfer: ${from} → ${to}`);
  console.log(`Amount: ${ethers.formatUnits(value, 6)} USDC`);
  console.log(`Tx: ${event.log.transactionHash}`);
});

// Listen once
contract.once('Transfer', (from, to, value) => {
  console.log('First transfer detected!');
});

// Filter specific events
const filter = contract.filters.Transfer(null, '0xmyaddress...');
contract.on(filter, (from, to, value) => {
  console.log('Received USDC from:', from);
});

// Query past events
const events = await contract.queryFilter(
  contract.filters.Transfer(),
  -10000 // Last 10000 blocks
);

for (const event of events) {
  console.log(`Block ${event.blockNumber}: ${event.args[0]} → ${event.args[1]}`);
}

// Remove listeners
contract.off('Transfer');
// or
contract.removeAllListeners();
```

---

## Utilities

### Formatting & Parsing

```typescript
import { ethers } from 'ethers';

// ETH formatting
const wei = ethers.parseEther('1.5');        // "1.5" → 1500000000000000000n
const eth = ethers.formatEther(wei);          // wei → "1.5"

// Custom units
const gwei = ethers.parseUnits('50', 'gwei'); // "50" → 50000000000n
const gweiString = ethers.formatUnits(gwei, 'gwei'); // → "50.0"

// Token amounts (USDC has 6 decimals)
const usdc = ethers.parseUnits('100', 6);     // 100000000n
const usdcString = ethers.formatUnits(usdc, 6); // "100.0"

// Generic parsing
ethers.parseUnits('1.5', 18);  // 1500000000000000000n
ethers.parseUnits('100', 6);   // 100000000n
```

### Address Utilities

```typescript
// Validate address
ethers.isAddress('0x1234...');  // true/false

// Checksum address
const checksummed = ethers.getAddress('0xabcd...');

// Compare addresses (case-insensitive)
const isSame = ethers.getAddress(addr1) === ethers.getAddress(addr2);

// Zero address
const ZERO = ethers.ZeroAddress; // 0x0000000000000000000000000000000000000000
```

### Hashing & Encoding

```typescript
// Keccak256 hash
const hash = ethers.keccak256(ethers.toUtf8Bytes('Hello'));
const hashHex = ethers.keccak256('0x1234');

// Solidity keccak256(abi.encodePacked(...))
const packed = ethers.solidityPackedKeccak256(
  ['address', 'uint256'],
  ['0xaddress...', 123]
);

// ABI encoding
const encoded = ethers.AbiCoder.defaultAbiCoder().encode(
  ['address', 'uint256', 'string'],
  ['0xaddress...', 123, 'hello']
);

// ABI decoding
const decoded = ethers.AbiCoder.defaultAbiCoder().decode(
  ['address', 'uint256', 'string'],
  encoded
);

// Function selector
const selector = ethers.id('transfer(address,uint256)').slice(0, 10);
// 0xa9059cbb
```

### ENS

```typescript
// Resolve name to address
const address = await provider.resolveName('vitalik.eth');

// Reverse lookup (address to name)
const name = await provider.lookupAddress('0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045');

// Get avatar
const avatar = await provider.getAvatar('vitalik.eth');
```

---

## Complete Example: Token Dashboard

```typescript
import { ethers } from 'ethers';

const ERC20_ABI = [
  'function name() view returns (string)',
  'function symbol() view returns (string)',
  'function decimals() view returns (uint8)',
  'function totalSupply() view returns (uint256)',
  'function balanceOf(address) view returns (uint256)',
  'event Transfer(address indexed from, address indexed to, uint256 value)',
];

async function getTokenInfo(
  provider: ethers.Provider,
  tokenAddress: string,
  holderAddress: string
) {
  const contract = new ethers.Contract(tokenAddress, ERC20_ABI, provider);
  
  const [name, symbol, decimals, totalSupply, balance] = await Promise.all([
    contract.name(),
    contract.symbol(),
    contract.decimals(),
    contract.totalSupply(),
    contract.balanceOf(holderAddress),
  ]);
  
  return {
    name,
    symbol,
    decimals,
    totalSupply: ethers.formatUnits(totalSupply, decimals),
    balance: ethers.formatUnits(balance, decimals),
  };
}

async function monitorTransfers(
  provider: ethers.Provider,
  tokenAddress: string,
  address: string
) {
  const contract = new ethers.Contract(tokenAddress, ERC20_ABI, provider);
  
  // Incoming transfers
  const inFilter = contract.filters.Transfer(null, address);
  contract.on(inFilter, (from, to, value, event) => {
    console.log(`📥 Received from ${from}`);
    console.log(`   Amount: ${ethers.formatUnits(value, 6)}`);
  });
  
  // Outgoing transfers
  const outFilter = contract.filters.Transfer(address, null);
  contract.on(outFilter, (from, to, value, event) => {
    console.log(`📤 Sent to ${to}`);
    console.log(`   Amount: ${ethers.formatUnits(value, 6)}`);
  });
}

// Usage
const provider = new ethers.JsonRpcProvider('https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY');
const USDC = '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48';
const MY_ADDRESS = '0x...';

const info = await getTokenInfo(provider, USDC, MY_ADDRESS);
console.log(info);

monitorTransfers(provider, USDC, MY_ADDRESS);
```

---

## Best Practices

### Error Handling

```typescript
try {
  const tx = await contract.transfer(to, amount);
  const receipt = await tx.wait();
  
  if (receipt.status === 0) {
    throw new Error('Transaction failed');
  }
} catch (error) {
  if (error.code === 'INSUFFICIENT_FUNDS') {
    console.error('Not enough ETH for gas');
  } else if (error.code === 'CALL_EXCEPTION') {
    console.error('Contract reverted:', error.reason);
  } else if (error.code === 'NETWORK_ERROR') {
    console.error('Network issue, retry...');
  } else {
    throw error;
  }
}
```

### Gas Estimation

```typescript
// Always estimate + buffer
const estimate = await contract.transfer.estimateGas(to, amount);
const gasLimit = estimate * 120n / 100n; // 20% buffer

const tx = await contract.transfer(to, amount, { gasLimit });
```

### Batch Calls with Multicall

```typescript
// Use multicall for multiple reads
const MULTICALL_ABI = [
  'function aggregate(tuple(address target, bytes callData)[] calls) view returns (uint256 blockNumber, bytes[] returnData)',
];

const multicall = new ethers.Contract(
  '0xcA11bde05977b3631167028862bE2a173976CA11',
  MULTICALL_ABI,
  provider
);

const erc20Interface = new ethers.Interface(ERC20_ABI);

const calls = addresses.map(address => ({
  target: USDC,
  callData: erc20Interface.encodeFunctionData('balanceOf', [address]),
}));

const [, results] = await multicall.aggregate(calls);

const balances = results.map(result => 
  erc20Interface.decodeFunctionResult('balanceOf', result)[0]
);
```

---

## Next Steps

1. **Build a dApp** - [Simple Token Project](../../../10-projects/beginner/simple-token/README.md)
2. **Learn wagmi** - [wagmi Guide](../wagmi-viem/wagmi_guide.md)
3. **DeFi Integration** - [Uniswap Guide](../../../05-defi-protocols/amm-dex/uniswap/uniswap_guide.md)
