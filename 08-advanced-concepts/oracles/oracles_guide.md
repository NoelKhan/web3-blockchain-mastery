# Blockchain Oracles

> Connecting smart contracts to real-world data

## The Oracle Problem

Smart contracts can't access external data. Oracles bridge this gap.

```
┌────────────────────────────────────────────────────────────────┐
│                    THE ORACLE PROBLEM                           │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  BLOCKCHAIN                       REAL WORLD                    │
│  ──────────                       ──────────                    │
│  ┌─────────────┐                  ┌─────────────┐              │
│  │             │                  │ Price Data  │              │
│  │   Smart     │      ????        │ Weather     │              │
│  │  Contract   │◄─────────────────│ Sports      │              │
│  │             │                  │ Events      │              │
│  └─────────────┘                  └─────────────┘              │
│                                                                 │
│  Problem: Blockchains are deterministic & isolated             │
│  Solution: Decentralized oracle networks                       │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Chainlink Price Feeds

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@chainlink/contracts/src/v0.8/interfaces/AggregatorV3Interface.sol";

contract PriceConsumer {
    AggregatorV3Interface internal priceFeed;
    
    // ETH/USD on Ethereum Mainnet
    constructor() {
        priceFeed = AggregatorV3Interface(
            0x5f4eC3Df9cbd43714FE2740f5E3616155c5b8419
        );
    }
    
    /**
     * @notice Get latest ETH/USD price
     * @return price Price with 8 decimals
     */
    function getLatestPrice() public view returns (int256) {
        (
            uint80 roundId,
            int256 price,
            uint256 startedAt,
            uint256 updatedAt,
            uint80 answeredInRound
        ) = priceFeed.latestRoundData();
        
        // Validate data freshness
        require(updatedAt > 0, "Round not complete");
        require(answeredInRound >= roundId, "Stale price");
        require(
            block.timestamp - updatedAt < 3600,
            "Price too old"
        );
        
        return price;
    }
    
    /**
     * @notice Convert ETH amount to USD
     */
    function ethToUsd(uint256 ethAmount) public view returns (uint256) {
        int256 price = getLatestPrice();
        // price has 8 decimals, ETH has 18
        // Result: 18 + 8 - 18 = 8 decimals
        return (ethAmount * uint256(price)) / 1e18;
    }
    
    /**
     * @notice Get price feed details
     */
    function getPriceFeedInfo() public view returns (
        uint8 decimals,
        string memory description,
        uint256 version
    ) {
        return (
            priceFeed.decimals(),
            priceFeed.description(),
            priceFeed.version()
        );
    }
}
```

## Common Chainlink Price Feeds

```
┌────────────────────────────────────────────────────────────────┐
│              CHAINLINK PRICE FEEDS (MAINNET)                    │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Pair          │ Address                                        │
│  ─────────────────────────────────────────────────────────────  │
│  ETH/USD       │ 0x5f4eC3Df9cbd43714FE2740f5E3616155c5b8419    │
│  BTC/USD       │ 0xF4030086522a5bEEa4988F8cA5B36dbC97BeE88c    │
│  LINK/USD      │ 0x2c1d072e956AFFC0D435Cb7AC38EF18d24d9127c    │
│  USDC/USD      │ 0x8fFfFfd4AfB6115b954Bd326cbe7B4BA576818f6    │
│  DAI/USD       │ 0xAed0c38402a5d19df6E4c03F4E2DceD6e29c1ee9    │
│                                                                 │
│  All have 8 decimals                                            │
│  Updated every 0.5% deviation or 1 hour                        │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Chainlink VRF (Verifiable Random)

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@chainlink/contracts/src/v0.8/vrf/VRFConsumerBaseV2.sol";
import "@chainlink/contracts/src/v0.8/vrf/interfaces/VRFCoordinatorV2Interface.sol";

contract RandomNFT is VRFConsumerBaseV2 {
    VRFCoordinatorV2Interface COORDINATOR;
    
    uint64 subscriptionId;
    bytes32 keyHash;
    uint32 callbackGasLimit = 100000;
    uint16 requestConfirmations = 3;
    uint32 numWords = 1;
    
    mapping(uint256 => address) public requestToSender;
    mapping(address => uint256) public userRandomNumber;
    
    event RandomnessRequested(uint256 requestId, address requester);
    event RandomnessFulfilled(uint256 requestId, uint256 randomWord);
    
    constructor(
        uint64 _subscriptionId,
        address _coordinator,
        bytes32 _keyHash
    ) VRFConsumerBaseV2(_coordinator) {
        COORDINATOR = VRFCoordinatorV2Interface(_coordinator);
        subscriptionId = _subscriptionId;
        keyHash = _keyHash;
    }
    
    function requestRandomNumber() external returns (uint256 requestId) {
        requestId = COORDINATOR.requestRandomWords(
            keyHash,
            subscriptionId,
            requestConfirmations,
            callbackGasLimit,
            numWords
        );
        
        requestToSender[requestId] = msg.sender;
        emit RandomnessRequested(requestId, msg.sender);
    }
    
    function fulfillRandomWords(
        uint256 requestId,
        uint256[] memory randomWords
    ) internal override {
        address requester = requestToSender[requestId];
        userRandomNumber[requester] = randomWords[0];
        
        // Use random number for NFT traits
        uint256 rarity = randomWords[0] % 100;
        // 0-59: Common, 60-89: Rare, 90-99: Legendary
        
        emit RandomnessFulfilled(requestId, randomWords[0]);
    }
}
```

