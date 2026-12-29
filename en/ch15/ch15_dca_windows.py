"""Chapter 15: count spreading vs all at once over every start month (monthly.json).

A port of dcaVsLump in engine.js. All at once = all in month 0; spread = 1/H a month,
at each month start. No cash interest, no cost. Ratio = all at once / spread.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch15/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def quantile(a, q):                      # quantile in engine.js (linear)
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]

def dca_vs_lump(r, H):
    out = []
    for s in range(len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H; lump *= 1 + r[s + k]; dca *= 1 + r[s + k]
        out.append((lump, dca))
    return out

def common_start(r):                     # commonWindow in engine.js (one series)
    s = len(r)
    for t in range(len(r) - 1, -1, -1):
        if r[t] is None: break
        s = t
    return s

def load(grp):
    return json.load(open(ROOT / "data" / grp / "monthly.json", encoding="utf-8"))

print("== 1. Design period (windows ending by 2023-12), 14 monthly series ==")
print("windows, share where spreading did better (win), quantiles of lump / spread")
print("series    | 36m: n  win med  | 60m: n  win  10%  50%  90%")
for grp in ("cm_metal_us", "cm_grain_us"):
    M = load(grp)
    end = M["months"].index("2023-12") + 1
    for k, r in M["returns"].items():
        r = r[common_start(r):end]
        cells = []
        for H in (36, 60):
            w = dca_vs_lump(r, H)
            win = sum(d > l for l, d in w) / len(w)
            ratio = [l / d for l, d in w]
            qs = [quantile(ratio, q) for q in ((0.5,) if H == 36 else (0.1, 0.5, 0.9))]
            cells.append(f"{len(w):4d}{win:5.0%} " + " ".join(f"{x:.2f}" for x in qs))
        print(f"{k:9} | {cells[0]:>18} | {cells[1]:>27}")

print("\n== 2. To the end of the data (holdout included), 36-month windows ==")
for grp, k in (("cm_metal_us", "Gold"), ("cm_grain_us", "CORN")):
    M = load(grp); r = M["returns"][k]; s0 = common_start(r)
    w = dca_vs_lump(r[s0:], 36)
    win = sum(d > l for l, d in w) / len(w)
    print(f"{k:5} {M['months'][s0]}~{M['months'][-1]} n={len(w)}, spread won {win:.0%}")

print("\n== 3. DCA screen reproduced: ETF reference asset, 12 months, KRW 12,000,000")
M = load("cm_etf"); k = "KODEXGoldF"; r = M["returns"][k]; s0 = common_start(r)
w = dca_vs_lump(r[s0:], 12); amt = 12_000_000
print(f"data {M['months'][s0]}~{M['months'][-1]}, {len(w)} start months")
print(f"start months where spreading did better {sum(d > l for l, d in w) / len(w):.0%}")
for name, xs, q in (("lump median", [l for l, _ in w], 0.5),
                    ("spread median", [d for _, d in w], 0.5),
                    ("lump 10th pct", [l for l, _ in w], 0.1),
                    ("spread 10th pct", [d for _, d in w], 0.1)):
    print(f"{name:15} KRW {amt * quantile(xs, q):12,.0f}")
ratio = [d / l for l, d in w]
print(f"screen chart (spread / lump) range {min(ratio):.2f} to {max(ratio):.2f}")
