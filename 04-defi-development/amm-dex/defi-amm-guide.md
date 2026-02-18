# DeFi Protocols: AMM & DEX Implementation

## Table of Contents

1. [DeFi Fundamentals](#fundamentals)
2. [Automated Market Makers (AMM)](#amm)
3. [Uniswap V2 Deep Dive](#uniswap-v2)
4. [Uniswap V3 Concentrated Liquidity](#uniswap-v3)
5. [Curve Stable Pools](#curve)
6. [Liquidity Provision](#liquidity)
7. [Price Oracles](#oracles)
8. [Flash Loans](#flash-loans)
9. [Complete DEX Implementation](#complete-dex)
10. [Security Considerations](#security)

---

## 1. DeFi Fundamentals {#fundamentals}

### What is DeFi?

Decentralized Finance (DeFi) recreates traditional financial systems using smart contracts on blockchains, eliminating intermediaries.

### Key Concepts

- **Liquidity Pools**: Smart contracts holding token reserves
- **AMM (Automated Market Maker)**: Algorithm-based trading without order books
- **Liquidity Providers (LPs)**: Users who deposit tokens into pools
- **Slippage**: Price change between transaction submission and execution
- **Impermanent Loss**: Temporary loss from price divergence in liquidity pools
- **Yield Farming**: Earning rewards by providing liquidity
- **Swap**: Trading one token for another

### Traditional Exchange vs DEX

| Feature | CEX (Coinbase) | DEX (Uniswap) |
|---------|----------------|---------------|
| Custody | Custodial | Non-custodial |
| Order Matching | Order book | AMM |
| KYC Required | Yes | No |
| Listing Process | Permissioned | Permissionless |
| Trading Fees | 0.1-0.5% | 0.05-0.3% |
| Liquidity | Centralized | Decentralized pools |

---

## 2. Automated Market Makers (AMM) {#amm}

### Constant Product Formula

The core of most AMMs is the constant product formula:

```
x * y = k

Where:
- x = reserve of token A
- y = reserve of token B
- k = constant
```

### Price Calculation

```solidity
// Price of token A in terms of token B
price_A = reserve_B / reserve_A

// Price of token B in terms of token A
price_B = reserve_A / reserve_B
```

### Swap Calculation

```solidity
// Swap amount_in of token A for token B
// Formula: (x + Δx) * (y - Δy) = k
// Solving for Δy: Δy = y - (k / (x + Δx))

function getAmountOut(
    uint256 amountIn,
    uint256 reserveIn,
    uint256 reserveOut
) public pure returns (uint256 amountOut) {
    require(amountIn > 0, "Insufficient input amount");
    require(reserveIn > 0 && reserveOut > 0, "Insufficient liquidity");
    
    // Apply 0.3% fee
    uint256 amountInWithFee = amountIn * 997;
    uint256 numerator = amountInWithFee * reserveOut;
    uint256 denominator = (reserveIn * 1000) + amountInWithFee;
    
    amountOut = numerator / denominator;
}
```

### Example Calculation

```
Pool state:
- ETH reserve: 100 ETH
- DAI reserve: 200,000 DAI
- k = 100 * 200,000 = 20,000,000

Current price:
- 1 ETH = 2000 DAI

User swaps 10 ETH for DAI:
- New ETH reserve: 110 ETH
- k remains constant: 20,000,000
- New DAI reserve: 20,000,000 / 110 = 181,818.18 DAI
- DAI out: 200,000 - 181,818.18 = 18,181.82 DAI
- Effective price: 18,181.82 / 10 = 1,818.18 DAI per ETH
- Slippage: (2000 - 1818.18) / 2000 = 9.09%
```

---

## 3. Uniswap V2 Deep Dive {#uniswap-v2}

### Core Contracts

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

// Simplified Uniswap V2 Pair
contract UniswapV2Pair {
    address public token0;
    address public token1;
    
    uint112 private reserve0;
    uint112 private reserve1;
    uint32 private blockTimestampLast;
    
    uint256 public price0CumulativeLast;
    uint256 public price1CumulativeLast;
    
    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    
    uint256 private constant MINIMUM_LIQUIDITY = 1000;
    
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
    event Sync(uint112 reserve0, uint112 reserve1);
    
    constructor(address _token0, address _token1) {
        token0 = _token0;
        token1 = _token1;
    }
    
    function getReserves() public view returns (
        uint112 _reserve0,
        uint112 _reserve1,
        uint32 _blockTimestampLast
    ) {
        _reserve0 = reserve0;
        _reserve1 = reserve1;
        _blockTimestampLast = blockTimestampLast;
    }
    
    function mint(address to) external returns (uint256 liquidity) {
        (uint112 _reserve0, uint112 _reserve1,) = getReserves();
        uint256 balance0 = IERC20(token0).balanceOf(address(this));
        uint256 balance1 = IERC20(token1).balanceOf(address(this));
        uint256 amount0 = balance0 - _reserve0;
        uint256 amount1 = balance1 - _reserve1;
        
        if (totalSupply == 0) {
            liquidity = sqrt(amount0 * amount1) - MINIMUM_LIQUIDITY;
            _mint(address(0), MINIMUM_LIQUIDITY); // Lock minimum liquidity
        } else {
            liquidity = min(
                (amount0 * totalSupply) / _reserve0,
                (amount1 * totalSupply) / _reserve1
            );
        }
        
        require(liquidity > 0, "Insufficient liquidity minted");
        _mint(to, liquidity);
        
        _update(balance0, balance1, _reserve0, _reserve1);
        emit Mint(msg.sender, amount0, amount1);
    }
    
    function burn(address to) external returns (uint256 amount0, uint256 amount1) {
        uint256 balance0 = IERC20(token0).balanceOf(address(this));
        uint256 balance1 = IERC20(token1).balanceOf(address(this));
        uint256 liquidity = balanceOf[address(this)];
        
        amount0 = (liquidity * balance0) / totalSupply;
        amount1 = (liquidity * balance1) / totalSupply;
        
        require(amount0 > 0 && amount1 > 0, "Insufficient liquidity burned");
        
        _burn(address(this), liquidity);
        _safeTransfer(token0, to, amount0);
        _safeTransfer(token1, to, amount1);
        
        balance0 = IERC20(token0).balanceOf(address(this));
        balance1 = IERC20(token1).balanceOf(address(this));
        
        _update(balance0, balance1, reserve0, reserve1);
        emit Burn(msg.sender, amount0, amount1, to);
    }
    
    function swap(
        uint256 amount0Out,
        uint256 amount1Out,
        address to
    ) external {
        require(amount0Out > 0 || amount1Out > 0, "Insufficient output amount");
        (uint112 _reserve0, uint112 _reserve1,) = getReserves();
        require(amount0Out < _reserve0 && amount1Out < _reserve1, "Insufficient liquidity");
        
        if (amount0Out > 0) _safeTransfer(token0, to, amount0Out);
        if (amount1Out > 0) _safeTransfer(token1, to, amount1Out);
        
        uint256 balance0 = IERC20(token0).balanceOf(address(this));
        uint256 balance1 = IERC20(token1).balanceOf(address(this));
        
        uint256 amount0In = balance0 > _reserve0 - amount0Out ? balance0 - (_reserve0 - amount0Out) : 0;
        uint256 amount1In = balance1 > _reserve1 - amount1Out ? balance1 - (_reserve1 - amount1Out) : 0;
        require(amount0In > 0 || amount1In > 0, "Insufficient input amount");
        
        // Verify constant product formula with 0.3% fee
        uint256 balance0Adjusted = (balance0 * 1000) - (amount0In * 3);
        uint256 balance1Adjusted = (balance1 * 1000) - (amount1In * 3);
        require(
            balance0Adjusted * balance1Adjusted >= uint256(_reserve0) * uint256(_reserve1) * (1000**2),
            "K"
        );
        
        _update(balance0, balance1, _reserve0, _reserve1);
        emit Swap(msg.sender, amount0In, amount1In, amount0Out, amount1Out, to);
    }
    
    function _update(uint256 balance0, uint256 balance1, uint112 _reserve0, uint112 _reserve1) private {
        require(balance0 <= type(uint112).max && balance1 <= type(uint112).max, "Overflow");
        
        uint32 blockTimestamp = uint32(block.timestamp % 2**32);
        uint32 timeElapsed = blockTimestamp - blockTimestampLast;
        
        if (timeElapsed > 0 && _reserve0 != 0 && _reserve1 != 0) {
            // Update price oracle
            price0CumulativeLast += uint256((_reserve1 * 1e18) / _reserve0) * timeElapsed;
            price1CumulativeLast += uint256((_reserve0 * 1e18) / _reserve1) * timeElapsed;
        }
        
        reserve0 = uint112(balance0);
        reserve1 = uint112(balance1);
        blockTimestampLast = blockTimestamp;
        
        emit Sync(reserve0, reserve1);
    }
    
    function _mint(address to, uint256 value) private {
        totalSupply += value;
        balanceOf[to] += value;
    }
    
    function _burn(address from, uint256 value) private {
        balanceOf[from] -= value;
        totalSupply -= value;
    }
    
    function _safeTransfer(address token, address to, uint256 value) private {
        (bool success, bytes memory data) = token.call(
            abi.encodeWithSignature("transfer(address,uint256)", to, value)
        );
        require(success && (data.length == 0 || abi.decode(data, (bool))), "Transfer failed");
    }
    
    function sqrt(uint256 y) internal pure returns (uint256 z) {
        if (y > 3) {
            z = y;
            uint256 x = y / 2 + 1;
            while (x < z) {
                z = x;
                x = (y / x + x) / 2;
            }
        } else if (y != 0) {
            z = 1;
        }
    }
    
    function min(uint256 x, uint256 y) internal pure returns (uint256 z) {
        z = x < y ? x : y;
    }
}

interface IERC20 {
    function balanceOf(address account) external view returns (uint256);
    function transfer(address to, uint256 amount) external returns (bool);
}
```

### Router Contract

```solidity
contract UniswapV2Router {
    address public immutable factory;
    address public immutable WETH;
    
    constructor(address _factory, address _WETH) {
        factory = _factory;
        WETH = _WETH;
    }
    
    function addLiquidity(
        address tokenA,
        address tokenB,
        uint256 amountADesired,
        uint256 amountBDesired,
        uint256 amountAMin,
        uint256 amountBMin,
        address to,
        uint256 deadline
    ) external returns (uint256 amountA, uint256 amountB, uint256 liquidity) {
        require(block.timestamp <= deadline, "Expired");
        
        (amountA, amountB) = _calculateAmounts(
            tokenA,
            tokenB,
            amountADesired,
            amountBDesired,
            amountAMin,
            amountBMin
        );
        
        address pair = pairFor(tokenA, tokenB);
        _safeTransferFrom(tokenA, msg.sender, pair, amountA);
        _safeTransferFrom(tokenB, msg.sender, pair, amountB);
        
        liquidity = IUniswapV2Pair(pair).mint(to);
    }
    
    function swapExactTokensForTokens(
        uint256 amountIn,
        uint256 amountOutMin,
        address[] calldata path,
        address to,
        uint256 deadline
    ) external returns (uint256[] memory amounts) {
        require(block.timestamp <= deadline, "Expired");
        
        amounts = getAmountsOut(amountIn, path);
        require(amounts[amounts.length - 1] >= amountOutMin, "Insufficient output amount");
        
        _safeTransferFrom(path[0], msg.sender, pairFor(path[0], path[1]), amounts[0]);
        _swap(amounts, path, to);
    }
    
    function _swap(uint256[] memory amounts, address[] memory path, address _to) private {
        for (uint256 i = 0; i < path.length - 1; i++) {
            (address input, address output) = (path[i], path[i + 1]);
            (address token0,) = sortTokens(input, output);
            uint256 amountOut = amounts[i + 1];
            (uint256 amount0Out, uint256 amount1Out) = input == token0
                ? (uint256(0), amountOut)
                : (amountOut, uint256(0));
            address to = i < path.length - 2 ? pairFor(output, path[i + 2]) : _to;
            IUniswapV2Pair(pairFor(input, output)).swap(amount0Out, amount1Out, to);
        }
    }
    
    function getAmountsOut(uint256 amountIn, address[] memory path)
        public
        view
        returns (uint256[] memory amounts)
    {
        require(path.length >= 2, "Invalid path");
        amounts = new uint256[](path.length);
        amounts[0] = amountIn;
        
        for (uint256 i = 0; i < path.length - 1; i++) {
            (uint256 reserveIn, uint256 reserveOut) = getReserves(path[i], path[i + 1]);
            amounts[i + 1] = getAmountOut(amounts[i], reserveIn, reserveOut);
        }
    }
    
    function getAmountOut(uint256 amountIn, uint256 reserveIn, uint256 reserveOut)
        public
        pure
        returns (uint256 amountOut)
    {
        require(amountIn > 0, "Insufficient input amount");
        require(reserveIn > 0 && reserveOut > 0, "Insufficient liquidity");
        
        uint256 amountInWithFee = amountIn * 997;
        uint256 numerator = amountInWithFee * reserveOut;
        uint256 denominator = (reserveIn * 1000) + amountInWithFee;
        amountOut = numerator / denominator;
    }
    
    function pairFor(address tokenA, address tokenB) public view returns (address pair) {
        (address token0, address token1) = sortTokens(tokenA, tokenB);
        pair = address(uint160(uint256(keccak256(abi.encodePacked(
            hex'ff',
            factory,
            keccak256(abi.encodePacked(token0, token1)),
            hex'96e8ac4277198ff8b6f785478aa9a39f403cb768dd02cbee326c3e7da348845f' // init code hash
        )))));
    }
    
    function sortTokens(address tokenA, address tokenB)
        internal
        pure
        returns (address token0, address token1)
    {
        require(tokenA != tokenB, "Identical addresses");
        (token0, token1) = tokenA < tokenB ? (tokenA, tokenB) : (tokenB, tokenA);
        require(token0 != address(0), "Zero address");
    }
    
    function getReserves(address tokenA, address tokenB)
        public
        view
        returns (uint256 reserveA, uint256 reserveB)
    {
        (address token0,) = sortTokens(tokenA, tokenB);
        (uint256 reserve0, uint256 reserve1,) = IUniswapV2Pair(pairFor(tokenA, tokenB)).getReserves();
        (reserveA, reserveB) = tokenA == token0 ? (reserve0, reserve1) : (reserve1, reserve0);
    }
    
    function _safeTransferFrom(address token, address from, address to, uint256 value) private {
        (bool success, bytes memory data) = token.call(
            abi.encodeWithSignature("transferFrom(address,address,uint256)", from, to, value)
        );
        require(success && (data.length == 0 || abi.decode(data, (bool))), "TransferFrom failed");
    }
    
    function _calculateAmounts(
        address tokenA,
        address tokenB,
        uint256 amountADesired,
        uint256 amountBDesired,
        uint256 amountAMin,
        uint256 amountBMin
    ) private view returns (uint256 amountA, uint256 amountB) {
        (uint256 reserveA, uint256 reserveB) = getReserves(tokenA, tokenB);
        
        if (reserveA == 0 && reserveB == 0) {
            (amountA, amountB) = (amountADesired, amountBDesired);
        } else {
            uint256 amountBOptimal = (amountADesired * reserveB) / reserveA;
            if (amountBOptimal <= amountBDesired) {
                require(amountBOptimal >= amountBMin, "Insufficient B amount");
                (amountA, amountB) = (amountADesired, amountBOptimal);
            } else {
                uint256 amountAOptimal = (amountBDesired * reserveA) / reserveB;
                assert(amountAOptimal <= amountADesired);
                require(amountAOptimal >= amountAMin, "Insufficient A amount");
                (amountA, amountB) = (amountAOptimal, amountBDesired);
            }
        }
    }
}

interface IUniswapV2Pair {
    function mint(address to) external returns (uint256 liquidity);
    function swap(uint256 amount0Out, uint256 amount1Out, address to) external;
    function getReserves() external view returns (uint112 reserve0, uint112 reserve1, uint32 blockTimestampLast);
}
```

---

## 4. Uniswap V3 Concentrated Liquidity {#uniswap-v3}

### Key Concepts

- **Concentrated Liquidity**: LPs can provide liquidity within specific price ranges
- **Tick System**: Price ranges divided into discrete ticks
- **Position NFTs**: Each liquidity position is represented as an NFT
- **Multiple Fee Tiers**: 0.05%, 0.30%, 1.00%
- **Capital Efficiency**: Up to 4000x more efficient than V2

### Price Math

```solidity
// Price is represented as sqrt(price) in Q64.96 fixed-point format
// sqrtPriceX96 = sqrt(price) * 2^96

function getSqrtPriceX96(uint256 price) public pure returns (uint160) {
    return uint160(sqrt(price) * (2**96));
}

function getPriceFromSqrtPriceX96(uint160 sqrtPriceX96) public pure returns (uint256) {
    uint256 sqrtPrice = uint256(sqrtPriceX96) / (2**96);
    return sqrtPrice * sqrtPrice;
}

// Calculate tick from price
function getTickAtSqrtRatio(uint160 sqrtPriceX96) public pure returns (int24 tick) {
    // Simplified - actual implementation more complex
    uint256 ratio = (uint256(sqrtPriceX96) * uint256(sqrtPriceX96)) >> 96;
    tick = int24(log_2(ratio) / log_2(1.0001));
}
```

### Simplified V3 Position

```solidity
contract UniswapV3Position {
    struct Position {
        uint128 liquidity;
        int24 tickLower;
        int24 tickUpper;
        uint256 feeGrowthInside0LastX128;
        uint256 feeGrowthInside1LastX128;
        uint128 tokensOwed0;
        uint128 tokensOwed1;
    }
    
    mapping(bytes32 => Position) public positions;
    
    function mint(
        address recipient,
        int24 tickLower,
        int24 tickUpper,
        uint128 amount
    ) external returns (uint256 amount0, uint256 amount1) {
        require(tickLower < tickUpper, "Invalid ticks");
        require(amount > 0, "Zero liquidity");
        
        bytes32 positionKey = keccak256(abi.encodePacked(recipient, tickLower, tickUpper));
        Position storage position = positions[positionKey];
        
        // Calculate token amounts needed
        (amount0, amount1) = _getAmountsForLiquidity(tickLower, tickUpper, amount);
        
        // Update position
        position.liquidity += amount;
        position.tickLower = tickLower;
        position.tickUpper = tickUpper;
        
        // Transfer tokens from user
        // ... transfer logic
        
        return (amount0, amount1);
    }
    
    function _getAmountsForLiquidity(
        int24 tickLower,
        int24 tickUpper,
        uint128 liquidity
    ) private view returns (uint256 amount0, uint256 amount1) {
        // Simplified calculation
        // Actual implementation uses complex math with sqrt prices
        uint160 sqrtRatioAX96 = getSqrtRatioAtTick(tickLower);
        uint160 sqrtRatioBX96 = getSqrtRatioAtTick(tickUpper);
        
        // Calculate amounts based on current price and range
        // ...math...
    }
    
    function getSqrtRatioAtTick(int24 tick) public pure returns (uint160) {
        // Convert tick to sqrt price
        // Actual implementation uses lookup tables and bit manipulation
        return uint160((1.0001 ** (tick / 2)) * (2**96));
    }
}
```

---

## 5. Curve Stable Pools {#curve}

### StableSwap Invariant

Curve uses a hybrid constant-product and constant-sum formula optimized for stablecoins:

```
A * n^n * sum(x_i) + D = A * D * n^n + D^(n+1) / (n^n * prod(x_i))

Where:
- A = amplification coefficient (determines curve flatness)
- n = number of tokens
- x_i = token balances
- D = total value in pool
```

### Simplified Curve Pool

```solidity
contract CurveStablePool {
    uint256 public constant N_COINS = 3;
    uint256 public constant A = 100; // Amplification coefficient
    
    address[N_COINS] public coins;
    uint256[N_COINS] public balances;
    
    function get_D() public view returns (uint256) {
        uint256 S = 0;
        for (uint256 i = 0; i < N_COINS; i++) {
            S += balances[i];
        }
        if (S == 0) return 0;
        
        uint256 D = S;
        uint256 Ann = A * N_COINS;
        
        for (uint256 j = 0; j < 255; j++) {
            uint256 D_P = D;
            for (uint256 i = 0; i < N_COINS; i++) {
                D_P = D_P * D / (balances[i] * N_COINS);
            }
            uint256 D_prev = D;
            D = (Ann * S + D_P * N_COINS) * D / ((Ann - 1) * D + (N_COINS + 1) * D_P);
            
            if (abs_diff(D, D_prev) <= 1) {
                return D;
            }
        }
        revert("D did not converge");
    }
    
    function get_y(uint256 i, uint256 j, uint256 x) public view returns (uint256) {
        require(i != j && i < N_COINS && j < N_COINS, "Invalid indices");
        
        uint256 D = get_D();
        uint256 Ann = A * N_COINS;
        uint256 c = D;
        uint256 S_ = 0;
        
        for (uint256 k = 0; k < N_COINS; k++) {
            uint256 x_k = k == i ? x : balances[k];
            S_ += x_k;
            c = c * D / (x_k * N_COINS);
        }
        c = c * D / (Ann * N_COINS);
        uint256 b = S_ + D / Ann;
        
        uint256 y_prev = 0;
        uint256 y = D;
        
        for (uint256 m = 0; m < 255; m++) {
            y_prev = y;
            y = (y * y + c) / (2 * y + b - D);
            if (abs_diff(y, y_prev) <= 1) {
                return y;
            }
        }
        revert("y did not converge");
    }
    
    function exchange(uint256 i, uint256 j, uint256 dx) external returns (uint256) {
        uint256 x = balances[i] + dx;
        uint256 y = get_y(i, j, x);
        uint256 dy = balances[j] - y;
        
        // Apply fee (0.04%)
        uint256 fee = (dy * 4) / 10000;
        dy = dy - fee;
        
        balances[i] += dx;
        balances[j] -= dy;
        
        // Transfer tokens
        // ...
        
        return dy;
    }
    
    function abs_diff(uint256 a, uint256 b) private pure returns (uint256) {
        return a > b ? a - b : b - a;
    }
}
```

---

## 6. Liquidity Provision {#liquidity}

### Impermanent Loss Calculation

```solidity
contract ImpermanentLossCalculator {
    // Calculate IL for a 50/50 pool
    function calculateIL(uint256 priceRatio) public pure returns (uint256 ilPercent) {
        // IL = 2 * sqrt(priceRatio) / (1 + priceRatio) - 1
        uint256 sqrtRatio = sqrt(priceRatio * 1e18);
        uint256 numerator = 2 * sqrtRatio;
        uint256 denominator = 1e18 + priceRatio;
        
        uint256 ratio = (numerator * 1e18) / denominator;
        ilPercent = ratio > 1e18 ? 0 : ((1e18 - ratio) * 100) / 1e18;
    }
    
    function sqrt(uint256 x) internal pure returns (uint256) {
        if (x == 0) return 0;
        uint256 z = (x + 1) / 2;
        uint256 y = x;
        while (z < y) {
            y = z;
            z = (x / z + z) / 2;
        }
        return y;
    }
}

/*
Example IL calculations:
Price 2x: 5.7% loss
Price 3x: 13.4% loss
Price 4x: 20% loss
Price 5x: 25.5% loss
*/
```

### LP Rewards Distribution

```solidity
contract LiquidityMining {
    struct UserInfo {
        uint256 amount;
        uint256 rewardDebt;
    }
    
    mapping(address => UserInfo) public userInfo;
    
    uint256 public accRewardPerShare;
    uint256 public lastRewardBlock;
    uint256 public rewardPerBlock;
    uint256 public totalLiquidity;
    
    function deposit(uint256 amount) external {
        updatePool();
        
        UserInfo storage user = userInfo[msg.sender];
        
        if (user.amount > 0) {
            uint256 pending = (user.amount * accRewardPerShare / 1e12) - user.rewardDebt;
            if (pending > 0) {
                safeRewardTransfer(msg.sender, pending);
            }
        }
        
        if (amount > 0) {
            user.amount += amount;
            totalLiquidity += amount;
        }
        
        user.rewardDebt = user.amount * accRewardPerShare / 1e12;
    }
    
    function withdraw(uint256 amount) external {
        UserInfo storage user = userInfo[msg.sender];
        require(user.amount >= amount, "Insufficient balance");
        
        updatePool();
        
        uint256 pending = (user.amount * accRewardPerShare / 1e12) - user.rewardDebt;
        if (pending > 0) {
            safeRewardTransfer(msg.sender, pending);
        }
        
        if (amount > 0) {
            user.amount -= amount;
            totalLiquidity -= amount;
        }
        
        user.rewardDebt = user.amount * accRewardPerShare / 1e12;
    }
    
    function updatePool() public {
        if (block.number <= lastRewardBlock) {
            return;
        }
        
        if (totalLiquidity == 0) {
            lastRewardBlock = block.number;
            return;
        }
        
        uint256 blocks = block.number - lastRewardBlock;
        uint256 reward = blocks * rewardPerBlock;
        accRewardPerShare += (reward * 1e12) / totalLiquidity;
        lastRewardBlock = block.number;
    }
    
    function pendingReward(address _user) external view returns (uint256) {
        UserInfo storage user = userInfo[_user];
        uint256 _accRewardPerShare = accRewardPerShare;
        
        if (block.number > lastRewardBlock && totalLiquidity != 0) {
            uint256 blocks = block.number - lastRewardBlock;
            uint256 reward = blocks * rewardPerBlock;
            _accRewardPerShare += (reward * 1e12) / totalLiquidity;
        }
        
        return (user.amount * _accRewardPerShare / 1e12) - user.rewardDebt;
    }
    
    function safeRewardTransfer(address to, uint256 amount) internal {
        // Transfer reward tokens
    }
}
```

---

## 7. Price Oracles {#oracles}

### TWAP (Time-Weighted Average Price)

```solidity
contract TWAPOracle {
    struct Observation {
        uint32 timestamp;
        uint256 price0Cumulative;
        uint256 price1Cumulative;
    }
    
    Observation[] public observations;
    address public pair;
    
    constructor(address _pair) {
        pair = _pair;
    }
    
    function update() external {
        (uint256 price0Cumulative, uint256 price1Cumulative, uint32 blockTimestamp) =
            UniswapV2OracleLibrary.currentCumulativePrices(pair);
        
        observations.push(Observation({
            timestamp: blockTimestamp,
            price0Cumulative: price0Cumulative,
            price1Cumulative: price1Cumulative
        }));
    }
    
    function consult(address token, uint256 amountIn, uint32 period)
        external
        view
        returns (uint256 amountOut)
    {
        require(observations.length > 0, "No observations");
        
        Observation memory firstObservation = observations[0];
        Observation memory lastObservation = observations[observations.length - 1];
        
        uint32 timeElapsed = lastObservation.timestamp - firstObservation.timestamp;
        require(timeElapsed >= period, "Period not elapsed");
        
        uint256 price0Average = (lastObservation.price0Cumulative - firstObservation.price0Cumulative) / timeElapsed;
        uint256 price1Average = (lastObservation.price1Cumulative - firstObservation.price1Cumulative) / timeElapsed;
        
        if (token == IUniswapV2Pair(pair).token0()) {
            amountOut = (amountIn * price0Average) / (2**112);
        } else {
            amountOut = (amountIn * price1Average) / (2**112);
        }
    }
}

library UniswapV2OracleLibrary {
    function currentCumulativePrices(address pair)
        internal
        view
        returns (uint256 price0Cumulative, uint256 price1Cumulative, uint32 blockTimestamp)
    {
        blockTimestamp = uint32(block.timestamp);
        price0Cumulative = IUniswapV2Pair(pair).price0CumulativeLast();
        price1Cumulative = IUniswapV2Pair(pair).price1CumulativeLast();
        
        (uint112 reserve0, uint112 reserve1, uint32 blockTimestampLast) = IUniswapV2Pair(pair).getReserves();
        
        if (blockTimestampLast != blockTimestamp) {
            uint32 timeElapsed = blockTimestamp - blockTimestampLast;
            price0Cumulative += uint256((reserve1 * 1e18) / reserve0) * timeElapsed;
            price1Cumulative += uint256((reserve0 * 1e18) / reserve1) * timeElapsed;
        }
    }
}
```

---

## 8. Flash Loans {#flash-loans}

### Flash Loan Implementation

```solidity
interface IFlashLoanReceiver {
    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        bytes calldata params
    ) external returns (bool);
}

contract FlashLoanPool {
    uint256 public constant FLASH_LOAN_FEE = 9; // 0.09%
    
    event FlashLoan(
        address indexed receiver,
        address indexed asset,
        uint256 amount,
        uint256 premium
    );
    
    function flashLoan(
        address receiver,
        address asset,
        uint256 amount,
        bytes calldata params
    ) external {
        uint256 balanceBefore = IERC20(asset).balanceOf(address(this));
        require(balanceBefore >= amount, "Insufficient liquidity");
        
        uint256 premium = (amount * FLASH_LOAN_FEE) / 10000;
        
        // Transfer tokens to receiver
        require(IERC20(asset).transfer(receiver, amount), "Transfer failed");
        
        // Execute receiver's logic
        require(
            IFlashLoanReceiver(receiver).executeOperation(
                asset,
                amount,
                premium,
                params
            ),
            "Execution failed"
        );
        
        // Check repayment
        uint256 balanceAfter = IERC20(asset).balanceOf(address(this));
        require(
            balanceAfter >= balanceBefore + premium,
            "Flash loan not repaid"
        );
        
        emit FlashLoan(receiver, asset, amount, premium);
    }
}

// Example flash loan arbitrage
contract FlashLoanArbitrage is IFlashLoanReceiver {
    address public owner;
    
    constructor() {
        owner = msg.sender;
    }
    
    function executeOperation(
        address asset,
        uint256 amount,
        uint256 premium,
        bytes calldata params
    ) external override returns (bool) {
        // Decode parameters
        (address dexA, address dexB, address tokenOut) = abi.decode(
            params,
            (address, address, address)
        );
        
        // 1. Swap on DEX A
        uint256 amountOut = swapOnDEX(dexA, asset, tokenOut, amount);
        
        // 2. Swap back on DEX B
        uint256 amountBack = swapOnDEX(dexB, tokenOut, asset, amountOut);
        
        // 3. Calculate profit
        uint256 repayAmount = amount + premium;
        require(amountBack >= repayAmount, "No profit");
        
        // 4. Repay flash loan
        IERC20(asset).transfer(msg.sender, repayAmount);
        
        // 5. Keep profit
        uint256 profit = amountBack - repayAmount;
        IERC20(asset).transfer(owner, profit);
        
        return true;
    }
    
    function swapOnDEX(
        address dex,
        address tokenIn,
        address tokenOut,
        uint256 amountIn
    ) internal returns (uint256) {
        // Swap implementation
        // ...
        return 0; // Placeholder
    }
}
```

---

## 9. Complete DEX Implementation {#complete-dex}

See the Solidity Advanced guide for the complete SimpleDEX implementation with:

- Liquidity provision
- Token swaps
- Fee collection
- LP token minting/burning

---

## 10. Security Considerations {#security}

### Common Vulnerabilities

```solidity
contract DEXSecurity {
    // ✅ GOOD: Reentrancy protection
    uint256 private locked = 1;
    
    modifier nonReentrant() {
        require(locked == 1, "Reentrancy");
        locked = 2;
        _;
        locked = 1;
    }
    
    function withdraw() external nonReentrant {
        // Safe from reentrancy
    }
    
    // ✅ GOOD: Slippage protection
    function swap(
        uint256 amountIn,
        uint256 minAmountOut,
        address[] calldata path
    ) external {
        uint256 amountOut = _swap(amountIn, path);
        require(amountOut >= minAmountOut, "Slippage too high");
    }
    
    // ✅ GOOD: Deadline check
    modifier ensure(uint256 deadline) {
        require(block.timestamp <= deadline, "Expired");
        _;
    }
    
    // ✅ GOOD: Front-running protection via commit-reveal
    mapping(bytes32 => uint256) public commits;
    
    function commit(bytes32 hash) external {
        commits[hash] = block.number;
    }
    
    function reveal(uint256 amount, uint256 nonce) external {
        bytes32 hash = keccak256(abi.encodePacked(msg.sender, amount, nonce));
        require(commits[hash] > 0, "Not committed");
        require(block.number > commits[hash] + 1, "Too early");
        
        // Execute trade
    }
    
    // ✅ GOOD: Oracle manipulation protection
    function getPriceWithTWAP(uint32 period) external view returns (uint256) {
        // Use TWAP instead of spot price
    }
}
```

---

## Summary

This guide covered:

1. **DeFi Fundamentals**: Core concepts and terminology
2. **AMM**: Constant product formula and price calculation
3. **Uniswap V2**: Complete implementation of pair and router
4. **Uniswap V3**: Concentrated liquidity and tick system
5. **Curve**: StableSwap invariant for stable assets
6. **Liquidity**: Impermanent loss and LP rewards
7. **Oracles**: TWAP implementation for price feeds
8. **Flash Loans**: Uncollateralized loans for arbitrage
9. **Complete DEX**: Full AMM implementation
10. **Security**: Common vulnerabilities and protections

### Best Practices

1. **Always use slippage protection** in swaps
2. **Implement deadline checks** for time-sensitive operations
3. **Use TWAP oracles** instead of spot prices
4. **Test thoroughly** with mainnet forks
5. **Audit smart contracts** before production
6. **Monitor for MEV** (Maximal Extractable Value)
7. **Implement emergency pause** mechanisms
8. **Consider gas optimization** for high-frequency operations

### Next Steps

1. **Build Frontend**: Integrate with React using ethers.js
2. **Advanced Features**: Add limit orders, stop-loss
3. **Multi-Chain**: Deploy on L2s (Arbitrum, Optimism)
4. **Aggregation**: Build DEX aggregator
5. **Analytics**: Track volume, TVL, APY
6. **Security**: Complete audits with Slither, Mythril
