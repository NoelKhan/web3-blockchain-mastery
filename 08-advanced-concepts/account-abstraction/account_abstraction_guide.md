# Account Abstraction (ERC-4337)

> Smart contract wallets that change everything

## The Problem with EOAs

```
┌────────────────────────────────────────────────────────────────┐
│              EOA vs SMART CONTRACT WALLET                       │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  EOA (Current)                 Smart Wallet (AA)                │
│  ────────────                  ─────────────────                │
│  • Private key = everything    • Programmable security          │
│  • Lose key = lose funds       • Social recovery                │
│  • Must hold ETH for gas       • Pay gas in any token           │
│  • One signature scheme        • Any signature scheme           │
│  • No batching                 • Batch transactions             │
│  • No automation               • Session keys, automation       │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## ERC-4337 Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                    ERC-4337 FLOW                                │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. User creates UserOperation (not a transaction)              │
│                                                                 │
│  ┌──────────────────────────────────────────────────────┐      │
│  │  UserOperation {                                      │      │
│  │    sender: smartWalletAddress,                       │      │
│  │    nonce: 0,                                          │      │
│  │    callData: encodedFunctionCall,                    │      │
│  │    signature: userSignature,                          │      │
│  │    // Gas fields...                                   │      │
│  │  }                                                    │      │
│  └──────────────────────────────────────────────────────┘      │
│                          │                                      │
│                          ▼                                      │
│  2. Send to Alt Mempool (Bundlers)                             │
│                          │                                      │
│                          ▼                                      │
│  3. Bundler aggregates UserOps into single tx                  │
│                          │                                      │
│                          ▼                                      │
│  4. EntryPoint contract executes all UserOps                   │
│     ┌─────────────────────────────────────────────┐            │
│     │  EntryPoint.handleOps([userOp1, userOp2])   │            │
│     │       │                                      │            │
│     │       ├── Validate userOp1                   │            │
│     │       ├── Execute userOp1                    │            │
│     │       ├── Validate userOp2                   │            │
│     │       └── Execute userOp2                    │            │
│     └─────────────────────────────────────────────┘            │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Smart Wallet Implementation

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@account-abstraction/contracts/core/BaseAccount.sol";
import "@account-abstraction/contracts/core/Helpers.sol";
import "@openzeppelin/contracts/utils/cryptography/ECDSA.sol";
import "@openzeppelin/contracts/proxy/utils/Initializable.sol";

contract SimpleSmartWallet is BaseAccount, Initializable {
    using ECDSA for bytes32;
    
    address public owner;
    IEntryPoint private immutable _entryPoint;
    
    event WalletInitialized(address indexed owner);
    event Executed(address indexed target, uint256 value, bytes data);
    
    modifier onlyOwner() {
        require(msg.sender == owner || msg.sender == address(this), "Not owner");
        _;
    }
    
    constructor(IEntryPoint entryPoint_) {
        _entryPoint = entryPoint_;
        _disableInitializers();
    }
    
    function initialize(address owner_) external initializer {
        owner = owner_;
        emit WalletInitialized(owner_);
    }
    
    function entryPoint() public view override returns (IEntryPoint) {
        return _entryPoint;
    }
    
    // Validate user operation signature
    function _validateSignature(
        PackedUserOperation calldata userOp,
        bytes32 userOpHash
    ) internal view override returns (uint256 validationData) {
        bytes32 hash = userOpHash.toEthSignedMessageHash();
        address signer = hash.recover(userOp.signature);
        
        if (signer != owner) {
            return SIG_VALIDATION_FAILED;
        }
        return 0; // Valid
    }
    
    // Execute a transaction
    function execute(
        address target,
        uint256 value,
        bytes calldata data
    ) external onlyOwner {
        (bool success, bytes memory result) = target.call{value: value}(data);
        if (!success) {
            assembly {
                revert(add(result, 32), mload(result))
            }
        }
        emit Executed(target, value, data);
    }
    
    // Execute batch of transactions
    function executeBatch(
        address[] calldata targets,
        uint256[] calldata values,
        bytes[] calldata datas
    ) external onlyOwner {
        require(
            targets.length == values.length && values.length == datas.length,
            "Length mismatch"
        );
        
        for (uint256 i = 0; i < targets.length; i++) {
            (bool success, bytes memory result) = targets[i].call{value: values[i]}(datas[i]);
            if (!success) {
                assembly {
                    revert(add(result, 32), mload(result))
                }
            }
        }
    }
    
    // Receive ETH
    receive() external payable {}
}
```

## Paymaster (Sponsor Gas)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@account-abstraction/contracts/core/BasePaymaster.sol";

/**
 * @title SimplePaymaster
 * @notice Sponsors gas for approved wallets
 */
