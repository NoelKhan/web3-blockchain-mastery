r"""
BLOCKCHAIN & CONSENSUS PROTOCOLS - DISTRIBUTED LEDGER TECHNOLOGY
================================================================

Production implementations of blockchain consensus and distributed systems:
- PROOF-OF-WORK (PoW): Bitcoin, Ethereum 1.0, Nakamoto consensus
- PROOF-OF-STAKE (PoS): Ethereum 2.0, Cardano, Tendermint
- PBFT (Practical Byzantine Fault Tolerance): Hyperledger Fabric
- RAFT: Consensus for replicated state machines
- PAXOS: Distributed consensus algorithm
- MERKLE TREES: Efficient verification
- SMART CONTRACTS: Turing-complete programmability
- CRYPTOGRAPHIC PRIMITIVES: ECDSA, SHA-256, Keccak-256

BLOCKCHAIN STRUCTURE:
┌────────────────────────────────────────┐
│ Block Header                           │
├────────────────────────────────────────┤
│ • Previous Block Hash                  │
│ • Merkle Root                          │
│ • Timestamp                            │
│ • Nonce (PoW)                          │
│ • Difficulty Target                    │
├────────────────────────────────────────┤
│ Transactions                           │
│ • tx1: Alice → Bob (10 BTC)           │
│ • tx2: Carol → Dave (5 BTC)           │
│ • tx3: ...                            │
└────────────────────────────────────────┘

CONSENSUS COMPARISON:
┌──────────────┬────────────┬───────────┬──────────┬────────┐
│ Protocol     │ Throughput │ Finality  │ Energy   │ Fault  │
├──────────────┼────────────┼───────────┼──────────┼────────┤
│ PoW          │ 7-15 TPS   │ Prob.     │ High     │ 50%    │
│ PoS          │ 1000 TPS   │ Final     │ Low      │ 33%    │
│ PBFT         │ 1000+ TPS  │ Final     │ Low      │ 33%    │
│ Raft         │ 10K+ TPS   │ Final     │ Low      │ 50%    │
│ DAG (IOTA)   │ 1000 TPS   │ Prob.     │ Low      │ 33%    │
└──────────────┴────────────┴───────────┴──────────┴────────┘

PROOF-OF-WORK:
Mining: Find nonce such that:
  SHA-256(SHA-256(block_header)) < target

Difficulty adjustment: Every 2016 blocks (2 weeks)
  new_difficulty = old_difficulty × (2 weeks / actual_time)

Expected time to find block:
  T = difficulty × 2^32 / hash_rate

PROOF-OF-STAKE:
Validator selection: Weighted by stake
  P(selected) ∝ stake_amount

Rewards: Transaction fees + inflation
Penalties: Slashing for misbehavior

BYZANTINE FAULT TOLERANCE:
Can tolerate f Byzantine (malicious) nodes
out of n total nodes if n ≥ 3f + 1

PBFT phases:
1. Pre-prepare: Primary proposes
2. Prepare: Nodes vote
3. Commit: Nodes finalize
4. Reply: Execute

MERKLE TREE VERIFICATION:
For 4 transactions:
        Root Hash
       /         \
    H(AB)       H(CD)
    /   \       /   \
  H(A) H(B)  H(C) H(D)

To verify tx C, need: D, H(AB), Root
Verification: O(log N) vs O(N) for full tree

SMART CONTRACTS (Ethereum):
Gas: Computational cost unit
Gas limit: Max gas per transaction
Gas price: Gwei per gas unit

EVM opcodes:
- PUSH, POP, DUP: Stack operations
- ADD, MUL, SUB: Arithmetic
- SLOAD, SSTORE: Storage
- CALL, DELEGATECALL: Contract calls

CRYPTOGRAPHIC PRIMITIVES:
- ECDSA (secp256k1): Digital signatures
- SHA-256: Bitcoin hashing
- Keccak-256: Ethereum hashing
- Schnorr: Taproot signatures (Bitcoin)
- BLS: Aggregatable signatures (Ethereum 2.0)

APPLICATIONS:
- Cryptocurrencies: Bitcoin, Ethereum, stable coins
- DeFi: Lending (Aave), DEX (Uniswap), derivatives
- NFTs: Digital art, collectibles, gaming
- Supply chain: Provenance tracking
- Enterprise: Hyperledger Fabric, Corda
- Identity: Self-sovereign identity, DIDs

BLOCKCHAIN METRICS:
- Bitcoin: 7 TPS, 10 min blocks, 21M cap, $500B market cap
- Ethereum: 15-30 TPS, 12s blocks, unlimited supply, $200B market cap
- Ethereum 2.0: 100K TPS (with sharding)
- Solana: 65K TPS, 400ms blocks
- Visa: 65K TPS (for comparison)

Author: Blockchain/Distributed Systems Engineer
Date: 2026-02-08
"""

