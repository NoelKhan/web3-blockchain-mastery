#!/usr/bin/env python3
"""verify_web3_blockchain.py — Portfolio verification for web3-blockchain-mastery."""
import sys, subprocess
from pathlib import Path

ROOT = Path(__file__).parent
PASS = FAIL = 0

def sec(t): print(f"\n{'─'*60}\n  {t}\n{'─'*60}")
def chk(label, ok, hint=""):
    global PASS, FAIL
    if ok: PASS += 1; print(f"  ✓  {label}")
    else: FAIL += 1; print(f"  ✗  {label}" + (f"  ← {hint}" if hint else ""))

def main():
    print("╔══════════════════════════════════════════════════════════╗")
    print("║  Web3 / Blockchain Mastery — Verification                ║")
    print("╚══════════════════════════════════════════════════════════╝")

    sec("1. Root-level Files")
    for f in ["README.md","Makefile","requirements.txt","run_demos.py","verify_web3_blockchain.py"]:
        chk(f"File: {f}", (ROOT/f).is_file())

    sec("2. Topic Directories")
    for topic in ["01-blockchain-fundamentals","03-development-tools","04-defi-development",
                  "04-web3-frontend","05-defi-protocols","05-security",
                  "06-layer2-solutions","07-defi-analytics","analytics"]:
        chk(f"Dir: {topic}/", (ROOT/topic).is_dir())

    sec("3. Analytics Scripts")
    for s in ["web3_analytics.py","web3_advanced_analytics.py"]:
        p = ROOT/"analytics"/s; chk(f"Exists: analytics/{s}", p.is_file())
        if p.is_file():
            t = p.read_text(); n = len(t.splitlines())
            chk(f"  Has __main__: {s}", "__main__" in t)
            chk(f"  ≥ 50 lines ({n}): {s}", n >= 50)

    sec("4. Python Syntax")
    for pyf in sorted(p for p in ROOT.rglob("*.py") if "__pycache__" not in str(p)):
        r = subprocess.run([sys.executable,"-m","py_compile",str(pyf)],capture_output=True)
        chk(f"Syntax OK: {pyf.relative_to(ROOT)}", r.returncode==0,
            r.stderr.decode().strip()[:80] if r.returncode else "")

    total = PASS+FAIL; pct = int(PASS/total*100) if total else 0
    print(f"\n{'═'*60}\n  Results: {PASS}/{total} ({pct}%)")
    print("  ✅  All checks passed!" if FAIL==0 else f"  ❌  {FAIL} check(s) failed.")
    print("═"*60); sys.exit(0 if FAIL==0 else 1)

if __name__ == "__main__": main()
