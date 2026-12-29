"""Chapter 3, real data: read size, as-of date and lag of the nine data sets from the
public meta.json, re-apply the cm_loader.py calendar rules (ECOS trading days, EIA
half rule) to the source copies, and check the published counts. No price levels."""
import collections
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch03/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
CUT = pd.Timestamp("2026-11-16")
SETS = ["cm_etf", "cm_metal", "cm_metal_us", "cm_energy", "cm_energy_us",
        "cm_grain", "cm_grain_us", "cm_fx", "cm_fx_us"]
meta = {s: json.load(open(ROOT / "data" / s / "meta.json", encoding="utf-8"))
        for s in SETS}

print("[1] set  calendar  series  obs min/max  as of  days to 11-16  worst day (shared)")
for s in SETS:
    m = meta[s]
    days = [a["days"] for a in m["assets"]]
    risk = json.load(open(ROOT / "data" / s / "risk.json", encoding="utf-8"))
    top = collections.Counter(v["worst_day_date"]
                              for v in risk["assets"].values()).most_common(1)[0]
    lag = (CUT - pd.Timestamp(m["asof"])).days
    print(f"  {s:13s}{m['calendar']:8s}{len(days):3d} {min(days):6,d}/{max(days):6,d}"
          f"  {m['asof']} {lag:4d} d  {top[0]} ({top[1]})")


def eia(sid):                        # same processing as _eia in cm_loader.py
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{sid}.parquet")
    s = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s[s > 0]


uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json",
                     encoding="utf-8"))["symbols"]
asof = pd.Timestamp(meta["cm_energy_us"]["asof"])
raw = {u["base"]: eia(u["src"]["id"]) for u in uni}
raw = {k: v[v.index <= asof] for k, v in raw.items()}
cnt = pd.concat([v.rename(k) for k, v in raw.items()], axis=1).notna().sum(axis=1)
cal = cnt[cnt >= (len(raw) + 1) // 2].index
pub = {a["base"]: a["days"] for a in meta["cm_energy_us"]["assets"]}
print(f"[2] EIA 7 series: days with any value {len(cnt)}, common calendar {len(cal)},"
      f" dropped (under 4 series) {len(cnt) - len(cal)}")
for k, s in raw.items():
    on_cal = s.reindex(cal).ffill()
    on_cal = on_cal[on_cal.index >= s.index[0]].dropna()
    lost = int((~s.index.isin(cal)).sum())
    print(f"  {k:12s} source {len(s):5d}  on calendar {len(on_cal):5d}"
          f"  public {pub[k]:5d}"
          f"  lost {lost:3d}  filled forward {len(on_cal) - len(s) + lost:3d}")
w = pd.read_parquet(ROOT / "raw" / "eia" / "RWTC.parquet")
neg = w[w["value"] <= 0]
print("  Values of 0 or less in WTI source:",
      ", ".join(f"{p:%Y-%m-%d}" for p in neg["period"]))

e = pd.read_parquet(ROOT / "raw" / "ecos_731Y003.parquet")
ecos = pd.Series(pd.to_numeric(e["DATA_VALUE"], errors="coerce").values,
                 index=pd.to_datetime(e["TIME"].astype(str)))
fx = json.load(open(ROOT / "pipeline" / "universe_cm_fx.json", encoding="utf-8"))
kr_days = None
for u in fx["symbols"]:
    if u["src"]["type"] != "etf_kr":
        continue
    d = pd.read_parquet(ROOT / "raw" / "etf_kr" / f"{u['src']['code']}.parquet")
    ix = pd.DatetimeIndex(pd.to_datetime(d["basDt"].astype(str)))
    kr_days = ix if kr_days is None else kr_days.union(ix)
asof_fx = pd.Timestamp(meta["cm_fx"]["asof"])
ecos = ecos[(ecos > 0) & (ecos.index <= asof_fx)]
extra = ecos.index[~ecos.index.isin(kr_days)]
kept = int(ecos.index.isin(kr_days).sum())
pub_fx = {a["base"]: a["days"] for a in meta["cm_fx"]["assets"]}["USDKRW"]
print(f"[3] ECOS won/dollar {len(ecos)} rows, days with no ETF trading {len(extra)},"
      f" rows kept {kept}, public {pub_fx}")
print("  dropped:", ", ".join(f"{x:%Y-%m-%d}" for x in extra))
