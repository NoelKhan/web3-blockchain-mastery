# Wagmi & Viem Guide

> Modern React hooks for Ethereum

## Why Wagmi?

- Type-safe React hooks for Ethereum
- Built on viem (fast, small, tree-shakeable)
- Automatic caching & request deduplication
- Built-in wallet connection UI libraries

## Installation

```bash
npm install wagmi viem @tanstack/react-query
```

## Setup

```tsx
// app/providers.tsx
'use client';

import { WagmiProvider, createConfig, http } from 'wagmi';
import { mainnet, sepolia, arbitrum, optimism } from 'wagmi/chains';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { injected, walletConnect, coinbaseWallet } from 'wagmi/connectors';

const config = createConfig({
  chains: [mainnet, sepolia, arbitrum, optimism],
  connectors: [
    injected(),
    walletConnect({ projectId: 'YOUR_PROJECT_ID' }),
    coinbaseWallet({ appName: 'My App' }),
  ],
  transports: {
    [mainnet.id]: http('https://eth-mainnet.g.alchemy.com/v2/KEY'),
    [sepolia.id]: http('https://eth-sepolia.g.alchemy.com/v2/KEY'),
    [arbitrum.id]: http(),
    [optimism.id]: http(),
  },
});

const queryClient = new QueryClient();

export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <WagmiProvider config={config}>
      <QueryClientProvider client={queryClient}>
        {children}
      </QueryClientProvider>
    </WagmiProvider>
  );
}
```

## Wallet Connection

```tsx
// components/ConnectWallet.tsx
'use client';

import { useAccount, useConnect, useDisconnect } from 'wagmi';

export function ConnectWallet() {
  const { address, isConnected, chain } = useAccount();
  const { connect, connectors, isPending } = useConnect();
  const { disconnect } = useDisconnect();

  if (isConnected) {
    return (
      <div className="flex items-center gap-4">
        <div>
          <p className="font-mono text-sm">
            {address?.slice(0, 6)}...{address?.slice(-4)}
          </p>
          <p className="text-xs text-gray-500">{chain?.name}</p>
        </div>
        <button
          onClick={() => disconnect()}
          className="px-4 py-2 bg-red-500 rounded-lg"
        >
          Disconnect
        </button>
      </div>
    );
  }

  return (
    <div className="flex gap-2">
      {connectors.map((connector) => (
        <button
          key={connector.uid}
          onClick={() => connect({ connector })}
          disabled={isPending}
          className="px-4 py-2 bg-blue-500 rounded-lg disabled:opacity-50"
        >
          {connector.name}
        </button>
      ))}
    </div>
  );
}
```

## Reading Data

```tsx
'use client';

import { useBalance, useReadContract, useBlockNumber } from 'wagmi';
import { formatEther, parseAbi } from 'viem';

// Get ETH balance
function Balance({ address }: { address: `0x${string}` }) {
  const { data, isLoading } = useBalance({ address });
  
  if (isLoading) return <span>Loading...</span>;
  return <span>{data?.formatted} {data?.symbol}</span>;
}

// Get token balance
function TokenBalance({ address }: { address: `0x${string}` }) {
  const { data } = useReadContract({
    address: '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48', // USDC
    abi: parseAbi(['function balanceOf(address) view returns (uint256)']),
    functionName: 'balanceOf',
    args: [address],
  });
  
  return <span>{data ? formatUnits(data, 6) : '0'} USDC</span>;
}

// Multiple contract reads
function ContractData() {
  const { data: name } = useReadContract({
    address: TOKEN_ADDRESS,
    abi: ERC20_ABI,
    functionName: 'name',
  });
  
  const { data: symbol } = useReadContract({
    address: TOKEN_ADDRESS,
    abi: ERC20_ABI,
    functionName: 'symbol',
  });
  
  const { data: totalSupply } = useReadContract({
    address: TOKEN_ADDRESS,
    abi: ERC20_ABI,
    functionName: 'totalSupply',
  });
  
  return (
    <div>
      <p>Name: {name}</p>
      <p>Symbol: {symbol}</p>
      <p>Supply: {totalSupply?.toString()}</p>
    </div>
  );
}
```

## Writing Data

```tsx
'use client';

import { useWriteContract, useWaitForTransactionReceipt } from 'wagmi';
import { parseEther, parseAbi } from 'viem';

function SendTransaction() {
  const { 
    data: hash,
    writeContract,
    isPending,
    error 
  } = useWriteContract();
  
  const { isLoading: isConfirming, isSuccess } = useWaitForTransactionReceipt({
    hash,
  });

  async function handleTransfer() {
    writeContract({
      address: '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
      abi: parseAbi(['function transfer(address, uint256) returns (bool)']),
      functionName: 'transfer',
      args: ['0xRecipient...', parseUnits('100', 6)],
    });
  }

  return (
    <div>
      <button 
        onClick={handleTransfer}
        disabled={isPending || isConfirming}
        className="px-4 py-2 bg-green-500 rounded-lg"
      >
        {isPending ? 'Confirming...' : isConfirming ? 'Processing...' : 'Send 100 USDC'}
      </button>
      
      {hash && <p>Tx: {hash}</p>}
      {isSuccess && <p className="text-green-500">Success!</p>}
      {error && <p className="text-red-500">{error.message}</p>}
    </div>
  );
}
```

## Contract Interaction

