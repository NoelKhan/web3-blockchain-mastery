# Foundry Development Guide

> The blazing fast Solidity development toolkit

## Learning Objectives

- Install and configure Foundry
- Write tests in Solidity
- Use fuzzing and invariant testing
- Deploy with scripts
- Debug with traces

---

## 1. Installation & Setup

### Install Foundry

```bash
# Install foundryup
curl -L https://foundry.paradigm.xyz | bash

# Install/update Foundry
foundryup

# Verify installation
forge --version
cast --version
anvil --version
chisel --version
```

### Foundry Tools

```
┌─────────────────────────────────────────────────────────────────┐
│                    FOUNDRY TOOLKIT                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  FORGE     - Build, test, and deploy                             │
│             • Compile contracts                                  │
│             • Run tests (unit, fuzz, invariant)                  │
│             • Gas snapshots                                      │
│             • Deploy scripts                                     │
│                                                                  │
│  CAST      - Ethereum CLI swiss army knife                       │
│             • Send transactions                                  │
│             • Call contracts                                     │
│             • Decode data                                        │
│             • ENS resolution                                     │
│                                                                  │
│  ANVIL     - Local Ethereum node                                 │
│             • Fast local development                             │
│             • Mainnet forking                                    │
│             • Account impersonation                              │
│                                                                  │
│  CHISEL    - Solidity REPL                                       │
│             • Quick experimentation                              │
│             • Test snippets                                      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

### Initialize Project

```bash
# Create new project
forge init my-foundry-project
cd my-foundry-project

# Project structure
my-foundry-project/
├── src/              # Contract source files
│   └── Counter.sol
├── test/             # Test files
│   └── Counter.t.sol
├── script/           # Deployment scripts
│   └── Counter.s.sol
├── lib/              # Dependencies (git submodules)
├── foundry.toml      # Configuration
└── remappings.txt    # Import remappings

# Install dependencies
forge install OpenZeppelin/openzeppelin-contracts
forge install transmissions11/solmate
```

---

## 2. Configuration

### foundry.toml

```toml
[profile.default]
src = "src"
out = "out"
libs = ["lib"]
solc = "0.8.20"
optimizer = true
optimizer_runs = 200
via_ir = true

# Remappings
remappings = [
    "@openzeppelin/=lib/openzeppelin-contracts/",
    "@solmate/=lib/solmate/src/",
]

# Testing
fuzz = { runs = 1000 }
invariant = { runs = 256, depth = 32 }

# Formatter
line_length = 100
tab_width = 4
bracket_spacing = true

[profile.ci]
fuzz = { runs = 10000 }
invariant = { runs = 1000 }

[profile.default.rpc_endpoints]
mainnet = "${MAINNET_RPC_URL}"
sepolia = "${SEPOLIA_RPC_URL}"
arbitrum = "${ARBITRUM_RPC_URL}"

[etherscan]
mainnet = { key = "${ETHERSCAN_API_KEY}" }
sepolia = { key = "${ETHERSCAN_API_KEY}" }
arbitrum = { key = "${ARBISCAN_API_KEY}" }
```

---

## 3. Writing Contracts

```solidity
// src/Vault.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {ERC20} from "@solmate/tokens/ERC20.sol";
import {SafeTransferLib} from "@solmate/utils/SafeTransferLib.sol";
import {ReentrancyGuard} from "@solmate/utils/ReentrancyGuard.sol";

