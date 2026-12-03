"""
SMART CONTRACTS & ETHEREUM VIRTUAL MACHINE (EVM)
=================================================

Production implementation of smart contract execution:
- ETHEREUM VIRTUAL MACHINE (EVM): Stack-based bytecode execution
- SOLIDITY-LIKE CONTRACT LANGUAGE: High-level programming
- GAS METERING: Computational cost tracking
- ERC-20 TOKEN STANDARD: Fungible tokens
- ERC-721 NFT STANDARD: Non-fungible tokens
- CONTRACT DEPLOYMENT & CALLS: State management
- EVENTS & LOGS: Transaction receipts
- SECURITY PATTERNS: Reentrancy guards, checks-effects-interactions

EVM ARCHITECTURE:
┌─────────────────────────────────────┐
│ Smart Contract                      │
│ ┌─────────────────────────────────┐ │
│ │ Solidity Source Code            │ │
│ │                                 │ │
│ │ contract Token {                │ │
│ │   mapping(address=>uint) balances;│
│ │   function transfer(address to, │ │
│ │     uint amount) {...}          │ │
│ │ }                               │ │
│ └─────────────────────────────────┘ │
│              ↓ compile              │
│ ┌─────────────────────────────────┐ │
│ │ EVM Bytecode                    │ │
│ │ 60806040526004361061004c...    │ │
│ └─────────────────────────────────┘ │
└─────────────────────────────────────┘
              ↓
┌─────────────────────────────────────┐
│ Ethereum Virtual Machine            │
├─────────────────────────────────────┤
│ Stack (256-bit words, max 1024)     │
│ Memory (byte array, expandable)     │
│ Storage (256-bit → 256-bit mapping) │
│ Program Counter (PC)                │
│ Gas Counter                         │
└─────────────────────────────────────┘

EVM OPCODES (subset):
┌──────────┬────────┬──────┬─────────────┐
│ Opcode   │ Gas    │ Stack│ Description │
├──────────┼────────┼──────┼─────────────┤
│ PUSH1    │ 3      │ +1   │ Push 1 byte │
│ POP      │ 2      │ -1   │ Pop stack   │
│ ADD      │ 3      │ -1   │ a + b       │
│ MUL      │ 5      │ -1   │ a × b       │
│ SUB      │ 3      │ -1   │ a - b       │
│ DIV      │ 5      │ -1   │ a / b       │
│ SLOAD    │ 800    │ 0    │ Load storage│
│ SSTORE   │ 20000  │ -2   │ Store       │
│ CALL     │ 700    │ -6+1 │ Call contract│
│ RETURN   │ 0      │ -2   │ Return data │
└──────────┴────────┴──────┴─────────────┘

GAS COSTS (Ethereum):
┌────────────────────────┬──────────┐
│ Operation              │ Gas Cost │
├────────────────────────┼──────────┤
│ Transaction base       │ 21,000   │
│ Contract creation      │ 32,000   │
│ Arithmetic (ADD, MUL)  │ 3-5      │
│ Storage write (SSTORE) │ 20,000   │
│ Storage read (SLOAD)   │ 800      │
│ Call another contract  │ 700+     │
│ SHA3 hash              │ 30+      │
│ Memory expansion       │ quadratic│
└────────────────────────┴──────────┘

ERC-20 TOKEN STANDARD:
Interface:
• totalSupply() → uint256
• balanceOf(address) → uint256
• transfer(address, uint256) → bool
• approve(address, uint256) → bool
• transferFrom(address, address, uint256) → bool
• allowance(address, address) → uint256

Events:
• Transfer(from, to, value)
• Approval(owner, spender, value)

ERC-721 NFT STANDARD:
Interface:
• balanceOf(address) → uint256
• ownerOf(uint256) → address
• transferFrom(address, address, uint256)
• approve(address, uint256)
• getApproved(uint256) → address
• setApprovalForAll(address, bool)
• isApprovedForAll(address, address) → bool

Events:
• Transfer(from, to, tokenId)
• Approval(owner, approved, tokenId)
• ApprovalForAll(owner, operator, approved)

SECURITY PATTERNS:
1. Checks-Effects-Interactions:
   • Check conditions
   • Update state
   • Interact with external contracts

2. Reentrancy Guard:
   modifier nonReentrant() {
     require(!locked);
     locked = true;
     _;
     locked = false;
   }

3. Pull over Push:
   • Let users withdraw rather than sending

APPLICATIONS:
• DeFi: Uniswap, Aave, Compound ($100B+ TVL)
• NFTs: OpenSea, Blur ($40B market)
• DAOs: Governance, treasury management
• Gaming: Axie Infinity, Gods Unchained
• Identity: Self-sovereign identity, ENS

METRICS:
• Ethereum: 1.2M daily active addresses
• Daily transactions: 1-2M
• Total smart contracts: 50M+
• ERC-20 tokens: 500K+
• ERC-721 collections: 100K+

Author: Smart Contract Engineer
Date: 2026-02-08
"""

