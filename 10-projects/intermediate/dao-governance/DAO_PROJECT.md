# 🗳️ DAO Governance System Project

**Build a fully functional Decentralized Autonomous Organization**

Create a DAO where token holders vote on proposals and control a treasury - the future of organizational governance.

---

## 📋 Project Overview

### What You'll Build

- **Governance Token** (ERC20) - Voting power
- **Treasury Contract** - Holds DAO funds
- **Governor Contract** - Proposal & voting logic
- **Timelock Contract** - Execution delay for security
- **Frontend** - Submit proposals, vote, execute

### Features

- ✅ Token-weighted voting (1 token = 1 vote)
- ✅ Proposal creation (anyone with min tokens)
- ✅ Voting periods (e.g., 3 days)
- ✅ Quorum requirements (e.g., 10% must vote)
- ✅ Execution delay (2-day timelock)
- ✅ Treasury management (spend funds)
- ✅ Delegation (lend voting power)

---

## 🏗️ Architecture

```
DAO System
├── GovernanceToken (ERC20Votes)
│   └── Tracks voting power & delegation
├── TimelockController
│   └── Delays proposal execution (48 hours)
├── Governor (OpenZeppelin Governor)
│   ├── Proposal creation
│   ├── Voting logic
│   ├── Quorum & threshold checks
│   └── Proposal execution
└── Treasury
    └── Holds ETH/tokens controlled by DAO
```

---

## 💻 Smart Contracts

### 1. Governance Token

**File**: `contracts/GovernanceToken.sol`

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Votes.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Permit.sol";

/**
 * @title GovernanceToken
 * @dev ERC20 token with voting capabilities
 */
contract GovernanceToken is ERC20, ERC20Votes, ERC20Permit {
    uint256 public constant MAX_SUPPLY = 1_000_000 * 10**18; // 1 million tokens
    
    constructor() 
        ERC20("DAO Governance Token", "DAO")
        ERC20Permit("DAO Governance Token")
    {
        _mint(msg.sender, MAX_SUPPLY);
    }
    
    // Override required by Solidity
    function _update(address from, address to, uint256 amount)
        internal
        override(ERC20, ERC20Votes)
    {
        super._update(from, to, amount);
    }
    
    function nonces(address owner)
        public
        view
        override(ERC20Permit, Nonces)
        returns (uint256)
    {
        return super.nonces(owner);
    }
}
```

---

### 2. DAO Governor

**File**: `contracts/DAOGovernor.sol`

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/governance/Governor.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorSettings.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorCountingSimple.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorVotes.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorVotesQuorumFraction.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorTimelockControl.sol";

/**
 * @title DAOGovernor
 * @dev Main governance contract handling proposals and voting
 */
contract DAOGovernor is
    Governor,
    GovernorSettings,
    GovernorCountingSimple,
    GovernorVotes,
    GovernorVotesQuorumFraction,
    GovernorTimelockControl
{
    constructor(
        IVotes _token,
        TimelockController _timelock,
        uint256 _votingDelay,      // Delay before voting starts (in blocks)
        uint256 _votingPeriod,     // How long voting lasts (in blocks)
        uint256 _proposalThreshold, // Min tokens to create proposal
        uint256 _quorumPercentage   // Min % of votes needed for quorum
    )
        Governor("DAO Governor")
        GovernorSettings(
            _votingDelay,           // 1 block = ~12 seconds (Ethereum)
            _votingPeriod,          // 50400 blocks = ~7 days
            _proposalThreshold      // e.g., 1000 tokens
        )
        GovernorVotes(_token)
        GovernorVotesQuorumFraction(_quorumPercentage) // e.g., 10%
        GovernorTimelockControl(_timelock)
    {}
    
    /**
     * @dev Override voting delay (required by GovernorSettings)
     */
    function votingDelay()
        public
        view
        override(Governor, GovernorSettings)
        returns (uint256)
    {
        return super.votingDelay();
    }
    
    /**
     * @dev Override voting period (required by GovernorSettings)
     */
    function votingPeriod()
        public
        view
        override(Governor, GovernorSettings)
        returns (uint256)
    {
        return super.votingPeriod();
    }
    
    /**
     * @dev Override quorum calculation (required by GovernorVotesQuorumFraction)
     */
    function quorum(uint256 blockNumber)
        public
        view
        override(Governor, GovernorVotesQuorumFraction)
        returns (uint256)
    {
        return super.quorum(blockNumber);
    }
    
    /**
     * @dev Override state (required by GovernorTimelockControl)
     */
    function state(uint256 proposalId)
        public
        view
        override(Governor, GovernorTimelockControl)
        returns (ProposalState)
    {
        return super.state(proposalId);
    }
    
    /**
     * @dev Override propose (required by Governor)
     */
    function propose(
        address[] memory targets,
        uint256[] memory values,
        bytes[] memory calldatas,
        string memory description
    )
        public
        override(Governor, GovernorSettings)
        returns (uint256)
    {
        return super.propose(targets, values, calldatas, description);
    }
    
    /**
     * @dev Override proposal threshold (required by GovernorSettings)
     */
    function proposalThreshold()
        public
        view
        override(Governor, GovernorSettings)
        returns (uint256)
    {
        return super.proposalThreshold();
    }
    
    /**
     * @dev Override _execute (required by GovernorTimelockControl)
     */
    function _execute(
        uint256 proposalId,
        address[] memory targets,
        uint256[] memory values,
        bytes[] memory calldatas,
        bytes32 descriptionHash
    )
        internal
        override(Governor, GovernorTimelockControl)
    {
        super._execute(proposalId, targets, values, calldatas, descriptionHash);
    }
    
    /**
     * @dev Override _cancel (required by GovernorTimelockControl)
     */
    function _cancel(
        address[] memory targets,
        uint256[] memory values,
        bytes[] memory calldatas,
        bytes32 descriptionHash
    )
        internal
        override(Governor, GovernorTimelockControl)
        returns (uint256)
    {
        return super._cancel(targets, values, calldatas, descriptionHash);
    }
    
    /**
     * @dev Override _executor (required by GovernorTimelockControl)
     */
    function _executor()
        internal
        view
        override(Governor, GovernorTimelockControl)
        returns (address)
    {
        return super._executor();
    }
}
```

