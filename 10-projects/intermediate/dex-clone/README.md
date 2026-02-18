# Project: Build a DEX Clone

> Create a simple Uniswap V2 style AMM

## Overview

Build a decentralized exchange with:

- Liquidity pools
- Token swaps
- LP tokens
- Fee collection

**Time:** 4-6 hours  
**Difficulty:** Intermediate

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      DEX ARCHITECTURE                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐         ┌──────────────┐         ┌─────────┐  │
│  │  Router  │────────►│    Factory   │────────►│  Pair   │  │
│  │          │         │              │         │  Pair   │  │
│  │ swap()   │         │ createPair() │         │  Pair   │  │
│  │ addLiq() │         │ getPair()    │         │  ...    │  │
│  │ removeLiq│         │              │         │         │  │
│  └──────────┘         └──────────────┘         └─────────┘  │
│       │                                              │       │
│       └──────────────────────────────────────────────┘       │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Step 1: LP Token (Pair)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";
import "@openzeppelin/contracts/utils/Math.sol";

contract SimplePair is ERC20, ReentrancyGuard {
    using Math for uint256;
    
    IERC20 public immutable token0;
    IERC20 public immutable token1;
    
    uint256 public reserve0;
    uint256 public reserve1;
    
    uint256 public constant MINIMUM_LIQUIDITY = 1000;
    uint256 public constant FEE_NUMERATOR = 997;  // 0.3% fee
    uint256 public constant FEE_DENOMINATOR = 1000;
    
    event Mint(address indexed sender, uint256 amount0, uint256 amount1);
    event Burn(address indexed sender, uint256 amount0, uint256 amount1, address indexed to);
    event Swap(
        address indexed sender,
        uint256 amount0In,
        uint256 amount1In,
        uint256 amount0Out,
        uint256 amount1Out,
        address indexed to
    );
    event Sync(uint256 reserve0, uint256 reserve1);
    
    constructor(address _token0, address _token1) ERC20("LP Token", "LP") {
        token0 = IERC20(_token0);
        token1 = IERC20(_token1);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // LIQUIDITY
    // ═══════════════════════════════════════════════════════════════
    
    function mint(address to) external nonReentrant returns (uint256 liquidity) {
        uint256 balance0 = token0.balanceOf(address(this));
        uint256 balance1 = token1.balanceOf(address(this));
        uint256 amount0 = balance0 - reserve0;
        uint256 amount1 = balance1 - reserve1;
        
        uint256 _totalSupply = totalSupply();
        
        if (_totalSupply == 0) {
            // First deposit: liquidity = sqrt(amount0 * amount1)
            liquidity = Math.sqrt(amount0 * amount1) - MINIMUM_LIQUIDITY;
            _mint(address(0xdead), MINIMUM_LIQUIDITY);  // Lock minimum
        } else {
            // Subsequent: proportional to existing liquidity
            liquidity = Math.min(
                (amount0 * _totalSupply) / reserve0,
                (amount1 * _totalSupply) / reserve1
            );
        }
        
        require(liquidity > 0, "Insufficient liquidity minted");
        _mint(to, liquidity);
        
        _update(balance0, balance1);
        emit Mint(msg.sender, amount0, amount1);
    }
    
    function burn(address to) external nonReentrant returns (uint256 amount0, uint256 amount1) {
        uint256 balance0 = token0.balanceOf(address(this));
        uint256 balance1 = token1.balanceOf(address(this));
        uint256 liquidity = balanceOf(address(this));
        
        uint256 _totalSupply = totalSupply();
        
        // Calculate proportional amounts
        amount0 = (liquidity * balance0) / _totalSupply;
        amount1 = (liquidity * balance1) / _totalSupply;
        
        require(amount0 > 0 && amount1 > 0, "Insufficient liquidity burned");
        
        _burn(address(this), liquidity);
        
        token0.transfer(to, amount0);
        token1.transfer(to, amount1);
        
        _update(token0.balanceOf(address(this)), token1.balanceOf(address(this)));
        emit Burn(msg.sender, amount0, amount1, to);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // SWAP
    // ═══════════════════════════════════════════════════════════════
    
    function swap(
        uint256 amount0Out,
        uint256 amount1Out,
        address to
    ) external nonReentrant {
        require(amount0Out > 0 || amount1Out > 0, "Insufficient output");
        require(amount0Out < reserve0 && amount1Out < reserve1, "Insufficient liquidity");
        
        // Transfer out
        if (amount0Out > 0) token0.transfer(to, amount0Out);
        if (amount1Out > 0) token1.transfer(to, amount1Out);
        
        // Get new balances
        uint256 balance0 = token0.balanceOf(address(this));
        uint256 balance1 = token1.balanceOf(address(this));
        
        // Calculate amounts in
        uint256 amount0In = balance0 > reserve0 - amount0Out 
            ? balance0 - (reserve0 - amount0Out) : 0;
        uint256 amount1In = balance1 > reserve1 - amount1Out 
            ? balance1 - (reserve1 - amount1Out) : 0;
        
        require(amount0In > 0 || amount1In > 0, "Insufficient input");
        
        // Verify K (with fee)
        // (balance0 * 1000 - amount0In * 3) * (balance1 * 1000 - amount1In * 3) >= reserve0 * reserve1 * 1000^2
        uint256 balance0Adjusted = balance0 * 1000 - amount0In * 3;
        uint256 balance1Adjusted = balance1 * 1000 - amount1In * 3;
        
        require(
            balance0Adjusted * balance1Adjusted >= reserve0 * reserve1 * 1000000,
            "K"
        );
        
        _update(balance0, balance1);
        emit Swap(msg.sender, amount0In, amount1In, amount0Out, amount1Out, to);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // HELPERS
    // ═══════════════════════════════════════════════════════════════
    
    function _update(uint256 balance0, uint256 balance1) private {
        reserve0 = balance0;
        reserve1 = balance1;
        emit Sync(reserve0, reserve1);
    }
    
    function getReserves() external view returns (uint256, uint256) {
        return (reserve0, reserve1);
    }
    
    // Calculate output amount given input
    function getAmountOut(
        uint256 amountIn,
        uint256 reserveIn,
        uint256 reserveOut
    ) public pure returns (uint256 amountOut) {
        uint256 amountInWithFee = amountIn * FEE_NUMERATOR;
        uint256 numerator = amountInWithFee * reserveOut;
        uint256 denominator = (reserveIn * FEE_DENOMINATOR) + amountInWithFee;
        amountOut = numerator / denominator;
    }
}
```

## Step 2: Factory

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./SimplePair.sol";

contract SimpleFactory {
    mapping(address => mapping(address => address)) public getPair;
    address[] public allPairs;
    
    event PairCreated(address indexed token0, address indexed token1, address pair, uint256 index);
    
    function createPair(address tokenA, address tokenB) external returns (address pair) {
        require(tokenA != tokenB, "Identical addresses");
        
        (address token0, address token1) = tokenA < tokenB 
            ? (tokenA, tokenB) 
            : (tokenB, tokenA);
        
        require(token0 != address(0), "Zero address");
        require(getPair[token0][token1] == address(0), "Pair exists");
        
        pair = address(new SimplePair(token0, token1));
        
        getPair[token0][token1] = pair;
        getPair[token1][token0] = pair;
        allPairs.push(pair);
        
        emit PairCreated(token0, token1, pair, allPairs.length);
    }
    
    function allPairsLength() external view returns (uint256) {
        return allPairs.length;
    }
}
```

## Step 3: Router

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "./SimpleFactory.sol";
import "./SimplePair.sol";
import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract SimpleRouter {
    SimpleFactory public immutable factory;
    
    constructor(address _factory) {
        factory = SimpleFactory(_factory);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // ADD LIQUIDITY
    // ═══════════════════════════════════════════════════════════════
    
    function addLiquidity(
        address tokenA,
        address tokenB,
        uint256 amountADesired,
        uint256 amountBDesired,
        uint256 amountAMin,
        uint256 amountBMin,
        address to
    ) external returns (uint256 amountA, uint256 amountB, uint256 liquidity) {
        // Create pair if doesn't exist
        if (factory.getPair(tokenA, tokenB) == address(0)) {
            factory.createPair(tokenA, tokenB);
        }
        
        // Calculate optimal amounts
        (amountA, amountB) = _calculateLiquidity(
            tokenA, tokenB,
            amountADesired, amountBDesired,
            amountAMin, amountBMin
        );
        
        address pair = factory.getPair(tokenA, tokenB);
        
        // Transfer tokens to pair
        IERC20(tokenA).transferFrom(msg.sender, pair, amountA);
        IERC20(tokenB).transferFrom(msg.sender, pair, amountB);
        
        // Mint LP tokens
        liquidity = SimplePair(pair).mint(to);
    }
    
    function _calculateLiquidity(
        address tokenA,
        address tokenB,
        uint256 amountADesired,
        uint256 amountBDesired,
        uint256 amountAMin,
        uint256 amountBMin
    ) internal view returns (uint256 amountA, uint256 amountB) {
        address pair = factory.getPair(tokenA, tokenB);
        
        if (pair == address(0)) {
            return (amountADesired, amountBDesired);
        }
        
        (uint256 reserveA, uint256 reserveB) = _getReserves(tokenA, tokenB);
        
        if (reserveA == 0 && reserveB == 0) {
            return (amountADesired, amountBDesired);
        }
        
        uint256 amountBOptimal = (amountADesired * reserveB) / reserveA;
        
        if (amountBOptimal <= amountBDesired) {
            require(amountBOptimal >= amountBMin, "Insufficient B");
            return (amountADesired, amountBOptimal);
        }
        
        uint256 amountAOptimal = (amountBDesired * reserveA) / reserveB;
        require(amountAOptimal <= amountADesired && amountAOptimal >= amountAMin, "Insufficient A");
        return (amountAOptimal, amountBDesired);
    }
    
    // ═══════════════════════════════════════════════════════════════
    // REMOVE LIQUIDITY
    // ═══════════════════════════════════════════════════════════════
    
    function removeLiquidity(
        address tokenA,
        address tokenB,
        uint256 liquidity,
        uint256 amountAMin,
        uint256 amountBMin,
        address to
    ) external returns (uint256 amountA, uint256 amountB) {
        address pair = factory.getPair(tokenA, tokenB);
        
        // Transfer LP tokens to pair
        IERC20(pair).transferFrom(msg.sender, pair, liquidity);
        
        // Burn and receive tokens
        (uint256 amount0, uint256 amount1) = SimplePair(pair).burn(to);
        
        (address token0,) = _sortTokens(tokenA, tokenB);
        (amountA, amountB) = tokenA == token0 
            ? (amount0, amount1) 
            : (amount1, amount0);
        
        require(amountA >= amountAMin, "Insufficient A");
        require(amountB >= amountBMin, "Insufficient B");
    }
    
    // ═══════════════════════════════════════════════════════════════
    // SWAP
    // ═══════════════════════════════════════════════════════════════
    
    function swapExactTokensForTokens(
        uint256 amountIn,
        uint256 amountOutMin,
        address[] calldata path,
        address to
    ) external returns (uint256[] memory amounts) {
        amounts = getAmountsOut(amountIn, path);
        require(amounts[amounts.length - 1] >= amountOutMin, "Insufficient output");
        
        // Transfer input to first pair
        address pair = factory.getPair(path[0], path[1]);
        IERC20(path[0]).transferFrom(msg.sender, pair, amounts[0]);
        
        // Execute swaps
        _swap(amounts, path, to);
    }
    
    function _swap(
        uint256[] memory amounts,
        address[] calldata path,
        address to
    ) internal {
        for (uint256 i; i < path.length - 1; i++) {
            (address input, address output) = (path[i], path[i + 1]);
            (address token0,) = _sortTokens(input, output);
            
            uint256 amountOut = amounts[i + 1];
            (uint256 amount0Out, uint256 amount1Out) = input == token0
                ? (uint256(0), amountOut)
                : (amountOut, uint256(0));
            
            address nextTo = i < path.length - 2
                ? factory.getPair(output, path[i + 2])
                : to;
            
            SimplePair(factory.getPair(input, output)).swap(
                amount0Out, amount1Out, nextTo
            );
        }
    }
    
    // ═══════════════════════════════════════════════════════════════
    // VIEW FUNCTIONS
    // ═══════════════════════════════════════════════════════════════
    
    function getAmountsOut(
        uint256 amountIn,
        address[] calldata path
    ) public view returns (uint256[] memory amounts) {
        require(path.length >= 2, "Invalid path");
        
        amounts = new uint256[](path.length);
        amounts[0] = amountIn;
        
        for (uint256 i; i < path.length - 1; i++) {
            (uint256 reserveIn, uint256 reserveOut) = _getReserves(path[i], path[i + 1]);
            amounts[i + 1] = SimplePair(address(0)).getAmountOut(amounts[i], reserveIn, reserveOut);
        }
    }
    
    function _getReserves(
        address tokenA,
        address tokenB
    ) internal view returns (uint256 reserveA, uint256 reserveB) {
        (address token0,) = _sortTokens(tokenA, tokenB);
        address pair = factory.getPair(tokenA, tokenB);
        
        (uint256 reserve0, uint256 reserve1) = SimplePair(pair).getReserves();
        
        (reserveA, reserveB) = tokenA == token0
            ? (reserve0, reserve1)
            : (reserve1, reserve0);
    }
    
    function _sortTokens(address tokenA, address tokenB) internal pure returns (address token0, address token1) {
        (token0, token1) = tokenA < tokenB ? (tokenA, tokenB) : (tokenB, tokenA);
    }
}
```

## Step 4: Tests

```typescript
import { expect } from "chai";
import { ethers } from "hardhat";

describe("SimpleDEX", function () {
  let factory, router, tokenA, tokenB, pair;
  let owner, alice;

  beforeEach(async function () {
    [owner, alice] = await ethers.getSigners();

    // Deploy tokens
    const Token = await ethers.getContractFactory("MockERC20");
    tokenA = await Token.deploy("Token A", "TKA", ethers.parseEther("1000000"));
    tokenB = await Token.deploy("Token B", "TKB", ethers.parseEther("1000000"));

    // Deploy DEX
    const Factory = await ethers.getContractFactory("SimpleFactory");
    factory = await Factory.deploy();

    const Router = await ethers.getContractFactory("SimpleRouter");
    router = await Router.deploy(await factory.getAddress());

    // Approve router
    await tokenA.approve(router, ethers.MaxUint256);
    await tokenB.approve(router, ethers.MaxUint256);
  });

  it("Should add liquidity", async function () {
    await router.addLiquidity(
      tokenA, tokenB,
      ethers.parseEther("1000"),
      ethers.parseEther("1000"),
      0, 0,
      owner.address
    );

    const pairAddress = await factory.getPair(tokenA, tokenB);
    pair = await ethers.getContractAt("SimplePair", pairAddress);

    expect(await pair.balanceOf(owner.address)).to.be.gt(0);
  });

  it("Should swap tokens", async function () {
    // Add liquidity first
    await router.addLiquidity(
      tokenA, tokenB,
      ethers.parseEther("10000"),
      ethers.parseEther("10000"),
      0, 0,
      owner.address
    );

    const balanceBefore = await tokenB.balanceOf(owner.address);

    // Swap
    await router.swapExactTokensForTokens(
      ethers.parseEther("100"),
      0,
      [await tokenA.getAddress(), await tokenB.getAddress()],
      owner.address
    );

    const balanceAfter = await tokenB.balanceOf(owner.address);
    expect(balanceAfter).to.be.gt(balanceBefore);
  });
});
```

## Next Steps

1. Add flash swaps
2. Add price oracle (TWAP)
3. Add multi-hop swaps
4. Build frontend with wagmi
5. Deploy to testnet
