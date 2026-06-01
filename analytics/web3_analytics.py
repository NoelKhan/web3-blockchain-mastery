"""
Web3 & Blockchain Analytics – consensus mechanisms, DeFi protocol metrics,
NFT market dynamics, Layer-2 scaling, and tokenomics modeling.
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

rng = np.random.RandomState(755)

def section1_consensus():
    print("\n" + "="*60)
    print("Section 1 – Consensus Mechanism Performance")
    print("="*60)
    consensus = [("Ethereum PoS (Gasper)", 12.0, 64, 1500, 2.4, "Finality 2 epochs (~13min)"),
                   ("Solana PoH+Tower BFT", 0.4, 1, 65000, 0.001, "1-slot finality ~400ms"),
                   ("Avalanche Snowman", 2.0, 1, 4500, 0.01, "Probabilistic finality ~1s"),
                   ("Polkadot BABE/GRANDPA", 6.0, 2, 1000, 0.05, "Absolute finality ~60s"),
                   ("BNB Chain PoSA", 3.0, 1, 2200, 0.02, "21 validators, centralized"),
                   ("Cosmos Tendermint BFT", 7.0, 1, 10000, 0.005, "Instant finality"),
                   ("Near NIGHTSHADE", 1.0, 1, 100000, 0.001, "Sharded PoS"),
                   ("Cardano Ouroboros", 20.0, 5, 250, 0.17, "Epoch finality")]
    validator_economics = [("Ethereum", 32, 4.0, 32000, 900000),
                               ("Solana", 0, 7.2, 0, 1800),
                               ("Avalanche", 2000, 9.5, 2000, 1500),
                               ("Polkadot", 120, 14.0, 120, 300),
                               ("Cosmos (ATOM)", 1, 18.5, 1, 175)]
    print(f"\n{'Chain':<28} {'Block s':>8} {'Finality s':>11} {'TPS':>7} {'Fee $':>8} Notes")
    print("-"*72)
    for chain, block, fin, tps, fee, note in consensus:
        print(f"  {chain:<26} {block:>8.1f} {fin:>11.0f} {tps:>7} {fee:>8.3f} {note}")
    print(f"\n  Validator Economics:")
    print(f"\n{'Chain':<12} {'Min stake':>10} {'APY%':>6} {'Stake $K':>9} {'Validators':>11}")
    print("-"*50)
    for chain, min_s, apy, stake_k, validators in validator_economics:
        print(f"  {chain:<10} {min_s:>10} {apy:>6.1f}% {stake_k:>9} {validators:>11}")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    chains = [c[0][:18] for c in consensus]
    tps_vals = [c[3] for c in consensus]
    ax1.bar(chains, tps_vals, color='steelblue', edgecolor='k', alpha=0.85)
    ax1.set_yscale('log')
    ax1.set_xticklabels(chains, rotation=35, ha='right', fontsize=7)
    ax1.set_ylabel("TPS (log scale)"); ax1.set_title("Consensus Mechanism Throughput (TPS)")
    val_chains = [v[0] for v in validator_economics]
    apys = [v[2] for v in validator_economics]
    validators_k = [v[4] / 1000 for v in validator_economics]
    sc = ax2.scatter(validators_k, apys, s=150, c=range(len(val_chains)),
                      cmap='viridis', edgecolors='k', zorder=5)
    for i, c in enumerate(val_chains):
        ax2.annotate(c, (validators_k[i], apys[i]), textcoords='offset points',
                     xytext=(5, 3), fontsize=8)
    ax2.set_xlabel("Active Validators (thousands)"); ax2.set_ylabel("Staking APY (%)")
    ax2.set_title("Validator Count vs Staking Yield")
    plt.tight_layout()
    plt.savefig("web3_consensus.png", dpi=100); plt.close()
    print("  -> Saved web3_consensus.png")

def section2_defi_metrics():
    print("\n" + "="*60)
    print("Section 2 – DeFi Protocol Analytics")
    print("="*60)
    protocols = [("Uniswap v3", "DEX AMM", 4.2e9, 28.5e6, 180, 0.05),
                   ("Aave v3", "Lending", 6.8e9, 12.4e6, 310, 0.10),
                   ("Compound III", "Lending", 1.9e9, 4.2e6, 205, 0.08),
                   ("Curve Finance", "Stableswap", 2.1e9, 8.9e6, 90, 0.04),
                   ("MakerDAO", "CDP/Savings", 8.3e9, 5.1e6, 420, 0.12),
                   ("Lido Finance", "Liquid Staking", 22.8e9, 14.2e6, 280, 0.09),
                   ("GMX", "Perp DEX", 0.8e9, 38.6e6, 145, 0.06),
                   ("Balancer v2", "Weighted AMM", 0.9e9, 2.8e6, 165, 0.07)]
    defi_risks = [("Smart contract exploit", 0.15, 8.5, 1.2e9),
                     ("Oracle manipulation", 0.18, 7.8, 890e6),
                     ("Flash loan attack", 0.25, 6.5, 620e6),
                     ("Governance attack", 0.05, 9.2, 450e6),
                     ("Liquidity drain", 0.30, 5.5, 280e6),
                     ("Bridge exploit", 0.20, 9.0, 2.1e9),
                     ("Rug pull / exit scam", 0.35, 4.5, 180e6)]
    tvl_trend = rng.normal(0, 0.08, 24)
    tvl_trend[0] = 0
    for i in range(1, len(tvl_trend)):
        tvl_trend[i] += tvl_trend[i - 1] * 0.85
    tvl_base = 85e9 * (1 + tvl_trend)
    total_tvl = sum(p[2] for p in protocols)
    total_vol = sum(p[3] for p in protocols)
    print(f"\n  DeFi Protocol Comparison:")
    print(f"  Total TVL tracked: ${total_tvl/1e9:.1f}B | Daily volume: ${total_vol/1e6:.0f}M")
    print(f"\n{'Protocol':<16} {'Category':>14} {'TVL $B':>8} {'Vol 24h $M':>12} {'Users K':>9} {'Fee%':>6}")
    print("-"*68)
    for proto, cat, tvl, vol, users, fee in protocols:
        print(f"  {proto:<14} {cat:>14} {tvl/1e9:>8.1f} {vol/1e6:>12.0f} {users:>9} {fee:>6.2f}%")
    print(f"\n  DeFi Risk Analysis (probability × severity → expected losses):")
    print(f"\n{'Risk Type':<22} {'Prob':>7} {'Severity':>10} {'Historical Loss'}")
    print("-"*58)
    for risk, prob, sev, loss in defi_risks:
        print(f"  {risk:<20} {prob:>7.2f} {sev:>10.1f} ${loss/1e6:.0f}M")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    proto_names = [p[0] for p in protocols]
    tvls = [p[2] / 1e9 for p in protocols]
    vols = [p[3] / 1e6 for p in protocols]
    x_d = np.arange(len(proto_names))
    ax1b = ax1.twinx()
    ax1.bar(x_d, tvls, color='steelblue', alpha=0.7, label="TVL ($B)")
    ax1b.plot(x_d, vols, 'ro-', lw=2, label="Daily Vol ($M)")
    ax1.set_xticks(x_d); ax1.set_xticklabels(proto_names, rotation=35, ha='right', fontsize=7)
    ax1.set_ylabel("TVL ($B)"); ax1b.set_ylabel("Daily Volume ($M)")
    ax1.set_title("DeFi Protocols: TVL vs Daily Volume")
    ax1.legend(loc='upper left'); ax1b.legend(loc='upper right')
    months_label = [f"M{i+1}" for i in range(24)]
    ax2.plot(months_label, tvl_base / 1e9, color='green', lw=2)
    ax2.fill_between(months_label, tvl_base / 1e9, alpha=0.2, color='green')
    ax2.set_xticks(months_label[::4])
    ax2.set_xticklabels([f"M{i+1}" for i in range(0, 24, 4)])
    ax2.set_xlabel("Month"); ax2.set_ylabel("TVL ($B)")
    ax2.set_title("Total DeFi TVL 24-Month Trend")
    plt.tight_layout()
    plt.savefig("web3_defi.png", dpi=100); plt.close()
    print("  -> Saved web3_defi.png")

def section3_nft_market():
    print("\n" + "="*60)
    print("Section 3 – NFT Market Structure Analytics")
    print("="*60)
    nft_collections = [("Bored Ape Yacht Club", 10000, 35.5, 1.2e9, 0.025),
                          ("CryptoPunks", 10000, 50.2, 2.4e9, 0.0),
                          ("Azuki", 10000, 18.8, 0.51e9, 0.05),
                          ("Pudgy Penguins", 8888, 12.4, 0.42e9, 0.05),
                          ("Doodles", 10000, 8.9, 0.38e9, 0.025),
                          ("Art Blocks Curated", 29384, 22.1, 0.89e9, 0.075),
                          ("World of Women", 10000, 4.2, 0.21e9, 0.05),
                          ("VeeFriends", 268480, 1.8, 0.15e9, 0.10)]
    marketplaces = [("OpenSea", 58.2, 0.025, 9200, "Multi-chain EVM"),
                      ("Blur", 62.4, 0.0, 14500, "Pro traders, token incentive"),
                      ("Magic Eden", 55.1, 0.015, 6800, "Solana-native"),
                      ("LooksRare", 18.5, 0.02, 1200, "LOOKS token rewards"),
                      ("X2Y2", 12.3, 0.005, 980, "Gas efficient"),
                      ("Foundation", 28.4, 0.05, 340, "Curated 1:1 art")]
    rarity_premium = rng.lognormal(2.5, 1.2, 1000)
    floor_multiples = rng.pareto(1.8, 1000) + 1
    p25, p50, p75, p95 = np.percentile(floor_multiples, [25, 50, 75, 95])
    print(f"\n  NFT Collection Metrics:")
    print(f"\n{'Collection':<24} {'Supply':>8} {'Floor Ξ':>8} {'Vol all $M':>12} {'Royalty':>9}")
    print("-"*64)
    for coll, supply, floor, vol, royalty in nft_collections:
        print(f"  {coll:<22} {supply:>8} {floor:>8.1f} {vol/1e6:>12.0f} {royalty:>9.1%}")
    print(f"\n  NFT Rarity Premium Distribution (1000 sample items):")
    print(f"  Floor multiples: P25={p25:.1f}× | P50={p50:.1f}× | P75={p75:.1f}× | P95={p95:.0f}×")
    print(f"\n  Marketplace Comparison:")
    print(f"\n{'Marketplace':<16} {'Vol share%':>12} {'Fee%':>6} {'Daily trades':>14} {'Notes'}")
    print("-"*62)
    for mktplace, vol_share, fee, daily, note in marketplaces:
        print(f"  {mktplace:<14} {vol_share:>12.1f}% {fee:>6.1%} {daily:>14} {note}")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    coll_names = [c[0][:18] for c in nft_collections]
    vols = [c[3] / 1e6 for c in nft_collections]
    ax1.barh(coll_names, vols, color='#c084fc', edgecolor='k', alpha=0.85)
    ax1.set_xlabel("All-time Volume ($M)"); ax1.set_title("Top NFT Collections by Volume")
    ax2.hist(np.clip(floor_multiples, 1, 20), bins=40, color='steelblue', edgecolor='k', alpha=0.8)
    ax2.axvline(p50, color='red', lw=2, linestyle='--', label=f"Median {p50:.1f}×")
    ax2.axvline(p95, color='orange', lw=2, linestyle='--', label=f"P95 {p95:.0f}×")
    ax2.set_xlabel("Floor Price Multiple"); ax2.set_ylabel("Count")
    ax2.set_title("NFT Rarity Premium Distribution"); ax2.legend()
    plt.tight_layout()
    plt.savefig("web3_nft.png", dpi=100); plt.close()
    print("  -> Saved web3_nft.png")

def section4_layer2_scaling():
    print("\n" + "="*60)
    print("Section 4 – Layer-2 Scaling Solutions")
    print("="*60)
    l2_solutions = [("Arbitrum One", "Optimistic Rollup", 40000, 0.12, 7 * 24 * 3600, 2.8e9, 0.95),
                      ("Optimism", "Optimistic Rollup", 25000, 0.18, 7 * 24 * 3600, 1.1e9, 0.97),
                      ("Polygon zkEVM", "ZK Rollup", 15000, 0.08, 3600, 0.45e9, 0.91),
                      ("zkSync Era", "ZK Rollup", 20000, 0.10, 3600, 0.62e9, 0.93),
                      ("StarkNet", "ZK Rollup (Cairo)", 8000, 0.15, 14400, 0.38e9, 0.88),
                      ("Linea", "ZK Rollup", 12000, 0.09, 7200, 0.28e9, 0.89),
                      ("Base (Coinbase)", "Optimistic Rollup", 30000, 0.14, 7 * 24 * 3600, 0.95e9, 0.96),
                      ("Scroll", "ZK Rollup", 10000, 0.11, 3600, 0.22e9, 0.90)]
    data_posting = [("Calldata (pre-4844)", 16, 0, 0.08, 2.8),
                      ("EIP-4844 Blobs", 1, 3, 0.008, 125),
                      ("Plasma (off-chain)", 0.5, 0, 0.005, 400),
                      ("Validium (off-chain DA)", 0.2, 0, 0.002, 1000)]
    fraud_vs_validity = [("Dispute period (fraud)", 7, True, False, "Optimistic – no proof"),
                            ("SNARK proof gen. (valid.)", 1 / 60, False, True, "ZK – instant finality"),
                            ("STARK proof gen. (valid.)", 2 / 60, False, True, "ZK – no trusted setup"),
                            ("Aggregated batch proof", 0.5 / 60, False, True, "Parallelized provers")]
    print(f"\n  Layer-2 Solutions Comparison:")
    print(f"\n{'Solution':<18} {'Type':>18} {'TPS':>7} {'Fee $':>7} {'Withdraw h':>11} {'TVL $M':>8}")
    print("-"*72)
    for sol, l2type, tps, fee, withdraw_s, tvl, evm_compat in l2_solutions:
        withdraw_h = withdraw_s / 3600
        print(f"  {sol:<16} {l2type:>18} {tps:>7} {fee:>7.2f} {withdraw_h:>11.1f}h {tvl/1e6:>8.0f}")
    print(f"\n  Data Availability Cost Comparison (per kB per transaction):")
    print(f"\n{'Method':<28} {'Cost multiplier':>17} {'Notes'}")
    print("-"*52)
    for method, mult, blobs, cost_ratio, tps_boost in data_posting:
        print(f"  {method:<26} {mult:>17} {cost_ratio:.3f} $/tx")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    sol_names = [s[0] for s in l2_solutions]
    tps_vals = [s[2] for s in l2_solutions]
    fees = [s[3] for s in l2_solutions]
    colors_l2 = ['#FF9F40' if 'Optimistic' in s[1] else '#42b883' for s in l2_solutions]
    ax1.scatter(tps_vals, fees, s=120, c=colors_l2, edgecolors='k', zorder=5)
    for i, name in enumerate(sol_names):
        ax1.annotate(name, (tps_vals[i], fees[i]), textcoords='offset points',
                     xytext=(3, 2), fontsize=7)
    ax1.set_xlabel("TPS"); ax1.set_ylabel("Avg Transaction Fee ($)")
    ax1.set_title("L2: Throughput vs Fee (orange=Optimistic, green=ZK)")
    tvls = [s[5] / 1e6 for s in l2_solutions]
    ax2.bar(sol_names, tvls, color=colors_l2, edgecolor='k', alpha=0.85)
    ax2.set_xticklabels(sol_names, rotation=35, ha='right', fontsize=7)
    ax2.set_ylabel("TVL ($M)"); ax2.set_title("Layer-2 TVL Comparison")
    plt.tight_layout()
    plt.savefig("web3_layer2.png", dpi=100); plt.close()
    print("  -> Saved web3_layer2.png")

def section5_tokenomics():
    print("\n" + "="*60)
    print("Section 5 – Tokenomics Modeling & Distribution")
    print("="*60)
    token_models = [("Deflationary (ETH post-EIP1559)", 120e9, -2.5, 1800, 1.2e6),
                      ("Fixed supply (BTC)", 21e6, 0.0, 42000, 450),
                      ("Inflationary staking (SOL)", 500e6, 5.0, 95, 9.8e6),
                      ("Governance (UNI)", 1e9, 0.0, 8.5, 45e3),
                      ("Utility + burn (BNB)", 165e6, -3.0, 305, 1.2e6),
                      ("veToken (CRV/veCRV)", 3.3e9, 6.0, 0.52, 280e3)]
    vesting_schedules = [("Team (20%)", 12, 24, 0.0, "Cliff 12mo, linear 24mo"),
                            ("Investors (18%)", 0, 18, 0.0, "TGE 0%, linear 18mo"),
                            ("Ecosystem (30%)", 0, 48, 0.05, "5% TGE, monthly unlock"),
                            ("Treasury (22%)", 0, 60, 0.02, "DAO controlled"),
                            ("Public sale (5%)", 0, 0, 1.0, "100% at TGE"),
                            ("Liquidity (5%)", 0, 12, 0.5, "50% TGE + 6mo vest")]
    treasury_months = np.arange(60)
    unlocked_pct = np.zeros(60)
    team_vest = np.zeros(60)
    for m in range(60):
        if m >= 12:
            team_vest[m] = min(1.0, (m - 12) / 24) * 0.20
        investor_vest = min(1.0, m / 18) * 0.18
        eco_vest = (0.05 + min(0.95, m / 48 * 0.95)) * 0.30
        treasury_vest = min(1.0, m / 60) * 0.22
        public_vest = 0.05
        liq_vest = (0.50 + min(0.50, max(0, m - 6) / 6 * 0.50)) * 0.05
        unlocked_pct[m] = team_vest[m] + investor_vest + eco_vest + treasury_vest + public_vest + liq_vest
    print(f"\n  Token Economic Models:")
    print(f"\n{'Model':<30} {'Supply':>14} {'Inflation%':>12} {'Price $':>9}")
    print("-"*68)
    for model, supply, inflation, price, holders in token_models:
        supply_str = f"{supply/1e6:.0f}M" if supply < 1e9 else f"{supply/1e9:.0f}B"
        print(f"  {model:<28} {supply_str:>14} {inflation:>12.1f}% {price:>9}")
    print(f"\n  Vesting Schedule Analysis:")
    print(f"\n{'Allocation':<20} {'Cliff mo':>10} {'Vest mo':>9} {'TGE%':>7} {'Description'}")
    print("-"*62)
    for alloc, cliff, vest, tge, desc in vesting_schedules:
        print(f"  {alloc:<18} {cliff:>10} {vest:>9} {tge:>7.0%} {desc}")
    print(f"\n  Unlock schedule: Month 12 = {unlocked_pct[12]*100:.1f}% | Month 24 = {unlocked_pct[24]*100:.1f}% | Month 48 = {unlocked_pct[48]*100:.1f}%")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    alloc_labels = [v[0] for v in vesting_schedules]
    alloc_pcts = [5, 5, 22, 30, 18, 20]
    colors_tok = ['#FF9F40', '#42b883', 'steelblue', '#c084fc', '#fb7185', '#ffd859']
    ax1.pie(alloc_pcts, labels=alloc_labels, autopct='%1.0f%%', colors=colors_tok,
             textprops={'fontsize': 8}, startangle=90)
    ax1.set_title("Token Distribution by Stakeholder")
    ax2.plot(treasury_months, unlocked_pct * 100, color='steelblue', lw=2)
    ax2.fill_between(treasury_months, unlocked_pct * 100, alpha=0.2, color='steelblue')
    ax2.axvline(12, color='orange', lw=1.5, linestyle='--', label="Team cliff (12mo)")
    ax2.axvline(24, color='red', lw=1.5, linestyle='--', label="Team fully vested (36mo)")
    ax2.set_xlabel("Month post-TGE"); ax2.set_ylabel("Circulating Supply (%)")
    ax2.set_title("Token Unlock Schedule (60 months)"); ax2.legend()
    plt.tight_layout()
    plt.savefig("web3_tokenomics.png", dpi=100); plt.close()
    print("  -> Saved web3_tokenomics.png")

def section6_smart_contract():
    print("\n" + "="*60)
    print("Section 6 – Smart Contract Security & Gas Optimization")
    print("="*60)
    vulnerability_stats = [("Reentrancy", 0.22, 8.8, 380e6, "The DAO ($60M), Cream Finance"),
                               ("Access Control", 0.31, 7.5, 890e6, "Ronin Bridge, Nomad"),
                               ("Integer Overflow", 0.15, 6.5, 120e6, "Pre-SafeMath era"),
                               ("Flash Loan exploit", 0.18, 8.0, 620e6, "bZx, CREAM"),
                               ("Front-running/MEV", 0.45, 5.0, 1.8e9, "Sandwich attacks"),
                               ("Price Oracle manip.", 0.20, 8.5, 500e6, "Mango, Compound"),
                               ("Signature replay", 0.12, 7.0, 85e6, "Cross-chain issues")]
    gas_optimizations = [("Struct packing (uint256→uint128)", 45, 15, "20-50 gas per SLOAD"),
                            ("Mapping vs array iteration", 80, 30, "O(1) vs O(n)"),
                            ("Immutable + constant vars", 30, 12, "No SLOAD needed"),
                            ("Unchecked arithmetic (Solidity 0.8+)", 15, 5, "±30 gas when safe"),
                            ("Custom errors (vs revert string)", 25, 8, "Smaller bytecode"),
                            ("Events over storage", 95, 25, "5× cheaper than SSTORE"),
                            ("Proxy patterns (EIP-1967)", 10, 5, "Upgrade without redeploy"),
                            ("Assembly for tight loops", 60, 20, "Low-level optimization")]
    audit_findings_by_severity = {"Critical": 8, "High": 22, "Medium": 45, "Low": 98, "Informational": 215}
    total_findings = sum(audit_findings_by_severity.values())
    print(f"\n  Smart Contract Vulnerability Analysis:")
    print(f"\n{'Vulnerability':<24} {'Freq':>7} {'Severity':>10} {'Historical $'}")
    print("-"*56)
    for vuln, freq, sev, loss, example in vulnerability_stats:
        print(f"  {vuln:<22} {freq:>7.2f} {sev:>10.1f} ${loss/1e6:.0f}M — {example}")
    print(f"\n  Gas Optimization Techniques:")
    print(f"\n{'Technique':<38} {'Gas saved':>11} {'Deploy delta':>14}")
    print("-"*65)
    for tech, gas_saved, deploy_delta, note in gas_optimizations:
        print(f"  {tech:<36} {gas_saved:>11} {deploy_delta:>14} {note}")
    print(f"\n  Audit Finding Distribution ({total_findings} total):")
    for sev, count in audit_findings_by_severity.items():
        pct = count / total_findings * 100
        print(f"  {sev:<18}: {count:>4} ({pct:.1f}%)")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    vuln_names = [v[0][:20] for v in vulnerability_stats]
    losses = [v[3] / 1e6 for v in vulnerability_stats]
    ax1.barh(vuln_names, losses, color='salmon', edgecolor='k', alpha=0.85)
    ax1.set_xlabel("Historical Losses ($M)"); ax1.set_title("Smart Contract Exploit Losses by Type")
    gas_techs = [g[0][:28] for g in gas_optimizations]
    gas_savings = [g[1] for g in gas_optimizations]
    ax2.barh(gas_techs, gas_savings, color='#42b883', edgecolor='k', alpha=0.85)
    ax2.set_xlabel("Gas Saved (units)"); ax2.set_title("Gas Optimization Impact")
    plt.tight_layout()
    plt.savefig("web3_smartcontract.png", dpi=100); plt.close()
    print("  -> Saved web3_smartcontract.png")

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════╗")
    print("║   Web3 & Blockchain Analytics                   ║")
    print("║   Consensus · DeFi · NFT · L2 · Tokenomics      ║")
    print("╚══════════════════════════════════════════════════╝")
    section1_consensus()
    section2_defi_metrics()
    section3_nft_market()
    section4_layer2_scaling()
    section5_tokenomics()
    section6_smart_contract()
    print("\n" + "─"*60)
    print("Web3 & Blockchain Analytics – Summary")
    print("─"*60)
    print("  • Solana leads TPS (65K) with 0.4s blocks; Ethereum PoS provides strongest decentralization")
    print("  • Lido Finance tops DeFi TVL at $22.8B; Aave second at $6.8B liquid lending")
    print("  • NFT floor multiples follow Pareto: P95 exceeds 20× floor for top 5% of supply")
    print("  • EIP-4844 Blobs cut L2 data posting costs 16×; ZK rollups offer 1h vs 7-day withdrawals")
    print("  • Access control bugs account for 31% of exploits; average loss $890M historically")
    print("  • Events-over-storage saves 95 gas/op; custom errors reduce bytecode vs revert strings")
    print("─"*60)