---

### 3. Treasury Contract

**File**: `contracts/Treasury.sol`

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

/**
 * @title Treasury
 * @dev Holds DAO funds, controlled by governance
 */
contract Treasury is Ownable {
    event FundsReceived(address indexed from, uint256 amount);
    event FundsWithdrawn(address indexed to, uint256 amount);
    event TokensWithdrawn(address indexed token, address indexed to, uint256 amount);
    
    constructor(address _governor) Ownable(_governor) {}
    
    /**
     * @dev Receive ETH
     */
    receive() external payable {
        emit FundsReceived(msg.sender, msg.value);
    }
    
    /**
     * @dev Withdraw ETH (only governance can call)
     */
    function withdrawETH(address payable to, uint256 amount) external onlyOwner {
        require(address(this).balance >= amount, "Insufficient balance");
        (bool success, ) = to.call{value: amount}("");
        require(success, "Transfer failed");
        emit FundsWithdrawn(to, amount);
    }
    
    /**
     * @dev Withdraw ERC20 tokens (only governance can call)
     */
    function withdrawTokens(
        address token,
        address to,
        uint256 amount
    ) external onlyOwner {
        require(IERC20(token).transfer(to, amount), "Transfer failed");
        emit TokensWithdrawn(token, to, amount);
    }
    
    /**
     * @dev Execute arbitrary call (only governance can call)
     * Allows DAO to interact with any contract
     */
    function execute(
        address target,
        uint256 value,
        bytes calldata data
    ) external onlyOwner returns (bytes memory) {
        (bool success, bytes memory result) = target.call{value: value}(data);
        require(success, "Execution failed");
        return result;
    }
    
    /**
     * @dev Get ETH balance
     */
    function getBalance() external view returns (uint256) {
        return address(this).balance;
    }
    
    /**
     * @dev Get ERC20 token balance
     */
    function getTokenBalance(address token) external view returns (uint256) {
        return IERC20(token).balanceOf(address(this));
    }
}
```

---

## 🚀 Deployment Script

**File**: `scripts/deployDAO.js`

```javascript
const hre = require("hardhat");