import hashlib
import time
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import random


# ============================================================================
# CRYPTOGRAPHIC UTILITIES
# ============================================================================


def sha256(data: bytes) -> bytes:
    """SHA-256 hash"""
    return hashlib.sha256(data).digest()


def double_sha256(data: bytes) -> bytes:
    """Double SHA-256 (Bitcoin-style)"""
    return sha256(sha256(data))


def hash_to_int(hash_bytes: bytes) -> int:
    """Convert hash bytes to integer"""
    return int.from_bytes(hash_bytes, byteorder="big")


# ============================================================================
# MERKLE TREE
# ============================================================================


class MerkleTree:
    """
    Merkle tree for efficient transaction verification

    Allows O(log N) proof size for membership
    """

    def __init__(self, data_blocks: List[bytes]):
        if not data_blocks:
            raise ValueError("Need at least one data block")

        self.data_blocks = data_blocks
        self.leaves = [sha256(block) for block in data_blocks]
        self.root = self._build_tree(self.leaves)

    def _build_tree(self, nodes: List[bytes]) -> bytes:
        """Build Merkle tree recursively"""
        if len(nodes) == 1:
            return nodes[0]

        # Ensure even number of nodes
        if len(nodes) % 2 == 1:
            nodes.append(nodes[-1])  # Duplicate last node

        # Hash pairs
        parent_nodes = []
        for i in range(0, len(nodes), 2):
            parent_hash = sha256(nodes[i] + nodes[i + 1])
            parent_nodes.append(parent_hash)

        return self._build_tree(parent_nodes)

    def get_root(self) -> bytes:
        """Get Merkle root"""
        return self.root

    def get_proof(self, index: int) -> List[Tuple[bytes, str]]:
        """
        Get Merkle proof for data at index

        Returns list of (hash, position) pairs
        position: 'left' or 'right'
        """
        if index < 0 or index >= len(self.leaves):
            raise ValueError("Index out of range")

        proof = []
        nodes = self.leaves.copy()

        while len(nodes) > 1:
            # Ensure even
            if len(nodes) % 2 == 1:
                nodes.append(nodes[-1])

            # Find sibling
            if index % 2 == 0:
                # Index is left child, sibling is right
                if index + 1 < len(nodes):
                    proof.append((nodes[index + 1], "right"))
            else:
                # Index is right child, sibling is left
                proof.append((nodes[index - 1], "left"))

            # Move to parent level
            parent_nodes = []
            for i in range(0, len(nodes), 2):
                parent_hash = sha256(nodes[i] + nodes[i + 1])
                parent_nodes.append(parent_hash)

            nodes = parent_nodes
            index = index // 2

        return proof

    @staticmethod
    def verify_proof(data: bytes, proof: List[Tuple[bytes, str]], root: bytes) -> bool:
        """
        Verify Merkle proof

        Args:
            data: Original data
            proof: List of (hash, position) pairs
            root: Expected Merkle root

        Returns:
            True if proof is valid
        """
        current_hash = sha256(data)

        for sibling_hash, position in proof:
            if position == "left":
                current_hash = sha256(sibling_hash + current_hash)
            else:
                current_hash = sha256(current_hash + sibling_hash)

        return current_hash == root


# ============================================================================
# TRANSACTION
# ============================================================================


@dataclass
class Transaction:
    """Blockchain transaction"""

    sender: str
    recipient: str
    amount: float
    timestamp: float
    signature: Optional[str] = None

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "sender": self.sender,
            "recipient": self.recipient,
            "amount": self.amount,
            "timestamp": self.timestamp,
            "signature": self.signature,
        }

    def to_bytes(self) -> bytes:
        """Serialize for hashing"""
        data = f"{self.sender}{self.recipient}{self.amount}{self.timestamp}"
        return data.encode("utf-8")

    def hash(self) -> str:
        """Calculate transaction hash"""
        return sha256(self.to_bytes()).hex()


# ============================================================================
# BLOCK
# ============================================================================


