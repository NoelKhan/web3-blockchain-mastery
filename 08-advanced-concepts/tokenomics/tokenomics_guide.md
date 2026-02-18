# Tokenomics Design

> Economic design of tokens

## What is Tokenomics?

The economic model that governs a token's:

- Supply & distribution
- Utility & demand drivers
- Incentive mechanisms
- Value capture

```
┌────────────────────────────────────────────────────────────────┐
│                  TOKENOMICS COMPONENTS                          │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  SUPPLY SIDE                      DEMAND SIDE                   │
│  ───────────                      ───────────                   │
│  • Max supply                     • Utility (fees, governance) │
│  • Emission schedule              • Staking rewards            │
│  • Inflation rate                 • Speculation                │
│  • Burn mechanisms                • Network effects            │
│                                                                 │
│              VALUE = f(Supply, Demand, Utility)                │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Supply Models

### Fixed Supply

```solidity
// Bitcoin-style: Fixed cap, decreasing emissions
uint256 public constant MAX_SUPPLY = 21_000_000e18;
uint256 public emissionRate = 50e18; // Halves every 4 years

function mint() external {
    require(totalSupply() + emissionRate <= MAX_SUPPLY);
    _mint(miner, emissionRate);
}

function halving() external {
    emissionRate = emissionRate / 2;
}
```

### Inflationary

```solidity
// Staking rewards model: Continuous inflation
uint256 public inflationRate = 5e16; // 5% per year

function mintInflation() external {
    uint256 yearlyMint = totalSupply() * inflationRate / 1e18;
    _mint(stakingPool, yearlyMint / 365);
}
```

### Deflationary

```solidity
// Burn on transaction
uint256 public burnRate = 1e16; // 1% burn

function transfer(address to, uint256 amount) public override returns (bool) {
    uint256 burnAmount = amount * burnRate / 1e18;
    _burn(msg.sender, burnAmount);
    return super.transfer(to, amount - burnAmount);
}
```

### Elastic Supply

```solidity
// Rebase token: Supply adjusts to target price
function rebase() external {
    uint256 currentPrice = oracle.getPrice();
    uint256 targetPrice = 1e18; // $1
    
    int256 supplyDelta = int256(totalSupply()) * 
        (int256(currentPrice) - int256(targetPrice)) / int256(targetPrice);
    
    if (supplyDelta > 0) {
        _mint(address(this), uint256(supplyDelta));
    } else {
        _burn(address(this), uint256(-supplyDelta));
    }
}
```

## Distribution Models

```
┌────────────────────────────────────────────────────────────────┐
│                TYPICAL TOKEN DISTRIBUTION                       │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────┐           │
│  │                                                  │           │
│  │   Team & Advisors      15%  ████░░░░░░░░░░░░   │           │
│  │   (4 year vest, 1yr cliff)                      │           │
│  │                                                  │           │
│  │   Investors            20%  █████░░░░░░░░░░░   │           │
│  │   (2-4 year vest)                               │           │
│  │                                                  │           │
│  │   Community/Airdrop    15%  ████░░░░░░░░░░░░   │           │
│  │   (immediate or staged)                         │           │
│  │                                                  │           │
│  │   Ecosystem Fund       25%  ██████░░░░░░░░░░   │           │
│  │   (grants, partnerships)                        │           │
│  │                                                  │           │
│  │   Liquidity Mining     20%  █████░░░░░░░░░░░   │           │
│  │   (distributed over time)                       │           │
│  │                                                  │           │
│  │   Treasury              5%  █░░░░░░░░░░░░░░░   │           │
│  │   (DAO controlled)                              │           │
│  │                                                  │           │
│  └─────────────────────────────────────────────────┘           │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Vesting Contract

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";

