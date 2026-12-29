"""Chapter 5: rebuild the regime table and ten-year holding table from world gold
monthly data. Reads raw/parsed/wb_monthly.parquet, data/cm_metal_us/regime.json
and regime_outlook.json. Price levels are not printed.
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch05/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
ANN, W3, WY, MAW = 12, 12, 36, 12   # monthly-data windows of derive_etf.py

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
g = pd.to_numeric(wb["Gold"], errors="coerce").dropna()
g.index = pd.DatetimeIndex(g.index) + pd.offsets.MonthEnd(0)
g = g[(g > 0) & (g.index >= "1990-01-01")]
r = np.log(g).diff()

v = r.rolling(W3).std() * math.sqrt(ANN)
lo, hi = v.expanding(WY).quantile(1 / 3), v.expanding(WY).quantile(2 / 3)
ma = g.rolling(MAW).mean()
trend = np.where(g > ma, "up", "down")
band = np.where(v <= lo, "calm", np.where(v >= hi, "stormy", "normal"))
lab = pd.Series([f"{b}_{d}" if not (pd.isna(x) or pd.isna(y)) else None
                 for b, d, x, y in zip(band, trend, lo, ma)], index=g.index)

site = json.load(open(ROOT / "data/cm_metal_us/regime.json", encoding="utf-8"))
print(f"labels {int(lab.notna().sum())} months, now {lab.iloc[-1]}"
      f" (stored {site['current']})")
print("regime        share  months  ann. vol  | equal to stored?")
for L, s in site["stats"].items():
    m = lab == L
    share, vol = m.mean() / lab.notna().mean(), r[m].std() * math.sqrt(ANN)
    same = (abs(share - s["share"]) < 6e-5 and int(m.sum()) == s["days"]
            and abs(vol - s["vol_ann"]) < 6e-5)
    print(f"{L:<12} {share:>6.1%} {int(m.sum()):>6} {vol:>10.1%} | "
          f"{'same' if same else 'DIFF'}")

out = json.load(open(ROOT / "data/cm_metal_us/regime_outlook.json",
                     encoding="utf-8"))
print(f"\nregime_outlook.json series count {len(out['assets'])}"
      f" (skipped when observations {len(g)} < 600)")


def windows(months, end="2023-12-31"):
    """Annualized change for each start month held `months` months, ending by end."""
    s = g[g.index <= end]
    x = (s.shift(-months) / s).dropna() ** (12 / months) - 1
    return x


print("\nGold, holding windows (nominal, no costs, ending by Dec 2023)")
print("span  windows  share down  10%   median   90%    worst   best")
for mo in (120, 60):
    x = windows(mo)
    q = np.percentile(x, [10, 50, 90])
    print(f"{mo // 12:>2}y {len(x):>6} {(x < 0).mean():>8.0%}"
          f" {q[0]:>6.1%} {q[1]:>6.1%} {q[2]:>6.1%} {x.min():>6.1%} {x.max():>6.1%}")
nonover = len(g[g.index <= "2023-12-31"]) / 120
print(f"non-overlapping 10-year windows: {nonover:.1f}")
