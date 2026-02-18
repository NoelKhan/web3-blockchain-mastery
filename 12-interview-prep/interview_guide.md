# Web3 Interview Preparation

> Ace your blockchain developer interview

## Common Interview Topics

### 1. Blockchain Fundamentals

**Q: What is a blockchain?**

> A distributed, immutable ledger where transactions are grouped into blocks and linked cryptographically. Each block contains a hash of the previous block, creating a chain.

**Q: What is consensus and why is it needed?**

> Consensus is how distributed nodes agree on the state of the blockchain without a central authority. It prevents double-spending and ensures all nodes have the same data.

**Q: Explain Proof of Work vs Proof of Stake**

> - **PoW:** Miners compete to solve computational puzzles. Energy-intensive but battle-tested (Bitcoin).
> - **PoS:** Validators stake tokens as collateral. Selected based on stake amount. More energy-efficient (Ethereum).

**Q: What is a hash function and its properties?**

> - Deterministic (same input = same output)
> - One-way (can't reverse)
> - Collision-resistant (can't find two inputs with same output)
> - Avalanche effect (small change = completely different output)

---

### 2. Ethereum & EVM

**Q: What is the EVM?**

> The Ethereum Virtual Machine is a stack-based runtime environment that executes smart contract bytecode. It's Turing-complete, deterministic, and isolated.

**Q: Explain the difference between EOA and Contract accounts**

> - **EOA:** Controlled by private key, can initiate transactions, no code
> - **Contract:** Controlled by code, cannot initiate transactions, has storage

**Q: How is gas calculated?**

> Gas = base cost + operation costs. Total fee = gas used × gas price. EIP-1559 introduced base fee (burned) + priority fee (to validator).

**Q: What happens if a transaction runs out of gas?**

> The transaction reverts, all state changes are undone, but the gas is still consumed and paid to validators.

**Q: Explain storage vs memory vs calldata**

> - **Storage:** Persistent, expensive, stored on-chain
> - **Memory:** Temporary, cheaper, exists during function execution
> - **Calldata:** Read-only, cheapest, used for function parameters

---

### 3. Solidity

**Q: What is the difference between `require`, `revert`, and `assert`?**

```solidity
require(condition, "message");  // Input validation, refunds remaining gas
revert CustomError();           // Custom errors, gas efficient
assert(condition);              // Check invariants, consumes all gas on fail
```

**Q: Explain function visibility**

> - `public`: Callable internally and externally
> - `external`: Only callable from outside (cheaper for large arrays)
> - `internal`: Only this contract and derived contracts
> - `private`: Only this contract (not inherited)

**Q: What is the Checks-Effects-Interactions pattern?**

```solidity
function withdraw(uint amount) external {
    // CHECKS
    require(balances[msg.sender] >= amount);
    
    // EFFECTS (update state)
    balances[msg.sender] -= amount;
    
    // INTERACTIONS (external calls)
    (bool success,) = msg.sender.call{value: amount}("");
    require(success);
}
```

**Q: How do you prevent reentrancy?**

> 1. Use CEI pattern (effects before interactions)
> 2. Use OpenZeppelin's ReentrancyGuard
> 3. Use pull payments instead of push

**Q: What is `delegatecall`?**

> Executes code from another contract in the context of the calling contract. The called contract's code runs using the caller's storage, msg.sender, and msg.value.

---

### 4. Security

**Q: What are common smart contract vulnerabilities?**

> 1. Reentrancy
> 2. Integer overflow/underflow (fixed in 0.8+)
> 3. Access control issues
> 4. Front-running
> 5. Oracle manipulation
> 6. Flash loan attacks

**Q: How do you protect against front-running?**

> - Commit-reveal schemes
> - Submarine sends
> - MEV protection services (Flashbots)
> - Slippage tolerance in DEX trades

**Q: What is a flash loan attack?**

> Borrowing large amounts without collateral within one transaction to manipulate prices or exploit vulnerabilities. Must be repaid in same transaction.

**Q: How should you handle external calls?**

```solidity
// Use SafeERC20 for token transfers
token.safeTransfer(to, amount);

// Check return values
(bool success, bytes memory data) = target.call(calldata);
require(success, "Call failed");

// Use reentrancy guards
```

---

### 5. DeFi

**Q: Explain how Uniswap's AMM works**

> Uses constant product formula: x × y = k
> - x, y = token reserves
> - k = constant
> - Price determined by ratio of reserves
> - Larger trades = more price impact (slippage)

**Q: What is impermanent loss?**

> Loss LPs experience when token prices change from when they deposited. If prices return to original, loss disappears. Caused by arbitrageurs rebalancing the pool.

**Q: How do lending protocols work?**

> - Users deposit collateral and earn interest
> - Borrowers overcollateralize loans
> - Interest rates adjust based on utilization
> - Liquidation if collateral ratio falls below threshold

**Q: What is a flash loan?**

> Uncollateralized loans that must be borrowed and repaid within single transaction. Used for arbitrage, liquidations, collateral swaps.

---

### 6. Layer 2 & Scaling

**Q: What are the types of Layer 2 solutions?**

> - **Optimistic Rollups:** Assume valid, fraud proofs (Optimism, Arbitrum)
> - **ZK Rollups:** Validity proofs, faster finality (zkSync, StarkNet)
> - **State Channels:** Off-chain transactions between parties
> - **Sidechains:** Separate chains with own consensus (Polygon PoS)

**Q: How do rollups work?**

> Execute transactions off-chain, post compressed data to L1. Inherit L1 security. Optimistic: 7-day challenge period. ZK: instant verification with proofs.

**Q: What are the tradeoffs of different L2s?**

> - **Optimistic:** EVM compatible, simpler, but 7-day withdrawal
> - **ZK:** Fast finality, but complex, limited EVM compatibility (improving)

---

### 7. Code Challenges

**Q: Implement a simple ERC-20 transfer function**

```solidity
mapping(address => uint256) public balanceOf;

function transfer(address to, uint256 amount) external returns (bool) {
    require(to != address(0), "Invalid address");
    require(balanceOf[msg.sender] >= amount, "Insufficient balance");
    
    balanceOf[msg.sender] -= amount;
    balanceOf[to] += amount;
    
    emit Transfer(msg.sender, to, amount);
    return true;
}
```

**Q: Find the bug in this code**

```solidity
// VULNERABLE
function withdraw(uint amount) external {
    require(balances[msg.sender] >= amount);
    (bool success,) = msg.sender.call{value: amount}("");
    require(success);
    balances[msg.sender] -= amount;  // Bug: state update after external call
}
```

**Q: Implement a time-locked withdrawal**

```solidity
mapping(address => uint256) public balances;
mapping(address => uint256) public unlockTime;
uint256 public constant LOCK_DURATION = 7 days;

function deposit() external payable {
    balances[msg.sender] += msg.value;
    unlockTime[msg.sender] = block.timestamp + LOCK_DURATION;
}

function withdraw() external {
    require(block.timestamp >= unlockTime[msg.sender], "Still locked");
    uint256 amount = balances[msg.sender];
    balances[msg.sender] = 0;
    
    (bool success,) = msg.sender.call{value: amount}("");
    require(success, "Transfer failed");
}
```

---

### 8. System Design

**Q: Design a simple DEX**

> Components:
> 1. Factory contract to create pairs
> 2. Pair contracts holding liquidity
> 3. Router for user interactions
> 4. Price oracle using TWAP
> 5. Fee collection mechanism

**Q: Design an NFT marketplace**

> Components:
> 1. Listing contract (price, seller, NFT)
> 2. Auction mechanism
> 3. Royalty distribution
> 4. Fee collection
> 5. Offer system
> 6. Collection verification

---

## Quick Reference Card

```
┌─────────────────────────────────────────────────────────────────┐
│                    QUICK REFERENCE                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  GAS COSTS (approximate):                                        │
│  • SSTORE (new): 20,000 gas                                      │
│  • SSTORE (update): 5,000 gas                                    │
│  • SLOAD: 2,100 gas (cold) / 100 gas (warm)                      │
│  • ETH transfer: 21,000 gas                                      │
│  • CALL: 2,600 gas (cold) + value transfer                       │
│                                                                  │
│  COMMON SELECTORS:                                               │
│  • transfer(address,uint256): 0xa9059cbb                         │
│  • approve(address,uint256): 0x095ea7b3                          │
│  • balanceOf(address): 0x70a08231                                │
│                                                                  │
│  ADDRESSES:                                                      │
│  • Zero address: 0x0000000000000000000000000000000000000000       │
│  • WETH (mainnet): 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2    │
│  • Uniswap V2 Router: 0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D │
│                                                                  │
│  BLOCK INFO:                                                     │
│  • Block time: ~12 seconds                                       │
│  • Block gas limit: ~30M                                         │
│  • Block target: ~15M                                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## Behavioral Questions

**Q: Tell me about a challenging bug you debugged**

> Structure: Situation → Task → Action → Result
> Include: Tools used, thought process, what you learned

**Q: How do you approach auditing a contract?**

> 1. Read documentation and understand intent
> 2. Manual line-by-line review
> 3. Check for common vulnerabilities
> 4. Write tests for edge cases
> 5. Use tools (Slither, Mythril)
> 6. Document findings with severity

**Q: How do you stay updated in Web3?**

> - Twitter/X (security researchers, protocol devs)
> - Newsletters (Week in Ethereum, Bankless)
> - GitHub (follow key repos)
> - Discord communities
> - Audit reports

---

Good luck with your interviews! 🚀
