"""
Web3 Blockchain Mastery – Blockchain Economics and Layer-2 Analysis
====================================================================
Python simulation and analysis of blockchain networks.
Covers:
  1. Blockchain data structure: hashing, Merkle trees, chain validation
  2. Proof-of-Work simulation: difficulty adjustment and hashrate economics
  3. Smart contract gas estimation model
  4. DeFi AMM: Uniswap V2 constant-product market maker
  5. Layer-2 rollup economics: optimistic vs ZK transaction costs
  6. Token distribution and Gini coefficient for wealth analysis

Dependencies: numpy, scipy, matplotlib, hashlib
Run: python blockchain_analysis.py
"""

import numpy as np
import matplotlib.pyplot as plt
import hashlib

rng = np.random.RandomState(13)


# ─────────────────────────────────────────────────────────────────────────────
# Section 1 – Blockchain Data Structure and Merkle Trees
# ─────────────────────────────────────────────────────────────────────────────


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def section1_blockchain_structure():
    print("\n" + "=" * 60)
    print("Section 1 – Blockchain Data Structure and Merkle Trees")
    print("=" * 60)

    def make_block(index, prev_hash, transactions, nonce=0):
        tx_data = "|".join(transactions).encode()
        merkle_root = sha256(tx_data)
        header = f"{index}{prev_hash}{merkle_root}{nonce}"
        block_hash = sha256(header.encode())
        return {
            "index": index,
            "prev_hash": prev_hash,
            "transactions": transactions,
            "merkle_root": merkle_root,
            "nonce": nonce,
            "hash": block_hash,
        }

    def merkle_root(leaves):
        """Build Merkle tree and return root hash."""
        nodes = [sha256(tx.encode()) for tx in leaves]
        while len(nodes) > 1:
            if len(nodes) % 2 == 1:
                nodes.append(nodes[-1])
            nodes = [sha256((nodes[i] + nodes[i + 1]).encode()) for i in range(0, len(nodes), 2)]
        return nodes[0] if nodes else sha256(b"")

    # Build a small test chain
    chain = []
    txs_per_block = [
        ["Alice→Bob:1.0", "Bob→Carol:0.5"],
        ["Carol→Dave:0.3", "Dave→Eve:0.1", "Eve→Alice:0.05"],
        ["Alice→Frank:2.0"],
    ]
    prev = "0" * 64
    for i, txs in enumerate(txs_per_block):
        block = make_block(i, prev, txs)
        block["merkle_root_v2"] = merkle_root(txs)
        chain.append(block)
        prev = block["hash"]

    print("  Chain of 3 blocks:")
    for b in chain:
        print(
            f"  Block #{b['index']}: hash={b['hash'][:16]}..., "
            f"prev={b['prev_hash'][:16]}..., txs={len(b['transactions'])}"
        )

    # Tamper detection: modify a tx and verify chain breaks
    chain_copy = [dict(b, transactions=list(b["transactions"])) for b in chain]
    chain_copy[1]["transactions"][0] = "Carol→Dave:99999"
    chain_copy[1]["merkle_root_v2"] = merkle_root(chain_copy[1]["transactions"])
    print("\n  After tampering block 1:")
    print(f"    Original merkle:  {chain[1]['merkle_root_v2'][:32]}...")
    print(f"    Tampered merkle:  {chain_copy[1]['merkle_root_v2'][:32]}...")
    print(f"    Match: {chain[1]['merkle_root_v2'] == chain_copy[1]['merkle_root_v2']}")

    # Merkle proof depth vs tree size
    N_txs = [2**i for i in range(1, 18)]
    proof_depth = [int(np.log2(n)) + 1 for n in N_txs]
    print("\n  Merkle proof depth (O(log N)):")
    for n, d in zip(N_txs[::3], proof_depth[::3]):
        print(f"    {n:>8} txs → proof = {d} hashes")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].semilogx(N_txs, proof_depth, "o-")
    axes[0].set(
        title="Merkle Proof Depth vs Block Size", xlabel="Transactions per block", ylabel="Proof length (hashes)"
    )
    axes[0].grid(which="both")
    # Visualise tiny Merkle tree
    axes[1].text(
        0.5,
        0.9,
        f"Root: {chain[1]['merkle_root_v2'][:20]}...",
        ha="center",
        transform=axes[1].transAxes,
        fontsize=9,
        bbox=dict(boxstyle="round", facecolor="gold"),
    )
    axes[1].text(
        0.25,
        0.6,
        f"L: {sha256(chain[1]['transactions'][0].encode())[:16]}...",
        ha="center",
        transform=axes[1].transAxes,
        fontsize=8,
    )
    axes[1].text(
        0.75,
        0.6,
        f"R: {sha256(chain[1]['transactions'][1].encode())[:16]}...",
        ha="center",
        transform=axes[1].transAxes,
        fontsize=8,
    )
    axes[1].text(0.25, 0.3, chain[1]["transactions"][0], ha="center", transform=axes[1].transAxes, fontsize=7)
    axes[1].text(0.75, 0.3, chain[1]["transactions"][1], ha="center", transform=axes[1].transAxes, fontsize=7)
    axes[1].set(title="Block 1 Merkle Tree")
    axes[1].axis("off")
    plt.tight_layout()
    plt.savefig("web3_blockchain.png", dpi=100)
    print("  → Saved web3_blockchain.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 2 – Proof-of-Work: Difficulty Adjustment
# ─────────────────────────────────────────────────────────────────────────────


def section2_pow():
    print("\n" + "=" * 60)
    print("Section 2 – Proof-of-Work and Difficulty Adjustment")
    print("=" * 60)

    TARGET_BLOCK_TIME = 600  # seconds (Bitcoin: 10 min)
    ADJUSTMENT_WINDOW = 2016  # blocks (Bitcoin: every 2016 blocks)

    # Simulate hashrates and block times over 20160 blocks (10 adjustment periods)
    N_PERIODS = 10
    N_BLOCKS = N_PERIODS * ADJUSTMENT_WINDOW
    # Hashrate changes: start at 1.0, grows realistically
    hashrate_changes = [1.0, 1.1, 1.3, 1.5, 1.2, 0.9, 1.1, 1.4, 1.6, 1.3]

    difficulty = 1.0
    block_times = []
    difficulties = []
    actual_hr_series = []

    for period, hr_mult in enumerate(hashrate_changes):
        actual_hashrate = hr_mult * 1e15  # hash/s
        for b in range(ADJUSTMENT_WINDOW):
            # Expected time = difficulty / hashrate
            expected_time = difficulty / actual_hashrate * 1e15
            noise = rng.exponential(expected_time)
            block_times.append(noise)
            difficulties.append(difficulty)
            actual_hr_series.append(actual_hashrate / 1e15)

        # Adjustment: clamp to [0.25, 4]× difficulty
        avg_time = np.mean(block_times[-ADJUSTMENT_WINDOW:])
        adj = avg_time / TARGET_BLOCK_TIME
        adj = np.clip(adj, 0.25, 4.0)
        difficulty = difficulty / adj  # harder if blocks too fast

    block_times = np.array(block_times)
    difficulties = np.array(difficulties)

    smooth_times = np.array([np.mean(block_times[max(0, i - 200) : i + 1]) for i in range(len(block_times))])

    print(f"  Simulated {N_BLOCKS:,} blocks ({N_PERIODS} adjustment periods)")
    print(f"  Final difficulty: {difficulties[-1]:.4f}×")
    print(f"  Overall mean block time: {block_times.mean():.1f}s  " f"(target: {TARGET_BLOCK_TIME}s)")
    print(f"  Block time volatility σ: {block_times.std():.1f}s")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    block_idx = np.arange(len(block_times))
    axes[0].plot(block_idx, smooth_times, alpha=0.8, lw=0.8)
    axes[0].axhline(TARGET_BLOCK_TIME, color="r", linestyle="--", label="Target 600s")
    for k in range(N_PERIODS):
        axes[0].axvline(k * ADJUSTMENT_WINDOW, color="g", alpha=0.3, lw=0.5)
    axes[0].set(title="Smoothed Block Times (200-block MA)", xlabel="Block #", ylabel="Block time (s)", ylim=(0, 2000))
    axes[0].legend()
    axes[0].grid()

    axes[1].semilogy(block_idx[::ADJUSTMENT_WINDOW], difficulties[::ADJUSTMENT_WINDOW], "o-")
    axes[1].set(title="Difficulty per Adjustment Period", xlabel="Block #", ylabel="Relative difficulty")
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("web3_pow.png", dpi=100)
    print("  → Saved web3_pow.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 3 – EVM Gas Estimation
# ─────────────────────────────────────────────────────────────────────────────


def section3_gas_estimation():
    print("\n" + "=" * 60)
    print("Section 3 – EVM Gas Estimation and Fee Market (EIP-1559)")
    print("=" * 60)

    # EVM opcode gas costs (approximate)
    OPCODES = {
        "SLOAD": 2100,
        "SSTORE_new": 20000,
        "SSTORE_mod": 2900,
        "CALL": 2600,
        "CREATE": 32000,
        "LOG": 375,
        "ADD": 3,
        "MUL": 5,
        "DIV": 5,
        "SHA3": 30,
        "BALANCE": 2600,
        "EXTCALL": 2600,
        "TX_BASE": 21000,
    }

    def estimate_gas(ops_list):
        return sum(OPCODES.get(op, 3) for op in ops_list)

    # ERC20 transfer simulation
    erc20_transfer_ops = ["TX_BASE", "SLOAD", "SSTORE_mod", "SLOAD", "SSTORE_mod", "LOG", "ADD", "MUL", "ADD"]
    erc20_approve_ops = ["TX_BASE", "SSTORE_mod", "LOG"]
    swap_ops = ["TX_BASE", "SLOAD"] * 3 + ["SSTORE_mod"] * 4 + ["CALL", "LOG"] * 2 + ["ADD"] * 5

    contracts = {
        "ERC20 Transfer": estimate_gas(erc20_transfer_ops),
        "ERC20 Approve": estimate_gas(erc20_approve_ops),
        "DEX Swap": estimate_gas(swap_ops),
        "Contract Deploy": OPCODES["CREATE"] + 50000,
        "NFT Mint": OPCODES["TX_BASE"] + OPCODES["SSTORE_new"] * 2 + OPCODES["LOG"],
    }

    # EIP-1559 fee model: base_fee + priority_fee
    BASE_FEE_GWEI = 30  # gwei
    ETH_PRICE_USD = 3000

    print(f"  ETH price: ${ETH_PRICE_USD}, Base fee: {BASE_FEE_GWEI}gwei")
    print(f"\n  {'Operation':<22}  {'Gas':>8}  {'Cost (USD) @30gwei':>20}")
    for name, gas in contracts.items():
        cost_eth = gas * BASE_FEE_GWEI * 1e-9
        cost_usd = cost_eth * ETH_PRICE_USD
        print(f"  {name:<22}  {gas:>8,}  ${cost_usd:>19.2f}")

    # Base fee dynamics (EIP-1559): adjusts by max ±12.5% per block
    N_BLOCKS = 300
    target_gas = 15e6  # 15M per block
    base_fee = BASE_FEE_GWEI
    fees = [base_fee]
    gas_useds = []
    for _ in range(N_BLOCKS):
        gas_used = rng.normal(target_gas, 5e6)
        gas_used = np.clip(gas_used, 0, 30e6)
        gas_useds.append(gas_used)
        delta = (gas_used - target_gas) / target_gas
        base_fee *= 1 + 0.125 * delta
        fees.append(max(base_fee, 1))

    print(f"\n  EIP-1559 simulation: mean base fee = {np.mean(fees):.1f} gwei")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].barh(list(contracts.keys()), list(contracts.values()))
    axes[0].set(title="Gas Usage by Operation", xlabel="Gas units")
    axes[0].grid(axis="x")
    axes[1].plot(fees)
    axes[1].axhline(BASE_FEE_GWEI, color="r", linestyle="--", label="Start")
    axes[1].set(title="EIP-1559 Base Fee Dynamics", xlabel="Block #", ylabel="Base fee (gwei)")
    axes[1].legend()
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("web3_gas.png", dpi=100)
    print("  → Saved web3_gas.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 4 – AMM: Uniswap V2 Constant-Product
# ─────────────────────────────────────────────────────────────────────────────


def section4_amm():
    print("\n" + "=" * 60)
    print("Section 4 – DeFi AMM: Uniswap V2 Constant-Product")
    print("=" * 60)

    # ETH/USDC pool: 100 ETH @ $3000, $300K USDC
    R_eth = 100.0
    R_usdc = 300_000.0
    K = R_eth * R_usdc
    FEE = 0.003  # 0.3%

    def spot_price(r_eth, r_usdc):
        return r_usdc / r_eth

    def swap_eth_for_usdc(r_eth, r_usdc, delta_eth, fee=FEE):
        """Return USDC out and new reserves."""
        delta_eth_eff = delta_eth * (1 - fee)
        r_eth_new = r_eth + delta_eth_eff
        r_usdc_new = K / r_eth_new
        delta_usdc = r_usdc - r_usdc_new
        return delta_usdc, r_eth + delta_eth, r_usdc_new

    def price_impact(r_eth, r_usdc, delta_eth):
        spot = spot_price(r_eth, r_usdc)
        usdc_out, _, _ = swap_eth_for_usdc(r_eth, r_usdc, delta_eth, fee=0)
        exec_price = usdc_out / delta_eth
        return (spot - exec_price) / spot * 100

    # Simulate swaps of increasing size
    swap_sizes = np.linspace(0.1, 50, 100)  # ETH
    impacts = [price_impact(R_eth, R_usdc, s) for s in swap_sizes]

    print(f"  Pool: {R_eth} ETH / {R_usdc:,.0f} USDC  (K={K:.0f})")
    print(f"  Spot price: ${spot_price(R_eth, R_usdc):.2f}/ETH")
    print("\n  Price impact by swap size:")
    for s in [0.1, 1, 5, 10, 25, 50]:
        im = price_impact(R_eth, R_usdc, s)
        out, _, _ = swap_eth_for_usdc(R_eth, R_usdc, s)
        print(f"    Swap {s:.0f} ETH: impact={im:.2f}%, USDC out={out:,.0f}")

    # Impermanent loss simulation
    price_ratios = np.linspace(0.25, 4, 200)
    IL = (2 * np.sqrt(price_ratios) / (1 + price_ratios) - 1) * 100

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(swap_sizes, impacts)
    axes[0].axhline(0, color="k", lw=0.5)
    axes[0].set(title="AMM Price Impact vs Swap Size", xlabel="ETH in", ylabel="Price impact (%)")
    axes[0].grid()
    axes[1].plot(price_ratios, IL)
    axes[1].axhline(-5, color="r", linestyle="--", label="-5% threshold")
    axes[1].set(title="Impermanent Loss vs Price Ratio", xlabel="Price ratio P_new/P_0", ylabel="IL (%)")
    axes[1].legend()
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("web3_amm.png", dpi=100)
    print("  → Saved web3_amm.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 5 – Layer-2 Rollup Economics
# ─────────────────────────────────────────────────────────────────────────────


def section5_l2_economics():
    print("\n" + "=" * 60)
    print("Section 5 – Layer-2 Rollup Economics: Optimistic vs ZK")
    print("=" * 60)

    # L1 costs
    L1_GAS_PER_TX = 21000
    L1_CALLDATA_BYTE = 16  # gas per non-zero byte
    BASE_FEE_GWEI = 30
    ETH_USD = 3000

    def l1_cost_usd(gas):
        return gas * BASE_FEE_GWEI * 1e-9 * ETH_USD

    # Optimistic Rollup (OP Mainnet / Arbitrum style)
    # Batch N transactions → 1 L1 tx (~50 bytes calldata each)
    def optimistic_cost(batch_size, n_txs_per_day=500_000, challenge_period_days=7):
        bytes_per_tx = 50  # compressed
        l1_calldata_gas = bytes_per_tx * L1_CALLDATA_BYTE * batch_size
        l1_tx_gas = 21000 + l1_calldata_gas
        cost_per_batch = l1_cost_usd(l1_tx_gas)
        cost_per_tx = cost_per_batch / batch_size
        return cost_per_tx

    # ZK Rollup (zkEVM style)
    # Batch N txs → 1 L1 tx but larger proof (~500KB SNARK proof)
    def zk_cost(batch_size, proof_bytes=500_000):
        bytes_compressed_per_tx = 12  # tighter calldata compression
        proof_cost_per_tx = proof_bytes * L1_CALLDATA_BYTE / batch_size
        l1_calldata_per_tx = bytes_compressed_per_tx * L1_CALLDATA_BYTE
        total_gas_per_tx = l1_calldata_per_tx + proof_cost_per_tx + 21000 / batch_size
        return l1_cost_usd(total_gas_per_tx)

    batch_sizes = [10, 50, 100, 500, 1000, 5000, 10000]
    print(f"  Base fee: {BASE_FEE_GWEI}gwei, ETH: ${ETH_USD}")
    print(f"\n  {'Batch size':>12}  {'Optimistic ($/tx)':>20}  {'ZK ($/tx)':>14}")
    for bs in batch_sizes:
        op_cost = optimistic_cost(bs)
        zk = zk_cost(bs)
        print(f"  {bs:>12,}  ${op_cost:>19.4f}  ${zk:>13.4f}")

    print(f"\n  L1 comparison: simple transfer ≈ ${l1_cost_usd(L1_GAS_PER_TX):.2f}")
    print("  ZK requires prover compute (SNARK/STARK):  ~1ms–10s/tx off-chain")
    print("  Optimistic: 7-day challenge window limits withdrawal UX")

    bs_range = np.arange(10, 10001, 50)
    op_costs = [optimistic_cost(bs) for bs in bs_range]
    zk_costs = [zk_cost(bs) for bs in bs_range]

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].loglog(bs_range, op_costs, label="Optimistic Rollup")
    axes[0].loglog(bs_range, zk_costs, label="ZK Rollup")
    axes[0].axhline(l1_cost_usd(L1_GAS_PER_TX), color="k", linestyle="--", label="L1 direct")
    axes[0].set(title="L2 Cost per Tx vs Batch Size", xlabel="Batch size", ylabel="Cost/tx (USD)")
    axes[0].legend()
    axes[0].grid(which="both")

    categories = ["L1 Direct", "OP (bs=1000)", "ZK (bs=1000)"]
    values = [l1_cost_usd(L1_GAS_PER_TX), optimistic_cost(1000), zk_cost(1000)]
    axes[1].bar(categories, values, color=["red", "steelblue", "green"])
    axes[1].set(title="Cost Comparison @ batch=1000", ylabel="USD/tx")
    axes[1].grid(axis="y")
    plt.tight_layout()
    plt.savefig("web3_l2_economics.png", dpi=100)
    print("  → Saved web3_l2_economics.png")
    plt.close()


# ─────────────────────────────────────────────────────────────────────────────
# Section 6 – Token Distribution and Gini Coefficient
# ─────────────────────────────────────────────────────────────────────────────


def section6_token_distribution():
    print("\n" + "=" * 60)
    print("Section 6 – Token Distribution and Wealth Inequality (Gini)")
    print("=" * 60)

    def gini(holdings):
        h = np.sort(holdings)
        n = len(h)
        cumh = np.cumsum(h) / h.sum()
        return 1 - 2 * np.trapezoid(cumh, np.linspace(0, 1, n))

    def lorenz(holdings):
        h = np.sort(holdings)
        cs = np.cumsum(h)
        cs = cs / cs[-1]
        return np.linspace(0, 1, len(h)), cs

    TOTAL_SUPPLY = 1_000_000_000  # 1B tokens

    # Different distribution scenarios
    scenarios = {
        "Highly concentrated (VC)": rng.pareto(1.0, 1000) * 1000,
        "VC + Community (typical)": rng.pareto(1.5, 1000) * 1000,
        "Fair launch (Gini~0.6)": rng.pareto(2.5, 1000) * 1000,
        "Perfect equal": np.ones(1000),
    }

    print(f"  Token supply: {TOTAL_SUPPLY:,}")
    print(f"\n  {'Scenario':<32}  {'Gini':>8}  {'Top-1% pct':>12}  " f"{'Top-10% pct':>13}")
    for name, raw in scenarios.items():
        h = raw / raw.sum() * TOTAL_SUPPLY
        g = gini(h)
        top1 = h[sorted(range(len(h)), key=lambda i: h[i], reverse=True)[:10]].sum() / TOTAL_SUPPLY
        top10 = h[sorted(range(len(h)), key=lambda i: h[i], reverse=True)[:100]].sum() / TOTAL_SUPPLY
        print(f"  {name:<32}  {g:>8.4f}  {top1:>11.1%}  {top10:>12.1%}")

    # ERC-20 holder simulation (whale-dominated)
    holders = rng.pareto(1.2, 10000) * 100
    holders = holders / holders.sum() * TOTAL_SUPPLY
    g_whale = gini(holders)
    print("\n  Simulated ERC-20 distribution (10K holders, Pareto α=1.2):")
    print(f"  Gini = {g_whale:.4f}")
    print(f"  Top-100 wallets hold: {holders[np.argsort(holders)[-100:]].sum()/TOTAL_SUPPLY:.1%}")

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for name, raw in scenarios.items():
        xs, ys = lorenz(raw)
        axes[0].plot(xs * 100, ys * 100, label=f"{name} (G={gini(raw):.3f})")
    axes[0].plot([0, 100], [0, 100], "k--", label="Perfect equality")
    axes[0].set(
        title="Lorenz Curve: Token Distribution", xlabel="Cumulative % of holders", ylabel="Cumulative % of supply"
    )
    axes[0].legend(fontsize=7)
    axes[0].grid()

    axes[1].hist(np.log10(holders + 1), bins=60)
    axes[1].set(title="ERC-20 Holder Distribution (log10 scale)", xlabel="log10(tokens)", ylabel="# holders")
    axes[1].grid()
    plt.tight_layout()
    plt.savefig("web3_token_dist.png", dpi=100)
    print("  → Saved web3_token_dist.png")
    plt.close()

    print("\n✅  Web3 Blockchain Analysis  COMPLETE")


if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════════════╗")
    print("║  Web3 Blockchain Mastery – Economics and Analysis        ║")
    print("╚══════════════════════════════════════════════════════════╝")
    section1_blockchain_structure()
    section2_pow()
    section3_gas_estimation()
    section4_amm()
    section5_l2_economics()
    section6_token_distribution()
    print("\n" + "─" * 60)
    print("Blockchain Analysis Summary")
    print("─" * 60)
    print("  Merkle: O(log N) proof for any tx; tamper changes root hash")
    print("  PoW difficulty: 2016-block window, ±12.5% per epoch (Bitcoin)")
    print("  Gas: SSTORE costs dominate (20K new / 2.9K modify)")
    print("  AMM: price impact ∝ swap_size/pool_size; IL = 2√p/(1+p)-1")
    print("  L2: 10-100× cheaper than L1 at batch ≥ 100; ZK>OP at scale")
    print("  Gini: typical VC token 0.95+; fair launch target <0.75")
    print("─" * 60)
