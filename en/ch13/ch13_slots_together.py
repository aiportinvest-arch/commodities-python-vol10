"""Chapter 13: did the four slots' worst falls come together, and how much was
really lost at cap weights? Reads drawdowns.json and monthly.json only.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch13/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda g, f: json.load(open(ROOT / "data" / g / f"{f}.json", encoding="utf-8"))
ONE = [("cm_metal_us", "Gold"), ("cm_energy_us", "WTI"),
       ("cm_grain_us", "CORN"), ("cm_fx_us", "BROAD")]
LIMIT = 0.03

print("[Deepest drawdown] peak -> bottom -> recovery")
mdd = {}
for g, k in ONE:
    e = J(g, "drawdowns")["assets"][k][0]          # sorted by depth
    mdd[k] = -e["depth"]
    print(f"{k:<6} {e['depth']:6.1%}  {e['peak']} -> {e['trough']} -> {e['recovered']}")

R = pd.concat([pd.DataFrame(J(g, "monthly")["returns"],
                            index=pd.PeriodIndex(J(g, "monthly")["months"], freq="M"),
                            dtype=float)[k] for g, k in ONE], axis=1).dropna()
print(f"\n{len(R)} common months ({R.index[0]} to {R.index[-1]})")

def sleeve(w, rebalance):
    """Portfolio holding only the slots; the rest is assumed not to move.
    rebalance=False: buy once and hold. True: restore the weights monthly."""
    if rebalance:
        v = (1 + R @ pd.Series(w)).cumprod()
    else:
        v = 1 + ((1 + R).cumprod() - 1) @ pd.Series(w)
    dd = v / v.cummax() - 1
    return dd.min(), dd.idxmin()

for label, div in (("Full limit (3% each)", 1), ("Split four ways (0.75% each)", 4)):
    w = {k: LIMIT / div / mdd[k] for _, k in ONE}
    print(f"\n{label}: weights " + ", ".join(f"{k} {x:.1%}" for k, x in w.items()))
    print(f"  assumed worst (all at max drawdown together): {-LIMIT * 4 / div:.2%}")
    for rb, name in ((False, "buy and hold"), (True, "restore monthly")):
        worst, when = sleeve(w, rb)
        print(f"  {name}: monthly max drawdown {worst:.2%} ({when})")

print("\n[Max drawdown on monthly data] compared with the daily value")
for k in R:
    v = (1 + R[k]).cumprod(); d = (v / v.cummax() - 1).min()
    print(f"{k:<6} monthly {d:6.1%}  daily/risk table {-mdd[k]:6.1%}")

print("\n[Deep together?] months each series sat below half its max drawdown")
under = pd.DataFrame({k: ((1 + R[k]).cumprod() / (1 + R[k]).cumprod().cummax() - 1)
                      <= -mdd[k] / 2 for k in R})
print(", ".join(f"{k} {int(under[k].sum())}" for k in under))
print(f"months all four did so: {int(under.all(axis=1).sum())}, "
      f"three or more: {int((under.sum(axis=1) >= 3).sum())}")
