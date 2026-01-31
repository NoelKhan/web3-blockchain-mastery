# Cross-Chain Development

> Building applications across multiple blockchains

## Why Cross-Chain?

- Access liquidity on multiple chains
- Reach users on different ecosystems
- Optimize for speed, cost, and security
- Avoid single-chain dependency

```
┌────────────────────────────────────────────────────────────────┐
│                   CROSS-CHAIN LANDSCAPE                         │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Ethereum ◄───────► Arbitrum                                   │
│     │                   ▲                                       │
│     │                   │                                       │
│     ▼                   │                                       │
│  Polygon ◄──────────────┼───────► Optimism                     │
│     │                   │             │                         │
│     │                   │             │                         │
│     ▼                   ▼             ▼                         │
│  BSC ◄────────────► Base ◄───────► Avalanche                  │
│                                                                 │
│  Bridges & Messaging Protocols Connect Them All                │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Cross-Chain Messaging

### Chainlink CCIP

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@chainlink/contracts-ccip/src/v0.8/interfaces/IRouterClient.sol";
import "@chainlink/contracts-ccip/src/v0.8/libraries/Client.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract CrossChainSender {
    IRouterClient public router;
    IERC20 public linkToken;
    
    constructor(address _router, address _link) {
        router = IRouterClient(_router);
        linkToken = IERC20(_link);
    }
    
    function sendMessage(
        uint64 destinationChainSelector,
        address receiver,
        string calldata message
    ) external returns (bytes32 messageId) {
        // Build message
        Client.EVM2AnyMessage memory evm2AnyMessage = Client.EVM2AnyMessage({
            receiver: abi.encode(receiver),
            data: abi.encode(message),
            tokenAmounts: new Client.EVMTokenAmount[](0),
            extraArgs: Client._argsToBytes(
                Client.EVMExtraArgsV1({gasLimit: 200_000})
            ),
            feeToken: address(linkToken)
        });
        
        // Get fee
        uint256 fees = router.getFee(destinationChainSelector, evm2AnyMessage);
        
        // Approve and send
        linkToken.approve(address(router), fees);
        
        messageId = router.ccipSend(destinationChainSelector, evm2AnyMessage);
    }
    
    function sendTokens(
        uint64 destinationChainSelector,
        address receiver,
        address token,
        uint256 amount
    ) external returns (bytes32 messageId) {
        // Approve token
        IERC20(token).approve(address(router), amount);
        
        Client.EVMTokenAmount[] memory tokenAmounts = new Client.EVMTokenAmount[](1);
        tokenAmounts[0] = Client.EVMTokenAmount({
            token: token,
            amount: amount
        });
        
        Client.EVM2AnyMessage memory evm2AnyMessage = Client.EVM2AnyMessage({
            receiver: abi.encode(receiver),
            data: "",
            tokenAmounts: tokenAmounts,
            extraArgs: Client._argsToBytes(
                Client.EVMExtraArgsV1({gasLimit: 200_000})
            ),
            feeToken: address(linkToken)
        });
        
        uint256 fees = router.getFee(destinationChainSelector, evm2AnyMessage);
        linkToken.approve(address(router), fees);
        
        messageId = router.ccipSend(destinationChainSelector, evm2AnyMessage);
    }
}
```

### CCIP Receiver

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@chainlink/contracts-ccip/src/v0.8/ccip/applications/CCIPReceiver.sol";
import "@chainlink/contracts-ccip/src/v0.8/libraries/Client.sol";

contract CrossChainReceiver is CCIPReceiver {
    event MessageReceived(
        bytes32 messageId,
        uint64 sourceChainSelector,
        address sender,
        string message
    );
    
    mapping(uint64 => mapping(address => bool)) public allowedSenders;
    
    constructor(address _router) CCIPReceiver(_router) {}
    
    function _ccipReceive(
        Client.Any2EVMMessage memory any2EvmMessage
    ) internal override {
        // Decode sender
        address sender = abi.decode(any2EvmMessage.sender, (address));
        
        // Verify sender is allowed
        require(
            allowedSenders[any2EvmMessage.sourceChainSelector][sender],
            "Sender not allowed"
        );
        
        // Decode and process message
        string memory message = abi.decode(any2EvmMessage.data, (string));
        
        emit MessageReceived(
            any2EvmMessage.messageId,
            any2EvmMessage.sourceChainSelector,
            sender,
            message
        );
        
        // Handle tokens received
        for (uint i = 0; i < any2EvmMessage.destTokenAmounts.length; i++) {
            // Process received tokens
        }
    }
    
    function setAllowedSender(
        uint64 chainSelector,
        address sender,
        bool allowed
    ) external {
        allowedSenders[chainSelector][sender] = allowed;
    }
}
```

## LayerZero

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@layerzerolabs/lz-evm-oapp-v2/contracts/oapp/OApp.sol";

contract LayerZeroMessenger is OApp {
    event MessageSent(uint32 dstEid, string message);
    event MessageReceived(uint32 srcEid, string message);
    
    constructor(address _endpoint, address _owner) OApp(_endpoint, _owner) {}
    
    function send(
        uint32 _dstEid,
        string memory _message,
        bytes calldata _options
    ) external payable {
        bytes memory payload = abi.encode(_message);
        
        _lzSend(
            _dstEid,
            payload,
            _options,
            MessagingFee(msg.value, 0),
            payable(msg.sender)
        );
        
        emit MessageSent(_dstEid, _message);
    }
    
    function _lzReceive(
        Origin calldata _origin,
        bytes32,
        bytes calldata _message,
        address,
        bytes calldata
    ) internal override {
        string memory message = abi.decode(_message, (string));
        emit MessageReceived(_origin.srcEid, message);
    }
    
    function quote(
        uint32 _dstEid,
        string memory _message,
        bytes calldata _options
    ) external view returns (uint256 nativeFee) {
        bytes memory payload = abi.encode(_message);
        MessagingFee memory fee = _quote(_dstEid, payload, _options, false);
        return fee.nativeFee;
    }
}
```

