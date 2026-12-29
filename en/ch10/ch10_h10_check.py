"""Ch 10: read the Fed H.10 source by the site rule (_h10), check direction and risk.

Find h10_daily columns by the keys of universe_cm_fx_us.json, drop <= 0, 1/x if
invert. Check direction by daily log-return correlation with the broad index
before and after. Match 252-day vol and MDD with risk.json, convert drawdown to
the other side's rise. Price levels are not printed.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch10/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_fx_us.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data" / "cm_fx_us" / "risk.json"))["assets"]
h10 = pd.read_parquet(ROOT / "raw" / "parsed" / "h10_daily.parquet")
print(f"H.10 last day: {h10.index[-1]:%Y-%m-%d}, {h10.shape[1]} columns")

raw, S = {}, {}
for s in uni["symbols"]:
    key, inv = s["src"]["key"], s["src"].get("invert", False)
    col = [c for c in h10.columns if c.startswith(key)][0]
    x = h10[col].dropna()
    x = x[x > 0]
    raw[s["base"]] = x
    S[s["base"]] = 1.0 / x if inv else x
broad = np.log(S["BROAD"]).diff()

print("\nkey   invert  raw-dir corr  used-dir corr  252d     site    MDD     other-side")
for s in uni["symbols"]:
    k, inv = s["base"], s["src"].get("invert", False)
    lr = np.log(S[k]).diff()
    c_raw = np.log(raw[k]).diff().corr(broad)
    c_use = lr.corr(broad)
    v = lr.dropna().iloc[-252:].std() * np.sqrt(252)
    mdd = (S[k] / S[k].cummax() - 1).min()
    ok = "same" if abs(round(v, 4) - risk[k]["vol365"]) < 1e-4 else "diff"
    print(f"{k:<5} {str(inv):<6}{c_raw:+12.2f}{c_use:+14.2f}  {v:6.1%} {ok}"
          f"  {mdd:7.1%}  {1 / (1 + mdd) - 1:+9.0%}")

k = "KRW"
s = np.expm1(np.log(S[k]).diff().dropna())
print(f"\nKRW worst day {s.min():+.2%} ({s.idxmin():%Y-%m-%d}), "
      f"site {risk[k]['worst_day']:+.2%} ({risk[k]['worst_day_date']})")
first = {k: f"{x.index[0]:%Y}" for k, x in S.items()}
print("first year:", " ".join(f"{k}={v}" for k, v in first.items()))
