"""Chapter 4: change the window and the risk ranking changes (synthetic data).
Five series of daily log returns; volatility over 21, 63 and 252 days is annualized
and ranked, like the site's risk table. Correlation uses 63 and 252 days and leaves
a cell blank with under 80% of observations (same rule as the site's corr.json).
All numbers are synthetic, not real market data.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
N, ANN = 600, 252
idx = pd.bdate_range("2024-01-01", periods=N)

# One common factor plus own noise: gold, silver and copper share the factor
common = rng.normal(0, 0.012, N)
spec = {"GOLD": (0.6, 0.006), "SILVER": (0.9, 0.011), "COPPER": (0.5, 0.011),
        "WTI": (0.0, 0.017), "CORN": (0.1, 0.017)}
rets = pd.DataFrame({k: b * common + rng.normal(0, s, N)
                     for k, (b, s) in spec.items()}, index=idx)
# Oil is rough (4x daily swings) only from 80 to 40 trading days before the end
rets.iloc[N - 80:N - 40, rets.columns.get_loc("WTI")] *= 4.0
# A series listed 40 trading days ago: no observations before that
rets["NEW"] = 0.8 * common + rng.normal(0, 0.010, N)
rets.iloc[:N - 40, rets.columns.get_loc("NEW")] = np.nan


def vol(r, n):
    """Std of the last n observations x sqrt(252). None with fewer than n."""
    x = r.dropna().iloc[-n:]
    return x.std() * np.sqrt(ANN) if len(x) >= n else None


print("Volatility ranking by window (highest first, annualized)")
for n in (21, 63, 252):
    v = {k: vol(rets[k], n) for k in spec}
    order = sorted(v, key=v.get, reverse=True)
    print(f"  {n:>3} days:", " > ".join(f"{k} {v[k]:.0%}" for k in order))
print("  NEW, 252-day volatility:", vol(rets["NEW"], 252))


def corr_matrix(n, cols):
    """cm() in the site's derive_etf.py: last n rows, minimum int(n*0.8) obs."""
    return rets[cols].iloc[-n:].corr(min_periods=int(n * 0.8))


cols = list(spec) + ["NEW"]
for n in (63, 252):
    m = corr_matrix(n, cols)
    print(f"\n{n}-day correlation matrix (first three rows, min obs {int(n * 0.8)})")
    print(m.iloc[:3].round(2).to_string())

m63, m252 = corr_matrix(63, cols), corr_matrix(252, cols)
for a, b in (("GOLD", "SILVER"), ("GOLD", "COPPER")):
    print(f"{a}-{b}: 63d {m63.loc[a, b]:.2f}, 252d {m252.loc[a, b]:.2f}")

# Weekly underwater curve: keep only the last trading day of each week
wk = idx.to_series().groupby(idx.to_period("W")).last().values
level = np.exp(rets["WTI"].cumsum())
uw = (level / level.cummax() - 1).reindex(pd.DatetimeIndex(wk))
print(f"\nWTI underwater curve points {len(uw)}, deepest week {uw.min():.1%}")