## Cross-Chain Token (OFT)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@layerzerolabs/lz-evm-oapp-v2/contracts/oft/OFT.sol";

/**
 * @title MyOFT
 * @notice Omnichain Fungible Token - same token on all chains
 */
contract MyOFT is OFT {
    constructor(
        string memory _name,
        string memory _symbol,
        address _endpoint,
        address _owner
    ) OFT(_name, _symbol, _endpoint, _owner) {
        _mint(msg.sender, 1_000_000 * 10 ** decimals());
    }
}
```

## Bridge Comparison

```
┌────────────────────────────────────────────────────────────────┐
│                   BRIDGE COMPARISON                             │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Protocol     │ Type         │ Speed    │ Security             │
│  ──────────────────────────────────────────────────────────────│
│  Chainlink    │ Oracle-based │ ~15 min  │ Very High            │
│  CCIP         │              │          │                       │
│               │              │          │                       │
│  LayerZero    │ Ultra-light  │ ~2-10min │ High                 │
│               │ node         │          │                       │
│               │              │          │                       │
│  Axelar       │ Validator    │ ~5 min   │ High                 │
│               │ set          │          │                       │
│               │              │          │                       │
│  Wormhole     │ Guardian     │ ~15 min  │ Medium-High          │
│               │ set          │          │                       │
│               │              │          │                       │
│  Native       │ Rollup       │ 7 days   │ Highest              │
│  Bridges      │ specific     │ (exit)   │ (L1 security)        │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Multi-Chain Deployment

```typescript
// hardhat.config.ts
const config: HardhatUserConfig = {
  solidity: "0.8.20",
  networks: {
    mainnet: {
      url: process.env.MAINNET_RPC,
      chainId: 1,
    },
    arbitrum: {
      url: process.env.ARBITRUM_RPC,
      chainId: 42161,
    },
    optimism: {
      url: process.env.OPTIMISM_RPC,
      chainId: 10,
    },
    polygon: {
      url: process.env.POLYGON_RPC,
      chainId: 137,
    },
    base: {
      url: process.env.BASE_RPC,
      chainId: 8453,
    },
  },
};

// scripts/deploy-multichain.ts
import { ethers } from "hardhat";

const CHAINS = ['mainnet', 'arbitrum', 'optimism', 'polygon', 'base'];

async function main() {
  const deployments: Record<string, string> = {};
  
  for (const chain of CHAINS) {
    console.log(`Deploying to ${chain}...`);
    
    // Switch network (using hardhat-deploy or manual)
    const Contract = await ethers.getContractFactory("MyContract");
    const contract = await Contract.deploy();
    await contract.waitForDeployment();
    
    deployments[chain] = await contract.getAddress();
    console.log(`${chain}: ${deployments[chain]}`);
  }
  
  // Link contracts (for cross-chain messaging)
  for (const chain of CHAINS) {
    // Set trusted remotes/peers on each deployment
  }
  
  console.log('Deployments:', deployments);
}
```

## Security Considerations

```
⚠️ CROSS-CHAIN SECURITY RISKS

1. Bridge Exploits
   - Largest crypto hacks target bridges
   - Wormhole: $320M, Ronin: $600M

2. Replay Attacks
   - Same message executed twice
   - Always track processed message IDs

3. Source Chain Validation
   - Verify message origin
   - Whitelist trusted senders

4. Finality
   - Wait for sufficient confirmations
   - Source chain reorg = invalid message

5. Fee Manipulation
   - Users may underpay gas
   - Validate fee estimates
```
