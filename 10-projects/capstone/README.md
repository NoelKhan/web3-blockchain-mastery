# Capstone Project: DeFi Aggregator Platform

> Build a complete DeFi application combining multiple concepts

## Overview

Build a production-ready DeFi aggregator that:

- Aggregates swaps across multiple DEXs
- Integrates yield farming opportunities
- Provides portfolio tracking
- Includes governance for protocol decisions
- Uses cross-chain bridging

**Time:** 40-60 hours  
**Difficulty:** Expert

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                 DEFI AGGREGATOR ARCHITECTURE                    │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                     FRONTEND (Next.js)                    │  │
│  │  • Wallet connection (wagmi)                              │  │
│  │  • Swap interface                                         │  │
│  │  • Yield dashboard                                        │  │
│  │  • Portfolio tracker                                      │  │
│  │  • Governance UI                                          │  │
│  └─────────────────────────┬────────────────────────────────┘  │
│                            │                                    │
│  ┌─────────────────────────┴────────────────────────────────┐  │
│  │                    SMART CONTRACTS                        │  │
│  │                                                           │  │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐         │  │
│  │  │ SwapRouter  │ │YieldManager │ │  Governor   │         │  │
│  │  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘         │  │
│  │         │               │               │                 │  │
│  │         ▼               ▼               ▼                 │  │
│  │  ┌─────────────────────────────────────────────────────┐ │  │
│  │  │                 Protocol Token (AGG)                 │ │  │
│  │  └─────────────────────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    INFRASTRUCTURE                         │  │
│  │  • The Graph (indexing)                                   │  │
│  │  • Chainlink (price feeds)                                │  │
│  │  • CCIP (cross-chain)                                     │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Smart Contracts

### 1. Protocol Token

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Permit.sol";
import "@openzeppelin/contracts/token/ERC20/extensions/ERC20Votes.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