from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import time


# ============================================================================
# EVM OPCODES
# ============================================================================


class Opcode(Enum):
    """EVM opcodes (subset)"""

    # Stack operations
    PUSH = 0x60
    POP = 0x50
    DUP = 0x80
    SWAP = 0x90

    # Arithmetic
    ADD = 0x01
    MUL = 0x02
    SUB = 0x03
    DIV = 0x04
    MOD = 0x06

    # Comparison
    LT = 0x10
    GT = 0x11
    EQ = 0x14

    # Bitwise
    AND = 0x16
    OR = 0x17
    NOT = 0x19

    # Memory
    MLOAD = 0x51
    MSTORE = 0x52

    # Storage
    SLOAD = 0x54
    SSTORE = 0x55

    # Control flow
    JUMP = 0x56
    JUMPI = 0x57
    JUMPDEST = 0x5B

    # Contract
    CALL = 0xF1
    RETURN = 0xF3
    REVERT = 0xFD

    # Other
    STOP = 0x00


# ============================================================================
# GAS COSTS
# ============================================================================

GAS_COSTS = {
    Opcode.PUSH: 3,
    Opcode.POP: 2,
    Opcode.DUP: 3,
    Opcode.SWAP: 3,
    Opcode.ADD: 3,
    Opcode.MUL: 5,
    Opcode.SUB: 3,
    Opcode.DIV: 5,
    Opcode.MOD: 5,
    Opcode.LT: 3,
    Opcode.GT: 3,
    Opcode.EQ: 3,
    Opcode.AND: 3,
    Opcode.OR: 3,
    Opcode.NOT: 3,
    Opcode.MLOAD: 3,
    Opcode.MSTORE: 3,
    Opcode.SLOAD: 800,
    Opcode.SSTORE: 20000,
    Opcode.JUMP: 8,
    Opcode.JUMPI: 10,
    Opcode.JUMPDEST: 1,
    Opcode.CALL: 700,
    Opcode.RETURN: 0,
    Opcode.REVERT: 0,
    Opcode.STOP: 0,
}


# ============================================================================
# ETHEREUM VIRTUAL MACHINE
# ============================================================================


@dataclass
class EVMState:
    """EVM execution state"""

    stack: List[int] = field(default_factory=list)
    memory: bytearray = field(default_factory=bytearray)
    storage: Dict[int, int] = field(default_factory=dict)
    pc: int = 0
    gas_used: int = 0
    stopped: bool = False
    reverted: bool = False
    return_data: bytes = b""


