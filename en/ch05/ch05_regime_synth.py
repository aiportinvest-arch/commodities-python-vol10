"""Chapter 5: regime labels on monthly data (synthetic).
The derive_etf.py regime rule with monthly windows, applied to a synthetic series.
  volatility: 12-month rolling std x sqrt(12)
  cut points: 1/3 and 2/3 quantiles of the expanding window (at least 36 months)
  trend: up if the index is above its 12-month average, else down
Also prints the values the screen engine's applyCalendar changes per calendar.
All numbers are synthetic.
"""
import math

import numpy as np
import pandas as pd

rng = np.random.default_rng(5)
N, ANN, W3, WY, MAW = 420, 12, 12, 36, 12
# Monthly returns whose volatility drifts slowly between 6% and 24% a year
t = np.arange(N)
sig = (0.06 + 0.18 * (0.5 + 0.5 * np.sin(t / 30.0)) ** 3) / math.sqrt(ANN)
r = pd.Series(rng.normal(0.004, sig), index=pd.period_range("1990-01", periods=N,
                                                              freq="M"))
c = np.exp(r.cumsum())

v = r.rolling(W3).std() * math.sqrt(ANN)
lo = v.expanding(WY).quantile(1 / 3)
hi = v.expanding(WY).quantile(2 / 3)
ma = c.rolling(MAW).mean()
trend = np.where(c > ma, "up", "down")
band = np.where(v <= lo, "calm", np.where(v >= hi, "stormy", "normal"))
lab = pd.Series([f"{b}_{d}" if not (pd.isna(x) or pd.isna(y)) else None
                 for b, d, x, y in zip(band, trend, lo, ma)], index=r.index)

named = lab.notna()
print(f"labeled months {int(named.sum())} / {N}, first label {lab.dropna().index[0]}")
print("regime          share  months  annualized vol in those months")
for L in sorted(lab.dropna().unique()):
    m = lab == L
    print(f"{L:<14} {m.sum() / named.sum():>6.1%} {int(m.sum()):>6}"
          f" {r[m].std() * math.sqrt(ANN):>12.1%}")

# The look-ahead alternative: cut points from thirds of the whole history
lo_all, hi_all = v.quantile(1 / 3), v.quantile(2 / 3)
band_all = np.where(v <= lo_all, "calm", np.where(v >= hi_all, "stormy", "normal"))
b_all = pd.Series(band_all, index=r.index)[named]
diff = b_all != pd.Series(band, index=r.index)[named]
print(f"\nMonths whose vol band changes with full-history thirds: {int(diff.sum())}"
      f" ({diff.mean():.0%})")

# engine2.js applyCalendar: per-calendar values laid over the default (365-day)
base = dict(ann=365, rv=30, mo=30, ma=200, ma2=50, slope=20, warm=220)
cal = {"default(365)": {},
       "trading": dict(ann=252, rv=21, mo=21),
       "monthly": dict(ann=12, rv=6, mo=1, ma=12, ma2=3, slope=3, warm=14)}
print("\ncalendar      " + " ".join(f"{k:>5}" for k in base))
for name, upd in cal.items():
    row = {**base, **upd}
    print(f"{name:<12}" + " ".join(f"{row[k]:>5}" for k in base))