contract AggToken is ERC20, ERC20Permit, ERC20Votes, Ownable {
    uint256 public constant MAX_SUPPLY = 100_000_000e18;
    
    mapping(address => bool) public minters;
    
    constructor() 
        ERC20("DeFi Aggregator", "AGG") 
        ERC20Permit("DeFi Aggregator")
        Ownable(msg.sender)
    {
        // Initial distribution
        _mint(msg.sender, 10_000_000e18); // Team + treasury
    }
    
    function setMinter(address minter, bool allowed) external onlyOwner {
        minters[minter] = allowed;
    }
    
    function mint(address to, uint256 amount) external {
        require(minters[msg.sender], "Not authorized");
        require(totalSupply() + amount <= MAX_SUPPLY, "Exceeds max supply");
        _mint(to, amount);
    }
    
    function _update(address from, address to, uint256 amount)
        internal override(ERC20, ERC20Votes)
    {
        super._update(from, to, amount);
    }
    
    function nonces(address owner) public view override(ERC20Permit, Nonces) returns (uint256) {
        return super.nonces(owner);
    }
}
```

### 2. DEX Aggregator Router

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

interface IDEXRouter {
    function getAmountsOut(uint amountIn, address[] calldata path) 
        external view returns (uint[] memory amounts);
    function swapExactTokensForTokens(
        uint amountIn, uint amountOutMin, address[] calldata path,
        address to, uint deadline
    ) external returns (uint[] memory amounts);
}

contract SwapAggregator is Ownable, ReentrancyGuard {
    using SafeERC20 for IERC20;
    
    struct Route {
        address router;
        address[] path;
        uint256 expectedOutput;
    }
    
    mapping(address => bool) public supportedRouters;
    address public feeCollector;
    uint256 public feeRate = 30; // 0.3% = 30 basis points
    
    event Swap(
        address indexed user,
        address indexed tokenIn,
        address indexed tokenOut,
        uint256 amountIn,
        uint256 amountOut,
        address router
    );
    
    constructor(address _feeCollector) Ownable(msg.sender) {
        feeCollector = _feeCollector;
    }
    
    function addRouter(address router) external onlyOwner {
        supportedRouters[router] = true;
    }
    
    /**
     * @notice Get best quote across all DEXs
     */
    function getBestQuote(
        address tokenIn,
        address tokenOut,
        uint256 amountIn
    ) external view returns (address bestRouter, uint256 bestOutput) {
        address[] memory routers = getRouters();
        address[] memory path = new address[](2);
        path[0] = tokenIn;
        path[1] = tokenOut;
        
        for (uint i = 0; i < routers.length; i++) {
            try IDEXRouter(routers[i]).getAmountsOut(amountIn, path) returns (uint[] memory amounts) {
                if (amounts[1] > bestOutput) {
                    bestOutput = amounts[1];
                    bestRouter = routers[i];
                }
            } catch {}
        }
    }
    
    /**
     * @notice Execute swap on best DEX
     */
    function swap(
        address tokenIn,
        address tokenOut,
        uint256 amountIn,
        uint256 minAmountOut,
        uint256 deadline
    ) external nonReentrant returns (uint256 amountOut) {
        require(block.timestamp <= deadline, "Expired");
        
        // Transfer tokens from user
        IERC20(tokenIn).safeTransferFrom(msg.sender, address(this), amountIn);
        
        // Deduct fee
        uint256 fee = (amountIn * feeRate) / 10000;
        uint256 swapAmount = amountIn - fee;
        IERC20(tokenIn).safeTransfer(feeCollector, fee);
        
        // Find best route
        (address bestRouter, ) = this.getBestQuote(tokenIn, tokenOut, swapAmount);
        require(bestRouter != address(0), "No route found");
        
        // Approve router
        IERC20(tokenIn).approve(bestRouter, swapAmount);
        
        // Execute swap
        address[] memory path = new address[](2);
        path[0] = tokenIn;
        path[1] = tokenOut;
        
        uint[] memory amounts = IDEXRouter(bestRouter).swapExactTokensForTokens(
            swapAmount,
            minAmountOut,
            path,
            msg.sender,
            deadline
        );
        
        amountOut = amounts[amounts.length - 1];
        
        emit Swap(msg.sender, tokenIn, tokenOut, amountIn, amountOut, bestRouter);
    }
    
    /**
     * @notice Execute swap across multiple DEXs for best execution
     */
    function splitSwap(
        address tokenIn,
        address tokenOut,
        uint256 amountIn,
        Route[] calldata routes,
        uint256 minAmountOut,
        uint256 deadline
    ) external nonReentrant returns (uint256 totalOut) {
        require(block.timestamp <= deadline, "Expired");
        
        IERC20(tokenIn).safeTransferFrom(msg.sender, address(this), amountIn);
        
        uint256 fee = (amountIn * feeRate) / 10000;
        IERC20(tokenIn).safeTransfer(feeCollector, fee);
        
        uint256 remaining = amountIn - fee;
        
        for (uint i = 0; i < routes.length; i++) {
            require(supportedRouters[routes[i].router], "Unsupported router");
            
            uint256 routeAmount = i == routes.length - 1 
                ? remaining 
                : routes[i].expectedOutput;
            
            IERC20(tokenIn).approve(routes[i].router, routeAmount);
            
            uint[] memory amounts = IDEXRouter(routes[i].router).swapExactTokensForTokens(
                routeAmount,
                0,
                routes[i].path,
                msg.sender,
                deadline
            );
            
            totalOut += amounts[amounts.length - 1];
            remaining -= routeAmount;
        }
        
        require(totalOut >= minAmountOut, "Insufficient output");
    }
    
    function getRouters() public view returns (address[] memory) {
        // Return list of supported routers
        // In production: maintain dynamic array
    }
}
```

### 3. Yield Aggregator

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC20/utils/SafeERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

interface IYieldStrategy {
    function deposit(uint256 amount) external;
    function withdraw(uint256 amount) external;
    function harvest() external returns (uint256);
    function balanceOf(address account) external view returns (uint256);
    function totalAssets() external view returns (uint256);
    function apy() external view returns (uint256);
}