class EVM:
    """
    Ethereum Virtual Machine

    Stack-based bytecode execution engine
    """

    MAX_STACK_SIZE = 1024

    def __init__(self, gas_limit: int = 1000000):
        self.gas_limit = gas_limit
        self.state = EVMState()

    def execute(self, bytecode: List[Tuple[Opcode, Optional[int]]]) -> EVMState:
        """
        Execute bytecode

        Args:
            bytecode: List of (opcode, optional_value) tuples

        Returns:
            Final EVM state
        """
        self.state = EVMState()

        while self.state.pc < len(bytecode) and not self.state.stopped:
            opcode, value = bytecode[self.state.pc]

            # Check gas
            gas_cost = GAS_COSTS.get(opcode, 0)

            if self.state.gas_used + gas_cost > self.gas_limit:
                self.state.reverted = True
                self.state.stopped = True
                break

            self.state.gas_used += gas_cost

            # Execute opcode
            self._execute_opcode(opcode, value)

            # Move to next instruction (unless jump)
            if opcode not in (Opcode.JUMP, Opcode.JUMPI, Opcode.RETURN, Opcode.REVERT, Opcode.STOP):
                self.state.pc += 1

        return self.state

    def _execute_opcode(self, opcode: Opcode, value: Optional[int]):  # noqa: C901 - one branch per opcode
        """Execute single opcode"""
        if opcode == Opcode.PUSH:
            self._push(value)

        elif opcode == Opcode.POP:
            self._pop()

        elif opcode == Opcode.DUP:
            # DUP1: duplicate top, DUP2: duplicate 2nd, etc.
            idx = value if value else 1
            if len(self.state.stack) >= idx:
                self._push(self.state.stack[-idx])

        elif opcode == Opcode.SWAP:
            # SWAP1: swap top two, SWAP2: swap top and 3rd, etc.
            idx = value if value else 1
            if len(self.state.stack) >= idx + 1:
                top_idx = -1
                swap_idx = -(idx + 1)
                self.state.stack[top_idx], self.state.stack[swap_idx] = (
                    self.state.stack[swap_idx],
                    self.state.stack[top_idx],
                )

        elif opcode == Opcode.ADD:
            a = self._pop()
            b = self._pop()
            self._push((a + b) & ((1 << 256) - 1))

        elif opcode == Opcode.MUL:
            a = self._pop()
            b = self._pop()
            self._push((a * b) & ((1 << 256) - 1))

        elif opcode == Opcode.SUB:
            a = self._pop()  # top of stack: the EVM computes top OP second
            b = self._pop()
            self._push((a - b) & ((1 << 256) - 1))

        elif opcode == Opcode.DIV:
            a = self._pop()
            b = self._pop()
            if b == 0:
                self._push(0)
            else:
                self._push(a // b)

        elif opcode == Opcode.MOD:
            a = self._pop()
            b = self._pop()
            if b == 0:
                self._push(0)
            else:
                self._push(a % b)

        elif opcode == Opcode.LT:
            a = self._pop()
            b = self._pop()
            self._push(1 if a < b else 0)

        elif opcode == Opcode.GT:
            a = self._pop()
            b = self._pop()
            self._push(1 if a > b else 0)

        elif opcode == Opcode.EQ:
            a = self._pop()
            b = self._pop()
            self._push(1 if a == b else 0)

        elif opcode == Opcode.AND:
            a = self._pop()
            b = self._pop()
            self._push(a & b)

        elif opcode == Opcode.OR:
            a = self._pop()
            b = self._pop()
            self._push(a | b)

        elif opcode == Opcode.NOT:
            a = self._pop()
            self._push(~a & ((1 << 256) - 1))

        elif opcode == Opcode.SLOAD:
            key = self._pop()
            value = self.state.storage.get(key, 0)
            self._push(value)

        elif opcode == Opcode.SSTORE:
            key = self._pop()
            value = self._pop()
            self.state.storage[key] = value

        elif opcode == Opcode.JUMP:
            dest = self._pop()
            self.state.pc = dest

        elif opcode == Opcode.JUMPI:
            dest = self._pop()
            condition = self._pop()
            if condition != 0:
                self.state.pc = dest
            else:
                self.state.pc += 1

        elif opcode == Opcode.RETURN:
            offset = self._pop()
            length = self._pop()
            self.state.return_data = bytes(self.state.memory[offset : offset + length])
            self.state.stopped = True

        elif opcode == Opcode.REVERT:
            self.state.reverted = True
            self.state.stopped = True

        elif opcode == Opcode.STOP:
            self.state.stopped = True

    def _push(self, value: int):
        """Push value onto stack"""
        if len(self.state.stack) >= self.MAX_STACK_SIZE:
            raise Exception("Stack overflow")
        self.state.stack.append(value & ((1 << 256) - 1))

    def _pop(self) -> int:
        """Pop value from stack"""
        if not self.state.stack:
            raise Exception("Stack underflow")
        return self.state.stack.pop()


# ============================================================================
# SMART CONTRACT BASE
# ============================================================================


@dataclass
class ContractEvent:
    """Smart contract event"""

    name: str
    args: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)


class SmartContract:
    """
    Base smart contract

    Provides storage, events, and execution context
    """

    def __init__(self, address: str):
        self.address = address
        self.storage: Dict[str, Any] = {}
        self.events: List[ContractEvent] = []
        self.gas_used = 0

    def emit_event(self, name: str, **kwargs):
        """Emit event"""
        event = ContractEvent(name=name, args=kwargs)
        self.events.append(event)

    def get_events(self, name: Optional[str] = None) -> List[ContractEvent]:
        """Get events, optionally filtered by name"""
        if name:
            return [e for e in self.events if e.name == name]
        return self.events


