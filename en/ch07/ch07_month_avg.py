"""Ch 7: monthly averages show shallower drawdown and volatility than daily data

Synthetic data. Make 20-year daily paths shaped like gold and silver (252 x 20),
and take the average of each month (21 trading days) as the 'monthly average'.
The numbers show the method only; they are not real metal values.
"""
import numpy as np

rng = np.random.default_rng(7)
DAYS, M = 252 * 20, 21
# daily volatility 16% and 28%, daily return correlation 0.8 (made-up values)
vol = np.array([0.16, 0.28]) / np.sqrt(252)
cov = np.array([[1, 0.8], [0.8, 1]]) * np.outer(vol, vol)
r = rng.multivariate_normal([0.0002, 0.0002], cov, size=DAYS)
# plant one long decline in the middle (4 years at -0.06% a day on average)
r[1500:2500] -= 0.0006
px = 100 * np.exp(np.cumsum(r, axis=0))


def mdd(x):
    return float((x / np.maximum.accumulate(x) - 1).min())


def ann_vol(x, per_year):
    lr = np.diff(np.log(x))
    return float(lr.std(ddof=1) * np.sqrt(per_year))


def months_under(x):
    """Months from the peak before the deepest low to recovery (None if not yet)."""
    dd = x / np.maximum.accumulate(x) - 1
    t = int(np.argmin(dd))
    s = int(np.argmax(x[: t + 1]))
    after = np.nonzero(x[t:] >= x[s])[0]
    return (t + int(after[0]) - s) if len(after) else None


names = ["Gold syn", "Silv syn"]
print("series    dailyMDD  mthly-MDD  daily-vol  mthly-vol  under(months)")
for c, nm in enumerate(names):
    d = px[:, c]
    mavg = d.reshape(-1, M).mean(axis=1)      # 21-day average for one month
    print(f"{nm:<8} {mdd(d):7.1%} {mdd(mavg):9.1%} "
          f"{ann_vol(d, 252):8.1%} {ann_vol(mavg, 12):10.1%}"
          f"  {months_under(mavg)}")

lr = np.diff(np.log(px.reshape(-1, M, 2).mean(axis=1)), axis=0)
print(f"\nmonthly-average return corr (gold, silver): {np.corrcoef(lr.T)[0, 1]:.2f}")
need = [0.21, 0.39, 0.67, 0.84]
print("rise needed to recover: " + ", ".join(
    f"-{x:.0%} -> +{1 / (1 - x) - 1:.0%}" for x in need))