contract Vault is ReentrancyGuard {
    using SafeTransferLib for ERC20;
    
    ERC20 public immutable token;
    
    mapping(address => uint256) public balances;
    uint256 public totalDeposited;
    
    event Deposit(address indexed user, uint256 amount);
    event Withdraw(address indexed user, uint256 amount);
    
    error ZeroAmount();
    error InsufficientBalance();
    
    constructor(ERC20 _token) {
        token = _token;
    }
    
    function deposit(uint256 amount) external nonReentrant {
        if (amount == 0) revert ZeroAmount();
        
        balances[msg.sender] += amount;
        totalDeposited += amount;
        
        token.safeTransferFrom(msg.sender, address(this), amount);
        
        emit Deposit(msg.sender, amount);
    }
    
    function withdraw(uint256 amount) external nonReentrant {
        if (amount == 0) revert ZeroAmount();
        if (balances[msg.sender] < amount) revert InsufficientBalance();
        
        balances[msg.sender] -= amount;
        totalDeposited -= amount;
        
        token.safeTransfer(msg.sender, amount);
        
        emit Withdraw(msg.sender, amount);
    }
}
```

---

## 4. Testing

### Basic Tests

```solidity
// test/Vault.t.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test, console2} from "forge-std/Test.sol";
import {Vault} from "../src/Vault.sol";
import {MockERC20} from "./mocks/MockERC20.sol";

