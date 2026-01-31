# Upgradeable Smart Contracts

> How to upgrade immutable code

## The Proxy Pattern

```
┌────────────────────────────────────────────────────────────────┐
│                    PROXY ARCHITECTURE                           │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  User calls Proxy address                                       │
│         │                                                       │
│         ▼                                                       │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  PROXY CONTRACT                                          │   │
│  │  • Stores all state                                      │   │
│  │  • Receives all calls                                    │   │
│  │  • Delegates to implementation                           │   │
│  │                                                          │   │
│  │  Storage:                                                │   │
│  │  ├── slot 0: balances mapping                           │   │
│  │  ├── slot 1: totalSupply                                │   │
│  │  └── admin slot: implementation address                 │   │
│  │                                                          │   │
│  │  fallback() {                                            │   │
│  │      delegatecall(implementation)                        │   │
│  │  }                                                       │   │
│  └─────────────────────────────────────────────────────────┘   │
│                    │                                            │
│                    │ delegatecall                               │
│                    ▼                                            │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  IMPLEMENTATION V1              IMPLEMENTATION V2        │   │
│  │  • Contains logic              • Updated logic           │   │
│  │  • No state stored             • Same storage layout    │   │
│  │                                 • New functions OK       │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Proxy Types

### Transparent Proxy

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/proxy/transparent/TransparentUpgradeableProxy.sol";
import "@openzeppelin/contracts/proxy/transparent/ProxyAdmin.sol";

// Deploy:
// 1. Deploy Implementation
// 2. Deploy ProxyAdmin
// 3. Deploy TransparentUpgradeableProxy(implementation, admin, data)
```

### UUPS Proxy (Recommended)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts-upgradeable/proxy/utils/UUPSUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/access/OwnableUpgradeable.sol";
import "@openzeppelin/contracts-upgradeable/proxy/utils/Initializable.sol";

contract MyTokenV1 is Initializable, UUPSUpgradeable, OwnableUpgradeable {
    mapping(address => uint256) public balances;
    uint256 public totalSupply;
    
    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() {
        _disableInitializers();
    }
    
    function initialize(address owner_) public initializer {
        __Ownable_init(owner_);
        __UUPSUpgradeable_init();
    }
    
    function mint(address to, uint256 amount) external onlyOwner {
        balances[to] += amount;
        totalSupply += amount;
    }
    
    // Required for UUPS
    function _authorizeUpgrade(address newImplementation) internal override onlyOwner {}
}

// V2: Add burning
contract MyTokenV2 is Initializable, UUPSUpgradeable, OwnableUpgradeable {
    mapping(address => uint256) public balances;
    uint256 public totalSupply;
    
    // NEW: Add variable at END of storage
    uint256 public burnedSupply;
    
    /// @custom:oz-upgrades-unsafe-allow constructor
    constructor() {
        _disableInitializers();
    }
    
    // No initialize - already initialized
    
    function mint(address to, uint256 amount) external onlyOwner {
        balances[to] += amount;
        totalSupply += amount;
    }
    
    // NEW: Add function
    function burn(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        balances[msg.sender] -= amount;
        totalSupply -= amount;
        burnedSupply += amount;
    }
    
    function _authorizeUpgrade(address newImplementation) internal override onlyOwner {}
}
```

## Storage Layout Rules

```solidity
// ⚠️ CRITICAL: Never change storage layout!

// V1 Storage Layout
contract TokenV1 {
    uint256 public totalSupply;     // slot 0
    mapping(address => uint256) balances;  // slot 1
    address public owner;           // slot 2
}

// ✅ VALID V2: Append new variables
contract TokenV2 {
    uint256 public totalSupply;     // slot 0 (unchanged)
    mapping(address => uint256) balances;  // slot 1 (unchanged)
    address public owner;           // slot 2 (unchanged)
    
    // NEW variables MUST be at end
    uint256 public maxSupply;       // slot 3 (new)
    bool public paused;             // slot 4 (new)
}

// ❌ INVALID: Reordering/removing variables
contract TokenV2Bad {
    address public owner;           // slot 0 - WRONG! Was totalSupply
    uint256 public totalSupply;     // slot 1 - WRONG!
    // Removed balances - WRONG!
}

// Use storage gaps for future flexibility
contract TokenV1WithGap {
    uint256 public totalSupply;
    mapping(address => uint256) balances;
    address public owner;
    
    // Reserve slots for future use
    uint256[50] private __gap;
}

