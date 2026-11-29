#!/usr/bin/env python3
"""Web3 & Blockchain Mastery — Interactive Demo Runner. Run: python run_demos.py"""
import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
ANALYTICS = ROOT / "analytics"


def clear():
    print("[2J[H", end="", flush=True)  # ANSI clear screen; no shell needed


def header():
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║           WEB3 / BLOCKCHAIN MASTERY — Demo Runner             ║")
    print("╚══════════════════════════════════════════════════════════════╝\n")


def run_py(path: Path):
    if not path.exists():
        print(f"  [ERROR] Not found: {path}")
        input("\n  Press Enter...")
        return
    print(f"\n  Running: {path.relative_to(ROOT)}\n  {'─'*56}")
    try:
        subprocess.run([sys.executable, str(path)], check=True, cwd=str(path.parent))
    except (subprocess.CalledProcessError, KeyboardInterrupt) as e:
        print(f"\n  [{'Interrupted' if isinstance(e,KeyboardInterrupt) else f'ERROR {e.returncode}'}]")
    input("\n  Press Enter to continue...")


def submenu_topics():
    topics = [
        ("01-blockchain-fundamentals", "Blockchain core concepts"),
        ("03-development-tools", "Hardhat, Foundry, testing tools"),
        ("04-defi-development", "DeFi protocol development"),
        ("04-web3-frontend", "Web3 frontend integration (ethers.js)"),
        ("05-defi-protocols", "AMMs, lending, yield"),
        ("05-security", "Smart contract security & auditing"),
        ("06-layer2-solutions", "Rollups, state channels, bridges"),
        ("07-defi-analytics", "DeFi data analytics"),
        ("07-layer2-scaling", "Layer 2 scaling strategies"),
    ]
    while True:
        clear()
        header()
        print("  Topic Directories\n  " + "─" * 56)
        for i, (slug, desc) in enumerate(topics, 1):
            print(f"  {i:2d}.  {slug:<35} — {desc}")
        print("   0.  Back")
        c = input("\n  Choice: ").strip()
        if c == "0":
            break
        elif c.isdigit() and 1 <= int(c) <= len(topics):
            slug, _ = topics[int(c) - 1]
            py_files = list((ROOT / slug).rglob("*.py"))
            if py_files:
                run_py(py_files[0])
            else:
                print(f"\n  [INFO] No Python demos in {slug}/ yet")
                input("  Press Enter...")


def submenu_analytics():
    while True:
        clear()
        header()
        print("  Analytics\n  " + "─" * 56)
        print("  1.  Web3 Core Analytics")
        print("  2.  Web3 Advanced Analytics")
        print("  0.  Back")
        c = input("\n  Choice: ").strip()
        if c == "1":
            run_py(ANALYTICS / "web3_analytics.py")
        elif c == "2":
            run_py(ANALYTICS / "web3_advanced_analytics.py")
        elif c == "0":
            break


def main():
    while True:
        clear()
        header()
        print("  1.  Topic Modules")
        print("  2.  Analytics & Visualisations")
        print("  3.  Verify Module")
        print("\n  0.  Exit")
        c = input("\n  Choice: ").strip()
        if c == "1":
            submenu_topics()
        elif c == "2":
            submenu_analytics()
        elif c == "3":
            subprocess.run([sys.executable, str(ROOT / "verify_web3_blockchain.py")], cwd=str(ROOT))
            input("\n  Press Enter...")
        elif c == "0":
            print("\n  Goodbye!")
            sys.exit(0)


if __name__ == "__main__":
    main()
