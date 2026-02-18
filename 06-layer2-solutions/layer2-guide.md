# Layer 2 Solutions: Optimistic & ZK Rollups Complete Guide

## Table of Contents

- [Introduction to Layer 2 Scaling](#introduction-to-layer-2-scaling)
- [L2 Architecture](#l2-architecture)
- [Optimistic Rollups](#optimistic-rollups)
- [Optimism](#optimism)
- [Arbitrum](#arbitrum)
- [ZK Rollups](#zk-rollups)
- [zkSync](#zksync)
- [StarkNet](#starknet)
- [Polygon zkEVM](#polygon-zkevm)
- [Bridge Development](#bridge-development)
- [Cross-L2 Communication](#cross-l2-communication)
- [Deployment Differences](#deployment-differences)
- [Migration Strategies](#migration-strategies)
- [Performance Comparison](#performance-comparison)
- [Security Considerations](#security-considerations)

---

## Introduction to Layer 2 Scaling

### The Scaling Problem

**Ethereum Mainnet Limitations:**
- **Throughput**: ~15 TPS (transactions per second)
- **Cost**: $5-$50+ per transaction
- **Confirmation**: 12-15 seconds per block
- **Finality**: ~15 minutes

**L2 Benefits:**
- **Higher throughput**: 2,000-10,000+ TPS
- **Lower costs**: $0.01-$0.50 per transaction
- **Faster confirmation**: Sub-second to 2 seconds
- **Maintains security**: Inherits Ethereum security

### Scaling Solutions Landscape

```
Layer 2 Solutions
├── Rollups
│   ├── Optimistic Rollups
│   │   ├── Optimism
│   │   ├── Arbitrum
│   │   └── Boba Network
│   └── ZK Rollups
│       ├── zkSync Era
│       ├── StarkNet
│       ├── Polygon zkEVM
│       └── Scroll
├── State Channels
│   └── Lightning Network style
├── Plasma
│   └── Polygon (Matic)
└── Sidechains
    ├── Polygon PoS
    └── xDai/Gnosis Chain
```

---

## L2 Architecture

### Common Components

```
┌─────────────────────────────────────┐
│         User Application            │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│         L2 Node / Sequencer         │
│  - Execute transactions             │
│  - Batch transactions               │
│  - Generate state roots             │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Ethereum Mainnet (L1)          │
│  - Store transaction data           │
│  - Verify proofs                    │
│  - Handle disputes                  │
│  - Manage bridges                   │
└─────────────────────────────────────┘
```

### Data Availability

**Where transaction data is stored:**

1. **On-chain (rollups)**

   - All transaction data posted to L1
   - Full security inheritance
   - Higher cost

2. **Off-chain (validiums)**

   - Data stored off-chain
   - Lower cost
   - Reduced security

---

## Optimistic Rollups

### How Optimistic Rollups Work

```
1. Transaction Execution
   - Users submit transactions to L2
   - Sequencer executes transactions
   - State updates computed off-chain

2. Batch Submission
   - Sequencer batches transactions
   - Posts batched data to L1
   - Assumes transactions are valid ("optimistic")

3. Challenge Period
   - ~7 day window for challenges
   - Anyone can submit fraud proof
   - Invalid batches rejected

4. Finalization
   - After challenge period
   - State root finalized on L1
   - Withdrawals enabled
```

### Fraud Proofs

```solidity
// Simplified fraud proof concept
contract OptimisticRollup {
    struct StateRoot {
        bytes32 root;
        uint256 timestamp;
        uint256 blockNumber;
        bool finalized;
    }
    
    StateRoot[] public stateRoots;
    uint256 public constant CHALLENGE_PERIOD = 7 days;
    
    // Sequencer submits state root
    function submitStateRoot(bytes32 root) external {
        stateRoots.push(StateRoot({
            root: root,
            timestamp: block.timestamp,
            blockNumber: block.number,
            finalized: false
        }));
    }
    
    // Challenge invalid state root
    function challengeStateRoot(
        uint256 index,
        bytes memory fraudProof
    ) external {
        StateRoot storage stateRoot = stateRoots[index];
        require(!stateRoot.finalized, "Already finalized");
        require(
            block.timestamp < stateRoot.timestamp + CHALLENGE_PERIOD,
            "Challenge period ended"
        );
        
        // Verify fraud proof
        if (verifyFraudProof(fraudProof, stateRoot.root)) {
            // Rollback invalid state
            delete stateRoots[index];
            // Slash sequencer bond
            // ...
        }
    }
    
    // Finalize state root after challenge period
    function finalizeStateRoot(uint256 index) external {
        StateRoot storage stateRoot = stateRoots[index];
        require(!stateRoot.finalized, "Already finalized");
        require(
            block.timestamp >= stateRoot.timestamp + CHALLENGE_PERIOD,
            "Challenge period not ended"
        );
        
        stateRoot.finalized = true;
    }
    
    function verifyFraudProof(bytes memory proof, bytes32 root) 
        internal 
        pure 
        returns (bool) 
    {
        // Verification logic
        return false;
    }
}
```

---

## Optimism

### Optimism Overview

**Key Features:**
- EVM equivalent (not just compatible)
- OVM 2.0 (identical to EVM)
- 7-day withdrawal period
- Bedrock upgrade improved performance

### Deploying to Optimism

**Hardhat Configuration:**

```javascript
// hardhat.config.js
require("@nomiclabs/hardhat-ethers");

module.exports = {
    solidity: "0.8.20",
    networks: {
        optimismMainnet: {
            url: "https://mainnet.optimism.io",
            chainId: 10,
            accounts: [process.env.PRIVATE_KEY]
        },
        optimismGoerli: {
            url: "https://goerli.optimism.io",
            chainId: 420,
            accounts: [process.env.PRIVATE_KEY]
        }
    },
    etherscan: {
        apiKey: {
            optimisticEthereum: process.env.OPTIMISM_ETHERSCAN_API_KEY,
            optimisticGoerli: process.env.OPTIMISM_ETHERSCAN_API_KEY
        },
        customChains: [
            {
                network: "optimisticGoerli",
                chainId: 420,
                urls: {
                    apiURL: "https://api-goerli-optimism.etherscan.io/api",
                    browserURL: "https://goerli-optimism.etherscan.io"
                }
            }
        ]
    }
};
```

**Deploy Script:**

```javascript
// scripts/deploy-optimism.js
const { ethers } = require("hardhat");

async function main() {
    console.log("Deploying to Optimism...");

    const MyContract = await ethers.getContractFactory("MyContract");
    
    // Deploy with gas estimation
    const gasPrice = await ethers.provider.getGasPrice();
    console.log("Gas price:", ethers.formatUnits(gasPrice, "gwei"), "gwei");
    
    const contract = await MyContract.deploy({
        gasPrice: gasPrice,
        // Optimism uses same gas mechanics as Ethereum
    });
    
    await contract.deployed();
    console.log("Contract deployed to:", contract.address);
    
    // Verify on Etherscan
    console.log("Verifying contract...");
    await hre.run("verify:verify", {
        address: contract.address,
        constructorArguments: [],
    });
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });
```

### Optimism Bridge

```javascript
// Bridge ETH from L1 to Optimism
import { CrossChainMessenger } from '@eth-optimism/sdk';
import { ethers } from 'ethers';

const l1Provider = new ethers.JsonRpcProvider('https://mainnet.infura.io/v3/...');
const l2Provider = new ethers.JsonRpcProvider('https://mainnet.optimism.io');

const l1Signer = new ethers.Wallet(privateKey, l1Provider);
const l2Signer = new ethers.Wallet(privateKey, l2Provider);

const messenger = new CrossChainMessenger({
    l1ChainId: 1,
    l2ChainId: 10,
    l1SignerOrProvider: l1Signer,
    l2SignerOrProvider: l2Signer,
});

// Deposit ETH to L2
async function depositETH(amount) {
    const tx = await messenger.depositETH(ethers.parseEther(amount));
    console.log('Deposit transaction:', tx.hash);
    
    await tx.wait();
    console.log('Waiting for L2 confirmation...');
    
    await messenger.waitForMessageStatus(tx.hash, 'RELAYED');
    console.log('Deposit complete!');
}

// Withdraw ETH to L1
async function withdrawETH(amount) {
    // Initiate withdrawal on L2
    const tx = await messenger.withdrawETH(ethers.parseEther(amount));
    console.log('Withdrawal initiated:', tx.hash);
    
    await tx.wait();
    console.log('Waiting for state root...');
    
    // Wait for state root to be published (few minutes)
    await messenger.waitForMessageStatus(tx.hash, 'READY_TO_PROVE');
    
    // Prove withdrawal
    const proveTx = await messenger.proveMessage(tx.hash);
    await proveTx.wait();
    console.log('Withdrawal proven');
    
    // Wait for challenge period (7 days)
    await messenger.waitForMessageStatus(tx.hash, 'READY_FOR_RELAY');
    
    // Finalize withdrawal
    const finalizeTx = await messenger.finalizeMessage(tx.hash);
    await finalizeTx.wait();
    console.log('Withdrawal complete!');
}

// Bridge ERC20 tokens
async function bridgeToken(tokenAddress, amount) {
    const tx = await messenger.depositERC20(
        tokenAddress, // L1 token
        await messenger.l2Bridge.address, // L2 bridge
        ethers.parseEther(amount)
    );
    
    await tx.wait();
    await messenger.waitForMessageStatus(tx.hash, 'RELAYED');
    console.log('Token bridged!');
}
```

---

## Arbitrum

### Arbitrum Overview

**Key Features:**
- EVM compatible
- Multi-round fraud proofs
- Lower gas costs than Optimism
- Arbitrum One (mainnet) and Nova (gaming/social)

### Deploying to Arbitrum

**Hardhat Configuration:**

```javascript
// hardhat.config.js
module.exports = {
    solidity: "0.8.20",
    networks: {
        arbitrumOne: {
            url: "https://arb1.arbitrum.io/rpc",
            chainId: 42161,
            accounts: [process.env.PRIVATE_KEY]
        },
        arbitrumGoerli: {
            url: "https://goerli-rollup.arbitrum.io/rpc",
            chainId: 421613,
            accounts: [process.env.PRIVATE_KEY]
        },
        arbitrumNova: {
            url: "https://nova.arbitrum.io/rpc",
            chainId: 42170,
            accounts: [process.env.PRIVATE_KEY]
        }
    }
};
```

### Arbitrum-Specific Features

**Retryable Tickets (L1→L2):**

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IArbInbox {
    function createRetryableTicket(
        address to,
        uint256 l2CallValue,
        uint256 maxSubmissionCost,
        address excessFeeRefundAddress,
        address callValueRefundAddress,
        uint256 gasLimit,
        uint256 maxFeePerGas,
        bytes calldata data
    ) external payable returns (uint256);
}

contract L1ToL2Messenger {
    IArbInbox public inbox;
    
    constructor(address _inbox) {
        inbox = IArbInbox(_inbox);
    }
    
    function sendMessageToL2(
        address target,
        bytes calldata data,
        uint256 maxSubmissionCost,
        uint256 gasLimit,
        uint256 maxFeePerGas
    ) external payable {
        inbox.createRetryableTicket{value: msg.value}(
            target,
            0, // l2CallValue
            maxSubmissionCost,
            msg.sender, // refund address
            msg.sender, // refund address
            gasLimit,
            maxFeePerGas,
            data
        );
    }
}
```

**L2→L1 Messages:**

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

interface IArbSys {
    function sendTxToL1(address destination, bytes calldata data)
        external
        payable
        returns (uint256);
}

contract L2ToL1Messenger {
    IArbSys constant arbSys = IArbSys(address(100));
    
    function sendMessageToL1(address target, bytes calldata data) 
        external 
        payable 
        returns (uint256) 
    {
        return arbSys.sendTxToL1(target, data);
    }
}
```

### Arbitrum Bridge

```javascript
import { Bridge } from 'arb-ts';
import { ethers } from 'ethers';

const l1Provider = new ethers.JsonRpcProvider('https://mainnet.infura.io/v3/...');
const l2Provider = new ethers.JsonRpcProvider('https://arb1.arbitrum.io/rpc');

const l1Signer = new ethers.Wallet(privateKey, l1Provider);
const l2Signer = new ethers.Wallet(privateKey, l2Provider);

const bridge = await Bridge.init(l1Signer, l2Signer);

// Deposit ETH
async function depositETH(amount) {
    const tx = await bridge.depositETH(ethers.parseEther(amount));
    const receipt = await tx.wait();
    
    console.log('Deposit initiated:', receipt.transactionHash);
    
    // Wait for L2 confirmation (~10 minutes)
    const l2Receipt = await receipt.waitForL2(l2Provider);
    console.log('Deposit confirmed on L2:', l2Receipt.transactionHash);
}

// Withdraw ETH
async function withdrawETH(amount) {
    const tx = await bridge.withdrawETH(ethers.parseEther(amount));
    const receipt = await tx.wait();
    
    console.log('Withdrawal initiated:', receipt.transactionHash);
    
    // Wait for dispute period (~1 week)
    // Then claim on L1
}
```

---

## ZK Rollups

### How ZK Rollups Work

```
1. Transaction Execution
   - Users submit transactions to L2
   - Operator executes transactions
   - State updates computed off-chain

2. Proof Generation
   - Operator generates zero-knowledge proof
   - Proof attests to validity of state transition
   - No fraud proof needed

3. Verification
   - Proof posted to L1
   - Smart contract verifies proof
   - State immediately finalized

4. Fast Finality
   - No challenge period needed
   - Withdrawals available immediately
   - Higher security guarantees
```

### ZK-SNARKs vs ZK-STARKs

| Feature | SNARKs | STARKs |
|---------|--------|--------|
| Proof Size | Small (~200 bytes) | Large (~100KB) |
| Verification Time | Fast | Fast |
| Trusted Setup | Required | Not required |
| Quantum Resistant | No | Yes |
| Complexity | High | Very high |
| Examples | zkSync, Polygon zkEVM | StarkNet |

---

## zkSync

### zkSync Era Overview

**Key Features:**
- zkEVM compatible
- Account abstraction native
- Fast finality (~15 minutes)
- Low gas costs

### Deploying to zkSync

**Install zkSync CLI:**

```bash
npm install -g @matterlabs/hardhat-zksync-solc
npm install -g @matterlabs/hardhat-zksync-deploy
```

**Hardhat Configuration:**

```javascript
// hardhat.config.js
require("@matterlabs/hardhat-zksync-deploy");
require("@matterlabs/hardhat-zksync-solc");

module.exports = {
    zksolc: {
        version: "1.3.13",
        compilerSource: "binary",
        settings: {}
    },
    solidity: {
        version: "0.8.20"
    },
    networks: {
        zkSyncMainnet: {
            url: "https://mainnet.era.zksync.io",
            ethNetwork: "mainnet",
            zksync: true,
            verifyURL: "https://zksync2-mainnet-explorer.zksync.io/contract_verification"
        },
        zkSyncTestnet: {
            url: "https://testnet.era.zksync.dev",
            ethNetwork: "goerli",
            zksync: true,
            verifyURL: "https://zksync2-testnet-explorer.zksync.dev/contract_verification"
        }
    }
};
```

**Deploy Script:**

```javascript
// deploy/deploy-zksync.js
const { Deployer } = require("@matterlabs/hardhat-zksync-deploy");
const { Wallet } = require("zksync-web3");

async function main() {
    const wallet = new Wallet(process.env.PRIVATE_KEY);
    const deployer = new Deployer(hre, wallet);
    
    const artifact = await deployer.loadArtifact("MyContract");
    
    const contract = await deployer.deploy(artifact, []);
    console.log("Contract deployed to:", contract.address);
    
    // Verify
    await hre.run("verify:verify", {
        address: contract.address,
        constructorArguments: []
    });
}

main()
    .then(() => process.exit(0))
    .catch((error) => {
        console.error(error);
        process.exit(1);
    });
```

### zkSync-Specific Features

**Account Abstraction:**

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@matterlabs/zksync-contracts/l2/system-contracts/interfaces/IAccount.sol";
import "@matterlabs/zksync-contracts/l2/system-contracts/libraries/TransactionHelper.sol";

contract CustomAccount is IAccount {
    using TransactionHelper for Transaction;
    
    address public owner;
    
    constructor(address _owner) {
        owner = _owner;
    }
    
    function validateTransaction(
        bytes32,
        bytes32,
        Transaction calldata _transaction
    ) external payable override returns (bytes4 magic) {
        // Custom validation logic
        if (_transaction.from == uint256(uint160(owner))) {
            magic = ACCOUNT_VALIDATION_SUCCESS_MAGIC;
        } else {
            magic = bytes4(0);
        }
    }
    
    function executeTransaction(
        bytes32,
        bytes32,
        Transaction calldata _transaction
    ) external payable override {
        // Execute transaction
        address to = address(uint160(_transaction.to));
        uint256 value = _transaction.value;
        bytes memory data = _transaction.data;
        
        (bool success, ) = to.call{value: value}(data);
        require(success, "Execution failed");
    }
    
    function payForTransaction(
        bytes32,
        bytes32,
        Transaction calldata _transaction
    ) external payable override {
        // Pay for transaction
        bool success = _transaction.payToTheBootloader();
        require(success, "Payment failed");
    }
    
    function prepareForPaymaster(
        bytes32,
        bytes32,
        Transaction calldata
    ) external payable override {
        // Prepare for paymaster (optional)
    }
}
```

**Paymaster (Gasless Transactions):**

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@matterlabs/zksync-contracts/l2/system-contracts/interfaces/IPaymaster.sol";

contract MyPaymaster is IPaymaster {
    function validateAndPayForPaymasterTransaction(
        bytes32,
        bytes32,
        Transaction calldata _transaction
    ) external payable override returns (bytes4 magic, bytes memory context) {
        // Validation logic
        // For example: check if user is whitelisted
        
        // Pay for transaction
        uint256 requiredETH = _transaction.gasLimit * _transaction.maxFeePerGas;
        (bool success, ) = address(BOOTLOADER_FORMAL_ADDRESS).call{value: requiredETH}("");
        require(success, "Payment failed");
        
        magic = PAYMASTER_VALIDATION_SUCCESS_MAGIC;
    }
    
    function postTransaction(
        bytes calldata _context,
        Transaction calldata _transaction,
        bytes32,
        bytes32,
        ExecutionResult _txResult,
        uint256 _maxRefundedGas
    ) external payable override {
        // Post-transaction logic (optional)
        // For example: refund unused gas
    }
}
```

---

## StarkNet

### StarkNet Overview

**Key Features:**
- Uses Cairo language (not Solidity)
- STARK proofs (quantum-resistant)
- No trusted setup
- Very low costs

### Cairo Smart Contract

```cairo
// counter.cairo
#[starknet::interface]
trait ICounter<TContractState> {
    fn get_counter(self: @TContractState) -> u32;
    fn increase_counter(ref self: TContractState);
}

#[starknet::contract]
mod Counter {
    use starknet::get_caller_address;
    use starknet::ContractAddress;

    #[storage]
    struct Storage {
        counter: u32,
        owner: ContractAddress,
    }

    #[constructor]
    fn constructor(ref self: ContractState, initial_counter: u32, owner: ContractAddress) {
        self.counter.write(initial_counter);
        self.owner.write(owner);
    }

    #[abi(embed_v0)]
    impl Counter of super::ICounter<ContractState> {
        fn get_counter(self: @ContractState) -> u32 {
            self.counter.read()
        }

        fn increase_counter(ref self: ContractState) {
            let current = self.counter.read();
            self.counter.write(current + 1);
        }
    }
}
```

### Deploying to StarkNet

```bash
# Install Scarb (Cairo package manager)
curl --proto '=https' --tlsv1.2 -sSf https://docs.swmansion.com/scarb/install.sh | sh

# Create new project
scarb new my_project
cd my_project

# Build
scarb build

# Deploy with Starkli
starkli declare target/dev/my_project_Counter.sierra.json \
    --rpc https://starknet-mainnet.public.blastapi.io \
    --account ~/.starkli-wallets/deployer/account.json \
    --keystore ~/.starkli-wallets/deployer/keystore.json
```

---

## Polygon zkEVM

### Polygon zkEVM Overview

**Key Features:**
- EVM equivalent
- Type 2 zkEVM
- Ethereum opcodes compatibility
- Polygon ecosystem integration

**Hardhat Configuration:**

```javascript
module.exports = {
    solidity: "0.8.20",
    networks: {
        polygonZkEVM: {
            url: "https://zkevm-rpc.com",
            chainId: 1101,
            accounts: [process.env.PRIVATE_KEY]
        },
        polygonZkEVMTestnet: {
            url: "https://rpc.public.zkevm-test.net",
            chainId: 1442,
            accounts: [process.env.PRIVATE_KEY]
        }
    }
};
```

**No code changes needed - fully EVM compatible!**

---

## Bridge Development

### Generic L1↔L2 Bridge

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/security/ReentrancyGuard.sol";

// L1 Bridge Contract
contract L1Bridge is ReentrancyGuard {
    address public l2Bridge;
    mapping(address => uint256) public deposits;
    
    event Deposited(address indexed user, address indexed token, uint256 amount);
    event WithdrawalFinalized(address indexed user, address indexed token, uint256 amount);
    
    constructor(address _l2Bridge) {
        l2Bridge = _l2Bridge;
    }
    
    function deposit(address token, uint256 amount) external nonReentrant {
        require(amount > 0, "Amount must be > 0");
        
        // Transfer tokens to bridge
        IERC20(token).transferFrom(msg.sender, address(this), amount);
        
        deposits[msg.sender] += amount;
        
        // Send message to L2 (implementation depends on L2)
        // sendMessageToL2(msg.sender, token, amount);
        
        emit Deposited(msg.sender, token, amount);
    }
    
    function finalizeWithdrawal(
        address user,
        address token,
        uint256 amount,
        bytes memory proof
    ) external nonReentrant {
        // Verify withdrawal proof from L2
        require(verifyWithdrawalProof(user, token, amount, proof), "Invalid proof");
        
        // Transfer tokens back to user
        IERC20(token).transfer(user, amount);
        
        emit WithdrawalFinalized(user, token, amount);
    }
    
    function verifyWithdrawalProof(
        address,
        address,
        uint256,
        bytes memory
    ) internal pure returns (bool) {
        // Proof verification logic
        return true;
    }
}

// L2 Bridge Contract
contract L2Bridge is ReentrancyGuard {
    address public l1Bridge;
    mapping(address => mapping(address => uint256)) public balances;
    
    event DepositFinalized(address indexed user, address indexed token, uint256 amount);
    event WithdrawalInitiated(address indexed user, address indexed token, uint256 amount);
    
    constructor(address _l1Bridge) {
        l1Bridge = _l1Bridge;
    }
    
    function finalizeDeposit(
        address user,
        address token,
        uint256 amount
    ) external {
        // Verify message from L1
        // require(msg.sender == L1_MESSENGER, "Only L1 messenger");
        
        balances[user][token] += amount;
        
        emit DepositFinalized(user, token, amount);
    }
    
    function withdraw(address token, uint256 amount) external nonReentrant {
        require(balances[msg.sender][token] >= amount, "Insufficient balance");
        
        balances[msg.sender][token] -= amount;
        
        // Send withdrawal message to L1
        // sendMessageToL1(msg.sender, token, amount);
        
        emit WithdrawalInitiated(msg.sender, token, amount);
    }
}
```

---

## Cross-L2 Communication

### Hop Protocol Pattern

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract HopBridge {
    mapping(uint256 => address) public chainBridges;
    mapping(bytes32 => bool) public processedTransfers;
    
    event TransferSent(
        bytes32 indexed transferId,
        uint256 destinationChainId,
        address indexed recipient,
        uint256 amount
    );
    
    event TransferReceived(
        bytes32 indexed transferId,
        uint256 sourceChainId,
        address indexed recipient,
        uint256 amount
    );
    
    function sendToChain(
        uint256 destinationChainId,
        address recipient,
        uint256 amount
    ) external payable {
        require(chainBridges[destinationChainId] != address(0), "Chain not supported");
        
        bytes32 transferId = keccak256(abi.encodePacked(
            block.chainid,
            destinationChainId,
            msg.sender,
            recipient,
            amount,
            block.timestamp
        ));
        
        // Lock funds
        // (implementation depends on token type)
        
        emit TransferSent(transferId, destinationChainId, recipient, amount);
    }
    
    function receiveFromChain(
        bytes32 transferId,
        uint256 sourceChainId,
        address recipient,
        uint256 amount,
        bytes memory proof
    ) external {
        require(!processedTransfers[transferId], "Already processed");
        require(verifyTransferProof(transferId, sourceChainId, proof), "Invalid proof");
        
        processedTransfers[transferId] = true;
        
        // Release funds to recipient
        // (implementation depends on token type)
        
        emit TransferReceived(transferId, sourceChainId, recipient, amount);
    }
    
    function verifyTransferProof(
        bytes32,
        uint256,
        bytes memory
    ) internal pure returns (bool) {
        // Proof verification
        return true;
    }
}
```

---

## Deployment Differences

### Key Differences by L2

```javascript
// Deployment checklist for different L2s

const deploymentGuide = {
    Optimism: {
        codeChanges: "None - EVM equivalent",
        gasToken: "ETH",
        gasPrice: "Use L1 provider gas price",
        specialFeatures: ["Cross-chain messaging"],
        estimatedCost: "Very low"
    },
    
    Arbitrum: {
        codeChanges: "None - EVM compatible",
        gasToken: "ETH",
        gasPrice: "Use Arbitrum gas price",
        specialFeatures: ["Retryable tickets", "L2 to L1 messages"],
        estimatedCost: "Very low"
    },
    
    zkSync: {
        codeChanges: "Account abstraction consideration",
        gasToken: "ETH",
        gasPrice: "Use zkSync gas price",
        specialFeatures: ["Account abstraction", "Paymasters"],
        estimatedCost: "Low",
        compiler: "zksolc"
    },
    
    StarkNet: {
        codeChanges: "Rewrite in Cairo",
        gasToken: "ETH",
        gasPrice: "STRK for gas (transitioning)",
        specialFeatures: ["Cairo language", "Native account abstraction"],
        estimatedCost: "Very low",
        compiler: "Cairo compiler"
    },
    
    PolygonZkEVM: {
        codeChanges: "None - EVM equivalent",
        gasToken: "ETH",
        gasPrice: "Use Polygon zkEVM gas price",
        specialFeatures: ["Full EVM opcodes"],
        estimatedCost: "Very low"
    }
};
```

### Contract Verification

```javascript
// Verify on different L2 explorers

async function verifyContract(network, address, args) {
    const verificationAPIs = {
        optimism: "https://api-optimistic.etherscan.io/api",
        arbitrum: "https://api.arbiscan.io/api",
        zkSync: "https://zksync2-mainnet-explorer.zksync.io/contract_verification",
        polygonZkEVM: "https://api-zkevm.polygonscan.com/api"
    };
    
    await hre.run("verify:verify", {
        address: address,
        constructorArguments: args,
        network: network
    });
}
```

---

## Migration Strategies

### Migrating from L1 to L2

```
Phase 1: Assessment
├─ Analyze contract dependencies
├─ Identify L1-specific features
├─ Estimate gas savings
└─ Choose target L2

Phase 2: Preparation
├─ Setup L2 development environment
├─ Modify contracts if needed
├─ Write migration tests
└─ Deploy to L2 testnet

Phase 3: Bridge Setup
├─ Deploy bridge contracts
├─ Setup token mappings
├─ Test bridge functionality
└─ Audit bridge security

Phase 4: Migration
├─ Deploy contracts to L2 mainnet
├─ Migrate state data
├─ Setup monitoring
└─ Update frontend

Phase 5: Transition
├─ Run L1 and L2 in parallel
├─ Gradually migrate users
├─ Monitor for issues
└─ Deprecate L1 (optional)
```

### State Migration Script

```javascript
// scripts/migrate-state.js
const { ethers } = require("hardhat");

async function migrateState(l1Contract, l2Contract) {
    console.log("Starting state migration...");
    
    // Get all state from L1
    const totalSupply = await l1Contract.totalSupply();
    const holders = []; // Get list of holders
    
    // Batch migrate in chunks
    const BATCH_SIZE = 100;
    for (let i = 0; i < holders.length; i += BATCH_SIZE) {
        const batch = holders.slice(i, i + BATCH_SIZE);
        const balances = await Promise.all(
            batch.map(holder => l1Contract.balanceOf(holder))
        );
        
        // Migrate to L2
        const tx = await l2Contract.migrateBatch(batch, balances);
        await tx.wait();
        
        console.log(`Migrated ${i + batch.length}/${holders.length}`);
    }
    
    console.log("Migration complete!");
}
```

---

## Performance Comparison

### Throughput

| Network | TPS | Block Time | Finality |
|---------|-----|------------|----------|
| Ethereum | ~15 | 12s | ~15 min |
| Optimism | ~2,000 | 2s | 7 days* |
| Arbitrum | ~4,000 | 0.25s | 7 days* |
| zkSync Era | ~2,000 | ~10s | ~15 min |
| StarkNet | ~10,000+ | ~10s | ~12 hours |
| Polygon zkEVM | ~2,000 | ~10s | ~15 min |

*Challenge period for withdrawals; transactions finalize immediately on L2

### Cost Comparison

**Typical ERC20 Transfer:**

```
Ethereum L1:  $5-50
Optimism:     $0.10-0.50
Arbitrum:     $0.05-0.30
zkSync:       $0.05-0.20
StarkNet:     $0.01-0.10
Polygon zkEVM: $0.05-0.20
```

---

## Security Considerations

### L2-Specific Risks

```
Optimistic Rollups:
├─ 7-day withdrawal delay
├─ Sequencer centralization
├─ Fraud proof complexity
└─ State root challenges

ZK Rollups:
├─ Prover complexity
├─ Circuit bugs
├─ Trusted setup (SNARKs only)
└─ Sequencer centralization

All L2s:
├─ Bridge vulnerabilities
├─ L1 data availability
├─ Upgrade risks
└─ Cross-chain replay
```

### Security Best Practices

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract SecureL2Contract {
    // ✅ Use chain ID to prevent replay attacks
    uint256 public immutable CHAIN_ID;
    
    constructor() {
        CHAIN_ID = block.chainid;
    }
    
    function verifySignature(
        bytes32 hash,
        bytes memory signature
    ) internal view returns (address) {
        // Include chain ID in hash
        bytes32 ethSignedHash = keccak256(abi.encodePacked(
            "\x19Ethereum Signed Message:\n32",
            keccak256(abi.encodePacked(hash, CHAIN_ID))
        ));
        
        // Verify signature
        // ...
        return address(0);
    }
    
    // ✅ Handle L1→L2 message verification
    function processL1Message(bytes memory message, bytes memory proof) 
        external 
    {
        require(verifyL1Message(message, proof), "Invalid L1 message");
        // Process message
    }
    
    function verifyL1Message(bytes memory, bytes memory) 
        internal 
        pure 
        returns (bool) 
    {
        // Verify message came from L1
        return true;
    }
}
```

---

## Summary

### Choosing an L2

**Choose Optimism if:**
- Need maximum EVM equivalence
- Building DeFi protocols
- Want mature ecosystem

**Choose Arbitrum if:**
- Need lowest gas costs
- Building gaming/NFT projects
- Want fastest transactions

**Choose zkSync if:**
- Want fast finality
- Need account abstraction
- Building wallets/AA dApps

**Choose StarkNet if:**
- Need highest throughput
- Want quantum resistance
- Building complex applications

**Choose Polygon zkEVM if:**
- Want EVM equivalence + ZK
- Need Polygon ecosystem
- Building cross-chain apps

### Development Checklist

```
[ ] Choose target L2(s)
[ ] Setup development environment
[ ] Deploy contracts to testnet
[ ] Test thoroughly
[ ] Implement bridge (if needed)
[ ] Optimize gas usage
[ ] Add L2-specific features
[ ] Security audit
[ ] Deploy to mainnet
[ ] Monitor and maintain
```

### Resources

- **Optimism**: https://docs.optimism.io
- **Arbitrum**: https://docs.arbitrum.io
- **zkSync**: https://era.zksync.io/docs
- **StarkNet**: https://docs.starknet.io
- **Polygon zkEVM**: https://docs.polygon.technology/zkEVM
- **L2BEAT**: https://l2beat.com (L2 comparison)

---

*Layer 2 solutions provide the scalability Ethereum needs while maintaining security. Choose the right L2 for your use case.*
