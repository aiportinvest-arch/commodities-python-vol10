"""Chapter 6: group the 40 Korea-listed commodity and currency ETFs by the structure
read from their names and count the stored values. Reads pipeline/universe_cm_etf.json
(name, group), data/cm_etf/risk.json, liquidity.json and raw/etf_kr/<code>.parquet
(daily closes). No product names, issuers or prices are printed, only statistics.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch06/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline/universe_cm_etf.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data/cm_etf/risk.json", encoding="utf-8"))["assets"]
liq = json.load(open(ROOT / "data/cm_etf/liquidity.json", encoding="utf-8"))["assets"]


# Korean group labels in the universe file -> English
GROUPS = {
    "\uae08": "Gold",
    "\uae08\u00b7\uc740 \ud63c\ud569 \uadc0\uae08\uc18d": "Gold+silver",
    "\uc740": "Silver",
    "\ud314\ub77c\ub4d0": "Palladium",
    "\uad6c\ub9ac": "Copper",
    "\uc6d0\uc720": "Crude oil",
    "\ub18d\uc0b0\ubb3c": "Farm goods",
    "\ud0c4\uc18c\ubc30\ucd9c\uad8c": "Carbon",
    "\ub2ec\ub7ec": "Dollar",
    "\uc5d4\ud654": "Yen",
}


def structure(name):
    """Read the structure from words in the Korean name (long words first);
    no word means a 1x futures fund."""
    n = name.replace(" ", "")
    words = (
        ("\uc778\ubc84\uc2a42X", "inverse 2x"),
        ("\ub808\ubc84\ub9ac\uc9c0", "leveraged 2x"),
        ("\uc778\ubc84\uc2a4", "inverse 1x"),
        ("\ucee4\ubc84\ub4dc\ucf5c", "covered call"),
        ("\uc561\ud2f0\ube0c", "spot/active"),
        ("\ud604\ubb3c", "spot/active"),
        ("\uc2e4\ubb3c", "spot/active"),
        ("\uad6d\uc81c\uae08", "spot/active"),
    )
    for word, label in words:
        if word in n:
            return label
    return "futures 1x"


rows = []
for s in uni["symbols"]:
    a = risk[s["base"]]
    rows.append(dict(group=GROUPS[s["group"].split("(")[0]], st=structure(s["name"]),
                     code=s["code"], days=a["days"], vol=a["vol365"], mdd=a["mdd"],
                     cagr=a["cagr_all"], tier=liq[s["base"]]["tier"]))
df = pd.DataFrame(rows)
print(f"ETFs {len(df)}, by group:", dict(Counter(df.group)))
print("By structure:", dict(Counter(df.st)))
print("Liquidity tiers:", dict(Counter(df.tier)))
print(f"History under 1,000 days: {int((df.days < 1000).sum())},"
      f" 252-day vol over 50%: {int((df.vol > 0.5).sum())},"
      f" max drawdown beyond -50%: {int((df.mdd < -0.5).sum())}")

print("\ngroup / structure             n     252d vol  max drawdown    annual growth")
for (g, st), d in df.groupby(["group", "st"], sort=False):
    v = d.vol.dropna()
    vr = f"{v.min():.0%}~{v.max():.0%}" if len(v) else "—"
    c = d.cagr.dropna()
    cr = f"{c.min():+.1%}~{c.max():+.1%}" if len(c) else "—"
    print(f"{g:<11} / {st:<12} {len(d):>3}  {vr:>11}  {d.mdd.max():.0%}~{d.mdd.min():.0%}"
          f"  {cr:>15}")

inv = df[(df.group == "Crude oil") & (df.st == "inverse 1x")].sort_values("cagr")
first_of = {s["code"]: risk[s["base"]]["first"] for s in uni["symbols"]}
print()
for _, r in inv.iterrows():
    yrs = (pd.Timestamp("2026-11-12") - pd.Timestamp(first_of[r.code])).days / 365.25
    print(f"Crude inverse: {r.cagr:+.1%} a year, {yrs:.2f} years compounded ->"
          f" {(1 + r.cagr) ** yrs:.2f}x start")

print("\nFunds where two days give over 50% of 252-day variance")
for _, r in df.iterrows():
    d = pd.read_parquet(ROOT / "raw" / "etf_kr" / f"{r.code}.parquet")
    c = pd.to_numeric(d.set_index(pd.to_datetime(d.basDt.astype(str)))["clpr"])
    x = np.log(c.sort_index()).diff().dropna().iloc[-252:]
    if len(x) < 252:
        continue
    dev = (x - x.mean()) ** 2
    share = dev.nlargest(2).sum() / dev.sum()
    if share > 0.5:
        rest = x.drop(dev.nlargest(2).index).std() * np.sqrt(252)
        days = ", ".join(str(t.date()) for t in dev.nlargest(2).index)
        print(f"  {r.group} / {r.st}: vol {r.vol:.1%}, two days ({days}) {share:.0%},"
              f" without them {rest:.1%}")