contract YieldAggregator is Ownable {
    using SafeERC20 for IERC20;
    
    struct Strategy {
        address strategyAddress;
        bool active;
        uint256 allocation; // Percentage (10000 = 100%)
    }
    
    IERC20 public baseToken;
    Strategy[] public strategies;
    
    mapping(address => uint256) public userDeposits;
    uint256 public totalDeposits;
    
    event Deposit(address indexed user, uint256 amount);
    event Withdraw(address indexed user, uint256 amount);
    event Rebalance(uint256 timestamp);
    
    constructor(address _baseToken) Ownable(msg.sender) {
        baseToken = IERC20(_baseToken);
    }
    
    function addStrategy(address strategy, uint256 allocation) external onlyOwner {
        strategies.push(Strategy({
            strategyAddress: strategy,
            active: true,
            allocation: allocation
        }));
    }
    
    /**
     * @notice Deposit and auto-allocate to best strategies
     */
    function deposit(uint256 amount) external {
        baseToken.safeTransferFrom(msg.sender, address(this), amount);
        
        userDeposits[msg.sender] += amount;
        totalDeposits += amount;
        
        // Allocate to strategies
        _allocate(amount);
        
        emit Deposit(msg.sender, amount);
    }
    
    /**
     * @notice Withdraw from strategies
     */
    function withdraw(uint256 amount) external {
        require(userDeposits[msg.sender] >= amount, "Insufficient balance");
        
        userDeposits[msg.sender] -= amount;
        totalDeposits -= amount;
        
        // Withdraw from strategies proportionally
        _deallocate(amount);
        
        baseToken.safeTransfer(msg.sender, amount);
        
        emit Withdraw(msg.sender, amount);
    }
    
    /**
     * @notice Rebalance across strategies based on APY
     */
    function rebalance() external onlyOwner {
        // Withdraw all from strategies
        for (uint i = 0; i < strategies.length; i++) {
            if (strategies[i].active) {
                IYieldStrategy strat = IYieldStrategy(strategies[i].strategyAddress);
                uint256 balance = strat.balanceOf(address(this));
                if (balance > 0) {
                    strat.withdraw(balance);
                }
            }
        }
        
        // Re-allocate based on current APYs
        uint256 balance = baseToken.balanceOf(address(this));
        _allocate(balance);
        
        emit Rebalance(block.timestamp);
    }
    
    /**
     * @notice Harvest rewards from all strategies
     */
    function harvest() external returns (uint256 totalRewards) {
        for (uint i = 0; i < strategies.length; i++) {
            if (strategies[i].active) {
                IYieldStrategy strat = IYieldStrategy(strategies[i].strategyAddress);
                totalRewards += strat.harvest();
            }
        }
        
        // Reinvest rewards
        if (totalRewards > 0) {
            _allocate(totalRewards);
        }
    }
    
    function _allocate(uint256 amount) internal {
        for (uint i = 0; i < strategies.length; i++) {
            if (strategies[i].active && strategies[i].allocation > 0) {
                uint256 strategyAmount = (amount * strategies[i].allocation) / 10000;
                
                baseToken.approve(strategies[i].strategyAddress, strategyAmount);
                IYieldStrategy(strategies[i].strategyAddress).deposit(strategyAmount);
            }
        }
    }
    
    function _deallocate(uint256 amount) internal {
        for (uint i = 0; i < strategies.length; i++) {
            if (strategies[i].active && strategies[i].allocation > 0) {
                uint256 strategyAmount = (amount * strategies[i].allocation) / 10000;
                IYieldStrategy(strategies[i].strategyAddress).withdraw(strategyAmount);
            }
        }
    }
    
    function getAPY() external view returns (uint256 weightedAPY) {
        for (uint i = 0; i < strategies.length; i++) {
            if (strategies[i].active) {
                uint256 stratAPY = IYieldStrategy(strategies[i].strategyAddress).apy();
                weightedAPY += (stratAPY * strategies[i].allocation) / 10000;
            }
        }
    }
}
```

## Subgraph Schema

```graphql
# schema.graphql
type User @entity {
  id: ID!
  totalSwapVolume: BigInt!
  totalDeposits: BigInt!
  swaps: [Swap!]! @derivedFrom(field: "user")
  deposits: [Deposit!]! @derivedFrom(field: "user")
}