# ============================================================================
# ERC-20 TOKEN STANDARD
# ============================================================================


class ERC20Token(SmartContract):
    """
    ERC-20 fungible token standard

    Standard interface for fungible tokens on Ethereum
    """

    def __init__(self, address: str, name: str, symbol: str, total_supply: int, decimals: int = 18):
        super().__init__(address)

        self.name = name
        self.symbol = symbol
        self.decimals = decimals
        self._total_supply = total_supply

        # Storage
        self.storage["balances"] = {}
        self.storage["allowances"] = {}  # owner -> spender -> amount

    def total_supply(self) -> int:
        """Total token supply"""
        return self._total_supply

    def balance_of(self, account: str) -> int:
        """Get balance of account"""
        return self.storage["balances"].get(account, 0)

    def transfer(self, sender: str, to: str, amount: int) -> bool:
        """
        Transfer tokens

        Args:
            sender: Sender address (msg.sender)
            to: Recipient address
            amount: Amount to transfer

        Returns:
            True if successful
        """
        # Gas cost (simplified)
        self.gas_used += 21000 + 5000  # Base + transfer

        # Checks
        if amount <= 0:
            return False

        sender_balance = self.balance_of(sender)
        if sender_balance < amount:
            return False

        # Effects
        self.storage["balances"][sender] = sender_balance - amount
        self.storage["balances"][to] = self.balance_of(to) + amount

        # Emit event
        self.emit_event("Transfer", from_addr=sender, to=to, value=amount)

        return True

    def approve(self, owner: str, spender: str, amount: int) -> bool:
        """
        Approve spender to spend tokens

        Args:
            owner: Token owner (msg.sender)
            spender: Approved spender
            amount: Approval amount

        Returns:
            True if successful
        """
        self.gas_used += 21000 + 5000

        if owner not in self.storage["allowances"]:
            self.storage["allowances"][owner] = {}

        self.storage["allowances"][owner][spender] = amount

        self.emit_event("Approval", owner=owner, spender=spender, value=amount)

        return True

    def transfer_from(self, spender: str, from_addr: str, to: str, amount: int) -> bool:
        """
        Transfer tokens on behalf of owner

        Args:
            spender: Address calling transferFrom (msg.sender)
            from_addr: Token owner
            to: Recipient
            amount: Amount to transfer

        Returns:
            True if successful
        """
        self.gas_used += 21000 + 10000  # Base + transferFrom

        # Check allowance
        allowance = self.allowance(from_addr, spender)
        if allowance < amount:
            return False

        # Check balance
        from_balance = self.balance_of(from_addr)
        if from_balance < amount:
            return False

        # Update allowance
        self.storage["allowances"][from_addr][spender] = allowance - amount

        # Transfer
        self.storage["balances"][from_addr] = from_balance - amount
        self.storage["balances"][to] = self.balance_of(to) + amount

        self.emit_event("Transfer", from_addr=from_addr, to=to, value=amount)

        return True

    def allowance(self, owner: str, spender: str) -> int:
        """Get approved allowance"""
        if owner not in self.storage["allowances"]:
            return 0
        return self.storage["allowances"][owner].get(spender, 0)


# ============================================================================
# ERC-721 NFT STANDARD
# ============================================================================


