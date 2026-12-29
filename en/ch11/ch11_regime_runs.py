"""Ch 11: read the regime tables (regime.json); how long monthly labels last.
labels in regime.json are one per month (monthly groups) or per week (daily).
"""
import json, os, sys
from itertools import groupby
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch11/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KO = {"calm": "calm", "normal": "norm", "stormy": "stormy", "up": "up", "down": "down"}
ORDER = ["calm_down", "calm_up", "normal_down", "normal_up",
         "stormy_down", "stormy_up"]

def ko(lab):
    a, b = lab.split("_")
    return f"{KO[a]},{KO[b]}"

def J(g):
    return json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))

# 1) table by regime: share, reference volatility, top-10 average correlation
for g in ("cm_energy_us", "cm_metal_us", "cm_grain_us", "cm_fx_us", "cm_metal"):
    r = J(g)
    print(f"\n[{g}] reference {r['asset']}, current {ko(r['current'])}")
    print("  regime        share    vol    avg-corr")
    for L in ORDER:
        s = r["stats"].get(L)
        if s:
            print(f"  {ko(L):<10} {s['share']:6.1%} {s['vol_ann']:7.1%} "
                  f"{s['avg_corr_top10']:8.2f}")
    cs = [r["stats"][L]["avg_corr_top10"] for L in ORDER if L in r["stats"]]
    print(f"  avg-corr range {min(cs):.2f} ~ {max(cs):.2f}")

# 2) monthly groups: unbroken runs of the same label
for g in ("cm_metal_us", "cm_grain_us"):
    labs = J(g)["labels"]
    named = [x for x in labs if x]
    runs = [(k, len(list(v))) for k, v in groupby(named)]
    print(f"\n[{g}] named months {len(named)}, unnamed {len(labs) - len(named)}")
    print("  regime      runs  mean(months)  longest")
    for L in ORDER:
        ln = [n for k, n in runs if k == L]
        if ln:
            print(f"  {ko(L):<10} {len(ln):4} {sum(ln) / len(ln):10.1f} {max(ln):5}")
    same = sum(1 for a, b in zip(named, named[1:]) if a == b) / (len(named) - 1)
    print(f"  overall mean run {len(named) / len(runs):.1f} months, "
          f"same label as last month {same:.0%}")
