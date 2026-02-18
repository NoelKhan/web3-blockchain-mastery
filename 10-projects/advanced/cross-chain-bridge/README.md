# Project: Cross-Chain Bridge

> Build a token bridge between chains

## Overview

Build a cross-chain bridge that:

- Locks tokens on source chain
- Mints wrapped tokens on destination
- Uses Chainlink CCIP for messaging
- Handles fees and security

**Time:** 6-8 hours  
**Difficulty:** Advanced

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                   BRIDGE ARCHITECTURE                           │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  SOURCE CHAIN                      DESTINATION CHAIN           │
│  ────────────                      ─────────────────           │
│                                                                 │
│  ┌─────────────┐                   ┌─────────────┐             │
│  │   Token     │                   │  Wrapped    │             │
│  │  (ERC20)    │                   │   Token     │             │
│  └──────┬──────┘                   └──────▲──────┘             │
│         │                                  │                    │
│         ▼                                  │                    │
│  ┌─────────────┐  CCIP Message     ┌──────┴──────┐             │
│  │   Bridge    │ ───────────────►  │   Bridge    │             │
│  │   Source    │                   │   Dest      │             │
│  └─────────────┘                   └─────────────┘             │
│         │                                  ▲                    │
│         │         Chainlink CCIP          │                    │
│         └──────────────────────────────────┘                   │
│                                                                 │
│  User: Lock 100 TOKEN ──► Bridge mints 100 wTOKEN             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Contracts

### 1. Wrapped Token

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract WrappedToken is ERC20, Ownable {
    address public bridge;
    
    constructor(
        string memory name,
        string memory symbol
    ) ERC20(name, symbol) Ownable(msg.sender) {}
    
    function setBridge(address _bridge) external onlyOwner {
        bridge = _bridge;
    }
    
    modifier onlyBridge() {
        require(msg.sender == bridge, "Only bridge");
        _;
    }
    
    function mint(address to, uint256 amount) external onlyBridge {
        _mint(to, amount);
    }
    
    function burn(address from, uint256 amount) external onlyBridge {
        _burn(from, amount);
    }
}
```

### 2. Source Chain Bridge

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {IRouterClient} from "@chainlink/contracts-ccip/src/v0.8/ccip/interfaces/IRouterClient.sol";
import {Client} from "@chainlink/contracts-ccip/src/v0.8/ccip/libraries/Client.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import {SafeERC20} from "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract BridgeSource is ReentrancyGuard {
    using SafeERC20 for IERC20;
    
    IRouterClient public router;
    IERC20 public token;
    address public linkToken;
    
    mapping(uint64 => address) public destinationBridges;
    mapping(bytes32 => bool) public processedMessages;
    
    uint256 public totalLocked;
    
    event TokensLocked(
        bytes32 indexed messageId,
        address indexed sender,
        uint256 amount,
        uint64 destinationChain
    );
    
    event TokensUnlocked(
        bytes32 indexed messageId,
        address indexed recipient,
        uint256 amount
    );
    
    constructor(
        address _router,
        address _token,
        address _linkToken
    ) {
        router = IRouterClient(_router);
        token = IERC20(_token);
        linkToken = _linkToken;
    }
    
    function setDestinationBridge(
        uint64 chainSelector,
        address bridgeAddress
    ) external {
        // In production: add access control
        destinationBridges[chainSelector] = bridgeAddress;
    }
    
    /**
     * @notice Lock tokens and send message to destination chain
     */
    function bridge(
        uint64 destinationChainSelector,
        address recipient,
        uint256 amount
    ) external nonReentrant returns (bytes32 messageId) {
        require(amount > 0, "Amount must be > 0");
        require(
            destinationBridges[destinationChainSelector] != address(0),
            "Destination not supported"
        );
        
        // Lock tokens in this contract
        token.safeTransferFrom(msg.sender, address(this), amount);
        totalLocked += amount;
        
        // Prepare CCIP message
        Client.EVM2AnyMessage memory message = Client.EVM2AnyMessage({
            receiver: abi.encode(destinationBridges[destinationChainSelector]),
            data: abi.encode(recipient, amount),
            tokenAmounts: new Client.EVMTokenAmount[](0),
            extraArgs: Client._argsToBytes(
                Client.EVMExtraArgsV1({gasLimit: 200_000})
            ),
            feeToken: linkToken
        });
        
        // Get fee
        uint256 fee = router.getFee(destinationChainSelector, message);
        
        // Pay fee with LINK
        IERC20(linkToken).safeTransferFrom(msg.sender, address(this), fee);
        IERC20(linkToken).approve(address(router), fee);
        
        // Send message
        messageId = router.ccipSend(destinationChainSelector, message);
        
        emit TokensLocked(messageId, msg.sender, amount, destinationChainSelector);
    }
    
    /**
     * @notice Estimate bridging fee
     */
    function estimateFee(
        uint64 destinationChainSelector,
        address recipient,
        uint256 amount
    ) external view returns (uint256) {
        Client.EVM2AnyMessage memory message = Client.EVM2AnyMessage({
            receiver: abi.encode(destinationBridges[destinationChainSelector]),
            data: abi.encode(recipient, amount),
            tokenAmounts: new Client.EVMTokenAmount[](0),
            extraArgs: Client._argsToBytes(
                Client.EVMExtraArgsV1({gasLimit: 200_000})
            ),
            feeToken: linkToken
        });
        
        return router.getFee(destinationChainSelector, message);
    }
}
```

