"""Ch 7: match the top bars (computed in the browser) with the table (pipeline)

Card 01 takes volatility from 30 log returns in lab.json (latest 120 months,
app/risk.html line 30). The table uses vol30, vol90, vol365 of risk.json,
which are 6, 12, 36 months for monthly data (derive_etf.py line 42).
"""
import json, math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch07/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = ROOT / "data" / "cm_metal_us"
lab = json.load(open(D / "lab.json"))
risk = json.load(open(D / "risk.json"))["assets"]
meta = json.load(open(D / "meta.json"))
ANN = meta["ann"]
print("calendar:", meta["calendar"], "| ann:", ANN, "| wins:", meta["wins"])
print("lab range:", lab["dates"][0], "~", lab["dates"][-1],
      f"({len(lab['dates'])} months)")


def screen_stats(a, n_obs):
    """risk.html lines 28-31, moved over for the last date only."""
    c = [None] * n_obs
    for j, v in enumerate(a["c"]):
        c[a["start"] + j] = v
    g = n_obs - 1
    hi = max(c[q] for q in range(max(a["start"], g - (ANN - 1)), g + 1))
    dd = c[g] / hi - 1
    r = [math.log(c[q] / c[q - 1]) for q in range(g - 29, g + 1)]
    m = sum(r) / 30
    vol = math.sqrt(sum((x - m) ** 2 for x in r) / 29 * ANN)
    return vol, dd, c[g] / c[g - 30] - 1


print("\nasset     screen30  tab6mo   tab12mo   tab36mo   scr-dd(12)  scr-ret(30)")
for k, a in lab["assets"].items():
    v, dd, ret = screen_stats(a, len(lab["dates"]))
    x = risk[k]
    print(f"{k:<9}{v:7.1%}  {x['vol30']:7.1%}  {x['vol90']:7.1%}  "
          f"{x['vol365']:7.1%}  {dd:9.1%}  {ret:+10.1%}")

print("\ntable '36-month return' = risk.json ret1y:",
      " ".join(f"{k}={risk[k]['ret1y']:+.1%}" for k in ["Gold", "Silver"]))