type Swap @entity {
  id: ID!
  user: User!
  tokenIn: Token!
  tokenOut: Token!
  amountIn: BigInt!
  amountOut: BigInt!
  router: Bytes!
  timestamp: BigInt!
  blockNumber: BigInt!
}

type Deposit @entity {
  id: ID!
  user: User!
  amount: BigInt!
  strategy: Strategy!
  timestamp: BigInt!
}

type Token @entity {
  id: ID!
  symbol: String!
  decimals: Int!
  totalVolume: BigInt!
}

type Strategy @entity {
  id: ID!
  address: Bytes!
  tvl: BigInt!
  apy: BigInt!
  active: Boolean!
}

type ProtocolMetrics @entity {
  id: ID!
  totalVolume: BigInt!
  totalTVL: BigInt!
  totalUsers: BigInt!
  totalSwaps: BigInt!
}
```

## Frontend Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── page.tsx           # Home
│   │   ├── swap/
│   │   │   └── page.tsx       # Swap interface
│   │   ├── earn/
│   │   │   └── page.tsx       # Yield opportunities
│   │   ├── portfolio/
│   │   │   └── page.tsx       # Portfolio tracker
│   │   └── governance/
│   │       └── page.tsx       # DAO governance
│   ├── components/
│   │   ├── SwapWidget.tsx
│   │   ├── YieldCard.tsx
│   │   ├── PortfolioChart.tsx
│   │   └── ProposalCard.tsx
│   ├── hooks/
│   │   ├── useSwap.ts
│   │   ├── useYield.ts
│   │   └── useGovernance.ts
│   └── lib/
│       ├── contracts.ts
│       └── subgraph.ts
├── package.json
└── next.config.js
```

## Development Phases

### Phase 1: Core Contracts (Week 1-2)

- [ ] Protocol token with governance
- [ ] Swap aggregator router
- [ ] Basic yield aggregator
- [ ] Unit tests (100% coverage)

### Phase 2: Infrastructure (Week 3)

- [ ] Subgraph deployment
- [ ] Chainlink price feed integration
- [ ] Backend API for route optimization

### Phase 3: Frontend (Week 4-5)

- [ ] Next.js setup with wagmi
- [ ] Swap interface
- [ ] Yield dashboard
- [ ] Portfolio tracking

### Phase 4: Governance (Week 6)

- [ ] Governor contract
- [ ] Timelock
- [ ] Governance UI
- [ ] Proposal templates

### Phase 5: Cross-Chain (Week 7-8)

- [ ] CCIP bridge integration
- [ ] Multi-chain deployment
- [ ] Cross-chain yield

### Phase 6: Audit & Launch (Week 9-10)

- [ ] Internal audit
- [ ] Bug bounty program
- [ ] Testnet deployment
- [ ] Documentation
- [ ] Mainnet launch

## Testing Requirements

```bash
# Unit tests
npx hardhat test

# Coverage
npx hardhat coverage

# Gas report
REPORT_GAS=true npx hardhat test

# Fuzzing
forge test --fuzz-runs 10000

# Slither
slither . --print human-summary
```

## Deployment Checklist

- [ ] All tests passing
- [ ] 100% code coverage
- [ ] Slither/Mythril clean
- [ ] Fuzzing completed
- [ ] Multi-sig ownership
- [ ] Emergency pause implemented
- [ ] Rate limiting active
- [ ] Monitoring setup
- [ ] Documentation complete
- [ ] Bug bounty active

## Resources

- [OpenZeppelin Contracts](https://docs.openzeppelin.com/contracts)
- [Chainlink Docs](https://docs.chain.link/)
- [The Graph](https://thegraph.com/docs/)
- [Wagmi](https://wagmi.sh/)

---

**Congratulations!** Completing this capstone demonstrates production-level DeFi development skills.
