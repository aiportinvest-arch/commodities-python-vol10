"""Chapter 6: path dependence of daily-reset (leveraged, inverse) funds, synthetic.
The underlying daily simple return r times L is compounded day by day.
No fees, roll or funding costs. All numbers are synthetic.
"""
import numpy as np


def grow(daily):
    """Array of daily returns -> value path starting at 1."""
    return np.concatenate([[1.0], np.cumprod(1 + np.asarray(daily))])


def stats(path, ann=252):
    r = path[1:] / path[:-1] - 1
    mdd = (path / np.maximum.accumulate(path) - 1).min()
    return r.std(ddof=1) * np.sqrt(ann), mdd, path[-1] - 1


# 1) Two-day examples: up-and-down, and one-way moves
print("two-day path    1x      2x     -1x     -2x")
for name, days in (("+10%, -10%", [0.10, -0.10]), ("+10%, +10%", [0.10, 0.10]),
                   ("-10%, -10%", [-0.10, -0.10])):
    out = [grow(L * np.array(days))[-1] - 1 for L in (1, 2, -1, -2)]
    print(f"{name:<12}" + "".join(f"{x:>8.1%}" for x in out))

# 2) Synthetic 4-year (1,008-day) path: 10% annual volatility, mild rise
rng = np.random.default_rng(6)
r = rng.normal(0.0005, 0.10 / np.sqrt(252), 1008)
print("\nstructure     ann. vol  max dd    4-year total")
res = {}
for name, L in (("1x", 1), ("2x leveraged", 2), ("-1x inverse", -1),
                ("-2x inverse", -2)):
    res[L] = stats(grow(L * r))
    v, mdd, tot = res[L]
    print(f"{name:<10} {v:>9.1%} {mdd:>9.1%} {tot:>9.1%}")

# 3) Distance from the multiple: volatility is exactly |L|x, drawdown and total no
print("\nMultiple of 1x: volatility / max drawdown / 4-year total")
for L in (2, -1, -2):
    print(f"  L={L:>2}: {res[L][0] / res[1][0]:.2f} / {res[L][1] / res[1][1]:.2f}"
          f" / {res[L][2] / res[1][2]:+.2f}")

# 4) How wrong is '4-year total of the underlying x L' for the same path
base_tot = res[1][2]
for L in (2, -1, -2):
    print(f"  L={L:>2}: simple-multiple guess {L * base_tot:+.1%},"
          f" actual {res[L][2]:+.1%}")
