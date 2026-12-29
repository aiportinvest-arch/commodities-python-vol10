"""Chapter 13: range of slot ingredients and the 'loss limit / max drawdown' cap.
Reads only the public risk tables (data/<group>/risk.json).
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch13/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
SLOTS = {"Metals": "cm_metal_us", "Energy": "cm_energy_us",
         "Grains": "cm_grain_us", "Dollar": "cm_fx_us"}
risk = {s: json.load(open(ROOT / "data" / g / "risk.json", encoding="utf-8"))["assets"]
        for s, g in SLOTS.items()}

print("[Range of slot ingredients] vol365 = 252 days (daily), 36 months (monthly)")
print("Slot    N  Start        Volatility range   Max drawdown range")
for s, A in risk.items():
    v = [a["vol365"] for a in A.values()]; d = [a["mdd"] for a in A.values()]
    first = sorted(a["first"][:4] for a in A.values())
    yrs = first[0] if first[0] == first[-1] else f"{first[0]}~{first[-1]}"
    print(f"{s:<5} {len(A):4}  {yrs:<10} {min(v):6.1%} ~ {max(v):6.1%}"
          f"   {max(d):6.1%} ~ {min(d):6.1%}")

def mdd(slot, key):
    return -risk[slot][key]["mdd"]

LIMIT = 0.03                               # loss limit (whole portfolio), assumed
ONE = [("Metals", "Gold", "Gold"), ("Energy", "WTI", "WTI"),
       ("Grains", "CORN", "Corn"), ("Dollar", "BROAD", "Broad USD")]
print(f"\n[Cap = limit / drawdown] limit {LIMIT:.0%}, split four ways {LIMIT / 4:.2%}")
tot_full = tot_split = 0.0
for slot, key, name in ONE:
    full, split = LIMIT / mdd(slot, key), LIMIT / 4 / mdd(slot, key)
    tot_full += full; tot_split += split
    print(f"{name:<9} max DD {-mdd(slot, key):6.1%}  cap {full:5.1%}  split {split:4.1%}")
print(f"{'Sum':<9} {'':19} cap {tot_full:5.1%}  split {tot_split:4.1%}")

PF = 200_000                               # record-sheet portfolio (USD), assumed
print(f"\n[Record sheet] portfolio ${PF:,}, limit {LIMIT:.0%} = ${PF * LIMIT:,.0f}")
for label, keys in (("Gold only", ["Gold"]), ("Gold+silver", ["Gold", "Silver"]),
                    ("Seven metals", list(risk["Metals"]))):
    worst = max(keys, key=lambda k: mdd("Metals", k))
    cap = LIMIT / mdd("Metals", worst)
    print(f"{label:<12} deepest fall {worst} {-mdd('Metals', worst):6.1%}"
          f" -> cap {cap:4.1%} = ${PF * cap:,.0f}")

print("\n[Portfolio loss if a 5% slot suffers its max drawdown]")
for k in ("Gold", "Silver", "Nickel"):
    print(f"{k:<7} 5% x {mdd('Metals', k):.1%} = {0.05 * mdd('Metals', k):.2%}")
