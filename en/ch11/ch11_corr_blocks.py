"""Ch 11: average pair correlation within/between groups, equal-weight basket vol.
Reads only the published monthly return files (data/<group>/monthly.json).
"""
import json, os, sys
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch11/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = {"Metals": "cm_metal_us", "Energy": "cm_energy_us", "Grains": "cm_grain_us"}
START, END = "2006-02", "2026-09"     # months where all three groups exist

def load(folder):
    d = json.load(open(ROOT / "data" / folder / "monthly.json", encoding="utf-8"))
    idx = pd.PeriodIndex(d["months"], freq="M")
    return pd.DataFrame(d["returns"], index=idx, dtype=float)

frames = {g: load(f) for g, f in GROUPS.items()}
M = pd.concat(frames.values(), axis=1).loc[START:END]
member = {c: g for g, f in frames.items() for c in f.columns}
C = M.corr()
print(f"months: {len(M)} ({M.index[0]} ~ {M.index[-1]}), {M.shape[1]} series")

def avg(ga, gb):
    a = [c for c in M if member[c] == ga]; b = [c for c in M if member[c] == gb]
    pairs = combinations(a, 2) if ga == gb else ((x, y) for x in a for y in b)
    v = [C.loc[x, y] for x, y in pairs]
    return np.mean(v), len(v), min(v), max(v)

print("\n[average pair correlation within/between groups]")
names = list(GROUPS)
print("        " + "".join(f"{g:>8}" for g in names))
for ga in names:
    print(f"{ga:<6}" + "".join(f"{avg(ga, gb)[0]:8.2f}" for gb in names))

print("\n[range of between-group pairs]")
for ga, gb in combinations(names, 2):
    m, n, lo, hi = avg(ga, gb)
    print(f"{ga}-{gb}: {n} pairs, min {lo:+.2f}, max {hi:+.2f}, mean {m:.2f}")

print("\n[within-group average correlation by period]")
for a, b in (("2006-02", "2012-12"), ("2013-01", "2019-12"), ("2020-01", END)):
    Ck = M.loc[a:b].corr()
    row = []
    for g in names:
        cols = [c for c in M if member[c] == g]
        row.append(np.mean([Ck.loc[x, y] for x, y in combinations(cols, 2)]))
    print(f"{a}~{b}: " + ", ".join(f"{g} {v:.2f}" for g, v in zip(names, row)))

def basket(cols):
    R = M[cols].dropna()
    vols = R.std() * np.sqrt(12)
    w = np.full(len(cols), 1 / len(cols))
    bv = np.sqrt(w @ (R.cov().values * 12) @ w)
    return len(R), vols, bv

print("\n[equal-weight baskets, annual volatility]")
for cols in (["Gold", "WTI", "CORN"], ["Gold", "Silver", "Copper"]):
    n, vols, bv = basket(cols)
    each = ", ".join(f"{c} {v:.1%}" for c, v in vols.items())
    print(f"{'+'.join(cols)} ({n} months): {each}")
    print(f"  member mean {vols.mean():.1%} -> basket {bv:.1%}, "
          f"reduction {(vols.mean() - bv) * 100:.1f} points")