contract TokenVesting {
    using SafeERC20 for IERC20;
    
    struct VestingSchedule {
        uint256 totalAmount;
        uint256 startTime;
        uint256 cliffDuration;
        uint256 vestingDuration;
        uint256 released;
    }
    
    IERC20 public token;
    mapping(address => VestingSchedule) public vestingSchedules;
    
    event TokensReleased(address beneficiary, uint256 amount);
    
    constructor(address _token) {
        token = IERC20(_token);
    }
    
    function createVestingSchedule(
        address beneficiary,
        uint256 totalAmount,
        uint256 startTime,
        uint256 cliffDuration,
        uint256 vestingDuration
    ) external {
        require(vestingSchedules[beneficiary].totalAmount == 0, "Schedule exists");
        
        vestingSchedules[beneficiary] = VestingSchedule({
            totalAmount: totalAmount,
            startTime: startTime,
            cliffDuration: cliffDuration,
            vestingDuration: vestingDuration,
            released: 0
        });
        
        token.safeTransferFrom(msg.sender, address(this), totalAmount);
    }
    
    function release(address beneficiary) external {
        VestingSchedule storage schedule = vestingSchedules[beneficiary];
        
        uint256 releasable = vestedAmount(beneficiary) - schedule.released;
        require(releasable > 0, "Nothing to release");
        
        schedule.released += releasable;
        token.safeTransfer(beneficiary, releasable);
        
        emit TokensReleased(beneficiary, releasable);
    }
    
    function vestedAmount(address beneficiary) public view returns (uint256) {
        VestingSchedule storage schedule = vestingSchedules[beneficiary];
        
        if (block.timestamp < schedule.startTime + schedule.cliffDuration) {
            return 0;
        }
        
        if (block.timestamp >= schedule.startTime + schedule.vestingDuration) {
            return schedule.totalAmount;
        }
        
        uint256 elapsed = block.timestamp - schedule.startTime;
        return schedule.totalAmount * elapsed / schedule.vestingDuration;
    }
}
```

## Utility Design

### Fee Token

```solidity
// Protocol fees paid in token
function swap(uint256 amount) external {
    uint256 fee = amount * feeRate / 1e18;
    
    // Pay fee in protocol token
    protocolToken.transferFrom(msg.sender, treasury, fee);
    
    // Or burn for deflation
    protocolToken.burn(msg.sender, fee);
}
```

### Governance Token

```solidity
// Voting power based on holdings
function vote(uint256 proposalId, bool support) external {
    uint256 votingPower = token.balanceOf(msg.sender);
    // Or use staked balance for ve-tokenomics
    // uint256 votingPower = veToken.balanceOf(msg.sender);
    
    if (support) {
        proposals[proposalId].forVotes += votingPower;
    } else {
        proposals[proposalId].againstVotes += votingPower;
    }
}
```

### Staking for Benefits

```solidity
// Tiered benefits based on stake
function getDiscount(address user) public view returns (uint256) {
    uint256 staked = stakingContract.stakedBalance(user);
    
    if (staked >= 100_000e18) return 50e16;  // 50% discount
    if (staked >= 10_000e18) return 25e16;   // 25% discount
    if (staked >= 1_000e18) return 10e16;    // 10% discount
    return 0;
}
```

## Ve-Tokenomics (Vote-Escrow)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title VotingEscrow
 * @notice Lock tokens for voting power (Curve-style)
 */
contract VotingEscrow {
    struct Lock {
        uint256 amount;
        uint256 end;
    }
    
    IERC20 public token;
    mapping(address => Lock) public locks;
    
    uint256 public constant MAX_LOCK = 4 * 365 days;
    
    function createLock(uint256 amount, uint256 duration) external {
        require(duration <= MAX_LOCK, "Lock too long");
        require(locks[msg.sender].amount == 0, "Lock exists");
        
        locks[msg.sender] = Lock({
            amount: amount,
            end: block.timestamp + duration
        });
        
        token.transferFrom(msg.sender, address(this), amount);
    }
    
    /**
     * @notice Voting power decays linearly to 0 at unlock
     */
    function votingPower(address user) public view returns (uint256) {
        Lock storage lock = locks[user];
        
        if (block.timestamp >= lock.end) return 0;
        
        uint256 remaining = lock.end - block.timestamp;
        return lock.amount * remaining / MAX_LOCK;
    }
    
    function withdraw() external {
        Lock storage lock = locks[msg.sender];
        require(block.timestamp >= lock.end, "Still locked");
        
        uint256 amount = lock.amount;
        delete locks[msg.sender];
        
        token.transfer(msg.sender, amount);
    }
}
```

## Flywheel Design

```
┌────────────────────────────────────────────────────────────────┐
│                   TOKENOMICS FLYWHEEL                           │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│                    ┌───────────────┐                           │
│         ┌─────────►│  More Users   │◄─────────┐                │
│         │          └───────┬───────┘          │                │
│         │                  │                   │                │
│         │                  ▼                   │                │
│  ┌──────┴──────┐   ┌───────────────┐   ┌──────┴──────┐        │
│  │ Token Value │   │   More TVL    │   │  More Fees  │        │
│  │  Increases  │◄──┤               ├──►│  Generated  │        │
│  └──────┬──────┘   └───────────────┘   └──────┬──────┘        │
│         │                                      │                │
│         │          ┌───────────────┐          │                │
│         └─────────►│ More Stakers  │◄─────────┘                │
│                    │ (buy pressure) │                          │
│                    └───────────────┘                           │
│                                                                 │
│  Key: Align incentives so growth creates more growth           │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Red Flags

```
⚠️ TOKENOMICS RED FLAGS

❌ Team allocation > 30%
❌ No vesting for team/investors  
❌ Concentrated ownership
❌ No clear utility
❌ Unsustainable APYs (ponzinomics)
❌ Inflationary with no burn/sink
❌ Complex mechanisms hiding flaws
❌ Short lockups for insiders
```

## Examples

| Protocol | Model | Key Mechanism |
|----------|-------|---------------|
| Bitcoin | Fixed supply | Halvings |
| Ethereum | Slight inflation + burn | EIP-1559 |
| Curve | ve-tokenomics | Vote locking |
| Uniswap | Fee switch (inactive) | Governance |
| MakerDAO | Burn & mint | Surplus auctions |
