# DAOs & Governance

> Decentralized decision making

## What is a DAO?

Decentralized Autonomous Organization:

- On-chain voting
- Treasury management
- No central authority
- Code-enforced rules

```
┌────────────────────────────────────────────────────────────────┐
│                    DAO STRUCTURE                                │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  TOKEN HOLDERS                                                  │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐                               │
│  │100  │ │50   │ │200  │ │150  │ ← Voting power               │
│  │tokens│ │tokens│ │tokens│ │tokens│                           │
│  └──┬──┘ └──┬──┘ └──┬──┘ └──┬──┘                               │
│     │       │       │       │                                   │
│     └───────┴───────┴───────┘                                   │
│                 │                                               │
│                 ▼                                               │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  GOVERNANCE CONTRACT                                     │   │
│  │  • Proposal creation                                     │   │
│  │  • Voting (For/Against/Abstain)                         │   │
│  │  • Quorum requirements                                   │   │
│  │  • Timelock execution                                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                 │                                               │
│                 ▼                                               │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  TREASURY / CONTROLLED CONTRACTS                         │   │
│  │  • Protocol parameters                                   │   │
│  │  • Fund allocation                                       │   │
│  │  • Upgrades                                              │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## OpenZeppelin Governor

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/governance/Governor.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorSettings.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorCountingSimple.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorVotes.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorVotesQuorumFraction.sol";
import "@openzeppelin/contracts/governance/extensions/GovernorTimelockControl.sol";

contract MyGovernor is 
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
        Governor("MyDAO")
        GovernorSettings(
            1 days,      // Voting delay (time before voting starts)
            1 weeks,     // Voting period
            100e18       // Proposal threshold (tokens needed to propose)
        )
        GovernorVotes(_token)
        GovernorVotesQuorumFraction(4)  // 4% of total supply needed
        GovernorTimelockControl(_timelock)
    {}

    // Required overrides for multiple inheritance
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

## Governance Token

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Permit.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Votes.sol";

contract GovernanceToken is ERC20, ERC20Permit, ERC20Votes {
    constructor() ERC20("MyDAO Token", "DAO") ERC20Permit("MyDAO Token") {
        _mint(msg.sender, 1_000_000e18);
    }

    // Overrides required for ERC20Votes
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

## Timelock Controller

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/governance/TimelockController.sol";

// Deploy with:
// - minDelay: 2 days
// - proposers: [governorAddress]
// - executors: [address(0)] // Anyone can execute
// - admin: address(0) // No admin
```

## Interacting with Governance

```typescript
import { ethers } from 'ethers';

const governorAbi = [
  'function propose(address[] targets, uint256[] values, bytes[] calldatas, string description) returns (uint256)',
  'function castVote(uint256 proposalId, uint8 support) returns (uint256)',
  'function queue(address[] targets, uint256[] values, bytes[] calldatas, bytes32 descriptionHash) returns (uint256)',
  'function execute(address[] targets, uint256[] values, bytes[] calldatas, bytes32 descriptionHash) returns (uint256)',
  'function state(uint256 proposalId) view returns (uint8)',
];

async function createProposal(governor: ethers.Contract) {
  // Example: Transfer 100 ETH from treasury
  const targets = [treasuryAddress];
  const values = [ethers.parseEther('100')];
  const calldatas = ['0x'];  // No function call, just ETH transfer
  const description = 'Proposal #1: Fund marketing budget';

  const tx = await governor.propose(targets, values, calldatas, description);
  const receipt = await tx.wait();
  
  // Get proposal ID from event
  const event = receipt.logs.find(log => log.fragment?.name === 'ProposalCreated');
  const proposalId = event.args.proposalId;
  
  console.log('Proposal ID:', proposalId);
}

async function vote(governor: ethers.Contract, proposalId: bigint) {
  // Support: 0 = Against, 1 = For, 2 = Abstain
  const tx = await governor.castVote(proposalId, 1);
  await tx.wait();
  console.log('Vote cast!');
}

async function executeProposal(governor: ethers.Contract) {
  const targets = [treasuryAddress];
  const values = [ethers.parseEther('100')];
  const calldatas = ['0x'];
  const descriptionHash = ethers.keccak256(
    ethers.toUtf8Bytes('Proposal #1: Fund marketing budget')
  );

  // First queue
  await governor.queue(targets, values, calldatas, descriptionHash);
  
  // Wait for timelock delay...
  
  // Then execute
  await governor.execute(targets, values, calldatas, descriptionHash);
}
```

## Proposal Lifecycle

```
┌────────────────────────────────────────────────────────────────┐
│                  PROPOSAL STATES                                │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Pending ──► Active ──► Succeeded ──► Queued ──► Executed      │
│     │          │            │                                   │
│     │          │            └──► Expired (not queued in time)  │
│     │          │                                                │
│     │          └──► Defeated (quorum not met or more against)  │
│     │                                                           │
│     └──► Canceled (by proposer)                                │
│                                                                 │
│  Timeline:                                                      │
│  ──────────────────────────────────────────────────────────────│
│  Day 0        Day 1-8        Day 8        Day 10      Day 10+  │
│  Propose      Voting         Succeeded    Queued      Execute  │
│  │            Period         │            │           │         │
│  │◄──Delay──►│◄───────────►│◄──Queue──►│◄─Timelock─►│        │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Vote Delegation

```solidity
// Users must delegate to vote (even to themselves)
token.delegate(myAddress);

// Delegate to someone else
token.delegate(delegateAddress);

// Check voting power at specific block
uint256 votes = token.getPastVotes(address, blockNumber);
```

## DAO Best Practices

```
┌────────────────────────────────────────────────────────────────┐
│                  DAO DESIGN CONSIDERATIONS                      │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  QUORUM                                                         │
│  • Too low: Easy manipulation                                  │
│  • Too high: Proposals never pass                              │
│  • Typical: 2-10% of total supply                              │
│                                                                 │
│  VOTING PERIOD                                                  │
│  • Too short: Not enough participation                         │
│  • Too long: Slow governance                                   │
│  • Typical: 3-7 days                                           │
│                                                                 │
│  TIMELOCK                                                       │
│  • Allows users to exit if they disagree                       │
│  • Prevents flash loan governance attacks                      │
│  • Typical: 1-3 days                                           │
│                                                                 │
│  PROPOSAL THRESHOLD                                             │
│  • Prevents spam proposals                                      │
│  • Typical: 0.1-1% of total supply                             │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Popular DAO Frameworks

| Framework | Features |
|-----------|----------|
| OpenZeppelin Governor | Standard, flexible, audited |
| Compound Governor | Battle-tested, used by many |
| Aragon | Full DAO OS, plugins |
| Snapshot | Off-chain voting, free |
| Tally | Governance dashboard |
