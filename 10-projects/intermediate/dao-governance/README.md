# Project: Build a DAO

> Create a governance system with proposals and voting

## Overview

Build a DAO with:

- Governance token with delegation
- Proposal creation & voting
- Timelock execution
- Treasury management

**Time:** 4-6 hours  
**Difficulty:** Intermediate

## Contracts

### 1. Governance Token

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Permit.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Votes.sol";

contract GovernanceToken is ERC20, ERC20Permit, ERC20Votes {
    uint256 public constant MAX_SUPPLY = 100_000_000e18;
    
    constructor() ERC20("DAO Token", "DAO") ERC20Permit("DAO Token") {
        _mint(msg.sender, 10_000_000e18);
    }
    
    function mint(address to, uint256 amount) external {
        require(totalSupply() + amount <= MAX_SUPPLY, "Exceeds max supply");
        _mint(to, amount);
    }
    
    function _update(
        address from,
        address to,
        uint256 amount
    ) internal override(ERC20, ERC20Votes) {
        super._update(from, to, amount);
    }
    
    function nonces(address owner) public view override(ERC20Permit, Nonces) returns (uint256) {
        return super.nonces(owner);
    }
}
```

### 2. Timelock Controller

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/governance/TimelockController.sol";

// Deploy with:
// minDelay = 1 days
// proposers = [governorAddress]
// executors = [address(0)] // Anyone can execute after delay
// admin = address(0) // No admin

// Example deployment:
// new TimelockController(
//     1 days,
//     [governor],
//     [address(0)],
//     address(0)
// );
```

### 3. Governor Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/governance/Governor.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorSettings.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorCountingSimple.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorVotes.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorVotesQuorumFraction.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorTimelockControl.sol";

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
        TimelockController _timelock
    )
        Governor("MyDAO Governor")
        GovernorSettings(
            7200,       // 1 day voting delay (blocks)
            50400,      // 1 week voting period (blocks)
            1000e18     // 1000 tokens to propose
        )
        GovernorVotes(_token)
        GovernorVotesQuorumFraction(4)  // 4% quorum
        GovernorTimelockControl(_timelock)
    {}

    // Required overrides
    function votingDelay() public view override(Governor, GovernorSettings) returns (uint256) {
        return super.votingDelay();
    }

    function votingPeriod() public view override(Governor, GovernorSettings) returns (uint256) {
        return super.votingPeriod();
    }

    function quorum(uint256 blockNumber) public view override(Governor, GovernorVotesQuorumFraction) returns (uint256) {
        return super.quorum(blockNumber);
    }

    function state(uint256 proposalId) public view override(Governor, GovernorTimelockControl) returns (ProposalState) {
        return super.state(proposalId);
    }

    function proposalNeedsQueuing(uint256 proposalId) public view override(Governor, GovernorTimelockControl) returns (bool) {
        return super.proposalNeedsQueuing(proposalId);
    }

    function proposalThreshold() public view override(Governor, GovernorSettings) returns (uint256) {
        return super.proposalThreshold();
    }

    function _queueOperations(
        uint256 proposalId,
        address[] memory targets,
        uint256[] memory values,
        bytes[] memory calldatas,
        bytes32 descriptionHash
    ) internal override(Governor, GovernorTimelockControl) returns (uint48) {
        return super._queueOperations(proposalId, targets, values, calldatas, descriptionHash);
    }

    function _executeOperations(
        uint256 proposalId,
        address[] memory targets,
        uint256[] memory values,
        bytes[] memory calldatas,
        bytes32 descriptionHash
    ) internal override(Governor, GovernorTimelockControl) {
        super._executeOperations(proposalId, targets, values, calldatas, descriptionHash);
    }

    function _cancel(
        address[] memory targets,
        uint256[] memory values,
        bytes[] memory calldatas,
        bytes32 descriptionHash
    ) internal override(Governor, GovernorTimelockControl) returns (uint256) {
        return super._cancel(targets, values, calldatas, descriptionHash);
    }

    function _executor() internal view override(Governor, GovernorTimelockControl) returns (address) {
        return super._executor();
    }
}
```

### 4. Treasury

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

contract Treasury {
    using SafeERC20 for IERC20;
    
    address public timelock;
    
    event FundsReleased(address indexed token, address indexed to, uint256 amount);
    event ETHReleased(address indexed to, uint256 amount);
    
    constructor(address _timelock) {
        timelock = _timelock;
    }
    
    modifier onlyTimelock() {
        require(msg.sender == timelock, "Only timelock");
        _;
    }
    
    function releaseFunds(
        address token,
        address to,
        uint256 amount
    ) external onlyTimelock {
        IERC20(token).safeTransfer(to, amount);
        emit FundsReleased(token, to, amount);
    }
    
    function releaseETH(address payable to, uint256 amount) external onlyTimelock {
        (bool success, ) = to.call{value: amount}("");
        require(success, "ETH transfer failed");
        emit ETHReleased(to, amount);
    }
    
    receive() external payable {}
}
```

## Deployment Script