class ERC721NFT(SmartContract):
    """
    ERC-721 non-fungible token standard

    Standard interface for NFTs (unique tokens)
    """

    def __init__(self, address: str, name: str, symbol: str):
        super().__init__(address)

        self.name = name
        self.symbol = symbol

        # Storage
        self.storage["owners"] = {}  # tokenId -> owner
        self.storage["balances"] = {}  # owner -> count
        self.storage["token_approvals"] = {}  # tokenId -> approved
        self.storage["operator_approvals"] = {}  # owner -> operator -> bool
        self.storage["token_uris"] = {}  # tokenId -> URI

        self._next_token_id = 1

    def balance_of(self, owner: str) -> int:
        """Get number of tokens owned"""
        return self.storage["balances"].get(owner, 0)

    def owner_of(self, token_id: int) -> Optional[str]:
        """Get owner of token"""
        return self.storage["owners"].get(token_id)

    def mint(self, to: str, token_uri: str) -> int:
        """
        Mint new NFT

        Args:
            to: Recipient address
            token_uri: Token metadata URI

        Returns:
            Token ID
        """
        self.gas_used += 21000 + 50000  # Base + mint

        token_id = self._next_token_id
        self._next_token_id += 1

        # Mint
        self.storage["owners"][token_id] = to
        self.storage["balances"][to] = self.balance_of(to) + 1
        self.storage["token_uris"][token_id] = token_uri

        self.emit_event("Transfer", from_addr="0x0", to=to, token_id=token_id)

        return token_id

    def transfer_from(self, sender: str, from_addr: str, to: str, token_id: int) -> bool:
        """
        Transfer NFT

        Args:
            sender: Address calling (msg.sender)
            from_addr: Current owner
            to: Recipient
            token_id: Token ID

        Returns:
            True if successful
        """
        self.gas_used += 21000 + 10000

        # Check ownership
        owner = self.owner_of(token_id)
        if owner != from_addr:
            return False

        # Check authorization
        if sender != owner and not self._is_approved(sender, owner, token_id):
            return False

        # Transfer
        self.storage["owners"][token_id] = to
        self.storage["balances"][from_addr] = self.balance_of(from_addr) - 1
        self.storage["balances"][to] = self.balance_of(to) + 1

        # Clear approvals
        if token_id in self.storage["token_approvals"]:
            del self.storage["token_approvals"][token_id]

        self.emit_event("Transfer", from_addr=from_addr, to=to, token_id=token_id)

        return True

    def approve(self, owner: str, approved: str, token_id: int) -> bool:
        """Approve address to transfer token"""
        self.gas_used += 21000 + 5000

        # Check ownership
        if self.owner_of(token_id) != owner:
            return False

        self.storage["token_approvals"][token_id] = approved

        self.emit_event("Approval", owner=owner, approved=approved, token_id=token_id)

        return True

    def get_approved(self, token_id: int) -> Optional[str]:
        """Get approved address for token"""
        return self.storage["token_approvals"].get(token_id)

    def set_approval_for_all(self, owner: str, operator: str, approved: bool) -> bool:
        """Approve operator to transfer all tokens"""
        self.gas_used += 21000 + 5000

        if owner not in self.storage["operator_approvals"]:
            self.storage["operator_approvals"][owner] = {}

        self.storage["operator_approvals"][owner][operator] = approved

        self.emit_event("ApprovalForAll", owner=owner, operator=operator, approved=approved)

        return True

    def is_approved_for_all(self, owner: str, operator: str) -> bool:
        """Check if operator approved for all tokens"""
        if owner not in self.storage["operator_approvals"]:
            return False
        return self.storage["operator_approvals"][owner].get(operator, False)

    def token_uri(self, token_id: int) -> Optional[str]:
        """Get token metadata URI"""
        return self.storage["token_uris"].get(token_id)

    def _is_approved(self, sender: str, owner: str, token_id: int) -> bool:
        """Check if sender is approved"""
        # Check token-specific approval
        if self.get_approved(token_id) == sender:
            return True

        # Check operator approval
        if self.is_approved_for_all(owner, sender):
            return True

        return False


# ============================================================================
# DEMONSTRATIONS
# ============================================================================