### 3. Destination Chain Bridge

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {CCIPReceiver} from "@chainlink/contracts-ccip/src/v0.8/ccip/applications/CCIPReceiver.sol";
import {Client} from "@chainlink/contracts-ccip/src/v0.8/ccip/libraries/Client.sol";
import {IRouterClient} from "@chainlink/contracts-ccip/src/v0.8/ccip/interfaces/IRouterClient.sol";
import {IERC20} from "@openzeppelin/contracts/token/ERC20/IERC20.sol";

interface IWrappedToken {
    function mint(address to, uint256 amount) external;
    function burn(address from, uint256 amount) external;
}

contract BridgeDestination is CCIPReceiver {
    IWrappedToken public wrappedToken;
    address public linkToken;
    
    mapping(uint64 => address) public sourceBridges;
    mapping(bytes32 => bool) public processedMessages;
    
    event TokensMinted(
        bytes32 indexed messageId,
        address indexed recipient,
        uint256 amount
    );
    
    event TokensBurned(
        bytes32 indexed messageId,
        address indexed sender,
        uint256 amount,
        uint64 destinationChain
    );
    
    constructor(
        address _router,
        address _wrappedToken,
        address _linkToken
    ) CCIPReceiver(_router) {
        wrappedToken = IWrappedToken(_wrappedToken);
        linkToken = _linkToken;
    }
    
    function setSourceBridge(
        uint64 chainSelector,
        address bridgeAddress
    ) external {
        // In production: add access control
        sourceBridges[chainSelector] = bridgeAddress;
    }
    
    /**
     * @notice Handle incoming CCIP messages
     */
    function _ccipReceive(
        Client.Any2EVMMessage memory message
    ) internal override {
        bytes32 messageId = message.messageId;
        require(!processedMessages[messageId], "Already processed");
        processedMessages[messageId] = true;
        
        // Verify source
        uint64 sourceChainSelector = message.sourceChainSelector;
        address sourceBridge = abi.decode(message.sender, (address));
        require(
            sourceBridge == sourceBridges[sourceChainSelector],
            "Invalid source"
        );
        
        // Decode message
        (address recipient, uint256 amount) = abi.decode(
            message.data,
            (address, uint256)
        );
        
        // Mint wrapped tokens
        wrappedToken.mint(recipient, amount);
        
        emit TokensMinted(messageId, recipient, amount);
    }
    
    /**
     * @notice Burn wrapped tokens to bridge back
     */
    function bridgeBack(
        uint64 destinationChainSelector,
        address recipient,
        uint256 amount
    ) external returns (bytes32 messageId) {
        require(amount > 0, "Amount must be > 0");
        
        // Burn wrapped tokens
        wrappedToken.burn(msg.sender, amount);
        
        // Send message to source chain
        Client.EVM2AnyMessage memory message = Client.EVM2AnyMessage({
            receiver: abi.encode(sourceBridges[destinationChainSelector]),
            data: abi.encode(recipient, amount),
            tokenAmounts: new Client.EVMTokenAmount[](0),
            extraArgs: Client._argsToBytes(
                Client.EVMExtraArgsV1({gasLimit: 200_000})
            ),
            feeToken: linkToken
        });
        
        uint256 fee = IRouterClient(getRouter()).getFee(
            destinationChainSelector,
            message
        );
        
        IERC20(linkToken).transferFrom(msg.sender, address(this), fee);
        IERC20(linkToken).approve(getRouter(), fee);
        
        messageId = IRouterClient(getRouter()).ccipSend(
            destinationChainSelector,
            message
        );
        
        emit TokensBurned(messageId, msg.sender, amount, destinationChainSelector);
    }
}
```

## Deployment

```typescript
import { ethers } from "hardhat";