```typescript
import { ethers } from "hardhat";

async function main() {
  const [deployer] = await ethers.getSigners();
  
  // 1. Deploy governance token
  const GovernanceToken = await ethers.getContractFactory("GovernanceToken");
  const token = await GovernanceToken.deploy();
  console.log("Token:", await token.getAddress());
  
  // 2. Deploy timelock (with empty proposers initially)
  const TimelockController = await ethers.getContractFactory("TimelockController");
  const timelock = await TimelockController.deploy(
    86400, // 1 day delay
    [],    // proposers (will set governor later)
    [ethers.ZeroAddress], // anyone can execute
    deployer.address // temporary admin
  );
  console.log("Timelock:", await timelock.getAddress());
  
  // 3. Deploy treasury
  const Treasury = await ethers.getContractFactory("Treasury");
  const treasury = await Treasury.deploy(await timelock.getAddress());
  console.log("Treasury:", await treasury.getAddress());
  
  // 4. Deploy governor
  const DAOGovernor = await ethers.getContractFactory("DAOGovernor");
  const governor = await DAOGovernor.deploy(
    await token.getAddress(),
    await timelock.getAddress()
  );
  console.log("Governor:", await governor.getAddress());
  
  // 5. Setup roles
  const PROPOSER_ROLE = await timelock.PROPOSER_ROLE();
  const EXECUTOR_ROLE = await timelock.EXECUTOR_ROLE();
  const ADMIN_ROLE = await timelock.DEFAULT_ADMIN_ROLE();
  
  // Grant governor proposer role
  await timelock.grantRole(PROPOSER_ROLE, await governor.getAddress());
  
  // Renounce admin (fully decentralized)
  await timelock.renounceRole(ADMIN_ROLE, deployer.address);
  
  console.log("Setup complete!");
}

main().catch(console.error);
```

## Frontend Integration

```typescript
import { ethers } from 'ethers';

const GOVERNOR_ABI = [
  'function propose(address[] targets, uint256[] values, bytes[] calldatas, string description) returns (uint256)',
  'function castVote(uint256 proposalId, uint8 support) returns (uint256)',
  'function queue(address[] targets, uint256[] values, bytes[] calldatas, bytes32 descriptionHash) returns (uint256)',
  'function execute(address[] targets, uint256[] values, bytes[] calldatas, bytes32 descriptionHash) returns (uint256)',
  'function state(uint256 proposalId) view returns (uint8)',
  'function proposalVotes(uint256 proposalId) view returns (uint256 againstVotes, uint256 forVotes, uint256 abstainVotes)',
];

async function createProposal(
  governor: ethers.Contract,
  treasury: string,
  recipient: string,
  amount: string
) {
  const treasuryInterface = new ethers.Interface([
    'function releaseETH(address to, uint256 amount)',
  ]);
  
  const targets = [treasury];
  const values = [0];
  const calldatas = [
    treasuryInterface.encodeFunctionData('releaseETH', [
      recipient,
      ethers.parseEther(amount),
    ]),
  ];
  const description = `Transfer ${amount} ETH to ${recipient}`;
  
  const tx = await governor.propose(targets, values, calldatas, description);
  const receipt = await tx.wait();
  
  // Get proposal ID from logs
  const event = receipt.logs.find(
    (log: any) => log.fragment?.name === 'ProposalCreated'
  );
  
  return event.args.proposalId;
}

async function vote(governor: ethers.Contract, proposalId: bigint, support: number) {
  // support: 0 = Against, 1 = For, 2 = Abstain
  const tx = await governor.castVote(proposalId, support);
  await tx.wait();
}

async function getProposalState(governor: ethers.Contract, proposalId: bigint) {
  const state = await governor.state(proposalId);
  const states = [
    'Pending',
    'Active', 
    'Canceled',
    'Defeated',
    'Succeeded',
    'Queued',
    'Expired',
    'Executed',
  ];
  return states[state];
}
```

## Tests

```typescript
import { expect } from "chai";
import { ethers } from "hardhat";
import { time } from "@nomicfoundation/hardhat-network-helpers";

describe("DAO", function () {
  let token, timelock, governor, treasury;
  let owner, alice, bob;

  beforeEach(async function () {
    [owner, alice, bob] = await ethers.getSigners();
    // Deploy all contracts...
    
    // Distribute tokens and delegate
    await token.transfer(alice.address, ethers.parseEther("10000"));
    await token.connect(alice).delegate(alice.address);
  });

  it("Should create and pass proposal", async function () {
    // Create proposal
    const targets = [treasury.target];
    const values = [0];
    const calldatas = [
      treasury.interface.encodeFunctionData("releaseETH", [
        bob.address,
        ethers.parseEther("1"),
      ]),
    ];
    const description = "Send 1 ETH to Bob";
    
    const proposalId = await governor.propose(
      targets,
      values,
      calldatas,
      description
    );
    
    // Wait for voting delay
    await time.increase(7201);
    
    // Vote
    await governor.connect(alice).castVote(proposalId, 1);
    
    // Wait for voting period
    await time.increase(50401);
    
    // Queue
    const descriptionHash = ethers.keccak256(ethers.toUtf8Bytes(description));
    await governor.queue(targets, values, calldatas, descriptionHash);
    
    // Wait for timelock
    await time.increase(86401);
    
    // Execute
    await governor.execute(targets, values, calldatas, descriptionHash);
    
    // Verify
    expect(await ethers.provider.getBalance(bob.address)).to.be.gt(0);
  });
});
```

## Next Steps

1. Add proposal categories
2. Implement vote delegation UI
3. Add off-chain voting (Snapshot)
4. Create proposal templates
5. Build governance dashboard
