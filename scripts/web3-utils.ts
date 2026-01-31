#!/usr/bin/env node
/**
 * Web3 Utility Script
 * Common blockchain operations in one place
 */

import { ethers } from 'ethers';

// ═══════════════════════════════════════════════════════════════════════════
// CONFIGURATION
// ═══════════════════════════════════════════════════════════════════════════

const NETWORKS = {
  mainnet: 'https://eth-mainnet.g.alchemy.com/v2/YOUR_KEY',
  sepolia: 'https://eth-sepolia.g.alchemy.com/v2/YOUR_KEY',
  arbitrum: 'https://arb1.arbitrum.io/rpc',
  optimism: 'https://mainnet.optimism.io',
  polygon: 'https://polygon-rpc.com',
  base: 'https://mainnet.base.org',
};

const ERC20_ABI = [
  'function name() view returns (string)',
  'function symbol() view returns (string)',
  'function decimals() view returns (uint8)',
  'function totalSupply() view returns (uint256)',
  'function balanceOf(address) view returns (uint256)',
  'function transfer(address to, uint256 amount) returns (bool)',
  'function approve(address spender, uint256 amount) returns (bool)',
  'function allowance(address owner, address spender) view returns (uint256)',
];

// ═══════════════════════════════════════════════════════════════════════════
// PROVIDER UTILITIES
// ═══════════════════════════════════════════════════════════════════════════

export function getProvider(network: keyof typeof NETWORKS = 'mainnet') {
  return new ethers.JsonRpcProvider(NETWORKS[network]);
}

export function getWallet(privateKey: string, network: keyof typeof NETWORKS = 'mainnet') {
  const provider = getProvider(network);
  return new ethers.Wallet(privateKey, provider);
}

// ═══════════════════════════════════════════════════════════════════════════
// ACCOUNT UTILITIES
// ═══════════════════════════════════════════════════════════════════════════

export async function getBalance(address: string, network: keyof typeof NETWORKS = 'mainnet') {
  const provider = getProvider(network);
  const balance = await provider.getBalance(address);
  return {
    wei: balance,
    ether: ethers.formatEther(balance),
  };
}

export async function getTokenBalance(
  tokenAddress: string,
  holderAddress: string,
  network: keyof typeof NETWORKS = 'mainnet'
) {
  const provider = getProvider(network);
  const token = new ethers.Contract(tokenAddress, ERC20_ABI, provider);
  
  const [balance, decimals, symbol] = await Promise.all([
    token.balanceOf(holderAddress),
    token.decimals(),
    token.symbol(),
  ]);
  
  return {
    raw: balance,
    formatted: ethers.formatUnits(balance, decimals),
    symbol,
    decimals,
  };
}

export async function getTokenInfo(tokenAddress: string, network: keyof typeof NETWORKS = 'mainnet') {
  const provider = getProvider(network);
  const token = new ethers.Contract(tokenAddress, ERC20_ABI, provider);
  
  const [name, symbol, decimals, totalSupply] = await Promise.all([
    token.name(),
    token.symbol(),
    token.decimals(),
    token.totalSupply(),
  ]);
  
  return {
    address: tokenAddress,
    name,
    symbol,
    decimals,
    totalSupply: ethers.formatUnits(totalSupply, decimals),
  };
}

// ═══════════════════════════════════════════════════════════════════════════
// TRANSACTION UTILITIES
// ═══════════════════════════════════════════════════════════════════════════

export async function getGasPrice(network: keyof typeof NETWORKS = 'mainnet') {
  const provider = getProvider(network);
  const feeData = await provider.getFeeData();
  
  return {
    gasPrice: feeData.gasPrice ? ethers.formatUnits(feeData.gasPrice, 'gwei') + ' gwei' : 'N/A',
    maxFeePerGas: feeData.maxFeePerGas ? ethers.formatUnits(feeData.maxFeePerGas, 'gwei') + ' gwei' : 'N/A',
    maxPriorityFeePerGas: feeData.maxPriorityFeePerGas ? ethers.formatUnits(feeData.maxPriorityFeePerGas, 'gwei') + ' gwei' : 'N/A',
  };
}

export async function estimateTransferGas(
  to: string,
  value: string,
  network: keyof typeof NETWORKS = 'mainnet'
) {
  const provider = getProvider(network);
  
  const gasEstimate = await provider.estimateGas({
    to,
    value: ethers.parseEther(value),
  });
  
  const feeData = await provider.getFeeData();
  const gasCost = gasEstimate * (feeData.gasPrice || 0n);
  
  return {
    gasUnits: gasEstimate.toString(),
    estimatedCost: ethers.formatEther(gasCost) + ' ETH',
  };
}

// ═══════════════════════════════════════════════════════════════════════════
// BLOCK UTILITIES
// ═══════════════════════════════════════════════════════════════════════════

export async function getLatestBlock(network: keyof typeof NETWORKS = 'mainnet') {
  const provider = getProvider(network);
  const block = await provider.getBlock('latest');
  
  if (!block) throw new Error('Could not fetch block');
  
  return {
    number: block.number,
    hash: block.hash,
    timestamp: new Date(block.timestamp * 1000).toISOString(),
    transactions: block.transactions.length,
    gasUsed: block.gasUsed.toString(),
    gasLimit: block.gasLimit.toString(),
    baseFeePerGas: block.baseFeePerGas ? ethers.formatUnits(block.baseFeePerGas, 'gwei') + ' gwei' : 'N/A',
  };
}