// Chainlink CCIP Router addresses
const ROUTERS = {
  ethereumSepolia: "0x0BF3dE8c5D3e8A2B34D2BEeB17ABfCeBaf363A59",
  polygonMumbai: "0x1035CabC275068e0F4b745A29CEDf38E13aF41b1",
};

const LINK = {
  ethereumSepolia: "0x779877A7B0D9E8603169DdbD7836e478b4624789",
  polygonMumbai: "0x326C977E6efc84E512bB9C30f76E30c160eD06FB",
};

const CHAIN_SELECTORS = {
  ethereumSepolia: 16015286601757825753n,
  polygonMumbai: 12532609583862916517n,
};

async function deploySource() {
  // Deploy on Ethereum Sepolia
  const Token = await ethers.getContractFactory("MockERC20");
  const token = await Token.deploy("Test Token", "TEST", 18);
  
  const BridgeSource = await ethers.getContractFactory("BridgeSource");
  const bridge = await BridgeSource.deploy(
    ROUTERS.ethereumSepolia,
    await token.getAddress(),
    LINK.ethereumSepolia
  );
  
  console.log("Source Token:", await token.getAddress());
  console.log("Source Bridge:", await bridge.getAddress());
  
  return { token, bridge };
}

async function deployDestination(sourceBridgeAddress: string) {
  // Deploy on Polygon Mumbai
  const WrappedToken = await ethers.getContractFactory("WrappedToken");
  const wrapped = await WrappedToken.deploy("Wrapped Test", "wTEST");
  
  const BridgeDestination = await ethers.getContractFactory("BridgeDestination");
  const bridge = await BridgeDestination.deploy(
    ROUTERS.polygonMumbai,
    await wrapped.getAddress(),
    LINK.polygonMumbai
  );
  
  // Set bridge on wrapped token
  await wrapped.setBridge(await bridge.getAddress());
  
  // Configure source bridge
  await bridge.setSourceBridge(
    CHAIN_SELECTORS.ethereumSepolia,
    sourceBridgeAddress
  );
  
  console.log("Wrapped Token:", await wrapped.getAddress());
  console.log("Dest Bridge:", await bridge.getAddress());
  
  return { wrapped, bridge };
}
```

## Frontend

```typescript
async function bridgeTokens(
  sourceBridge: Contract,
  token: Contract,
  link: Contract,
  amount: bigint,
  destChainSelector: bigint,
  recipient: string
) {
  // 1. Get fee estimate
  const fee = await sourceBridge.estimateFee(
    destChainSelector,
    recipient,
    amount
  );
  
  // 2. Approve tokens
  await token.approve(sourceBridge.target, amount);
  await link.approve(sourceBridge.target, fee);
  
  // 3. Bridge
  const tx = await sourceBridge.bridge(
    destChainSelector,
    recipient,
    amount
  );
  
  const receipt = await tx.wait();
  console.log("Bridging initiated:", receipt.hash);
  
  // CCIP messages take ~20 minutes
  console.log("Tokens will arrive in ~20 minutes");
}
```

## Security Considerations

```
⚠️ BRIDGE SECURITY

1. MESSAGE VALIDATION
   • Verify source chain & sender
   • Prevent replay attacks
   • Check message signatures

2. RATE LIMITING
   • Limit amount per transaction
   • Daily/hourly caps

3. EMERGENCY CONTROLS
   • Pause functionality
   • Emergency withdrawal

4. MONITORING
   • Track locked vs minted
   • Alert on anomalies

Most DeFi hacks target bridges!
```

## Testing

```typescript
describe("Bridge", function () {
  it("Should lock tokens on source", async function () {
    const amount = ethers.parseEther("100");
    
    await token.approve(sourceBridge.target, amount);
    await link.approve(sourceBridge.target, ethers.parseEther("1"));
    
    await sourceBridge.bridge(
      CHAIN_SELECTORS.polygonMumbai,
      user.address,
      amount
    );
    
    expect(await sourceBridge.totalLocked()).to.equal(amount);
  });
  
  // Mock CCIP receive for testing
  it("Should mint on destination", async function () {
    // Simulate CCIP message...
  });
});
```

## Production Checklist

- [ ] Multi-sig ownership
- [ ] Rate limiting
- [ ] Pause mechanism
- [ ] Event monitoring
- [ ] Audit completed
- [ ] Gradual rollout
