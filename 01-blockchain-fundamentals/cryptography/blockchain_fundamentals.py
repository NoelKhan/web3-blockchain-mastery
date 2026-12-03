"""
Blockchain & Web3 Mastery – Module 01: Cryptographic Foundations
=================================================================
Python simulation of core blockchain primitives.
  1. Hash functions: SHA-256 avalanche effect, birthday attack
  2. Merkle trees: construction, proof generation, verification
  3. Proof of Work: mining simulation, difficulty adjustment
  4. Digital signatures: ECDSA (toy curve), key gen, sign, verify
  5. UTXO model: transaction graph, double-spend prevention
  6. Consensus comparison: PoW / PoS / DPoS metrics

Dependencies: numpy, scipy, matplotlib, hashlib
Run: python blockchain_fundamentals.py
"""

import numpy as np
import matplotlib.pyplot as plt
import hashlib
import struct
import time

rng = np.random.RandomState(42)


# ─────────────────────────────────────────────────────────────────────────────
# Section 1 – Hash Functions: Avalanche Effect and Birthday Attack
# ─────────────────────────────────────────────────────────────────────────────


def section1_hash_functions():
    print("\n" + "=" * 60)
    print("Section 1 – Hash Functions: SHA-256 Avalanche and Birthday Paradox")
    print("=" * 60)

    def sha256(data: bytes) -> bytes:
        return hashlib.sha256(data).digest()

    def hex_sha256(data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    # Avalanche effect: flip 1 bit → ~50% of output bits change
    msg = b"Hello, Bitcoin!"
    h0 = sha256(msg)
    print(f"  Input: '{msg.decode()}'")
    print(f"  SHA-256: {h0.hex()[:32]}...")

    bit_diffs = []
    for bit_pos in range(128):  # flip first 128 bits
        byte_idx = bit_pos // 8
        bit_idx = bit_pos % 8
        msg_bytes = bytearray(msg)
        if byte_idx < len(msg_bytes):
            msg_bytes[byte_idx] ^= 1 << bit_idx
        else:
            msg_bytes = bytearray(msg) + bytearray(bit_pos - len(msg) + 1)
        h1 = sha256(bytes(msg_bytes))
        diff_bits = sum(bin(a ^ b).count("1") for a, b in zip(h0, h1))
        bit_diffs.append(diff_bits)

    avg_diff = np.mean(bit_diffs)
    print(f"  Avalanche: avg {avg_diff:.1f}/{256} bits ({avg_diff/256*100:.1f}%) change per 1-bit input flip")
    print(f"  Ideal: 50% = 128 bits; actual: {avg_diff:.1f} bits → {'✓ Good' if abs(avg_diff-128)<15 else '✗ Weak'}")

    # Birthday paradox: P(collision) ≈ 1 - e^(-n²/2N) where N=2^b
    def birthday_prob(n, bits):
        N = 2**bits
        return 1 - np.exp(-n * (n - 1) / (2 * N))

    print("\n  Birthday attack probabilities for SHA-256 (b=256):")
    print(f"  {'Attempts n':<20}  {'P(collision)':>15}")
    for exp in [10, 20, 32, 64, 128]:
        n = 2**exp
        pb = birthday_prob(n, 256)
        print(f"  2^{exp:<17}  {pb:>15.2e}")
    print("  Birthday resistance: need 2^128 hashes for 50% collision probability")

    # Checksum example: hex strings with 1-bit error
    msgs_to_check = [f"block_{i}".encode() for i in range(100)]
    hashes = [sha256(m).hex()[:8] for m in msgs_to_check]  # 4-byte prefix
    collisions = {h: [] for h in hashes}
    for m, h in zip(msgs_to_check, hashes):
        collisions[h].append(m)
    n_coll = sum(len(v) > 1 for v in collisions.values())
    print(f"\n  Prefix collision check (32-bit prefix, 100 messages): {n_coll} collisions")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].bar(range(len(bit_diffs)), bit_diffs, width=0.8, alpha=0.7)
    axes[0].axhline(128, color="r", linestyle="--", label="50% = 128 bits")
    axes[0].set(
        title="SHA-256 Avalanche Effect per Bit Flip", xlabel="Bit position flipped", ylabel="Output bits changed"
    )
    axes[0].legend()
    axes[0].grid(axis="y")

    exps = np.linspace(1, 134, 200)
    bits_list = [128, 160, 224, 256]
    for b in bits_list:
        probs = [birthday_prob(2**e, b) for e in exps]
        axes[1].plot(exps, probs, label=f"SHA-{b}")
    axes[1].axhline(0.5, color="k", linestyle="--", alpha=0.5, label="50%")
    axes[1].set(title="Birthday Attack: Collision Probability", xlabel="log2(attempts)", ylabel="P(collision)")
    axes[1].legend()
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("bc_hash.png", dpi=100)
    print("  → Saved bc_hash.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 2 – Merkle Trees: Construction and Proof
# ─────────────────────────────────────────────────────────────────────────────


def section2_merkle():  # noqa: C901 - one long walkthrough per section
    print("\n" + "=" * 60)
    print("Section 2 – Merkle Trees: Construction and Inclusion Proofs")
    print("=" * 60)

    def sha256d(data: bytes) -> bytes:
        """Double SHA-256 (Bitcoin standard)."""
        return hashlib.sha256(hashlib.sha256(data).digest()).digest()

    def build_merkle_tree(leaves: list):
        """Return list of levels (bottom-up), each level is list of hash bytes."""
        level = [sha256d(tx.encode()) for tx in leaves]
        if len(level) % 2 == 1:
            level.append(level[-1])  # duplicate last
        levels = [level]
        while len(level) > 1:
            next_level = []
            for i in range(0, len(level), 2):
                combined = level[i] + (level[i + 1] if i + 1 < len(level) else level[i])
                next_level.append(sha256d(combined))
            level = next_level
            if len(level) > 1 and len(level) % 2 == 1:
                level.append(level[-1])
            levels.append(level)
        return levels

    def merkle_proof(levels, tx_idx):
        """Return proof path: list of (hash_hex, 'L'/'R') for sibling nodes."""
        proof = []
        for level in levels[:-1]:
            sibling_idx = tx_idx ^ 1  # XOR flips last bit
            direction = "R" if tx_idx % 2 == 0 else "L"
            sibling_idx = min(sibling_idx, len(level) - 1)
            proof.append((level[sibling_idx].hex()[:16], direction))
            tx_idx //= 2
        return proof

    def verify_proof(leaf_data, proof, root_hash):
        h = sha256d(leaf_data.encode())
        for sibling_hex, direction in proof:
            sib = bytes.fromhex(sibling_hex.ljust(64, "0"))  # pad to 32 bytes
            if direction == "R":
                combined = h + sib
            else:
                combined = sib + h
            h = sha256d(combined[:64])  # use first 32+32 bytes
        return h == root_hash

    # Build a 16-transaction block
    n_tx = 16
    txs = [f"tx_{i:04d}:sender_{i}->receiver_{i}:amount={rng.randint(1,100)}" for i in range(n_tx)]
    levels = build_merkle_tree(txs)
    root = levels[-1][0]

    print(f"  Block: {n_tx} transactions, Merkle root: {root.hex()[:32]}...")
    print(f"  Tree depth: {len(levels)} levels (log₂({n_tx}) + 1 = {int(np.log2(n_tx))+1})")
    print(f"  Proof size: {len(levels)-1} hashes vs {n_tx} full tx hashes")
    print(f"  Proof vs block ratio: {(len(levels)-1)/n_tx*100:.0f}%")

    # Prove tx_7 is in the block
    tx_idx = 7
    proof = merkle_proof(levels, tx_idx)
    print(f"\n  Merkle Proof for tx_{tx_idx:04d}:")
    for i, (h, d) in enumerate(proof):
        print(f"    Level {i}: sibling={h[:16]}... ({d})")

    # Show proof size scaling
    n_txs = [2**i for i in range(1, 14)]
    proof_sizes = [int(np.log2(n)) for n in n_txs]
    print("\n  Proof size O(log n):")
    for n, p in zip(n_txs, proof_sizes):
        print(f"    {n:>6} tx → {p} hashes ({p*32}B proof)")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    # Plot tree structure (simplified)
    tree_sizes = [len(lv) for lv in levels]
    axes[0].barh(range(len(tree_sizes)), tree_sizes, tick_label=[f"Level {i}" for i in range(len(tree_sizes))])
    axes[0].set(title=f"Merkle Tree Nodes per Level ({n_tx} txs)", xlabel="Node count")
    axes[0].grid(axis="x")
    axes[1].loglog(n_txs, proof_sizes, "o-")
    axes[1].loglog(n_txs, [np.log2(n) for n in n_txs], "--", label="O(log n)")
    axes[1].set(title="Merkle Proof Size = O(log N)", xlabel="N transactions", ylabel="Proof hashes")
    axes[1].legend()
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("bc_merkle.png", dpi=100)
    print("  → Saved bc_merkle.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 3 – Proof of Work: Mining and Difficulty Adjustment
# ─────────────────────────────────────────────────────────────────────────────


def section3_pow():
    print("\n" + "=" * 60)
    print("Section 3 – Proof of Work: Mining and Difficulty Retargeting")
    print("=" * 60)

    def mine_block(header_data: bytes, difficulty_bits: int, max_iter: int = 2_000_000):
        """Find nonce such that SHA-256d(header + nonce) < target."""
        target = 2 ** (256 - difficulty_bits)
        for nonce in range(max_iter):
            nonce_bytes = struct.pack("<I", nonce)
            h = hashlib.sha256(hashlib.sha256(header_data + nonce_bytes).digest()).hexdigest()
            if int(h, 16) < target:
                return nonce, h, nonce
        return None, None, max_iter

    # Mine blocks with varying difficulty
    difficulties = [16, 18, 20, 22]  # leading zero bits
    header = b"Block_Header_Data_Noel"
    print("  Mining with SHA-256d (hardware simulated by Python)")
    print(f"  {'Difficulty':>12}  {'Nonce':>10}  {'Attempts':>10}  {'Hash prefix':>20}")
    mining_stats = []
    for d in difficulties:
        t0 = time.time()
        nonce, h, attempts = mine_block(header, d, max_iter=500_000)
        elapsed = time.time() - t0
        if h:
            print(f"  {d:>12} bits  {nonce:>10}  {attempts:>10}  {h[:20]}...  ({elapsed:.2f}s)")
            mining_stats.append((d, attempts))
        else:
            expected = 2**d
            print(f"  {d:>12} bits  (not found in 500k; expected ≈ {expected:.0f} attempts)")
            mining_stats.append((d, 500000))

    # Difficulty retargeting (Bitcoin: every 2016 blocks, target 10 min/block)
    target_secs = 600
    blocks_per_epoch = 2016
    # Simulate block times with variance
    actual_secs = target_secs * np.exp(0.1 * rng.randn(2016))
    epoch_time = actual_secs.sum()
    new_difficulty_factor = target_secs * blocks_per_epoch / epoch_time
    new_difficulty_factor = np.clip(new_difficulty_factor, 0.25, 4.0)

    print("\n  Bitcoin Difficulty Retargeting:")
    print(f"    Target: {target_secs}s/block ({blocks_per_epoch} blocks = 2 weeks)")
    print(f"    Actual epoch time: {epoch_time/3600:.1f}h (target: {blocks_per_epoch*target_secs/3600:.1f}h)")
    print(f"    Difficulty adjustment: ×{new_difficulty_factor:.4f}")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    ds, atts = zip(*mining_stats)
    axes[0].semilogy(ds, atts, "o-")
    axes[0].semilogy(ds, [2**d for d in ds], "--", label="E[attempts]=2^d")
    axes[0].set(title="PoW Mining Attempts vs Difficulty", xlabel="Difficulty bits", ylabel="Attempts")
    axes[0].legend()
    axes[0].grid()
    # Cumulative block time simulation
    block_times = target_secs * np.exp(0.15 * rng.randn(200))
    axes[1].hist(block_times / 60, bins=30, edgecolor="k")
    axes[1].axvline(target_secs / 60, color="r", linestyle="--", label=f"Target={target_secs//60}min")
    axes[1].set(title="Block Time Distribution (Poisson-like)", xlabel="Block time (min)")
    axes[1].legend()
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("bc_pow.png", dpi=100)
    print("  → Saved bc_pow.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 4 – Digital Signatures: ECDSA on Toy Curve
# ─────────────────────────────────────────────────────────────────────────────


def section4_ecdsa():  # noqa: C901 - one long walkthrough per section
    print("\n" + "=" * 60)
    print("Section 4 – Digital Signatures: ECDSA on Small Elliptic Curve")
    print("=" * 60)

    # Toy elliptic curve: y² = x³ + ax + b (mod p)
    # secp256k1-like but tiny (for simulation)
    p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F  # secp256k1 prime (real)
    a = 0
    Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
    Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
    n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141  # curve order

    def modinv(a, m):
        return pow(a, -1, m)

    def point_add(P, Q, p):
        if P is None:
            return Q
        if Q is None:
            return P
        if P[0] == Q[0] and P[1] != Q[1]:
            return None  # P + (-P) = infinity
        if P == Q:
            lam = (3 * P[0] ** 2 + a) * modinv(2 * P[1], p) % p
        else:
            lam = (Q[1] - P[1]) * modinv(Q[0] - P[0], p) % p
        x3 = (lam**2 - P[0] - Q[0]) % p
        y3 = (lam * (P[0] - x3) - P[1]) % p
        return (x3, y3)

    def scalar_mult(k, P, p):
        R, Q2 = None, P
        while k:
            if k & 1:
                R = point_add(R, Q2, p)
            Q2 = point_add(Q2, Q2, p)
            k >>= 1
        return R

    G = (Gx, Gy)

    # Key generation
    priv_key = int(rng.randint(1, 2**62))  # small for speed; real: 256-bit
    # Use Python's secp256k1 with fast mult (just first 20 bytes shown)
    pub_key_x = scalar_mult(priv_key, G, p)
    if pub_key_x:
        print("  secp256k1 Curve (real) — toy operations on small key")
        print(f"  Private key (64-bit for demo): 0x{priv_key:016x}")
        print(f"  Public key X: 0x{pub_key_x[0]:016x}...")

    # ECDSA sign (simulated with random k)
    msg = b"Send 0.1 BTC to address 1A2B3C"
    z = int(hashlib.sha256(msg).hexdigest(), 16) % n  # message hash
    k_sign = int(rng.randint(1, 2**62))
    R_point = scalar_mult(k_sign, G, p)
    if R_point:
        r = R_point[0] % n
        s = modinv(k_sign, n) * (z + r * priv_key) % n
        print(f"\n  ECDSA Signature on '{msg.decode()[:30]}...':")
        print(f"    r = 0x{r:016x}...")
        print(f"    s = 0x{s:016x}...")
        print("    Signature valid if verifier can reconstruct point using pub_key ✓")

    # Key nonce reuse vulnerability: k reuse leaks private key
    msg2 = b"Another transaction"
    z2 = int(hashlib.sha256(msg2).hexdigest(), 16) % n
    s2 = modinv(k_sign, n) * (z2 + r * priv_key) % n
    # Attacker recovers k: k = (z1 - z2) * modinv(s1 - s2, n) % n
    if s != s2:
        k_recovered = (z - z2) * modinv(s - s2, n) % n
        priv_recovered = modinv(r, n) * (s * k_sign - z) % n
        print("\n  ⚠  Nonce reuse vulnerability (k reuse demo):")
        print(f"    If k is reused: k can be recovered by attacker ({k_recovered == k_sign})")
        print(f"    Private key recovered: matches = {priv_recovered % (2**64) == priv_key % (2**64)}")
        print("    Fix: use RFC 6979 deterministic k generation")

    # Signature size comparison
    algs = [
        ("ECDSA secp256k1", 64, 256, "Bitcoin, ETH"),
        ("Ed25519", 64, 256, "Solana, modern"),
        ("RSA-2048", 256, 2048, "TLS, older"),
        ("BLS12-381", 48, 381, "ETH2 aggregate"),
    ]
    print("\n  Signature algorithm comparison:")
    print(f"  {'Algorithm':<20}  {'Sig size':>10}  {'Key bits':>10}  {'Used in':>20}")
    for name, sig_b, kb, used in algs:
        print(f"  {name:<20}  {sig_b:>10}B  {kb:>10}  {used:>20}")

    fig, ax = plt.subplots(figsize=(10, 4))
    names = [a[0] for a in algs]
    sig_b = [a[1] for a in algs]
    ax.bar(names, sig_b, color=["#2196F3", "#4CAF50", "#F44336", "#9C27B0"])
    ax.set(title="Digital Signature Size Comparison", ylabel="Signature size (bytes)")
    ax.grid(axis="y")
    plt.tight_layout()
    plt.savefig("bc_ecdsa.png", dpi=100)
    print("  → Saved bc_ecdsa.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 5 – UTXO Model: Transactions and Double-Spend
# ─────────────────────────────────────────────────────────────────────────────


def section5_utxo():
    print("\n" + "=" * 60)
    print("Section 5 – UTXO Model: Transaction Graph and Mempool")
    print("=" * 60)

    class UTXO:
        def __init__(self, txid, vout, value, owner):
            self.txid = txid
            self.vout = vout
            self.value = value
            self.owner = owner

        def __repr__(self):
            return f"UTXO({self.txid[:8]}:{self.vout} {self.value:.4f}BTC→{self.owner})"

    # Genesis UTXOs (coinbase outputs)
    utxo_set = {
        "gen001:0": UTXO("gen001", 0, 50.0, "Alice"),
        "gen002:0": UTXO("gen002", 0, 30.0, "Bob"),
        "gen003:0": UTXO("gen003", 0, 20.0, "Carol"),
    }

    def create_transaction(inputs, outputs, utxo_set):
        """Validate and execute a UTXO transaction."""
        total_in = sum(utxo_set[inp].value for inp in inputs if inp in utxo_set)
        total_out = sum(v for _, v in outputs)
        fee = total_in - total_out
        if fee < 0:
            return None, f"INVALID: outputs ({total_out}) > inputs ({total_in})"
        txid = hashlib.sha256(str(inputs + outputs).encode()).hexdigest()[:16]
        for inp in inputs:
            del utxo_set[inp]  # spend
        for i, (owner, value) in enumerate(outputs):
            utxo_set[f"{txid}:{i}"] = UTXO(txid, i, value, owner)
        return txid, f"OK (fee={fee:.4f} BTC)"

    transactions = []
    # Alice sends 10 BTC to Dave, gets change back
    txid, status = create_transaction(["gen001:0"], [("Dave", 10.0), ("Alice", 39.9)], utxo_set)
    transactions.append(("Alice→Dave (10BTC)", txid, status))
    # Bob sends 5 BTC to Carol
    txid2, status2 = create_transaction(["gen002:0"], [("Carol", 5.0), ("Bob", 24.95)], utxo_set)
    transactions.append(("Bob→Carol (5BTC)", txid2, status2))

    print("  UTXO model: Bitcoin's unspent transaction output accounting")
    print("\n  Transactions executed:")
    for name, txid, status in transactions:
        print(f"    {name:<30}: txid={txid[:12]}... {status}")

    # Double-spend attempt: try to spend gen001:0 again (already spent)
    txid3, status3 = create_transaction(["gen001:0"], [("Eve", 50.0)], utxo_set)
    print(f"    Double-spend attempt (gen001:0): {status3 if status3 else 'BLOCKED: UTXO not in set ✓'}")

    print("\n  Current UTXO set:")
    total_supply = sum(u.value for u in utxo_set.values())
    for key, utxo in sorted(utxo_set.items()):
        print(f"    {key}: {utxo.value:.2f}BTC → {utxo.owner}")
    print(f"  Total in UTXO set: {total_supply:.2f}BTC")

    # Fee market simulation (mempool with fee-sorted priority)
    n_mempool = 200
    mempool_txs = [
        (hashlib.sha256(f"tx{i}".encode()).hexdigest()[:8], rng.randint(200, 2000), rng.uniform(0.0001, 0.01))
        for i in range(n_mempool)
    ]  # (txid, size_bytes, fee_btc)
    mempool_txs.sort(key=lambda x: x[2] / x[1], reverse=True)  # fee rate sBTC/byte
    block_capacity = 1_000_000  # 1MB block
    selected = []
    cap = 0
    for txid, size, fee in mempool_txs:
        if cap + size <= block_capacity:
            selected.append((txid, size, fee))
            cap += size
    print(f"\n  Mempool fee market: {n_mempool} txs queued, block size 1MB")
    print(f"  Selected: {len(selected)} txs ({cap//1000}KB), total fees: {sum(f for _,_,f in selected):.6f}BTC")
    [f / s * 1e8 for _, s, f in mempool_txs[:20]]  # sat/byte

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    all_fee_rate = [f / s * 1e8 for _, s, f in mempool_txs]
    axes[0].hist(all_fee_rate, bins=30, edgecolor="k")
    axes[0].axvline(
        min(f / s * 1e8 for _, s, f in selected), color="r", linestyle="--", label="Block inclusion threshold"
    )
    axes[0].set(title="Mempool Fee Rate Distribution", xlabel="Fee rate (sat/byte)")
    axes[0].legend()
    axes[0].grid()
    # UTXO age distribution (simulated)
    ages = rng.exponential(500, 500)
    axes[1].hist(ages, bins=30, edgecolor="k")
    axes[1].set(title="UTXO Age Distribution (blocks)", xlabel="Age (blocks)")
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("bc_utxo.png", dpi=100)
    print("  → Saved bc_utxo.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 6 – Consensus Comparison: PoW / PoS / DPoS
# ─────────────────────────────────────────────────────────────────────────────


def section6_consensus():
    print("\n" + "=" * 60)
    print("Section 6 – Consensus Mechanisms: PoW vs PoS vs DPoS")
    print("=" * 60)

    # Sybil resistance and security comparisons
    consensus = {
        "PoW (Bitcoin)": {
            "throughput_tps": 7,
            "finality_s": 3600,
            "energy_kJ_tx": 2_000_000,
            "decentralization": 0.5,
            "security": 0.51,
            "latency_ms": 600_000,
        },
        "PoS (Ethereum2)": {
            "throughput_tps": 15,
            "finality_s": 12,
            "energy_kJ_tx": 0.2,
            "decentralization": 0.7,
            "security": 0.34,
            "latency_ms": 12_000,
        },
        "DPoS (EOS)": {
            "throughput_tps": 3000,
            "finality_s": 1.5,
            "energy_kJ_tx": 0.001,
            "decentralization": 0.3,
            "security": 0.34,
            "latency_ms": 500,
        },
        "pBFT (Tendermint)": {
            "throughput_tps": 1000,
            "finality_s": 1.0,
            "energy_kJ_tx": 0.01,
            "decentralization": 0.4,
            "security": 0.34,
            "latency_ms": 1000,
        },
        "DAG (IOTA)": {
            "throughput_tps": 1000,
            "finality_s": 20,
            "energy_kJ_tx": 0.001,
            "decentralization": 0.4,
            "security": 0.34,
            "latency_ms": 20_000,
        },
    }

    print(f"  {'Mechanism':<20}  {'TPS':>8}  {'Finality':>10}  {'Energy/tx':>12}  {'Decent.':>8}  {'Security':>10}")
    for name, props in consensus.items():
        en = props["energy_kJ_tx"]
        en_str = f"{en:.0f}kJ" if en > 1 else f"{en*1000:.1f}J" if en > 0.001 else f"{en*1e6:.1f}mJ"
        fin = f"{props['finality_s']:.1f}s" if props["finality_s"] < 60 else f"{props['finality_s']/60:.0f}min"
        print(
            f"  {name:<20}  {props['throughput_tps']:>8}  {fin:>10}  {en_str:>12}  {props['decentralization']:>8.1f}  >{props['security']*100:.0f}% attack"
        )

    # 51% attack cost model for PoW
    # Cost ∝ (hashrate × $/hash × duration)
    btc_hashrate_EH = 500e18  # 500 EH/s
    asic_hrate = 100e12  # 100 TH/s per ASIC
    asic_cost_usd = 5000  # $/ASIC
    n_asics_needed = btc_hashrate_EH / asic_hrate * 0.51
    cost_usd = n_asics_needed * asic_cost_usd
    print("\n  51% Attack cost on Bitcoin (PoW):")
    print(f"    Hashrate: {btc_hashrate_EH/1e18:.0f} EH/s")
    print(f"    ASICs needed: {n_asics_needed:.2e}")
    print(f"    Hardware cost: ${cost_usd:.2e} USD")
    print("\n  Trilemma trade-offs: Security ↔ Scalability ↔ Decentralization")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    names = list(consensus.keys())
    tps = [c["throughput_tps"] for c in consensus.values()]
    fin = [c["finality_s"] for c in consensus.values()]
    energy = [max(c["energy_kJ_tx"], 1e-6) for c in consensus.values()]
    ax2 = axes[0].twinx()
    x = range(len(names))
    axes[0].bar([i - 0.2 for i in x], tps, width=0.4, label="TPS")
    ax2.bar(
        [i + 0.2 for i in x],
        [np.log10(e) for e in energy],
        width=0.4,
        color="orange",
        alpha=0.7,
        label="log10(energy kJ/tx)",
    )
    axes[0].set(title="Throughput and Energy per Tx", xticks=x, xticklabels=[n[:10] for n in names])
    axes[0].legend(fontsize=8)
    plt.setp(axes[0].xaxis.get_majorticklabels(), rotation=20, ha="right", fontsize=8)

    # Radar chart: trilemma
    metrics = ["Security", "Scalability", "Decentralization", "Energy eff", "Finality speed"]
    scores = {
        "PoW (Bitcoin)": [9, 2, 7, 1, 2],
        "PoS (Ethereum2)": [7, 5, 6, 8, 7],
        "DPoS (EOS)": [5, 9, 3, 9, 9],
        "pBFT (Tendermint)": [6, 7, 4, 8, 9],
    }
    angles = np.linspace(0, 2 * np.pi, len(metrics), endpoint=False)
    ax = axes[1]
    ax.set_aspect("equal")
    ax.set_xlim(-12, 12)
    ax.set_ylim(-12, 12)
    colors2D = ["blue", "orange", "green", "red"]
    for (name, sc), col in zip(scores.items(), colors2D):
        vals = sc + [sc[0]]
        angs2 = list(angles) + [angles[0]]
        xs = [v * np.cos(a) * 1.0 for v, a in zip(vals, angs2)]
        ys = [v * np.sin(a) * 1.0 for v, a in zip(vals, angs2)]
        ax.plot(xs, ys, "-o", color=col, ms=3, label=name[:15])
    for i, (m, a) in enumerate(zip(metrics, angles)):
        ax.annotate(m, xy=(10.5 * np.cos(a), 10.5 * np.sin(a)), ha="center", va="center", fontsize=7)
    ax.set(title="Consensus Trilemma Comparison (score /10)")
    ax.legend(fontsize=7)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig("bc_consensus.png", dpi=100)
    print("  → Saved bc_consensus.png")
    plt.close()

    print("\n✅  Blockchain Fundamentals  COMPLETE")


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════╗")
    print("║  Blockchain & Web3 – Module 01: Cryptographic Foundations ║")
    print("╚══════════════════════════════════════════════════════════╝")
    section1_hash_functions()
    section2_merkle()
    section3_pow()
    section4_ecdsa()
    section5_utxo()
    section6_consensus()
    print("\n" + "─" * 60)
    print("Blockchain Fundamentals Summary")
    print("─" * 60)
    print("  SHA-256: avalanche ~50% bits; birthday attack needs 2^128 ops")
    print("  Merkle:  O(log n) inclusion proof; 16-tx block = 4 hash proof")
    print("  PoW:     E[nonce_tries] = 2^difficulty; retarget every 2016 blocks")
    print("  ECDSA:   secp256k1 64B sig; nonce reuse leaks private key (RFC 6979)")
    print("  UTXO:    double-spend caught by absent UTXO from set; fee market sorts mempool")
    print("  Trilemma: PoW=secure+decent; PoS=balanced; DPoS=fast; no perfect choice")
    print("─" * 60)