```tsx
// hooks/useToken.ts
import { useReadContract, useWriteContract } from 'wagmi';
import { formatUnits, parseUnits } from 'viem';

const ERC20_ABI = [
  {
    name: 'balanceOf',
    type: 'function',
    stateMutability: 'view',
    inputs: [{ name: 'account', type: 'address' }],
    outputs: [{ type: 'uint256' }],
  },
  {
    name: 'transfer',
    type: 'function',
    stateMutability: 'nonpayable',
    inputs: [
      { name: 'to', type: 'address' },
      { name: 'amount', type: 'uint256' },
    ],
    outputs: [{ type: 'bool' }],
  },
  {
    name: 'approve',
    type: 'function',
    stateMutability: 'nonpayable',
    inputs: [
      { name: 'spender', type: 'address' },
      { name: 'amount', type: 'uint256' },
    ],
    outputs: [{ type: 'bool' }],
  },
] as const;

export function useToken(tokenAddress: `0x${string}`, userAddress?: `0x${string}`) {
  const { data: balance } = useReadContract({
    address: tokenAddress,
    abi: ERC20_ABI,
    functionName: 'balanceOf',
    args: userAddress ? [userAddress] : undefined,
    query: { enabled: !!userAddress },
  });

  const { writeContract: transfer } = useWriteContract();
  const { writeContract: approve } = useWriteContract();

  return {
    balance: balance ? formatUnits(balance, 18) : '0',
    transfer: (to: `0x${string}`, amount: string) => {
      transfer({
        address: tokenAddress,
        abi: ERC20_ABI,
        functionName: 'transfer',
        args: [to, parseUnits(amount, 18)],
      });
    },
    approve: (spender: `0x${string}`, amount: string) => {
      approve({
        address: tokenAddress,
        abi: ERC20_ABI,
        functionName: 'approve',
        args: [spender, parseUnits(amount, 18)],
      });
    },
  };
}
```

## Event Watching

```tsx
import { useWatchContractEvent } from 'wagmi';
import { parseAbi } from 'viem';

function TransferWatcher() {
  const [transfers, setTransfers] = useState<any[]>([]);

  useWatchContractEvent({
    address: '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
    abi: parseAbi(['event Transfer(address indexed from, address indexed to, uint256 value)']),
    eventName: 'Transfer',
    onLogs(logs) {
      setTransfers((prev) => [...logs, ...prev].slice(0, 10));
    },
  });

  return (
    <div>
      <h3>Recent Transfers</h3>
      {transfers.map((log, i) => (
        <div key={i}>
          {log.args.from} → {log.args.to}: {formatUnits(log.args.value, 6)}
        </div>
      ))}
    </div>
  );
}
```

## Using Viem Directly

```typescript
import { createPublicClient, createWalletClient, http, parseEther } from 'viem';
import { mainnet } from 'viem/chains';
import { privateKeyToAccount } from 'viem/accounts';

// Public client (read-only)
const publicClient = createPublicClient({
  chain: mainnet,
  transport: http('https://eth-mainnet.g.alchemy.com/v2/KEY'),
});

// Read balance
const balance = await publicClient.getBalance({
  address: '0x...',
});

// Read contract
const result = await publicClient.readContract({
  address: '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
  abi: ERC20_ABI,
  functionName: 'balanceOf',
  args: ['0x...'],
});

// Wallet client (write)
const account = privateKeyToAccount('0x...');
const walletClient = createWalletClient({
  account,
  chain: mainnet,
  transport: http(),
});

// Send transaction
const hash = await walletClient.sendTransaction({
  to: '0x...',
  value: parseEther('0.1'),
});

// Write contract
const txHash = await walletClient.writeContract({
  address: '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
  abi: ERC20_ABI,
  functionName: 'transfer',
  args: ['0xRecipient', parseUnits('100', 6)],
});
```

## RainbowKit Integration

```bash
npm install @rainbow-me/rainbowkit
```

```tsx
// app/providers.tsx
import '@rainbow-me/rainbowkit/styles.css';
import { RainbowKitProvider, getDefaultConfig } from '@rainbow-me/rainbowkit';
import { WagmiProvider } from 'wagmi';
import { mainnet, polygon, optimism, arbitrum } from 'wagmi/chains';
import { QueryClientProvider, QueryClient } from '@tanstack/react-query';

const config = getDefaultConfig({
  appName: 'My Web3 App',
  projectId: 'YOUR_PROJECT_ID',
  chains: [mainnet, polygon, optimism, arbitrum],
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

// In your component
import { ConnectButton } from '@rainbow-me/rainbowkit';

function Header() {
  return (
    <header>
      <ConnectButton />
    </header>
  );
}
```

## Best Practices

```tsx
// 1. Use suspense for loading states
const { data } = useReadContract({
  // ...
  query: { suspense: true }
});

// 2. Handle errors properly
const { error, isError } = useWriteContract();
if (isError) {
  if (error.message.includes('user rejected')) {
    // User cancelled
  } else if (error.message.includes('insufficient')) {
    // Not enough funds
  }
}

// 3. Simulate before write
import { useSimulateContract, useWriteContract } from 'wagmi';

const { data: simulation } = useSimulateContract({
  address: TOKEN,
  abi: ERC20_ABI,
  functionName: 'transfer',
  args: [to, amount],
});

const { writeContract } = useWriteContract();

// Only write if simulation succeeds
if (simulation?.request) {
  writeContract(simulation.request);
}

// 4. Type safety with const assertions
const abi = [...] as const;  // Important for type inference
```