async function main() {
  const [deployer] = await hre.ethers.getSigners();
  
  console.log("Deploying DAO with account:", deployer.address);
  console.log("Account balance:", (await deployer.provider.getBalance(deployer.address)).toString());

  // Configuration
  const VOTING_DELAY = 1;           // 1 block
  const VOTING_PERIOD = 50400;      // ~7 days (12s per block)
  const PROPOSAL_THRESHOLD = hre.ethers.parseEther("1000"); // 1000 tokens
  const QUORUM_PERCENTAGE = 10;     // 10% of supply must vote
  const TIMELOCK_MIN_DELAY = 172800; // 2 days in seconds

  // 1. Deploy Governance Token
  console.log("\n1. Deploying Governance Token...");
  const Token = await hre.ethers.getContractFactory("GovernanceToken");
  const token = await Token.deploy();
  await token.waitForDeployment();
  const tokenAddress = await token.getAddress();
  console.log("✅ GovernanceToken deployed to:", tokenAddress);

  // 2. Deploy Timelock
  console.log("\n2. Deploying Timelock...");
  const Timelock = await hre.ethers.getContractFactory("TimelockController");
  const timelock = await Timelock.deploy(
    TIMELOCK_MIN_DELAY,
    [],  // proposers (will be governor)
    [],  // executors (will be governor)
    deployer.address // admin
  );
  await timelock.waitForDeployment();
  const timelockAddress = await timelock.getAddress();
  console.log("✅ Timelock deployed to:", timelockAddress);

  // 3. Deploy Governor
  console.log("\n3. Deploying Governor...");
  const Governor = await hre.ethers.getContractFactory("DAOGovernor");
  const governor = await Governor.deploy(
    tokenAddress,
    timelockAddress,
    VOTING_DELAY,
    VOTING_PERIOD,
    PROPOSAL_THRESHOLD,
    QUORUM_PERCENTAGE
  );
  await governor.waitForDeployment();
  const governorAddress = await governor.getAddress();
  console.log("✅ Governor deployed to:", governorAddress);

  // 4. Deploy Treasury
  console.log("\n4. Deploying Treasury...");
  const Treasury = await hre.ethers.getContractFactory("Treasury");
  const treasury = await Treasury.deploy(timelockAddress);
  await treasury.waitForDeployment();
  const treasuryAddress = await treasury.getAddress();
  console.log("✅ Treasury deployed to:", treasuryAddress);

  // 5. Setup Roles
  console.log("\n5. Setting up roles...");
  
  const PROPOSER_ROLE = await timelock.PROPOSER_ROLE();
  const EXECUTOR_ROLE = await timelock.EXECUTOR_ROLE();
  const ADMIN_ROLE = await timelock.DEFAULT_ADMIN_ROLE();

  // Grant governor proposer and executor roles
  await timelock.grantRole(PROPOSER_ROLE, governorAddress);
  console.log("✅ Granted PROPOSER_ROLE to Governor");
  
  await timelock.grantRole(EXECUTOR_ROLE, governorAddress);
  console.log("✅ Granted EXECUTOR_ROLE to Governor");
  
  // Revoke deployer admin role (DAO is now in control!)
  await timelock.revokeRole(ADMIN_ROLE, deployer.address);
  console.log("✅ Revoked admin role from deployer");

  // 6. Delegate voting power to self
  console.log("\n6. Delegating voting power...");
  await token.delegate(deployer.address);
  console.log("✅ Voting power delegated");

  // 7. Fund treasury (optional)
  console.log("\n7. Funding treasury...");
  await deployer.sendTransaction({
    to: treasuryAddress,
    value: hre.ethers.parseEther("10") // 10 ETH
  });
  console.log("✅ Treasury funded with 10 ETH");

  // Summary
  console.log("\n" + "=".repeat(60));
  console.log("🎉 DAO DEPLOYMENT COMPLETE!");
  console.log("=".repeat(60));
  console.log("\nContract Addresses:");
  console.log("-------------------");
  console.log("Governance Token:", tokenAddress);
  console.log("Timelock:        ", timelockAddress);
  console.log("Governor:        ", governorAddress);
  console.log("Treasury:        ", treasuryAddress);
  
  console.log("\nDAO Configuration:");
  console.log("------------------");
  console.log("Voting Delay:          ", VOTING_DELAY, "blocks");
  console.log("Voting Period:         ", VOTING_PERIOD, "blocks (~7 days)");
  console.log("Proposal Threshold:    ", hre.ethers.formatEther(PROPOSAL_THRESHOLD), "tokens");
  console.log("Quorum:                ", QUORUM_PERCENTAGE, "%");
  console.log("Timelock Delay:        ", TIMELOCK_MIN_DELAY / 86400, "days");
  console.log("Treasury Balance:      ", "10 ETH");
  
  console.log("\n" + "=".repeat(60));
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

---

## 🗳️ Creating & Voting on Proposals

### Example Proposal: Withdraw 5 ETH from Treasury

**File**: `scripts/proposeWithdrawal.js`

```javascript
const hre = require("hardhat");

async function main() {
  const [proposer] = await hre.ethers.getSigners();
  
  // Contract addresses (from deployment)
  const GOVERNOR_ADDRESS = "0x...";
  const TREASURY_ADDRESS = "0x...";
  const RECIPIENT_ADDRESS = "0x..."; // Who receives the funds

  const governor = await hre.ethers.getContractAt("DAOGovernor", GOVERNOR_ADDRESS);
  const treasury = await hre.ethers.getContractAt("Treasury", TREASURY_ADDRESS);

  // Encode function call
  const withdrawAmount = hre.ethers.parseEther("5"); // 5 ETH
  const calldata = treasury.interface.encodeFunctionData("withdrawETH", [
    RECIPIENT_ADDRESS,
    withdrawAmount
  ]);

  // Propose
  console.log("Creating proposal...");
  const tx = await governor.propose(
    [TREASURY_ADDRESS],           // targets
    [0],                          // values (ETH to send with call)
    [calldata],                   // calldatas
    "Proposal: Withdraw 5 ETH from treasury for marketing campaign"
  );
  
  const receipt = await tx.wait();
  
  // Get proposal ID from event
  const proposalId = receipt.logs[0].args.proposalId;
  
  console.log("✅ Proposal created!");
  console.log("Proposal ID:", proposalId.toString());
  console.log("\nNext steps:");
  console.log("1. Wait for voting delay (1 block)");
  console.log("2. Vote on proposal");
  console.log("3. Wait for voting period (7 days)");
  console.log("4. Queue proposal (if passed)");
  console.log("5. Wait timelock delay (2 days)");
  console.log("6. Execute proposal");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

---

### Voting on Proposal

**File**: `scripts/vote.js`

```javascript
const hre = require("hardhat");

async function main() {
  const [voter] = await hre.ethers.getSigners();
  
  const GOVERNOR_ADDRESS = "0x...";
  const PROPOSAL_ID = "123..."; // From proposeWithdrawal.js
  
  const governor = await hre.ethers.getContractAt("DAOGovernor", GOVERNOR_ADDRESS);
  
  // Vote
  // 0 = Against, 1 = For, 2 = Abstain
  const support = 1; // Vote FOR
  
  console.log("Casting vote...");
  const tx = await governor.castVote(PROPOSAL_ID, support);
  await tx.wait();
  
  console.log("✅ Vote cast successfully!");
  
  // Check proposal state
  const state = await governor.state(PROPOSAL_ID);
  const stateNames = ["Pending", "Active", "Canceled", "Defeated", "Succeeded", "Queued", "Expired", "Executed"];
  console.log("Proposal state:", stateNames[state]);
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

---

### Executing Proposal

**File**: `scripts/execute.js`

```javascript
const hre = require("hardhat");

async function main() {
  const [executor] = await hre.ethers.getSigners();
  
  const GOVERNOR_ADDRESS = "0x...";
  const TREASURY_ADDRESS = "0x...";
  const RECIPIENT_ADDRESS = "0x...";
  const PROPOSAL_ID = "123...";
  
  const governor = await hre.ethers.getContractAt("DAOGovernor", GOVERNOR_ADDRESS);
  const treasury = await hre.ethers.getContractAt("Treasury", TREASURY_ADDRESS);
  
  // Reconstruct proposal (must match original exactly)
  const withdrawAmount = hre.ethers.parseEther("5");
  const calldata = treasury.interface.encodeFunctionData("withdrawETH", [
    RECIPIENT_ADDRESS,
    withdrawAmount
  ]);
  
  const description = "Proposal: Withdraw 5 ETH from treasury for marketing campaign";
  const descriptionHash = hre.ethers.id(description);
  
  // Check if proposal succeeded
  const state = await governor.state(PROPOSAL_ID);
  console.log("Proposal state:", state); // Should be 4 (Succeeded)
  
  // Queue proposal (sends to timelock)
  console.log("Queueing proposal...");
  let tx = await governor.queue(
    [TREASURY_ADDRESS],
    [0],
    [calldata],
    descriptionHash
  );
  await tx.wait();
  console.log("✅ Proposal queued");
  
  // Wait timelock delay (2 days in production)
  console.log("\nWaiting for timelock delay...");
  console.log("(In production, wait 2 days)");
  console.log("(For testing, increase EVM time)");
  
  // Execute proposal
  console.log("\nExecuting proposal...");
  tx = await governor.execute(
    [TREASURY_ADDRESS],
    [0],
    [calldata],
    descriptionHash
  );
  await tx.wait();
  
  console.log("✅ Proposal executed!");
  console.log("5 ETH withdrawn from treasury");
}

main()
  .then(() => process.exit(0))
  .catch((error) => {
    console.error(error);
    process.exit(1);
  });
```

---

## 🎯 Common Proposal Types

### 1. Treasury Withdrawal

Withdraw funds from treasury to specific address.

**Use case**: Pay contractor, fund marketing, grant allocation

---

### 2. Parameter Update

Update DAO parameters (voting period, quorum, etc.)

```javascript
// Proposal to change quorum to 15%
const calldata = governor.interface.encodeFunctionData("updateQuorumNumerator", [15]);
```

---

### 3. Add New Member

Grant tokens to new member (if token is mintable).

```javascript
const calldata = token.interface.encodeFunctionData("mint", [
  newMemberAddress,
  hre.ethers.parseEther("1000")
]);
```

---

### 4. Execute External Contract

Call any function on any contract.

```javascript
// Example: Swap tokens on Uniswap
const calldata = uniswapRouter.interface.encodeFunctionData("swapExactTokensForTokens", [
  amountIn,
  amountOutMin,
  path,
  treasury.address,
  deadline
]);
```

---

## 🔐 Security Best Practices

### 1. Timelock Delay

Always use timelock! Gives community time to exit if malicious proposal passes.

**Minimum**: 24-48 hours

---

### 2. Quorum Requirements

Prevent proposals passing with few votes.

**Recommended**: 10-20% of supply must vote

---

### 3. Proposal Threshold

Prevent spam proposals.

**Recommended**: 0.1-1% of supply to create proposal

---

### 4. Voting Period

Give enough time for everyone to vote.

**Recommended**: 3-7 days

---

### 5. Vote Delegation

Allow users to delegate to trusted voters if they can't participate.

```javascript
await token.delegate(trustedVoterAddress);
```

---

## 💡 Advanced Features

### 1. Quadratic Voting

Vote strength = sqrt(tokens)

Makes voting more fair (whales have less power).

---

### 2. Vote Escrow (ve-Tokens)

Lock tokens for extended periods = more voting power.

**Curve Finance model**: 4-year lock = 4x voting power

---

### 3. Snapshot Voting (Off-Chain)

Gasless voting using Snapshot.

On-chain execution after off-chain vote passes.

---

### 4. Multi-Sig Guardian

Emergency pause mechanism (e.g., 3-of-5 multi-sig can veto).

Safety net for critical bugs.

---

### 5. Rage Quit

Users can exit with proportional treasury share if they disagree.

**Moloch DAO design**: Minority protection

---

## 📊 Real-World DAO Examples

### 1. MakerDAO

- **Market cap**: $5 billion
- **Treasury**: $8 billion
- **Governs**: DAI stablecoin, interest rates, collateral types
- **Token**: MKR

---

### 2. Uniswap DAO

- **Market cap**: $4 billion
- **Treasury**: $3 billion (UNI tokens + fees)
- **Governs**: Protocol fees, grants, partnerships
- **Token**: UNI

---

### 3. Compound DAO

- **Market cap**: $500 million
- **Treasury**: $400 million
- **Governs**: Interest rates, collateral factors, oracle updates
- **Token**: COMP

---

### 4. Nouns DAO

- **Treasury**: $70 million
- **Unique mechanism**: 1 NFT auctioned daily = 1 vote
- **Funds**: Art, public goods, memes

---

## 🎓 What You Learned

- ✅ DAO architecture (token, governor, timelock, treasury)
- ✅ OpenZeppelin Governor pattern
- ✅ Proposal creation & voting
- ✅ Timelock security
- ✅ Treasury management
- ✅ Role-based access control
- ✅ Delegation mechanisms
- ✅ Real-world DAO patterns

---

## 🚀 Next Steps

1. **Add frontend** - React UI for proposals/voting
2. **Integrate Snapshot** - Off-chain voting
3. **Add multi-sig** - Emergency guardian
4. **Deploy to testnet** - Test full flow
5. **Audit contract** - Security review
6. **Launch DAO** - Build your community!

---

**🗳️ You've built a DAO governance system!**

*The future is decentralized* 🌐
