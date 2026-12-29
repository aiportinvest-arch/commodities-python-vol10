"""Ch 7: recount metal drawdown episodes from World Bank data, match the site file

Build the series by the rule of cm_loader._wb (month end, drop <= 0, from 1990)
and count the deepest episodes by the same rule as derive_etf.episodes.
Compare depth and peak date with data/cm_metal_us/drawdowns.json of the site.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch07/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
S = {}
for m in METALS:
    s = pd.to_numeric(wb[m], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    s = s[s > 0]
    S[m] = s[s.index >= "1990-01-01"]
print("observations:", sorted({len(s) for s in S.values()}), "months (seven metals)")


def episodes(c, k=3):
    dd = (c / c.cummax() - 1).values
    idx, out, i, n = c.index, [], 0, len(c)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            out.append({"peak": idx[s], "trough": idx[t], "depth": dd[t],
                        "to_trough": t - s,
                        "rec": j - t if j < n else None,
                        "under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    return sorted(out, key=lambda e: e["depth"])[:k]


site = json.load(open(ROOT / "data" / "cm_metal_us" / "drawdowns.json"))
print("\nmetal    peak~trough      depth  peak-recovery(months)  matches site")
for m in METALS:
    for e, se in zip(episodes(S[m]), site["assets"][m]):
        if e["rec"] is None:
            span = f"so far {e['under']}"
        else:
            span = str(e["to_trough"] + e["rec"])
        ok = abs(e["depth"] - se["depth"]) < 1e-4 and \
            str(e["peak"].date()) == se["peak"]
        print(f"{m:<9}{e['peak']:%Y-%m}~{e['trough']:%Y-%m} "
              f"{e['depth']:6.1%}  {span:>12}  {'yes' if ok else 'no'}")

gold = S["Gold"]
print("\ngold vs latest peak:", f"{gold.iloc[-1] / gold.max() - 1:.1%}",
      "| last observation:", f"{gold.index[-1]:%Y-%m}")
lr = pd.DataFrame({m: np.log(S[m]).diff() for m in METALS}).dropna()
c = lr.corr()
print("\nfull-history monthly log-return correlation (gold row):",
      " ".join(f"{m}={c.loc['Gold', m]:.2f}" for m in METALS[1:]))
print("copper-aluminum:", f"{c.loc['Copper', 'Aluminum']:.2f}",
      "copper-zinc:", f"{c.loc['Copper', 'Zinc']:.2f}")
