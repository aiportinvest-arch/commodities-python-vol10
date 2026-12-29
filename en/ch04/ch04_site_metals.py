"""Chapter 4: rebuild the risk and drawdown tables from world metal monthly data and
compare with the site's stored values. Reads raw/parsed/wb_monthly.parquet,
data/cm_metal_us/risk.json and drawdowns.json. Price levels are not printed.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch04/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]
WY = 36   # 'long window' for monthly data (key stays vol365, meaning 36 months)

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
closes = {}
for k in METALS:   # as cm_loader._wb: month-end dates, positive only, from 1990
    s = pd.to_numeric(wb[k], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    closes[k] = s[(s > 0) & (s.index >= "1990-01-01")]
C = pd.DataFrame(closes)
R = np.log(C).diff()


def episodes(close, k=3):
    """Same rule as derive_etf.episodes: deepest point of each run below the peak."""
    dd = (close / close.cummax() - 1).values
    eps, i, n = [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append((float(round(dd[t], 4)), str(close.index[s].date())[:7],
                        str(close.index[j].date())[:7] if j < n else "not yet",
                        (j if j < n else n - 1) - s))
            i = j
        else:
            i += 1
    return sorted(eps)[:k]


site_r = json.load(open(ROOT / "data/cm_metal_us/risk.json", encoding="utf-8"))
site_d = json.load(open(ROOT / "data/cm_metal_us/drawdowns.json", encoding="utf-8"))
print(f"data {C.index[0]:%Y-%m}~{C.index[-1]:%Y-%m}, {len(C)} months")
print("series    36m vol     from peak   max dd    | equal to stored?")
bad = 0
for k in METALS:
    v = R[k].dropna().iloc[-WY:].std() * np.sqrt(12)
    cur = C[k].iloc[-1] / C[k].max() - 1
    mdd = (C[k] / C[k].cummax() - 1).min()
    s = site_r["assets"][k]
    same = all(abs(a - b) < 6e-5 for a, b in
               ((v, s["vol365"]), (cur, s["cur_dd"]), (mdd, s["mdd"])))
    bad += not same
    print(f"{k:<9} {v:>10.1%} {cur:>9.1%} {mdd:>9.1%} | {'same' if same else 'DIFF'}")

print("\nThree deepest drawdowns (depth, peak month, recovery month, months under)")
for k in ("Gold", "Copper", "Nickel"):
    mine = episodes(C[k])
    saved = [(e["depth"], e["days_under"]) for e in site_d["assets"][k][:3]]
    ok = [(a[0], a[3]) for a in mine] == saved
    bad += not ok
    print(f"{k}: {mine}  {'same as' if ok else 'differs from'} stored")

# Main book 4.4 table: full-period monthly correlation, Feb 2006 to Oct 2026
for name, X in (("log returns", R), ("simple returns", C.pct_change())):
    X = X.loc["2006-02-01":]
    m = X.corr()
    up = m.values[np.triu_indices(len(METALS), 1)]
    print(f"{name} ({len(X)} mo): gold-silver {m.loc['Gold', 'Silver']:.2f},"
          f" copper-zinc {m.loc['Copper', 'Zinc']:.2f}, 21-pair mean {up.mean():.2f}")
print("values that differ:", bad)