## Pyth Network

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@pythnetwork/pyth-sdk-solidity/IPyth.sol";
import "@pythnetwork/pyth-sdk-solidity/PythStructs.sol";

contract PythPriceConsumer {
    IPyth pyth;
    
    // Pyth price feed IDs (different from addresses)
    bytes32 constant ETH_USD = 0xff61491a931112ddf1bd8147cd1b641375f79f5825126d665480874634fd0ace;
    bytes32 constant BTC_USD = 0xe62df6c8b4a85fe1a67db44dc12de5db330f7ac66b72dc658afedf0f4a415b43;
    
    constructor(address pythContract) {
        pyth = IPyth(pythContract);
    }
    
    /**
     * @notice Get price with update
     * @dev Pyth requires off-chain price update data
     */
    function getPrice(
        bytes[] calldata priceUpdateData
    ) public payable returns (int64 price, uint64 conf) {
        // Update price feeds (requires fee)
        uint256 fee = pyth.getUpdateFee(priceUpdateData);
        pyth.updatePriceFeeds{value: fee}(priceUpdateData);
        
        // Get price
        PythStructs.Price memory priceData = pyth.getPrice(ETH_USD);
        
        return (priceData.price, priceData.conf);
    }
    
    /**
     * @notice Get price without update (may be stale)
     */
    function getPriceUnsafe() public view returns (
        int64 price,
        uint64 conf,
        int32 expo,
        uint256 publishTime
    ) {
        PythStructs.Price memory priceData = pyth.getPriceUnsafe(ETH_USD);
        return (
            priceData.price,
            priceData.conf,
            priceData.expo,
            priceData.publishTime
        );
    }
}
```

## Oracle Comparison

```
┌────────────────────────────────────────────────────────────────┐
│                   ORACLE COMPARISON                             │
├────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Feature        │ Chainlink      │ Pyth          │ API3         │
│  ──────────────────────────────────────────────────────────────│
│  Model          │ Push           │ Pull          │ First-party  │
│  Latency        │ ~1 min         │ ~400ms        │ ~1 min       │
│  Update Cost    │ Oracle pays    │ User pays     │ Oracle pays  │
│  # Price Feeds  │ 100+           │ 250+          │ 50+          │
│  Decentralized  │ Yes            │ Yes           │ Partially    │
│  Best For       │ DeFi           │ Perps/Trading │ Insurance    │
│                                                                 │
│  Chainlink: Most battle-tested, wide adoption                  │
│  Pyth: Fastest updates, trading focused                        │
│  API3: First-party data, no middleman                          │
│                                                                 │
└────────────────────────────────────────────────────────────────┘
```

## Oracle Security

```solidity
contract SecureOracleUsage {
    AggregatorV3Interface priceFeed;
    
    uint256 public constant MAX_PRICE_AGE = 3600; // 1 hour
    uint256 public constant MIN_PRICE = 100e8;    // $100
    uint256 public constant MAX_PRICE = 100000e8; // $100,000
    
    function getValidatedPrice() public view returns (uint256) {
        (
            uint80 roundId,
            int256 price,
            ,
            uint256 updatedAt,
            uint80 answeredInRound
        ) = priceFeed.latestRoundData();
        
        // 1. Check for stale data
        require(
            block.timestamp - updatedAt <= MAX_PRICE_AGE,
            "Stale price"
        );
        
        // 2. Check round completeness
        require(answeredInRound >= roundId, "Incomplete round");
        
        // 3. Check price bounds (circuit breaker)
        require(price > 0, "Negative price");
        require(uint256(price) >= MIN_PRICE, "Price too low");
        require(uint256(price) <= MAX_PRICE, "Price too high");
        
        return uint256(price);
    }
}
```

## JavaScript Integration

```typescript
import { ethers } from 'ethers';

const AGGREGATOR_ABI = [
  'function latestRoundData() view returns (uint80, int256, uint256, uint256, uint80)',
  'function decimals() view returns (uint8)',
];

async function getChainlinkPrice(feedAddress: string) {
  const provider = new ethers.JsonRpcProvider(RPC_URL);
  const feed = new ethers.Contract(feedAddress, AGGREGATOR_ABI, provider);
  
  const [, price, , updatedAt] = await feed.latestRoundData();
  const decimals = await feed.decimals();
  
  const age = Date.now() / 1000 - Number(updatedAt);
  if (age > 3600) {
    throw new Error('Stale price data');
  }
  
  return {
    price: ethers.formatUnits(price, decimals),
    updatedAt: new Date(Number(updatedAt) * 1000),
    age: `${Math.floor(age / 60)} minutes ago`,
  };
}

// Usage
const ethPrice = await getChainlinkPrice(
  '0x5f4eC3Df9cbd43714FE2740f5E3616155c5b8419'
);
console.log(`ETH Price: $${ethPrice.price}`);
```