contract TokenV2WithGap {
    uint256 public totalSupply;
    mapping(address => uint256) balances;
    address public owner;
    
    // Use some reserved slots
    uint256 public maxSupply;  // Uses one gap slot
    uint256[49] private __gap;  // 50 - 1 = 49
}
```

## Deployment Scripts

### Hardhat Upgrades

```bash
npm install @openzeppelin/hardhat-upgrades
```

```typescript
// scripts/deploy-upgradeable.ts
import { ethers, upgrades } from "hardhat";

async function main() {
  // Deploy V1
  const TokenV1 = await ethers.getContractFactory("MyTokenV1");
  const proxy = await upgrades.deployProxy(TokenV1, ["0xOwner..."], {
    kind: "uups",
    initializer: "initialize",
  });
  await proxy.waitForDeployment();
  
  console.log("Proxy deployed to:", await proxy.getAddress());
  
  // Later: Upgrade to V2
  const TokenV2 = await ethers.getContractFactory("MyTokenV2");
  const upgraded = await upgrades.upgradeProxy(await proxy.getAddress(), TokenV2);
  
  console.log("Upgraded to V2");
  
  // Verify storage layout compatibility
  await upgrades.validateUpgrade(
    await proxy.getAddress(),
    TokenV2,
    { kind: "uups" }
  );
}
```

### Foundry Upgrades

```solidity
// script/Deploy.s.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Script.sol";
import "@openzeppelin/contracts/proxy/ERC1967/ERC1967Proxy.sol";
import "../src/MyTokenV1.sol";

contract DeployScript is Script {
    function run() external {
        vm.startBroadcast();
        
        // Deploy implementation
        MyTokenV1 implementation = new MyTokenV1();
        
        // Deploy proxy
        bytes memory data = abi.encodeWithSelector(
            MyTokenV1.initialize.selector,
            msg.sender
        );
        
        ERC1967Proxy proxy = new ERC1967Proxy(
            address(implementation),
            data
        );
        
        console.log("Proxy:", address(proxy));
        console.log("Implementation:", address(implementation));
        
        vm.stopBroadcast();
    }
}

// script/Upgrade.s.sol
contract UpgradeScript is Script {
    function run() external {
        address proxyAddress = 0x...; // Your proxy address
        
        vm.startBroadcast();
        
        // Deploy new implementation
        MyTokenV2 newImplementation = new MyTokenV2();
        
        // Upgrade (calls upgradeTo on UUPS proxy)
        MyTokenV1(proxyAddress).upgradeTo(address(newImplementation));
        
        console.log("Upgraded to:", address(newImplementation));
        
        vm.stopBroadcast();
    }
}
```

## Security Considerations

```solidity
// 1. Initialize in same transaction as deployment
// (prevent front-running)

// 2. Use initializer modifier
function initialize() public initializer {
    __Ownable_init(msg.sender);
}

// 3. Disable initializers in constructor
constructor() {
    _disableInitializers();
}

// 4. Secure upgrade authorization
function _authorizeUpgrade(address) internal override onlyOwner {}

// 5. Consider timelock for upgrades
contract TimelockUpgrade is UUPSUpgradeable {
    uint256 public upgradeTime;
    address public pendingImplementation;
    uint256 public constant UPGRADE_DELAY = 2 days;
    
    function scheduleUpgrade(address impl) external onlyOwner {
        pendingImplementation = impl;
        upgradeTime = block.timestamp + UPGRADE_DELAY;
    }
    
    function executeUpgrade() external onlyOwner {
        require(block.timestamp >= upgradeTime, "Too early");
        _upgradeToAndCallUUPS(pendingImplementation, "", false);
    }
}
```

## Comparison

```
┌────────────────────────────────────────────────────────────────┐
│                    PROXY COMPARISON                             │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Type         │ Gas    │ Complexity │ Upgrade Location         │
│  ──────────────────────────────────────────────────────────────│
│  Transparent  │ Higher │ Simple     │ ProxyAdmin               │
│  UUPS         │ Lower  │ Moderate   │ Implementation           │
│  Beacon       │ Medium │ Complex    │ Single beacon            │
│  Diamond      │ Higher │ Complex    │ Multiple facets          │
│                                                                 │
│  Recommendation:                                                │
│  • New projects: UUPS (cheaper, simpler)                       │
│  • Existing: Keep what you have                                │
│  • Multiple proxies: Beacon                                    │
│  • Large contracts: Diamond (EIP-2535)                         │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```