contract SimplePaymaster is BasePaymaster {
    mapping(address => bool) public approvedWallets;
    
    constructor(IEntryPoint entryPoint_) BasePaymaster(entryPoint_) {}
    
    function addApprovedWallet(address wallet) external onlyOwner {
        approvedWallets[wallet] = true;
    }
    
    function _validatePaymasterUserOp(
        PackedUserOperation calldata userOp,
        bytes32,
        uint256 maxCost
    ) internal view override returns (bytes memory context, uint256 validationData) {
        // Only sponsor approved wallets
        require(approvedWallets[userOp.sender], "Wallet not approved");
        
        // Check we have enough deposit
        require(
            entryPoint.balanceOf(address(this)) >= maxCost,
            "Insufficient deposit"
        );
        
        return ("", 0);
    }
    
    function _postOp(
        PostOpMode,
        bytes calldata,
        uint256 actualGasCost,
        uint256
    ) internal override {
        // Could charge user in ERC-20 tokens here
        // Or track usage for billing
    }
}
```

## Using Account Abstraction (SDK)

```typescript
import { 
  createSmartAccountClient,
  ENTRYPOINT_ADDRESS_V07 
} from "permissionless";
import { privateKeyToSimpleSmartAccount } from "permissionless/accounts";
import { createPimlicoClient } from "permissionless/clients/pimlico";
import { http, createPublicClient } from "viem";
import { sepolia } from "viem/chains";

async function createAAWallet() {
  const publicClient = createPublicClient({
    transport: http("https://eth-sepolia.g.alchemy.com/v2/KEY"),
    chain: sepolia,
  });
  
  // Create bundler client
  const pimlicoClient = createPimlicoClient({
    transport: http("https://api.pimlico.io/v2/sepolia/rpc?apikey=KEY"),
    entryPoint: {
      address: ENTRYPOINT_ADDRESS_V07,
      version: "0.7",
    },
  });
  
  // Create smart account
  const account = await privateKeyToSimpleSmartAccount(publicClient, {
    privateKey: "0x...",
    entryPoint: ENTRYPOINT_ADDRESS_V07,
  });
  
  // Create smart account client
  const smartAccountClient = createSmartAccountClient({
    account,
    entryPoint: ENTRYPOINT_ADDRESS_V07,
    chain: sepolia,
    bundlerTransport: http("https://api.pimlico.io/v2/sepolia/rpc?apikey=KEY"),
    middleware: {
      gasPrice: async () => (await pimlicoClient.getUserOperationGasPrice()).fast,
    },
  });
  
  console.log("Smart wallet address:", account.address);
  
  // Send a transaction (gas sponsored or paid by wallet)
  const txHash = await smartAccountClient.sendTransaction({
    to: "0xRecipient...",
    value: parseEther("0.1"),
    data: "0x",
  });
  
  console.log("Transaction hash:", txHash);
}

// Batch transactions
async function batchTransactions(client: any) {
  const txHash = await client.sendTransactions({
    transactions: [
      {
        to: "0xToken1...",
        data: encodeApprove("0xSpender", MaxUint256),
      },
      {
        to: "0xSpender...",
        data: encodeSwap(...),
      },
    ],
  });
}
```

## Key Benefits

```
┌────────────────────────────────────────────────────────────────┐
│                  ACCOUNT ABSTRACTION BENEFITS                   │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1. GAS ABSTRACTION                                             │
│     • Pay gas in USDC, DAI, or any ERC-20                      │
│     • Sponsored transactions (app pays gas)                    │
│     • Users don't need ETH to start                            │
│                                                                 │
│  2. SIGNATURE ABSTRACTION                                       │
│     • Passkeys (Face ID, fingerprint)                          │
│     • Multi-sig                                                 │
│     • Social login (Google, Apple)                             │
│     • Hardware security keys                                    │
│                                                                 │
│  3. TRANSACTION BATCHING                                        │
│     • Approve + swap in one click                              │
│     • Multiple actions atomically                              │
│     • Better UX                                                 │
│                                                                 │
│  4. RECOVERY                                                    │
│     • Social recovery (trusted friends)                        │
│     • Time-locked recovery                                     │
│     • Guardian system                                           │
│                                                                 │
│  5. SESSION KEYS                                                │
│     • Temporary keys with limits                               │
│     • Gaming: approve moves without signing each               │
│     • Subscriptions                                             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Providers

| Provider | Type | Features |
|----------|------|----------|
| Pimlico | Bundler + Paymaster | Full stack, good docs |
| Stackup | Bundler | Open source |
| Alchemy | Bundler + Paymaster | Enterprise |
| Biconomy | SDK + Bundler | Developer friendly |
| Safe | Smart Wallet | Battle-tested multi-sig |
| ZeroDev | SDK | Kernel wallet |

## Resources

- [ERC-4337 Spec](https://eips.ethereum.org/EIPS/eip-4337)
- [Viem AA](https://viem.sh/account-abstraction)
- [Pimlico Docs](https://docs.pimlico.io/)