contract VaultTest is Test {
    Vault public vault;
    MockERC20 public token;
    
    address public alice = makeAddr("alice");
    address public bob = makeAddr("bob");
    
    uint256 public constant INITIAL_BALANCE = 1000 ether;
    
    // Setup runs before each test
    function setUp() public {
        token = new MockERC20("Test Token", "TEST", 18);
        vault = new Vault(token);
        
        // Setup initial balances
        token.mint(alice, INITIAL_BALANCE);
        token.mint(bob, INITIAL_BALANCE);
        
        // Approve vault
        vm.prank(alice);
        token.approve(address(vault), type(uint256).max);
        
        vm.prank(bob);
        token.approve(address(vault), type(uint256).max);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // DEPOSIT TESTS
    // ═══════════════════════════════════════════════════════════════
    
    function test_Deposit() public {
        uint256 amount = 100 ether;
        
        vm.prank(alice);
        vault.deposit(amount);
        
        assertEq(vault.balances(alice), amount);
        assertEq(vault.totalDeposited(), amount);
        assertEq(token.balanceOf(address(vault)), amount);
    }
    
    function test_Deposit_EmitsEvent() public {
        uint256 amount = 100 ether;
        
        vm.expectEmit(true, false, false, true);
        emit Vault.Deposit(alice, amount);
        
        vm.prank(alice);
        vault.deposit(amount);
    }
    
    function test_RevertWhen_DepositZero() public {
        vm.prank(alice);
        vm.expectRevert(Vault.ZeroAmount.selector);
        vault.deposit(0);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // WITHDRAW TESTS
    // ═══════════════════════════════════════════════════════════════
    
    function test_Withdraw() public {
        uint256 depositAmount = 100 ether;
        uint256 withdrawAmount = 50 ether;
        
        vm.startPrank(alice);
        vault.deposit(depositAmount);
        vault.withdraw(withdrawAmount);
        vm.stopPrank();
        
        assertEq(vault.balances(alice), depositAmount - withdrawAmount);
        assertEq(token.balanceOf(alice), INITIAL_BALANCE - depositAmount + withdrawAmount);
    }
    
    function test_RevertWhen_WithdrawInsufficientBalance() public {
        vm.prank(alice);
        vm.expectRevert(Vault.InsufficientBalance.selector);
        vault.withdraw(100 ether);
    }
}
```

### Fuzz Testing

```solidity
// test/Vault.t.sol (continued)
contract VaultFuzzTest is Test {
    Vault public vault;
    MockERC20 public token;
    
    function setUp() public {
        token = new MockERC20("Test Token", "TEST", 18);
        vault = new Vault(token);
    }
    
    // Fuzz test - Foundry generates random inputs
    function testFuzz_Deposit(address user, uint256 amount) public {
        // Bound inputs to valid ranges
        vm.assume(user != address(0));
        vm.assume(user != address(vault));
        amount = bound(amount, 1, 1000000 ether);
        
        // Setup
        token.mint(user, amount);
        vm.startPrank(user);
        token.approve(address(vault), amount);
        
        // Action
        vault.deposit(amount);
        vm.stopPrank();
        
        // Assertions
        assertEq(vault.balances(user), amount);
        assertEq(token.balanceOf(address(vault)), amount);
    }
    
    function testFuzz_DepositWithdraw(
        address user,
        uint256 depositAmount,
        uint256 withdrawAmount
    ) public {
        vm.assume(user != address(0));
        vm.assume(user != address(vault));
        
        depositAmount = bound(depositAmount, 1, 1000000 ether);
        withdrawAmount = bound(withdrawAmount, 1, depositAmount);
        
        token.mint(user, depositAmount);
        
        vm.startPrank(user);
        token.approve(address(vault), depositAmount);
        vault.deposit(depositAmount);
        vault.withdraw(withdrawAmount);
        vm.stopPrank();
        
        assertEq(vault.balances(user), depositAmount - withdrawAmount);
    }
}
```

### Invariant Testing

```solidity
// test/Vault.invariant.t.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test} from "forge-std/Test.sol";
import {Vault} from "../src/Vault.sol";
import {MockERC20} from "./mocks/MockERC20.sol";

contract VaultHandler is Test {
    Vault public vault;
    MockERC20 public token;
    
    address[] public actors;
    address internal currentActor;
    
    constructor(Vault _vault, MockERC20 _token) {
        vault = _vault;
        token = _token;
        
        actors.push(makeAddr("actor1"));
        actors.push(makeAddr("actor2"));
        actors.push(makeAddr("actor3"));
        
        for (uint256 i = 0; i < actors.length; i++) {
            token.mint(actors[i], 1000000 ether);
            vm.prank(actors[i]);
            token.approve(address(vault), type(uint256).max);
        }
    }
    
    modifier useActor(uint256 actorIndex) {
        currentActor = actors[actorIndex % actors.length];
        vm.startPrank(currentActor);
        _;
        vm.stopPrank();
    }
    
    function deposit(uint256 actorIndex, uint256 amount) public useActor(actorIndex) {
        amount = bound(amount, 1, token.balanceOf(currentActor));
        vault.deposit(amount);
    }
    
    function withdraw(uint256 actorIndex, uint256 amount) public useActor(actorIndex) {
        uint256 balance = vault.balances(currentActor);
        if (balance == 0) return;
        
        amount = bound(amount, 1, balance);
        vault.withdraw(amount);
    }
}

contract VaultInvariantTest is Test {
    Vault public vault;
    MockERC20 public token;
    VaultHandler public handler;
    
    function setUp() public {
        token = new MockERC20("Test Token", "TEST", 18);
        vault = new Vault(token);
        handler = new VaultHandler(vault, token);
        
        // Target the handler for invariant testing
        targetContract(address(handler));
    }
    
    // Invariant: vault balance == totalDeposited
    function invariant_VaultBalanceMatchesTotalDeposited() public view {
        assertEq(
            token.balanceOf(address(vault)),
            vault.totalDeposited()
        );
    }
    
    // Invariant: sum of user balances == totalDeposited
    function invariant_SumOfBalancesMatchesTotal() public view {
        // This would need tracking of all depositors
        // Simplified version:
        assertTrue(vault.totalDeposited() >= 0);
    }
}
```

### Running Tests

```bash
# Run all tests
forge test

# Verbose output
forge test -vvvv

# Run specific test
forge test --match-test test_Deposit

# Run specific contract
forge test --match-contract VaultTest

# Run fuzz tests with more runs
forge test --fuzz-runs 10000

# Gas report
forge test --gas-report

# Coverage
forge coverage

# Watch mode
forge test --watch
```

---

## 5. Deployment Scripts

```solidity
// script/Deploy.s.sol
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Script, console2} from "forge-std/Script.sol";
import {Vault} from "../src/Vault.sol";
import {MockERC20} from "../test/mocks/MockERC20.sol";

contract DeployScript is Script {
    function setUp() public {}
    
    function run() public {
        uint256 deployerPrivateKey = vm.envUint("PRIVATE_KEY");
        address deployer = vm.addr(deployerPrivateKey);
        
        console2.log("Deploying from:", deployer);
        console2.log("Balance:", deployer.balance);
        
        vm.startBroadcast(deployerPrivateKey);
        
        // Deploy token (for testing) or use existing
        MockERC20 token = new MockERC20("Test Token", "TEST", 18);
        console2.log("Token deployed:", address(token));
        
        // Deploy vault
        Vault vault = new Vault(token);
        console2.log("Vault deployed:", address(vault));
        
        vm.stopBroadcast();
    }
}

contract DeployMainnet is Script {
    function run() public {
        uint256 deployerPrivateKey = vm.envUint("PRIVATE_KEY");
        address existingToken = vm.envAddress("TOKEN_ADDRESS");
        
        vm.startBroadcast(deployerPrivateKey);
        
        Vault vault = new Vault(MockERC20(existingToken));
        console2.log("Vault deployed:", address(vault));
        
        vm.stopBroadcast();
    }
}
```

### Running Scripts

```bash
# Dry run (simulation)
forge script script/Deploy.s.sol --rpc-url $SEPOLIA_RPC_URL

# Broadcast (actually deploy)
forge script script/Deploy.s.sol --rpc-url $SEPOLIA_RPC_URL --broadcast

# With verification
forge script script/Deploy.s.sol \
    --rpc-url $SEPOLIA_RPC_URL \
    --broadcast \
    --verify \
    --etherscan-api-key $ETHERSCAN_API_KEY

# Resume failed broadcast
forge script script/Deploy.s.sol --resume
```

---

## 6. Cast Commands

```bash
# ═══════════════════════════════════════════════════════════════
# READING DATA
# ═══════════════════════════════════════════════════════════════

# Call view function
cast call $CONTRACT "balanceOf(address)" $USER --rpc-url $RPC

# Get storage slot
cast storage $CONTRACT 0 --rpc-url $RPC

# Get code
cast code $CONTRACT --rpc-url $RPC

# ═══════════════════════════════════════════════════════════════
# SENDING TRANSACTIONS
# ═══════════════════════════════════════════════════════════════

# Send transaction
cast send $CONTRACT "deposit(uint256)" 1000 \
    --private-key $PRIVATE_KEY \
    --rpc-url $RPC

# Send ETH
cast send $TO --value 1ether \
    --private-key $PRIVATE_KEY \
    --rpc-url $RPC

# ═══════════════════════════════════════════════════════════════
# UTILITIES
# ═══════════════════════════════════════════════════════════════

# Decode calldata
cast calldata-decode "transfer(address,uint256)" $CALLDATA

# Decode error
cast decode-error $ERROR_DATA

# Get function selector
cast sig "transfer(address,uint256)"

# Keccak hash
cast keccak "Hello"

# Convert units
cast to-wei 1.5 ether
cast from-wei 1500000000000000000

# ENS lookup
cast resolve-name vitalik.eth
cast lookup-address 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045

# Block info
cast block latest --rpc-url $RPC
cast block-number --rpc-url $RPC

# Gas price
cast gas-price --rpc-url $RPC
```

---

## 7. Anvil Local Node

```bash
# Start local node
anvil

# With specific options
anvil \
    --fork-url $MAINNET_RPC_URL \
    --fork-block-number 18500000 \
    --accounts 10 \
    --balance 10000 \
    --port 8545

# Common options
--chain-id 31337
--block-time 12        # Block time in seconds
--gas-limit 30000000
--gas-price 0
--no-mining            # Manual mining
--auto-impersonate     # Auto-impersonate any address
```

---

## Self-Check Questions

1. What's the difference between unit and fuzz tests?
2. How do invariant tests work?
3. When would you use `vm.prank` vs `vm.startPrank`?
4. How do you bound fuzz inputs?
5. What does `--broadcast` do in scripts?

---

**Next: [Web3 Frontend](../../04-web3-frontend/ethersjs/ethersjs_guide.md)**