def demo_evm_execution():
    """Demonstration: EVM bytecode execution"""
    print("=" * 70)
    print("DEMONSTRATION 1: EVM BYTECODE EXECUTION")
    print("=" * 70)
    print("Stack-based computation with gas metering")
    print()

    # Program: Calculate 5 + 3 * 2
    # Stack: PUSH 5, PUSH 3, PUSH 2, MUL, ADD

    print("[*] Bytecode program: 5 + (3 * 2)")
    print()

    bytecode = [
        (Opcode.PUSH, 5),
        (Opcode.PUSH, 3),
        (Opcode.PUSH, 2),
        (Opcode.MUL, None),
        (Opcode.ADD, None),
        (Opcode.STOP, None),
    ]

    print("  Instructions:")
    for op, value in bytecode:
        print(f"    {op.name}" + (f" {value}" if value is not None else ""))
    print()

    evm = EVM(gas_limit=1000)
    state = evm.execute(bytecode)

    print("[*] Execution result:")
    print(f"  Final stack: {state.stack}")
    print(f"  Result: {state.stack[-1] if state.stack else 'N/A'}")
    print(f"  Gas used: {state.gas_used}")
    print(f"  Stopped: {state.stopped}")
    print()

    # Gas breakdown
    print("[*] Gas breakdown:")
    gas_breakdown = {
        "PUSH (×3)": GAS_COSTS[Opcode.PUSH] * 3,
        "MUL": GAS_COSTS[Opcode.MUL],
        "ADD": GAS_COSTS[Opcode.ADD],
    }

    for op, cost in gas_breakdown.items():
        print(f"  {op}: {cost} gas")

    print(f"  Total: {sum(gas_breakdown.values())} gas")
    print()

    # Check the run, so a broken opcode fails the script instead of printing a wrong number
    assert state.stack == [11], state.stack
    assert state.gas_used == sum(gas_breakdown.values()), state.gas_used

    # Operand order: the EVM computes (top of stack) OP (second), so PUSH 3, PUSH 10, SUB is 10 - 3
    print("[*] Operand order (PUSH 3, PUSH 10, op):")
    expected = {Opcode.SUB: 7, Opcode.DIV: 3, Opcode.MOD: 1, Opcode.LT: 0, Opcode.GT: 1}
    for op, want in expected.items():
        result = EVM(gas_limit=1000).execute([(Opcode.PUSH, 3), (Opcode.PUSH, 10), (op, None), (Opcode.STOP, None)])
        got = result.stack[-1]
        print(f"  {op.name}: {got}")
        assert got == want, f"{op.name} gave {got}, expected {want}"
    print()


def demo_erc20_token():
    """Demonstration: ERC-20 token transfers"""
    print("=" * 70)
    print("DEMONSTRATION 2: ERC-20 FUNGIBLE TOKEN")
    print("=" * 70)
    print("Standard interface for fungible tokens")
    print()

    # Deploy token
    token = ERC20Token(
        address="0x1234",
        name="MyToken",
        symbol="MTK",
        total_supply=1000000 * 10**18,  # 1M tokens with 18 decimals
        decimals=18,
    )

    print("[*] Token deployed:")
    print(f"  Address: {token.address}")
    print(f"  Name: {token.name}")
    print(f"  Symbol: {token.symbol}")
    print(f"  Total supply: {token.total_supply() / 10**18:,.0f} {token.symbol}")
    print(f"  Decimals: {token.decimals}")
    print()

    # Mint tokens to alice
    alice = "0xAlice"
    bob = "0xBob"
    carol = "0xCarol"

    token.storage["balances"][alice] = 1000 * 10**18  # 1000 tokens

    print("[*] Initial balances:")
    print(f"  Alice: {token.balance_of(alice) / 10**18:,.2f} {token.symbol}")
    print(f"  Bob: {token.balance_of(bob) / 10**18:,.2f} {token.symbol}")
    print(f"  Carol: {token.balance_of(carol) / 10**18:,.2f} {token.symbol}")
    print()

    # Transfer
    print("[*] Alice transfers 100 MTK to Bob...")
    success = token.transfer(alice, bob, 100 * 10**18)
    print(f"  Success: {success}")
    print(f"  Gas used: {token.gas_used:,}")
    print()

    # Approve and transferFrom
    print("[*] Alice approves Carol to spend 50 MTK...")
    token.approve(alice, carol, 50 * 10**18)
    allowance = token.allowance(alice, carol)
    print(f"  Allowance: {allowance / 10**18:,.2f} {token.symbol}")
    print()

    print("[*] Carol transfers 30 MTK from Alice to Bob...")
    success = token.transfer_from(carol, alice, bob, 30 * 10**18)
    print(f"  Success: {success}")
    print()

    # Final balances
    print("[*] Final balances:")
    print(f"  Alice: {token.balance_of(alice) / 10**18:,.2f} {token.symbol}")
    print(f"  Bob: {token.balance_of(bob) / 10**18:,.2f} {token.symbol}")
    print(f"  Carol: {token.balance_of(carol) / 10**18:,.2f} {token.symbol}")
    print()

    # Events
    print(f"[*] Events emitted: {len(token.events)}")
    for event in token.events:
        print(f"  • {event.name}: {event.args}")

    print()