export async function getTransaction(txHash: string, network: keyof typeof NETWORKS = 'mainnet') {
  const provider = getProvider(network);
  
  const [tx, receipt] = await Promise.all([
    provider.getTransaction(txHash),
    provider.getTransactionReceipt(txHash),
  ]);
  
  if (!tx) throw new Error('Transaction not found');
  
  return {
    hash: tx.hash,
    from: tx.from,
    to: tx.to,
    value: ethers.formatEther(tx.value) + ' ETH',
    gasPrice: tx.gasPrice ? ethers.formatUnits(tx.gasPrice, 'gwei') + ' gwei' : 'N/A',
    gasLimit: tx.gasLimit.toString(),
    nonce: tx.nonce,
    status: receipt ? (receipt.status === 1 ? 'Success' : 'Failed') : 'Pending',
    gasUsed: receipt ? receipt.gasUsed.toString() : 'N/A',
    blockNumber: receipt?.blockNumber || 'Pending',
  };
}

// ═══════════════════════════════════════════════════════════════════════════
// CONTRACT UTILITIES
// ═══════════════════════════════════════════════════════════════════════════

export async function isContract(address: string, network: keyof typeof NETWORKS = 'mainnet') {
  const provider = getProvider(network);
  const code = await provider.getCode(address);
  return code !== '0x';
}

export function getFunctionSelector(functionSig: string) {
  return ethers.id(functionSig).slice(0, 10);
}

export function decodeCalldata(abi: string[], data: string) {
  const iface = new ethers.Interface(abi);
  return iface.parseTransaction({ data });
}

// ═══════════════════════════════════════════════════════════════════════════
// WALLET UTILITIES
// ═══════════════════════════════════════════════════════════════════════════

export function generateWallet() {
  const wallet = ethers.Wallet.createRandom();
  return {
    address: wallet.address,
    privateKey: wallet.privateKey,
    mnemonic: wallet.mnemonic?.phrase,
  };
}

export function fromMnemonic(mnemonic: string, index: number = 0) {
  const path = `m/44'/60'/0'/0/${index}`;
  const wallet = ethers.HDNodeWallet.fromPhrase(mnemonic, undefined, path);
  return {
    address: wallet.address,
    privateKey: wallet.privateKey,
    path,
  };
}

export function verifySignature(message: string, signature: string) {
  return ethers.verifyMessage(message, signature);
}

// ═══════════════════════════════════════════════════════════════════════════
// ENS UTILITIES
// ═══════════════════════════════════════════════════════════════════════════

export async function resolveENS(name: string) {
  const provider = getProvider('mainnet');
  const address = await provider.resolveName(name);
  return address;
}

export async function lookupAddress(address: string) {
  const provider = getProvider('mainnet');
  const name = await provider.lookupAddress(address);
  return name;
}

// ═══════════════════════════════════════════════════════════════════════════
// CLI
// ═══════════════════════════════════════════════════════════════════════════

async function main() {
  const args = process.argv.slice(2);
  const command = args[0];
  
  console.log('\n🔗 Web3 Utilities\n');
  
  switch (command) {
    case 'balance':
      const addr = args[1];
      const net = (args[2] || 'mainnet') as keyof typeof NETWORKS;
      const bal = await getBalance(addr, net);
      console.log(`Balance of ${addr}:`);
      console.log(`  ${bal.ether} ETH`);
      break;
      
    case 'gas':
      const gasNet = (args[1] || 'mainnet') as keyof typeof NETWORKS;
      const gas = await getGasPrice(gasNet);
      console.log(`Gas prices on ${gasNet}:`);
      console.log(`  Gas Price: ${gas.gasPrice}`);
      console.log(`  Max Fee: ${gas.maxFeePerGas}`);
      console.log(`  Priority Fee: ${gas.maxPriorityFeePerGas}`);
      break;
      
    case 'block':
      const blockNet = (args[1] || 'mainnet') as keyof typeof NETWORKS;
      const block = await getLatestBlock(blockNet);
      console.log(`Latest block on ${blockNet}:`);
      console.log(`  Number: ${block.number}`);
      console.log(`  Time: ${block.timestamp}`);
      console.log(`  Txns: ${block.transactions}`);
      console.log(`  Base Fee: ${block.baseFeePerGas}`);
      break;
      
    case 'wallet':
      const newWallet = generateWallet();
      console.log('New wallet generated:');
      console.log(`  Address: ${newWallet.address}`);
      console.log(`  Private Key: ${newWallet.privateKey}`);
      console.log(`  Mnemonic: ${newWallet.mnemonic}`);
      break;
      
    case 'ens':
      const ensName = args[1];
      const resolved = await resolveENS(ensName);
      console.log(`${ensName} → ${resolved}`);
      break;
      
    case 'token':
      const tokenAddr = args[1];
      const tokenNet = (args[2] || 'mainnet') as keyof typeof NETWORKS;
      const info = await getTokenInfo(tokenAddr, tokenNet);
      console.log(`Token info:`);
      console.log(`  Name: ${info.name}`);
      console.log(`  Symbol: ${info.symbol}`);
      console.log(`  Decimals: ${info.decimals}`);
      console.log(`  Total Supply: ${info.totalSupply}`);
      break;
      
    default:
      console.log('Usage:');
      console.log('  balance <address> [network]');
      console.log('  gas [network]');
      console.log('  block [network]');
      console.log('  wallet');
      console.log('  ens <name>');
      console.log('  token <address> [network]');
      console.log('\nNetworks: mainnet, sepolia, arbitrum, optimism, polygon, base');
  }
}

// Run if called directly
main().catch(console.error);
