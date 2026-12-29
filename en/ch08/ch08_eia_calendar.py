"""Ch 8: read the seven EIA series by the site's rules and align to one calendar.

Follow cm_loader._eia (drop values <= 0) and the EIA calendar of load_cm (dates
with a value in half or more series, gaps carry the last value), then recompute
risk-table cells from log returns; match risk.json. Only returns are printed.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch08/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json", encoding="utf-8"))
site = json.load(open(ROOT / "data" / "cm_energy_us" / "risk.json"))["assets"]

raw, dropped = {}, {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{s['src']['id']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    dropped[s["base"]] = x[x <= 0].index.strftime("%Y-%m-%d").tolist()
    raw[s["base"]] = x[x > 0]
print("days dropped (value <= 0):", {k: v for k, v in dropped.items() if v})

# load_cm lines 157-169: a date with values in half or more (4 of 7) series
cnt = pd.concat(raw, axis=1).notna().sum(axis=1)
need = (len(raw) + 1) // 2
cal = cnt[cnt >= need].index
print(f"common calendar: {len(cal)} days (dates with values in {need}+ series)")
C = {}
for k, x in raw.items():
    r = x.reindex(cal.union(x.index[:0])).ffill()
    C[k] = r[r.index >= x.index[0]].dropna()
print("\nseries       source rows  cal rows")
for k in raw:
    print(f"{k:<13}{len(raw[k]):8d}{len(C[k]):9d}")

px = pd.DataFrame(C).ffill()
ret = np.log(px).diff()
w = ret.loc["2020-04-15":"2020-04-23", "WTI"]
print("\nWTI daily simple return, mid April 2020")
for d, v in w.items():
    print(f"  {d:%Y-%m-%d}  {np.expm1(v):+7.1%}")

print("\nseries         vol21  vol63  vol252   site252  worst day")
for k in raw:
    r = ret[k].dropna()
    v = [r.iloc[-n:].std() * np.sqrt(252) for n in (21, 63, 252)]
    s = np.expm1(r)
    ok = abs(round(v[2], 4) - site[k]["vol365"]) < 1e-4
    print(f"{k:<13}{v[0]:6.1%}{v[1]:7.1%}{v[2]:8.1%}{site[k]['vol365']:10.1%}"
          f"  {s.min():+.1%} {s.idxmin():%Y-%m-%d} {'same' if ok else 'differs'}")

s = np.expm1(ret["WTI"].dropna())
print(f"\nWTI excess kurtosis: {s.kurt():.1f} (site {site['WTI']['kurt']})")
s2 = s.drop(pd.Timestamp("2020-04-21"))
print(f"without 2020-04-21 alone: {s2.kurt():.1f}")
