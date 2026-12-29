"""Chapter 16: correlation in storms, group by group, from regime.json.

derive_etf.py stores the top-10 average correlation (avg_corr_top10) per regime; here up
and down are pooled into calm and stormy, weighted by days. Full history; not the H3 test.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch16/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = ["cm_etf", "cm_metal", "cm_metal_us", "cm_energy", "cm_energy_us",
          "cm_grain", "cm_grain_us", "cm_fx", "cm_fx_us"]

def pooled(stats, vol):
    """Day-weighted average of up and down within one volatility class."""
    parts = [s for k, s in stats.items() if k.startswith(vol + "_")]
    n = sum(s["days"] for s in parts)
    c = sum(s["avg_corr_top10"] * s["days"] for s in parts) / n
    v = sum(s["vol_ann"] * s["days"] for s in parts) / n
    return n, c, v

print("group        unit | calm corr (n)  | stormy corr (n) | diff")
for g in GROUPS:
    d = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))
    reg = json.load(open(ROOT / "sealed" / f"registry_{g}.json", encoding="utf-8"))
    unit = "m" if reg.get("calendar") == "monthly" else "d"
    nc, cc, vc = pooled(d["stats"], "calm")
    ns, cs, vs = pooled(d["stats"], "stormy")
    print(f"{g:13} {unit} | {cc:5.2f} ({nc:5d}) |"
          f" {cs:6.2f} ({ns:5d})  | {cs - cc:+.2f}")

print("\nOne cell each (calm_down vs the higher of the two stormy cells)")
for g in ("cm_metal_us", "cm_energy_us", "cm_grain_us", "cm_fx_us", "cm_etf"):
    st = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))["stats"]
    hi = max(("stormy_up", "stormy_down"), key=lambda k: st[k]["avg_corr_top10"])
    c0, c1 = st["calm_down"]["avg_corr_top10"], st[hi]["avg_corr_top10"]
    print(f"{g:13} {c0:5.2f} → {c1:5.2f} ({hi})  diff {c1 - c0:+.2f}")

print("\nSix regimes: international grains (monthly) and Korea gold (daily)")
for g in ("cm_grain_us", "cm_metal"):
    d = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))
    print(f"[{g}] current regime {d['current']}, as of {d['asof']}")
    print("  regime       share   obs     vol  corr  worst fall after (median)")
    for k in sorted(d["stats"]):
        s = d["stats"][k]
        print(f"  {k:12} {s['share']:5.1%} {s['days']:5d}  {s['vol_ann']:5.1%}"
              f"  {s['avg_corr_top10']:.2f}  {s['worst_30d_dd_median']:+.1%}")

print("\nH3 registered parameters and verdict zone")
for g in ("cm_metal", "cm_metal_us"):
    h3 = [s for s in json.load(open(ROOT / "sealed" / f"registry_{g}.json",
                                    encoding="utf-8"))["studies"] if s["id"] == "H3"][0]
    print(f"  {g}: verdict zones {h3['zones']}")
    for k, v in h3["params"].items():
        print(f"    {k} = {v}")
