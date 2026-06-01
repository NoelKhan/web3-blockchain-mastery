"""
Web3 & Blockchain Advanced Analytics – MEV/maximal extractable value,
cross-chain bridges, DAO governance, on-chain data analytics, and wallet UX.
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

rng = np.random.RandomState(760)

def section1_mev():
    print("\n" + "="*60)
    print("Section 1 – MEV (Maximal Extractable Value) Analysis")
    print("="*60)
    mev_strategies = [("Sandwich Attack", 0.38, 850e3, 45, "DEX front/back-run"),
                         ("Arbitrage (atomic)", 0.42, 1.2e6, 12, "CEX-DEX spread"),
                         ("Liquidation bots", 0.22, 420e3, 8, "Aave/Compound triggers"),
                         ("Backrunning (JIT)", 0.28, 380e3, 18, "Just-in-time liquidity"),
                         ("Long-tail MEV", 0.15, 180e3, 25, "Complex multi-hop"),
                         ("Time-bandit (reorg)", 0.02, 2.8e6, 95, "Requires >51% hash")]
    mev_supply_chain = [("User submits tx", 0, 0),
                           ("Mempool broadcast", 50, 15),
                           ("Searcher detects", 80, 45),
                           ("Searcher bundles", 50, 20),
                           ("MEV-Boost relay", 20, 8),
                           ("Block builder wins", 30, 12),
                           ("Validator includes", 10, 3),
                           ("Block finalized", 12000, 0)]
    mev_monthly = rng.lognormal(13.5, 0.3, 24)
    validators_share = 0.45
    searchers_share = 0.35
    builders_share = 0.20
    total_daily_mev = 4.2e6
    print(f"\n  MEV Strategy Breakdown:")
    print(f"\n{'Strategy':<24} {'Frequency':>10} {'Daily $':>10} {'Latency ms':>12} {'Notes'}")
    print("-"*62)
    for strat, freq, daily, latency, note in mev_strategies:
        print(f"  {strat:<22} {freq:>10.2f} {daily/1e3:>10.0f}K {latency:>12}ms {note}")
    print(f"\n  MEV Supply Chain Latency (mempool → finalized):")
    for stage, latency, jitter in mev_supply_chain:
        print(f"    {stage:<30} {latency:>6}ms (±{jitter}ms)")
    print(f"\n  MEV Revenue Split: Validators {validators_share*100:.0f}% | Searchers {searchers_share*100:.0f}% | Builders {builders_share*100:.0f}%")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    strat_names = [s[0] for s in mev_strategies]
    daily_vals = [s[2] / 1e3 for s in mev_strategies]
    ax1.bar(strat_names, daily_vals, color=['red' if s[4].startswith('DEX') else 'steelblue' for s in mev_strategies],
             edgecolor='k', alpha=0.85)
    ax1.set_xticklabels(strat_names, rotation=35, ha='right', fontsize=7)
    ax1.set_ylabel("Daily MEV ($K)"); ax1.set_title("MEV by Strategy Type")
    ax2.plot(range(24), mev_monthly / 1e6, color='purple', lw=2, marker='o')
    ax2.fill_between(range(24), mev_monthly / 1e6, alpha=0.2, color='purple')
    ax2.set_xlabel("Month"); ax2.set_ylabel("MEV Extracted ($M)")
    ax2.set_title("Monthly MEV Extraction Trend")
    plt.tight_layout()
    plt.savefig("web3_mev.png", dpi=100); plt.close()
    print("  -> Saved web3_mev.png")

def section2_bridges():
    print("\n" + "="*60)
    print("Section 2 – Cross-Chain Bridge Architecture")
    print("="*60)
    bridges = [("Across Protocol", "Optimistic relay", 8500, 0.12, 180, 2.8e9, 0),
                 ("Stargate (LayerZero)", "Ultra Light Node", 6200, 0.15, 90, 4.2e9, 0),
                 ("Hop Protocol", "AMM bonders", 4800, 0.22, 240, 1.5e9, 0),
                 ("Synapse Protocol", "AMM + liquidity", 3900, 0.18, 180, 0.9e9, 0),
                 ("Celer cBridge", "Liquidity network", 5100, 0.20, 120, 1.2e9, 0),
                 ("Wormhole", "Multi-sig guardian", 7200, 0.10, 60, 3.8e9, 325e6),
                 ("Ronin Bridge", "Multi-sig PoA", 8900, 0.05, 45, 1.1e9, 625e6),
                 ("Nomad", "Optimistic relay", 2800, 0.30, 5400, 0.2e9, 190e6)]
    bridge_vectors = [("Validator/multi-sig compromise", 0.28, 9.5, 1.2e9),
                         ("Wrapped token logic bug", 0.20, 8.8, 620e6),
                         ("Relayer manipulation", 0.15, 7.5, 280e6),
                         ("Liquidity drain via price manip.", 0.18, 7.0, 190e6),
                         ("Fraudulent proof submission", 0.10, 8.0, 90e6),
                         ("Network reorganization", 0.05, 9.0, 425e6)]
    total_bridge_hacks = sum(b[6] for b in bridges if b[6] > 0)
    print(f"\n  Cross-Chain Bridge Comparison:")
    print(f"  Total losses from bridge hacks: ${total_bridge_hacks/1e6:.0f}M")
    print(f"\n{'Bridge':<22} {'Type':>20} {'TPS':>5} {'Fee%':>6} {'Wait s':>8} {'TVL $M':>8} {'Hack $M':>9}")
    print("-"*82)
    for name, btype, tps, fee, wait, tvl, hack in bridges:
        hack_str = f"${hack/1e6:.0f}M" if hack > 0 else "—"
        print(f"  {name:<20} {btype:>20} {tps:>5} {fee:>6.2f}% {wait:>8} {tvl/1e6:>8.0f} {hack_str:>9}")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    bridge_names = [b[0][:16] for b in bridges]
    tvls = [b[5] / 1e6 for b in bridges]
    hacks = [b[6] / 1e6 for b in bridges]
    x_b = np.arange(len(bridge_names))
    ax1.bar(x_b, tvls, color='steelblue', alpha=0.7, label="TVL ($M)")
    ax1.bar(x_b, hacks, color='red', alpha=0.8, label="Hack losses ($M)")
    ax1.set_xticks(x_b); ax1.set_xticklabels(bridge_names, rotation=35, ha='right', fontsize=7)
    ax1.set_ylabel("$M"); ax1.set_title("Bridge TVL vs Security Incidents")
    ax1.legend()
    vec_names = [v[0][:28] for v in bridge_vectors]
    expected_loss = [v[1] * v[3] / 1e6 for v in bridge_vectors]
    ax2.barh(vec_names, expected_loss, color='salmon', edgecolor='k', alpha=0.85)
    ax2.set_xlabel("Expected Loss ($M = freq × historical)"); ax2.set_title("Bridge Attack Vector Risk")
    plt.tight_layout()
    plt.savefig("web3_bridges.png", dpi=100); plt.close()
    print("  -> Saved web3_bridges.png")

def section3_dao_governance():
    print("\n" + "="*60)
    print("Section 3 – DAO Governance Analytics")
    print("="*60)
    daos = [("MakerDAO", 85e3, 12.5, 0.032, 2.8e9, 195),
              ("Uniswap", 360e3, 8.2, 0.018, 4.2e9, 42),
              ("Compound", 195e3, 15.8, 0.045, 0.8e9, 88),
              ("Aave", 145e3, 22.1, 0.028, 1.1e9, 134),
              ("Curve Finance", 220e3, 35.4, 0.082, 0.9e9, 210),
              ("ENS DAO", 96e3, 28.7, 0.095, 0.4e9, 56),
              ("Gitcoin", 78e3, 18.3, 0.062, 0.12e9, 38),
              ("Nouns DAO", 2800, 48.5, 0.420, 0.52e9, 12)]
    governance_risks = [("Voter apathy (< 5% quorum)", 0.65, "Low participation"),
                            ("Whale dominance (top 5 hold > 50%)", 0.58, "Plutocracy"),
                            ("Forum lobbying / bribery", 0.42, "Off-chain coordination"),
                            ("Smart contract upgrade risk", 0.18, "Governance attack"),
                            ("Flash loan vote attack", 0.12, "Block-level governance"),
                            ("Sybil voting (fake wallets)", 0.38, "Identity unverified")]
    vote_distribution = rng.pareto(2.5, 1000)
    vote_distribution = vote_distribution / vote_distribution.sum() * 100
    top_5_pct = np.sort(vote_distribution)[-50:].sum()
    top_1_pct = np.sort(vote_distribution)[-10:].sum()
    print(f"\n  DAO Governance Metrics:")
    print(f"\n{'DAO':<12} {'Token holders':>14} {'Turnout%':>10} {'Quorum':>8} {'Treasury $M':>13} {'Proposals':>11}")
    print("-"*72)
    for dao, holders, turnout, quorum, treasury, proposals in daos:
        print(f"  {dao:<10} {holders:>14,.0f} {turnout:>10.1f}% {quorum:>8.1%} {treasury/1e6:>13.0f} {proposals:>11}")
    print(f"\n  Vote Concentration (simulated 1000 token holders):")
    print(f"  Top 1% of holders = {top_1_pct:.1f}% of votes")
    print(f"  Top 5% of holders = {top_5_pct:.1f}% of votes (classic Pareto)")
    print(f"\n  Governance Risk Assessment:")
    for risk, probability, note in governance_risks:
        print(f"  [{probability:.0%}] {risk}: {note}")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    dao_names = [d[0] for d in daos]
    turnouts = [d[2] for d in daos]
    treasuries = [d[4] / 1e6 for d in daos]
    ax1b = ax1.twinx()
    ax1.bar(dao_names, treasuries, color='gold', edgecolor='k', alpha=0.7, label="Treasury ($M)")
    ax1b.plot(dao_names, turnouts, 'ro-', lw=2, label="Avg Turnout%")
    ax1.set_xticklabels(dao_names, rotation=35, ha='right', fontsize=7)
    ax1.set_ylabel("Treasury ($M)"); ax1b.set_ylabel("Voter Turnout (%)")
    ax1.set_title("DAO Treasury vs Voter Participation")
    ax1.legend(loc='upper right'); ax1b.legend(loc='upper left')
    lorenz = np.cumsum(np.sort(vote_distribution))
    ax2.plot(np.linspace(0, 100, len(lorenz)), lorenz, color='red', lw=2, label="Vote Lorenz")
    ax2.plot([0, 100], [0, 100], 'k--', lw=1, label="Perfect equality")
    ax2.fill_between(np.linspace(0, 100, len(lorenz)), lorenz,
                      np.linspace(0, 100, len(lorenz)), alpha=0.15, color='red')
    ax2.set_xlabel("% of Token Holders"); ax2.set_ylabel("Cumulative % of Votes")
    ax2.set_title("DAO Vote Concentration (Lorenz Curve)"); ax2.legend()
    plt.tight_layout()
    plt.savefig("web3_dao.png", dpi=100); plt.close()
    print("  -> Saved web3_dao.png")

def section4_onchain_analytics():
    print("\n" + "="*60)
    print("Section 4 – On-Chain Data & DeFi Analytics")
    print("="*60)
    address_cohorts = [("Whales (> $1M)", 4200, 0.012, 0.58, 0.85),
                          ("Sharks ($100K-$1M)", 28500, 0.082, 0.22, 0.72),
                          ("Fish ($10K-$100K)", 185000, 0.53, 0.14, 0.58),
                          ("Shrimp ($1K-$10K)", 920000, 2.64, 0.04, 0.42),
                          ("Plankton (< $1K)", 8200000, 23.48, 0.01, 0.28)]
    on_chain_signals = [("Exchange inflows (24h)", 2.8e9, 1.8e9, "High = sell pressure"),
                           ("Exchange outflows (24h)", 2.1e9, 2.9e9, "High = accumulation"),
                           ("Active addresses", 485000, 820000, "Network health proxy"),
                           ("New addresses", 42000, 68000, "Onboarding metric"),
                           ("Avg transaction value", 4850, 7200, "Wealth transfer signal"),
                           ("MVRV ratio", 1.2, 3.8, ">3.5 = historically overvalued"),
                           ("Realized cap", 180e9, 220e9, "Aggregate cost basis"),
                           ("NVT ratio (net. val/tx vol)", 45, 28, "Lower = undervalued")]
    days = np.arange(365)
    whale_activity = 0.4 + 0.3 * np.sin(2 * np.pi * days / 30) + rng.normal(0, 0.05, 365)
    retail_activity = 0.3 + 0.4 * np.sin(2 * np.pi * days / 14) + rng.normal(0, 0.08, 365)
    correlation_whale_retail = np.corrcoef(whale_activity, retail_activity)[0, 1]
    print(f"\n  Address Cohort Analysis:")
    print(f"\n{'Cohort':<22} {'Addresses':>10} {'% total':>9} {'Vol share':>11} {'HODLer%':>9}")
    print("-"*64)
    for cohort, addrs, pct, vol_share, hodler in address_cohorts:
        print(f"  {cohort:<20} {addrs:>10,.0f} {pct:>9.2f}% {vol_share:>11.0%} {hodler:>9.0%}")
    print(f"\n  On-Chain Signals (Bear market vs Bull market):")
    print(f"\n{'Signal':<28} {'Bear':>12} {'Bull':>12} {'Interpretation'}")
    print("-"*68)
    for signal, bear, bull, interp in on_chain_signals:
        bear_str = f"${bear/1e9:.1f}B" if bear > 1e8 else f"{bear:,.0f}"
        bull_str = f"${bull/1e9:.1f}B" if bull > 1e8 else f"{bull:,.0f}"
        print(f"  {signal:<26} {bear_str:>12} {bull_str:>12} {interp}")
    print(f"\n  Whale-retail activity correlation: r={correlation_whale_retail:.3f}")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    cohort_names = [c[0][:18] for c in address_cohorts]
    vol_shares = [c[3] * 100 for c in address_cohorts]
    ax1.bar(cohort_names, vol_shares, color=['#c084fc', 'steelblue', '#42b883', '#ffd859', 'salmon'],
             edgecolor='k', alpha=0.85)
    ax1.set_ylabel("Volume Share (%)"); ax1.set_title("Transaction Volume by Holder Cohort")
    ax1.set_xticklabels(cohort_names, rotation=20, ha='right', fontsize=8)
    ax2.plot(days[:60], whale_activity[:60], color='#c084fc', lw=1.5, label="Whale activity")
    ax2.plot(days[:60], retail_activity[:60], color='steelblue', lw=1.5, alpha=0.8, label="Retail activity")
    ax2.set_xlabel("Day"); ax2.set_ylabel("Normalized Activity Index")
    ax2.set_title(f"Whale vs Retail Pattern (r={correlation_whale_retail:.2f})")
    ax2.legend()
    plt.tight_layout()
    plt.savefig("web3_onchain.png", dpi=100); plt.close()
    print("  -> Saved web3_onchain.png")

def section5_wallet_ux():
    print("\n" + "="*60)
    print("Section 5 – Wallet UX & User Onboarding Analytics")
    print("="*60)
    wallets = [("MetaMask", 30e6, 0.42, 4.8, 4.2, "EVM-only, browser ext."),
                 ("Coinbase Wallet", 12e6, 0.38, 4.6, 4.5, "MPC, social recovery"),
                 ("Phantom", 8e6, 0.56, 4.7, 4.6, "Solana-native + EVM"),
                 ("Rainbow", 3e6, 0.62, 4.9, 4.8, "iOS/Android, ENS focus"),
                 ("Trust Wallet", 70e6, 0.28, 4.3, 4.2, "Multi-chain, mobile"),
                 ("Ledger Live", 6e6, 0.15, 3.8, 4.5, "HW wallet, cold"),
                 ("Safe (Gnosis)", 1.8e6, 0.08, 3.2, 4.7, "Multi-sig, enterprise"),
                 ("WalletConnect", 50e6, 0.72, 4.5, 4.3, "Protocol, 500+ wallets")]
    onboarding_funnel = [("Landing page view", 100000),
                            ("CTA click (get wallet)", 35200),
                            ("Extension install", 18500),
                            ("Create/import wallet", 12800),
                            ("Backup seed phrase", 9420),
                            ("First transaction", 6280),
                            ("Second transaction (D7)", 3840),
                            ("Active at D30", 2150)]
    ux_pain_points = [("Gas estimation confusion", 0.68, "Users don't understand GWEI"),
                         ("Seed phrase anxiety", 0.75, "Fear of losing funds"),
                         ("Failed transaction debugging", 0.52, "Opaque error messages"),
                         ("Token approval UX", 0.58, "Unlimited approval risk"),
                         ("Chain switching friction", 0.45, "Multi-chain complexity"),
                         ("NFT metadata loading", 0.38, "IPFS latency issues"),
                         ("Hardware wallet setup", 0.82, "Steep learning curve")]
    conversions = [o[1] / onboarding_funnel[0][1] * 100 for o in onboarding_funnel]
    d7_retention = onboarding_funnel[6][1] / onboarding_funnel[5][1] * 100
    d30_retention = onboarding_funnel[7][1] / onboarding_funnel[5][1] * 100
    print(f"\n  Wallet Comparison (MAU / retention / UX scores):")
    print(f"\n{'Wallet':<16} {'MAU':>10} {'Retention':>11} {'UX score':>10} {'Security':>10}")
    print("-"*62)
    for wallet, mau, ret, ux, sec, note in wallets:
        print(f"  {wallet:<14} {mau/1e6:>10.0f}M {ret:>11.0%} {ux:>10.1f} {sec:>10.1f}")
    print(f"\n  Onboarding Funnel ({onboarding_funnel[0][1]:,} visitors):")
    for stage, count in onboarding_funnel:
        pct = count / onboarding_funnel[0][1] * 100
        print(f"    {stage:<32}: {count:>8,} ({pct:.1f}%)")
    print(f"\n  D7 retention: {d7_retention:.1f}% | D30 retention: {d30_retention:.1f}%")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    funnel_stages = [o[0][:22] for o in onboarding_funnel]
    funnel_counts = [o[1] for o in onboarding_funnel]
    ax1.barh(funnel_stages, funnel_counts, color='steelblue', edgecolor='k', alpha=0.85)
    ax1.set_xlabel("Users"); ax1.set_title("Crypto Wallet Onboarding Funnel")
    pain_names = [p[0][:28] for p in ux_pain_points]
    severities = [p[1] for p in ux_pain_points]
    ax2.barh(pain_names, severities, color='salmon', edgecolor='k', alpha=0.85)
    ax2.axvline(0.5, color='orange', lw=1.5, linestyle='--', label="50% threshold")
    ax2.set_xlabel("% Users Affected"); ax2.set_title("Wallet UX Pain Points")
    ax2.legend()
    plt.tight_layout()
    plt.savefig("web3_walletux.png", dpi=100); plt.close()
    print("  -> Saved web3_walletux.png")

def section6_regulatory():
    print("\n" + "="*60)
    print("Section 6 – Regulatory Landscape & Compliance")
    print("="*60)
    jurisdictions = [("EU (MiCA)", 2024, 0.72, 0.85, "CASP licensing, stablecoin cap"),
                        ("United States (SEC/CFTC)", 2023, 0.45, 0.55, "Howey test, securities focus"),
                        ("United Kingdom (FCA)", 2024, 0.65, 0.78, "Crypto promotions, AML"),
                        ("Singapore (MAS)", 2023, 0.82, 0.88, "DPT service license"),
                        ("Hong Kong (SFC)", 2023, 0.78, 0.85, "VASP regime, retail access"),
                        ("Japan (FSA)", 2017, 0.88, 0.92, "Virtual currency exchange"),
                        ("UAE (VARA)", 2023, 0.75, 0.80, "VARA license framework"),
                        ("India", 2022, 0.30, 0.45, "30% tax, 1% TDS, unclear")]
    compliance_costs = [("KYC/AML implementation", 180000, 45000, "One-time + annual"),
                            ("Smart contract audits", 120000, 40000, "Per protocol version"),
                            ("Legal opinions (per country)", 25000, 8000, "Securities analysis"),
                            ("Fincen/MSB registration (US)", 5000, 2000, "Money services"),
                            ("Travel rule compliance", 95000, 35000, "FATF recommendation"),
                            ("Treasury sanctions screening", 40000, 15000, "OFAC, UN lists"),
                            ("MiCA CASP application (EU)", 500000, 120000, "Staffing + legal")]
    stablecoin_landscape = [("USDT (Tether)", "Commercial paper+reserves", 95e9, 0.28, "Offshore, opaque"),
                                ("USDC (Circle)", "US Treasuries", 32e9, 0.15, "MiCA compliant"),
                                ("DAI/USDS (MakerDAO)", "Crypto-collateral", 5.2e9, 0.05, "Decentralized"),
                                ("PYUSD (PayPal)", "US Treasuries", 0.45e9, 0.08, "Institutional"),
                                ("FDUSD (First Digital)", "Cash equivalent", 2.8e9, 0.12, "APAC focused")]
    total_compliance = sum(c[1] for c in compliance_costs)
    print(f"\n  Regulatory Landscape by Jurisdiction:")
    print(f"\n{'Jurisdiction':<22} {'Since':>7} {'Clarity':>9} {'Compliance%':>13}")
    print("-"*54)
    for jur, year, clarity, compliance, notes in jurisdictions:
        print(f"  {jur:<20} {year:>7} {clarity:>9.0%} {compliance:>13.0%}")
        print(f"    Notes: {notes}")
    print(f"\n  Compliance Cost Estimates (total one-time: ${total_compliance:,}):")
    print(f"\n{'Item':<32} {'One-time $':>12} {'Annual $':>10}")
    print("-"*56)
    for item, one_time, annual, note in compliance_costs:
        print(f"  {item:<30} {one_time:>12,} {annual:>10,}")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    jur_names = [j[0][:18] for j in jurisdictions]
    clarity = [j[2] for j in jurisdictions]
    compliance_scores = [j[3] for j in jurisdictions]
    ax1.scatter(clarity, compliance_scores, s=100, c=range(len(jur_names)),
                 cmap='RdYlGn', edgecolors='k', zorder=5)
    for i, name in enumerate(jur_names):
        ax1.annotate(name, (clarity[i], compliance_scores[i]),
                     textcoords='offset points', xytext=(3, 2), fontsize=7)
    ax1.set_xlabel("Regulatory Clarity Score"); ax1.set_ylabel("Compliance Rate")
    ax1.set_title("Regulatory Clarity vs Compliance Rate")
    stable_names = [s[0][:14] for s in stablecoin_landscape]
    stable_tvls = [s[2] / 1e9 for s in stablecoin_landscape]
    ax2.bar(stable_names, stable_tvls, color=['#42b883', 'steelblue', '#c084fc', '#ffd859', '#fb7185'],
             edgecolor='k', alpha=0.85)
    ax2.set_ylabel("Market Cap ($B)"); ax2.set_title("Stablecoin Market Cap Comparison")
    ax2.set_xticklabels(stable_names, rotation=20, ha='right', fontsize=8)
    plt.tight_layout()
    plt.savefig("web3_regulatory.png", dpi=100); plt.close()
    print("  -> Saved web3_regulatory.png")

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════╗")
    print("║   Web3 & Blockchain Advanced Analytics          ║")
    print("║   MEV · Bridges · DAO · On-chain · Wallets      ║")
    print("╚══════════════════════════════════════════════════╝")
    section1_mev()
    section2_bridges()
    section3_dao_governance()
    section4_onchain_analytics()
    section5_wallet_ux()
    section6_regulatory()
    print("\n" + "─"*60)
    print("Web3 Blockchain Advanced Analytics – Summary")
    print("─"*60)
    print("  • MEV totals $4.2M/day: arbitrage (42%) and sandwich attacks (38%) dominate")
    print("  • Bridge hacks exceed $1.14B in tracked incidents; multi-sig failures #1 vector")
    print("  • DAO voter turnout averages 8-48%; top 1% of wallets hold 58% of votes")
    print("  • Whales represent only 0.012% of addresses but control 58% of transaction volume")
    print("  • MetaMask-to-first-tx conversion = 6.3%; D30 retention only 34% (high churn)")
    print("  • MiCA (EU 2024) offers highest regulatory clarity; India lowest at 30% clarity")
    print("─"*60)