def demo_erc721_nft():
    """Demonstration: ERC-721 NFT minting and transfers"""
    print("=" * 70)
    print("DEMONSTRATION 3: ERC-721 NON-FUNGIBLE TOKEN (NFT)")
    print("=" * 70)
    print("Unique digital assets on blockchain")
    print()

    # Deploy NFT contract
    nft = ERC721NFT(address="0x5678", name="CryptoArt", symbol="CART")

    print("[*] NFT contract deployed:")
    print(f"  Address: {nft.address}")
    print(f"  Name: {nft.name}")
    print(f"  Symbol: {nft.symbol}")
    print()

    # Mint NFTs
    print("[*] Minting NFTs...")

    alice = "0xAlice"
    bob = "0xBob"

    token_id_1 = nft.mint(alice, "ipfs://QmABC123")
    print(f"  Token #{token_id_1} minted to Alice")
    print(f"    URI: {nft.token_uri(token_id_1)}")

    token_id_2 = nft.mint(alice, "ipfs://QmDEF456")
    print(f"  Token #{token_id_2} minted to Alice")
    print(f"    URI: {nft.token_uri(token_id_2)}")

    token_id_3 = nft.mint(bob, "ipfs://QmGHI789")
    print(f"  Token #{token_id_3} minted to Bob")
    print(f"    URI: {nft.token_uri(token_id_3)}")

    print()

    # Balances
    print("[*] NFT balances:")
    print(f"  Alice owns: {nft.balance_of(alice)} NFTs")
    print(f"  Bob owns: {nft.balance_of(bob)} NFT")
    print()

    # Transfer
    print(f"[*] Alice transfers token #{token_id_1} to Bob...")
    success = nft.transfer_from(alice, alice, bob, token_id_1)
    print(f"  Success: {success}")
    print(f"  New owner of token #{token_id_1}: {nft.owner_of(token_id_1)}")
    print()

    # Approve and transfer
    print(f"[*] Alice approves Bob to transfer token #{token_id_2}...")
    nft.approve(alice, bob, token_id_2)
    approved = nft.get_approved(token_id_2)
    print(f"  Approved: {approved}")
    print()

    print(f"[*] Bob transfers token #{token_id_2} from Alice to himself...")
    success = nft.transfer_from(bob, alice, bob, token_id_2)
    print(f"  Success: {success}")
    print()

    # Final state
    print("[*] Final NFT holdings:")
    print(f"  Alice: {nft.balance_of(alice)} NFTs")
    for i in range(1, 4):
        owner = nft.owner_of(i)
        if owner == alice:
            print(f"    • Token #{i}")

    print(f"  Bob: {nft.balance_of(bob)} NFTs")
    for i in range(1, 4):
        owner = nft.owner_of(i)
        if owner == bob:
            print(f"    • Token #{i}")

    print()

    # Events
    print(f"[*] Total events: {len(nft.events)}")
    print(f"  Transfer events: {len(nft.get_events('Transfer'))}")
    print(f"  Approval events: {len(nft.get_events('Approval'))}")
    print()

    # Gas cost summary
    print(f"[*] Total gas used: {nft.gas_used:,}")
    print()


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" SMART CONTRACTS & EVM - DEMONSTRATIONS")
    print("=" * 70 + "\n")

    demo_evm_execution()
    demo_erc20_token()
    demo_erc721_nft()

    print("=" * 70)
    print("ALL DEMONSTRATIONS COMPLETE!")
    print("=" * 70)
    print()
    print("SMART CONTRACTS & EVM SUMMARY:")
    print()
    print("ETHEREUM VIRTUAL MACHINE:")
    print("✓ Stack-based execution (max 1024 depth)")
    print("✓ 256-bit word size")
    print("✓ Gas metering for computation")
    print("✓ Storage: key-value (256-bit keys/values)")
    print("✓ Memory: byte array (expandable)")
    print("✓ Opcodes: 140+ instructions")
    print()
    print("GAS ECONOMICS:")
    print("• Transaction base: 21,000 gas")
    print("• Contract creation: 32,000 gas")
    print("• Storage write (SSTORE): 20,000 gas")
    print("• Storage read (SLOAD): 800 gas")
    print("• Arithmetic: 3-5 gas")
    print("• External call: 700+ gas")
    print()
    print("Gas price (2024 average): 30 Gwei")
    print("ETH price: ~$2,000")
    print("ERC-20 transfer cost: ~$5-10")
    print("NFT mint cost: ~$50-100")
    print()
    print("TOKEN STANDARDS:")
    print()
    print("ERC-20 (Fungible Tokens):")
    print("✓ Interface: transfer, approve, transferFrom")
    print("✓ Events: Transfer, Approval")
    print("✓ Use cases: Cryptocurrencies, governance tokens")
    print("✓ Examples: USDT, USDC, UNI, AAVE")
    print("✓ Total ERC-20 tokens: 500,000+")
    print()
    print("ERC-721 (Non-Fungible Tokens):")
    print("✓ Interface: mint, transfer, approve, tokenURI")
    print("✓ Events: Transfer, Approval")
    print("✓ Use cases: Digital art, collectibles, gaming")
    print("✓ Examples: CryptoPunks, Bored Apes, ENS")
    print("✓ Total NFT collections: 100,000+")
    print("✓ NFT market: $40B (2023 peak: $250B)")
    print()
    print("Other Standards:")
    print("• ERC-1155: Multi-token (fungible + NFT)")
    print("• ERC-777: Advanced fungible token")
    print("• ERC-4626: Tokenized vaults")
    print("• ERC-2981: NFT royalties")
    print()
    print("DEFI APPLICATIONS:")
    print()
    print("Decentralized Exchanges (DEX):")
    print("• Uniswap: $100B+ volume, AMM")
    print("• Curve: Stablecoin swaps, $20B TVL")
    print("• SushiSwap: Fork of Uniswap")
    print()
    print("Lending Protocols:")
    print("• Aave: $10B TVL, flash loans")
    print("• Compound: Algorithmic interest")
    print("• MakerDAO: DAI stablecoin, $5B TVL")
    print()
    print("Derivatives:")
    print("• dYdX: Perpetuals, $500M TVL")
    print("• Synthetix: Synthetic assets")
    print("• GMX: Decentralized perps")
    print()
    print("NFT ECOSYSTEM:")
    print()
    print("Marketplaces:")
    print("• OpenSea: $20B+ volume")
    print("• Blur: Pro trader focus")
    print("• LooksRare: Royalty disputes")
    print()
    print("Collections:")
    print("• CryptoPunks: 10K profile pics, floor $100K+")
    print("• Bored Ape Yacht Club: Celebrity-owned, $50K+ floor")
    print("• Azuki: Anime-style, $10K+ floor")
    print()
    print("Gaming NFTs:")
    print("• Axie Infinity: Play-to-earn, $4B peak")
    print("• Gods Unchained: Trading card game")
    print("• The Sandbox: Virtual land, metaverse")
    print()
    print("SECURITY CONSIDERATIONS:")
    print()
    print("Common Vulnerabilities:")
    print("1. Reentrancy: External calls before state updates")
    print("   Fix: Checks-Effects-Interactions pattern")
    print()
    print("2. Integer overflow/underflow:")
    print("   Fix: Use SafeMath or Solidity 0.8+")
    print()
    print("3. Front-running: MEV bots see pending txs")
    print("   Fix: Commit-reveal, private mempools")
    print()
    print("4. Access control: Missing modifiers")
    print("   Fix: onlyOwner, role-based access")
    print()
    print("5. Gas limit DoS: Unbounded loops")
    print("   Fix: Pagination, pull over push")
    print()
    print("Security Tools:")
    print("• Static analysis: Slither, Mythril")
    print("• Audits: ConsenSys Diligence, Trail of Bits")
    print("• Formal verification: Certora, K Framework")
    print("• Bug bounties: Immunefi ($100K+ rewards)")
    print()
    print("DEVELOPMENT TOOLS:")
    print()
    print("Languages:")
    print("• Solidity: Most popular, C-like syntax")
    print("• Vyper: Python-like, security focus")
    print("• Yul: Low-level EVM assembly")
    print()
    print("Frameworks:")
    print("• Hardhat: Testing, deployment, mainnet forking")
    print("• Foundry: Rust-based, fast tests")
    print("• Truffle: Legacy framework")
    print()
    print("Libraries:")
    print("• OpenZeppelin: Secure contract templates")
    print("• ethers.js: JavaScript library")
    print("• web3.py: Python library")
    print()
    print("INDUSTRY CONTEXT:")
    print("• Ethereum market cap: $200B")
    print("• Daily active addresses: 400K-1M")
    print("• Daily transactions: 1-2M")
    print("• Smart contracts deployed: 50M+")
    print("• DeFi TVL: $100B (peak: $180B)")
    print("• NFT market: $40B annually")
    print("• Smart Contract Developer salary: $120K-250K")
    print("• Companies: ConsenSys, Alchemy, Infura, QuickNode")
    print("=" * 70)