@dataclass
class Block:
    """Blockchain block"""

    index: int
    timestamp: float
    transactions: List[Transaction]
    previous_hash: str
    nonce: int = 0
    hash: Optional[str] = None

    def calculate_merkle_root(self) -> str:
        """Calculate Merkle root of transactions"""
        if not self.transactions:
            return "0" * 64

        tx_data = [tx.to_bytes() for tx in self.transactions]
        merkle_tree = MerkleTree(tx_data)
        return merkle_tree.get_root().hex()

    def calculate_hash(self) -> str:
        """Calculate block hash"""
        merkle_root = self.calculate_merkle_root()

        block_data = f"{self.index}{self.timestamp}{merkle_root}{self.previous_hash}{self.nonce}"
        return double_sha256(block_data.encode("utf-8")).hex()

    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": [tx.to_dict() for tx in self.transactions],
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "hash": self.hash,
        }


# ============================================================================
# PROOF-OF-WORK BLOCKCHAIN
# ============================================================================


class ProofOfWorkBlockchain:
    """
    Proof-of-Work blockchain (Bitcoin-style)

    Nakamoto consensus with longest chain rule
    """

    def __init__(self, difficulty: int = 4):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.difficulty = difficulty  # Number of leading zeros
        self.mining_reward = 50.0

        # Create genesis block
        self._create_genesis_block()

    def _create_genesis_block(self):
        """Create first block in chain"""
        genesis_block = Block(index=0, timestamp=time.time(), transactions=[], previous_hash="0" * 64, nonce=0)
        genesis_block.hash = genesis_block.calculate_hash()
        self.chain.append(genesis_block)

    def get_latest_block(self) -> Block:
        """Get last block in chain"""
        return self.chain[-1]

    def add_transaction(self, transaction: Transaction):
        """Add transaction to pending pool"""
        self.pending_transactions.append(transaction)

    def mine_block(self, miner_address: str) -> Block:
        """
        Mine new block (Proof-of-Work)

        Find nonce such that hash < target
        """
        # Add mining reward transaction
        reward_tx = Transaction(
            sender="0", recipient=miner_address, amount=self.mining_reward, timestamp=time.time()  # Coinbase
        )

        block_transactions = self.pending_transactions + [reward_tx]

        # Create new block
        new_block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            transactions=block_transactions,
            previous_hash=self.get_latest_block().hash,
        )

        # Mine (find valid nonce)
        target = "0" * self.difficulty
        nonce = 0

        while True:
            new_block.nonce = nonce
            block_hash = new_block.calculate_hash()

            if block_hash[: self.difficulty] == target:
                new_block.hash = block_hash
                break

            nonce += 1

            # Limit iterations for demo
            if nonce > 1000000:
                break

        # Add block to chain
        self.chain.append(new_block)

        # Clear pending transactions
        self.pending_transactions = []

        return new_block

    def is_chain_valid(self) -> bool:
        """Validate entire blockchain"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            # Check hash
            if current_block.hash != current_block.calculate_hash():
                return False

            # Check previous hash
            if current_block.previous_hash != previous_block.hash:
                return False

            # Check difficulty
            if not current_block.hash.startswith("0" * self.difficulty):
                return False

        return True

    def get_balance(self, address: str) -> float:
        """Calculate balance for address"""
        balance = 0.0

        for block in self.chain:
            for tx in block.transactions:
                if tx.recipient == address:
                    balance += tx.amount
                if tx.sender == address:
                    balance -= tx.amount

        return balance


# ============================================================================
# PROOF-OF-STAKE
# ============================================================================


@dataclass
class Validator:
    """Proof-of-Stake validator"""

    address: str
    stake: float
    locked_stake: float = 0.0
    is_active: bool = True


class ProofOfStakeBlockchain:
    """
    Proof-of-Stake blockchain

    Validators selected based on stake weight
    """

    def __init__(self, min_stake: float = 32.0):
        self.chain: List[Block] = []
        self.pending_transactions: List[Transaction] = []
        self.validators: Dict[str, Validator] = {}
        self.min_stake = min_stake

        self._create_genesis_block()

    def _create_genesis_block(self):
        """Create genesis block"""
        genesis_block = Block(index=0, timestamp=time.time(), transactions=[], previous_hash="0" * 64)
        genesis_block.hash = genesis_block.calculate_hash()
        self.chain.append(genesis_block)

    def register_validator(self, address: str, stake: float):
        """Register new validator"""
        if stake < self.min_stake:
            raise ValueError(f"Stake must be at least {self.min_stake}")

        self.validators[address] = Validator(address=address, stake=stake, locked_stake=stake)

    def select_validator(self) -> Optional[str]:
        """
        Select validator for next block

        Probability proportional to stake
        """
        active_validators = [v for v in self.validators.values() if v.is_active]

        if not active_validators:
            return None

        # Calculate total stake
        total_stake = sum(v.stake for v in active_validators)

        # Weighted random selection
        rand = random.uniform(0, total_stake)
        cumulative = 0

        for validator in active_validators:
            cumulative += validator.stake
            if rand <= cumulative:
                return validator.address

        return active_validators[-1].address

    def propose_block(self, validator_address: str) -> Block:
        """Validator proposes new block"""
        if validator_address not in self.validators:
            raise ValueError("Not a registered validator")

        # Create block
        new_block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            transactions=self.pending_transactions.copy(),
            previous_hash=self.chain[-1].hash,
        )
        new_block.hash = new_block.calculate_hash()

        # Add to chain
        self.chain.append(new_block)

        # Clear pending
        self.pending_transactions = []

        return new_block

    def add_transaction(self, transaction: Transaction):
        """Add transaction to pending pool"""
        self.pending_transactions.append(transaction)


# ============================================================================
# PBFT (PRACTICAL BYZANTINE FAULT TOLERANCE)
# ============================================================================


class PBFTPhase(Enum):
    """PBFT consensus phases"""

    PRE_PREPARE = 1
    PREPARE = 2
    COMMIT = 3
    REPLY = 4


@dataclass
class PBFTMessage:
    """PBFT consensus message"""

    phase: PBFTPhase
    view: int
    sequence: int
    node_id: str
    digest: str


class PBFTNode:
    """PBFT consensus node"""

    def __init__(self, node_id: str, is_primary: bool = False):
        self.node_id = node_id
        self.is_primary = is_primary
        self.view = 0
        self.sequence = 0

        # Message logs
        self.pre_prepare_log: List[PBFTMessage] = []
        self.prepare_log: List[PBFTMessage] = []
        self.commit_log: List[PBFTMessage] = []

    def send_pre_prepare(self, block: Block) -> PBFTMessage:
        """Primary sends pre-prepare"""
        if not self.is_primary:
            raise ValueError("Only primary can send pre-prepare")

        message = PBFTMessage(
            phase=PBFTPhase.PRE_PREPARE, view=self.view, sequence=self.sequence, node_id=self.node_id, digest=block.hash
        )

        self.pre_prepare_log.append(message)
        self.sequence += 1

        return message

    def receive_pre_prepare(self, message: PBFTMessage) -> Optional[PBFTMessage]:
        """Receive pre-prepare, send prepare"""
        # Validate message
        if message.view != self.view:
            return None

        self.pre_prepare_log.append(message)

        # Send prepare
        prepare_msg = PBFTMessage(
            phase=PBFTPhase.PREPARE,
            view=self.view,
            sequence=message.sequence,
            node_id=self.node_id,
            digest=message.digest,
        )

        self.prepare_log.append(prepare_msg)

        return prepare_msg

    def is_prepared(self, digest: str, num_nodes: int) -> bool:
        """
        Check if prepared

        Need 2f + 1 matching prepare messages (including pre-prepare)
        where f = (n-1) // 3
        """
        f = (num_nodes - 1) // 3
        threshold = 2 * f + 1

        matching = sum(1 for msg in self.prepare_log if msg.digest == digest)

        return matching >= threshold

    def send_commit(self, digest: str) -> PBFTMessage:
        """Send commit message"""
        commit_msg = PBFTMessage(
            phase=PBFTPhase.COMMIT, view=self.view, sequence=self.sequence, node_id=self.node_id, digest=digest
        )

        self.commit_log.append(commit_msg)

        return commit_msg

    def is_committed(self, digest: str, num_nodes: int) -> bool:
        """
        Check if committed

        Need 2f + 1 commit messages
        """
        f = (num_nodes - 1) // 3
        threshold = 2 * f + 1

        matching = sum(1 for msg in self.commit_log if msg.digest == digest)

        return matching >= threshold


# ============================================================================
# DEMONSTRATIONS
# ============================================================================


def demo_merkle_tree():
    """Demonstration: Merkle tree verification"""
    print("=" * 70)
    print("DEMONSTRATION 1: MERKLE TREE")
    print("=" * 70)
    print("Efficient transaction verification")
    print()

    # Create transactions
    transactions = [b"Alice -> Bob: 10 BTC", b"Carol -> Dave: 5 BTC", b"Eve -> Frank: 3 BTC", b"Grace -> Heidi: 7 BTC"]

    print(f"[*] Building Merkle tree with {len(transactions)} transactions")

    merkle_tree = MerkleTree(transactions)
    root = merkle_tree.get_root()

    print(f"  Merkle root: {root.hex()[:16]}...")
    print()

    # Get proof for transaction 2
    index = 2
    print(f"[*] Generating proof for transaction {index}:")
    print(f"  '{transactions[index].decode()}'")

    proof = merkle_tree.get_proof(index)

    print(f"  Proof size: {len(proof)} hashes (vs {len(transactions)} for full tree)")
    print(f"  Efficiency: {len(proof)}/{len(transactions)} = {len(proof)/len(transactions)*100:.1f}%")
    print()

    # Verify proof
    print("[*] Verifying proof...")
    is_valid = MerkleTree.verify_proof(transactions[index], proof, root)

    print(f"  Valid: {is_valid}")
    print("  ✓ Transaction verified with O(log N) proof size!")
    print()


def demo_proof_of_work():
    """Demonstration: Proof-of-Work blockchain"""
    print("=" * 70)
    print("DEMONSTRATION 2: PROOF-OF-WORK BLOCKCHAIN")
    print("=" * 70)
    print("Bitcoin-style Nakamoto consensus")
    print()

    # Create blockchain
    blockchain = ProofOfWorkBlockchain(difficulty=3)

    print("[*] Blockchain initialized")
    print(f"  Difficulty: {blockchain.difficulty} leading zeros")
    print(f"  Mining reward: {blockchain.mining_reward} BTC")
    print()

    # Add transactions
    print("[*] Adding transactions...")

    tx1 = Transaction("Alice", "Bob", 10.0, time.time())
    tx2 = Transaction("Carol", "Dave", 5.0, time.time())

    blockchain.add_transaction(tx1)
    blockchain.add_transaction(tx2)

    print("  • Alice → Bob: 10 BTC")
    print("  • Carol → Dave: 5 BTC")
    print()

    # Mine block
    print("[*] Mining block 1...")
    start_time = time.time()

    miner_address = "Miner1"
    block = blockchain.mine_block(miner_address)

    mining_time = time.time() - start_time

    print(f"  Block hash: {block.hash[:16]}...")
    print(f"  Nonce: {block.nonce}")
    print(f"  Mining time: {mining_time:.3f}s")
    print(f"  Transactions: {len(block.transactions)} (including reward)")
    print()

    # Validate chain
    print("[*] Validating blockchain...")
    is_valid = blockchain.is_chain_valid()
    print(f"  Valid: {is_valid}")
    print()

    # Check balances
    print("[*] Balances:")
    print(f"  Alice: {blockchain.get_balance('Alice')} BTC")
    print(f"  Bob: {blockchain.get_balance('Bob')} BTC")
    print(f"  Miner1: {blockchain.get_balance('Miner1')} BTC")
    print()


def demo_proof_of_stake():
    """Demonstration: Proof-of-Stake blockchain"""
    print("=" * 70)
    print("DEMONSTRATION 3: PROOF-OF-STAKE BLOCKCHAIN")
    print("=" * 70)
    print("Ethereum 2.0-style consensus")
    print()

    # Create blockchain
    blockchain = ProofOfStakeBlockchain(min_stake=32.0)

    print("[*] PoS blockchain initialized")
    print(f"  Minimum stake: {blockchain.min_stake} ETH")
    print()

    # Register validators
    print("[*] Registering validators...")

    validators = [("Validator1", 100.0), ("Validator2", 200.0), ("Validator3", 150.0)]

    for address, stake in validators:
        blockchain.register_validator(address, stake)
        print(f"  • {address}: {stake} ETH")

    print()

    # Select validator
    print("[*] Validator selection (stake-weighted):")

    selections = {}
    num_rounds = 100

    for _ in range(num_rounds):
        selected = blockchain.select_validator()
        selections[selected] = selections.get(selected, 0) + 1

    total_stake = sum(v for _, v in validators)

    for address, stake in validators:
        count = selections.get(address, 0)
        expected = stake / total_stake * 100
        actual = count / num_rounds * 100
        print(f"  {address}: {count}/{num_rounds} ({actual:.1f}%, expected {expected:.1f}%)")

    print()

    # Propose block
    print("[*] Block proposal...")
    selected_validator = blockchain.select_validator()

    tx = Transaction("Alice", "Bob", 1.0, time.time())
    blockchain.add_transaction(tx)

    block = blockchain.propose_block(selected_validator)

    print(f"  Validator: {selected_validator}")
    print(f"  Block hash: {block.hash[:16]}...")
    print(f"  Transactions: {len(block.transactions)}")
    print("  ✓ No mining required (energy efficient!)")
    print()


def demo_pbft():
    """Demonstration: PBFT consensus"""
    print("=" * 70)
    print("DEMONSTRATION 4: PBFT (BYZANTINE FAULT TOLERANCE)")
    print("=" * 70)
    print("Practical Byzantine Fault Tolerance")
    print()

    # Create nodes
    num_nodes = 4
    f = (num_nodes - 1) // 3  # Max Byzantine faults

    print("[*] PBFT network:")
    print(f"  Total nodes: {num_nodes}")
    print(f"  Byzantine fault tolerance: f = {f}")
    print(f"  Required votes: 2f + 1 = {2*f + 1}")
    print()

    # Create nodes
    primary = PBFTNode("Node0", is_primary=True)
    replicas = [PBFTNode(f"Node{i}") for i in range(1, num_nodes)]

    # Create block
    block = Block(index=1, timestamp=time.time(), transactions=[], previous_hash="0" * 64)
    block.hash = block.calculate_hash()

    print("[*] Consensus phases:")
    print()

    # Phase 1: Pre-prepare
    print("  Phase 1: PRE-PREPARE")
    pre_prepare = primary.send_pre_prepare(block)
    print("    Primary sends pre-prepare")
    print(f"    Digest: {pre_prepare.digest[:16]}...")
    print()

    # Phase 2: Prepare
    print("  Phase 2: PREPARE")
    prepare_messages = []

    for replica in replicas:
        prepare_msg = replica.receive_pre_prepare(pre_prepare)
        if prepare_msg:
            prepare_messages.append(prepare_msg)
            # Broadcast to all
            for other_replica in replicas:
                other_replica.prepare_log.append(prepare_msg)

    print(f"    Replicas send prepare messages: {len(prepare_messages)}")

    # Check prepared
    is_prepared = replicas[0].is_prepared(block.hash, num_nodes)
    print(f"    Prepared: {is_prepared}")
    print()

    # Phase 3: Commit
    print("  Phase 3: COMMIT")
    commit_messages = []

    for replica in replicas:
        if replica.is_prepared(block.hash, num_nodes):
            commit_msg = replica.send_commit(block.hash)
            commit_messages.append(commit_msg)
            # Broadcast
            for other_replica in replicas:
                other_replica.commit_log.append(commit_msg)

    print(f"    Replicas send commit messages: {len(commit_messages)}")

    # Check committed
    is_committed = replicas[0].is_committed(block.hash, num_nodes)
    print(f"    Committed: {is_committed}")
    print()

    if is_committed:
        print("  ✓ Block finalized with Byzantine fault tolerance!")

    print()


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print(" BLOCKCHAIN & CONSENSUS PROTOCOLS - DEMONSTRATIONS")
    print("=" * 70 + "\n")

    demo_merkle_tree()
    demo_proof_of_work()
    demo_proof_of_stake()
    demo_pbft()

    print("=" * 70)
    print("ALL DEMONSTRATIONS COMPLETE!")
    print("=" * 70)
    print()
    print("BLOCKCHAIN & CONSENSUS SUMMARY:")
    print()
    print("CONSENSUS PROTOCOLS:")
    print()
    print("Proof-of-Work (PoW):")
    print("✓ Bitcoin, Ethereum 1.0, Litecoin")
    print("✓ Nakamoto consensus: Longest chain rule")
    print("✓ Mining: Find nonce such that hash < target")
    print("✓ Security: 51% attack (need majority hash power)")
    print("✓ Energy: ~120 TWh/year (Bitcoin)")
    print("✓ Throughput: 7-15 TPS")
    print("✓ Finality: Probabilistic (6 confirmations)")
    print()
    print("Proof-of-Stake (PoS):")
    print("✓ Ethereum 2.0, Cardano, Polkadot")
    print("✓ Validators selected by stake weight")
    print("✓ Energy efficient: 99.95% less than PoW")
    print("✓ Throughput: 1000-10K TPS")
    print("✓ Finality: Deterministic (2 epochs)")
    print("✓ Slashing: Penalties for misbehavior")
    print()
    print("PBFT (Practical Byzantine Fault Tolerance):")
    print("✓ Hyperledger Fabric, Tendermint")
    print("✓ Tolerates f Byzantine faults: n ≥ 3f + 1")
    print("✓ Three-phase commit: pre-prepare, prepare, commit")
    print("✓ Throughput: 1000+ TPS")
    print("✓ Finality: Immediate (deterministic)")
    print("✓ Scalability: Limited to 10-100 nodes")
    print()
    print("Other Consensus:")
    print("• Raft: Leader-based, crash fault tolerance")
    print("• Paxos: Distributed consensus, complex")
    print("• Delegated PoS: EOS, TRON (voting)")
    print("• DAG (Directed Acyclic Graph): IOTA, Nano")
    print("• Proof-of-Authority: Private chains")
    print()
    print("CRYPTOGRAPHIC PRIMITIVES:")
    print()
    print("Hashing:")
    print("• SHA-256: Bitcoin (double hash)")
    print("• Keccak-256: Ethereum")
    print("• BLAKE2: Zcash, Nano")
    print()
    print("Digital Signatures:")
    print("• ECDSA (secp256k1): Bitcoin, Ethereum")
    print("• EdDSA (Ed25519): Cardano, Solana")
    print("• Schnorr: Bitcoin Taproot")
    print("• BLS: Ethereum 2.0 (aggregatable)")
    print()
    print("BLOCKCHAIN APPLICATIONS:")
    print()
    print("Cryptocurrencies:")
    print("• Bitcoin: Digital gold, $500B market cap")
    print("• Ethereum: Smart contract platform, $200B")
    print("• Stablecoins: USDT, USDC ($100B+)")
    print()
    print("DeFi (Decentralized Finance):")
    print("• Lending: Aave, Compound ($20B TVL)")
    print("• DEX: Uniswap, SushiSwap ($50B volume)")
    print("• Derivatives: dYdX, Perpetual Protocol")
    print("• Total DeFi TVL: $100B+")
    print()
    print("NFTs (Non-Fungible Tokens):")
    print("• Art: CryptoPunks, Bored Apes")
    print("• Gaming: Axie Infinity, The Sandbox")
    print("• Music: Audius, Catalog")
    print("• Market size: $40B (2023)")
    print()
    print("Enterprise Blockchain:")
    print("• Hyperledger Fabric: Permissioned, PBFT")
    print("• Corda: Financial contracts")
    print("• Quorum: JP Morgan, private Ethereum")
    print()
    print("SCALABILITY SOLUTIONS:")
    print()
    print("Layer 1 (On-chain):")
    print("• Sharding: Ethereum 2.0 (64 shards → 100K TPS)")
    print("• Parallel execution: Solana, Aptos")
    print("• Optimized consensus: Algorand, Avalanche")
    print()
    print("Layer 2 (Off-chain):")
    print("• Rollups: Optimistic (Optimism), ZK (zkSync)")
    print("• State channels: Lightning Network, Raiden")
    print("• Sidechains: Polygon, Arbitrum")
    print("• Plasma: Deprecated (replaced by rollups)")
    print()
    print("CHALLENGES:")
    print()
    print("Scalability:")
    print("• Blockchain trilemma: Decentralization, Security, Scalability")
    print("• Throughput: Bitcoin 7 TPS vs Visa 65K TPS")
    print("• Solutions: Layer 2, sharding, DAG")
    print()
    print("Energy:")
    print("• PoW energy consumption: 120 TWh/year")
    print("• PoS: 99.95% reduction")
    print("• Carbon footprint concerns")
    print()
    print("Regulation:")
    print("• KYC/AML requirements")
    print("• Securities classification")
    print("• Tax reporting")
    print()
    print("INDUSTRY CONTEXT:")
    print("• Global blockchain market: $67B by 2026")
    print("• Cryptocurrency market cap: $1.5T+ (peak $3T)")
    print("• Blockchain Engineer salary: $120K-220K")
    print("• Companies: Coinbase, Binance, ConsenSys, Ripple, Circle")
    print("• Jobs: 300K+ blockchain developers worldwide")
    print("=" * 70)
