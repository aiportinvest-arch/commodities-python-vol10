"""Ch 8: how many days make natural gas 252-day volatility; co-movement with oil.

Read the EIA source of the site, take the last 252 log returns of Henry Hub,
compute each day's share of the window variance, and the volatility without
the big days. Then print the WTI row of month-end return correlations.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch08/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data" / "cm_energy_us" / "risk.json"))["assets"]

S = {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{s['src']['id']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    S[s["base"]] = x[x > 0]
cnt = pd.concat(S, axis=1).notna().sum(axis=1)
cal = cnt[cnt >= 4].index
px = {}
for k, x in S.items():
    r = x.reindex(cal.union(x.index[:0])).ffill()
    px[k] = r[r.index >= x.index[0]]
px = pd.DataFrame(px).ffill()
ret = np.log(px).diff()

w = ret["HenryHub"].dropna().iloc[-252:]
dev2 = (w - w.mean()) ** 2
share = (dev2 / dev2.sum()).sort_values(ascending=False)
print(f"Henry Hub 252-day window: {w.index[0]:%Y-%m-%d} ~ {w.index[-1]:%Y-%m-%d}")
print(f"252-day vol {w.std() * np.sqrt(252):.1%} (site {risk['HenryHub']['vol365']:.1%})")
print("\ntop five days by share  daily simple ret  share  cumul")
acc = 0.0
for d in share.index[:5]:
    acc += share[d]
    print(f"  {d:%Y-%m-%d}        {np.expm1(w[d]):+9.1%}   {share[d]:5.1%}  {acc:5.1%}")
for n in (1, 3, 5):
    rest = w.drop(share.index[:n])
    print(f"252-day vol without top {n}: {rest.std() * np.sqrt(252):.1%}")
for n, key in ((21, "vol30"), (63, "vol90")):
    v = ret["HenryHub"].dropna().iloc[-n:].std() * np.sqrt(252)
    print(f"{n}-day vol: {v:.1%} (site {risk['HenryHub'][key]:.1%})")
worst = np.expm1(ret["HenryHub"]).idxmin()
print(f"worst day {worst:%Y-%m-%d} in window: {'yes' if worst in w.index else 'no'}")

m = np.log(px.resample("ME").last()).diff().dropna(how="all")
c = m.corr()
print("\nmonth-end log-return correlation, full history (WTI row)")
print("  " + "  ".join(f"{k}={c.loc['WTI', k]:.2f}" for k in c.columns if k != "WTI"))
print(f"diesel-jet {c.loc['NYHDiesel', 'GulfJet']:.2f}, "
      f"natural gas average {c['HenryHub'].drop('HenryHub').mean():.2f}")
