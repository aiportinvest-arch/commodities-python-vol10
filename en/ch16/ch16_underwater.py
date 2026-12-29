"""Chapter 16: longest time under water from the underwater curves (underwater.json) and
a retiree example (assumed inputs) from max drawdown in the risk table (risk.json).

Under water = months from the peak until the old peak is regained (or to the data end).
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch16/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load(grp, name):
    return json.load(open(ROOT / "data" / grp / f"{name}.json", encoding="utf-8"))

def longest_spell(dates, dd):
    """Longest run with dd < 0: (peak, trough month, depth, months, recovered)."""
    best, i, n = None, 0, len(dd)
    while i < n:
        if dd[i] is not None and dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] is not None and dd[j] < 0: j += 1
            t = min(range(i, j), key=lambda k: dd[k])
            months = (j if j < n else n - 1) - s
            if best is None or months > best[3]:
                best = (dates[s], dates[t], dd[t], months, j < n)
            i = j
        else:
            i += 1
    return best

print("Longest spell (peak → bottom), months (years), recovered, loss per $10,000")
for grp in ("cm_metal_us", "cm_grain_us"):
    uw, risk = load(grp, "underwater"), load(grp, "risk")
    for k, dd in uw["series"].items():
        pk, tr, depth, m, rec = longest_spell(uw["dates"], dd)
        mdd = risk["assets"][k]["mdd"]
        print(f"{k:9}{mdd:7.1%} | {pk[:7]}→{tr[:7]}{depth:7.1%} |"
              f"{m:4d}({m / 12:4.1f}) {'yes' if rec else 'no':3}|{10_000 * -depth:6,.0f}")

print("\nAssumed case: 3% slot of $500,000 ($15,000), withdrawals $20,000 a year")
picks = [("cm_metal_us", "Gold"), ("cm_metal_us", "Copper"), ("cm_grain_us", "CORN"),
         ("cm_energy_us", "WTI"), ("cm_fx_us", "BROAD")]
for grp, k in picks:
    mdd = load(grp, "risk")["assets"][k]["mdd"]
    loss = 15_000 * -mdd
    print(f"{k:6} max DD {mdd:6.1%}  loss ${loss:6,.0f}"
          f"  {loss / 20_000:4.0%} of a year's withdrawal")

print("\nAssumed case: $400,000, loss limit 3% ($12,000), gold slot")
gm = load("cm_metal_us", "risk")["assets"]["Gold"]["mdd"]
cap = 0.03 / abs(gm)
print(f"gold cap {cap:.1%} = ${400_000 * cap:,.0f},"
      f" loss if the record repeats ${400_000 * cap * -gm:,.0f}")
