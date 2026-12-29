"""Chapter 14: slot caps and today's weights from max drawdown and recent volatility
in the risk tables (risk.json).
Cap = loss limit / |max drawdown| (a ceiling, not an allocation)
Today's weight = min(1, 10% / recent volatility)
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch14/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = [("Metals (monthly)", "cm_metal_us"), ("Energy (daily)", "cm_energy_us"),
          ("Grains (monthly)", "cm_grain_us"), ("Currencies (daily)", "cm_fx_us")]
LIMITS = (0.02, 0.03, 0.05)

def cap(limit, mdd):
    return limit / abs(mdd)

rows = {}
for label, grp in GROUPS:
    risk = json.load(open(ROOT / "data" / grp / "risk.json", encoding="utf-8"))
    print(f"\n[{label}] as of {risk['asof']}")
    print("series       since  max DD  | cap 2%  3%    5% | wt 10%")
    for k, a in risk["assets"].items():
        m, v = a["mdd"], a["vol365"]
        caps = " ".join(f"{cap(L, m):5.1%}" for L in LIMITS)
        print(f"{k:12} {a['first'][:4]} {m:8.1%} | {caps} | {min(1, 0.10 / v):5.0%}")
        rows[k] = a

# lowest and highest cap at the 3% limit
c3 = {k: cap(0.03, a["mdd"]) for k, a in rows.items()}
lo, hi = min(c3, key=c3.get), max(c3, key=c3.get)
print(f"\nRange of caps at 3%: {lo} {c3[lo]:.1%} to {hi} {c3[hi]:.1%}")

print("\nIf the next fall is deeper than the record (3% limit)")
print("series     record  same    x1.25   x1.5")
for k in ("Gold", "Copper", "WTI", "CORN", "BROAD"):
    m = rows[k]["mdd"]
    caps = "  ".join(f"{cap(0.03, m * x):6.1%}" for x in (1, 1.25, 1.5))
    print(f"{k:8} {m:7.1%}  {caps}")

print("\nAssumed case: portfolio $250,000, loss limit 3% = $7,500")
for k in ("Gold", "WTI", "BROAD"):
    m = rows[k]["mdd"]
    amt = 250_000 * cap(0.03, m)
    print(f"{k:6} cap {cap(0.03, m):5.1%} = ${amt:7,.0f}, loss if the record repeats "
          f"${amt * abs(m):5,.0f}")
