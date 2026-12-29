"""Chapter 2, try it: turn two synthetic series into an index, then treat one path
as daily data and as 'every 21st day' monthly data (synthetic, numpy)."""
import numpy as np

rng = np.random.default_rng(11)
N = 1260                                    # 5 years of trading days
lr_a = rng.normal(0.0001, 0.012, N)        # synthetic log returns
lr_b = rng.standard_t(4, N) * 0.011 + 0.0002
a = 85000.0 * np.exp(np.concatenate([[0], np.cumsum(lr_a)]))
b = 12.5 * np.exp(np.concatenate([[0], np.cumsum(lr_b)]))

print("[1] Two series at different levels and their index (first value = 100)")
for name, s in (("A (high level)", a), ("B (low level)", b)):
    idx = s / s[0] * 100
    print(f"  {name:14s} first {s[0]:>10,.2f}  last {s[-1]:>10,.2f}"
          f"  index {idx[-1]:6.1f}")


def risk(c, ann, w30, w90, wy):
    """Part of the derive_etf.py risk table, same formulas (std x sqrt(ann))."""
    r = np.diff(np.log(c))
    simple = np.expm1(r)
    vol = lambda n: r[-n:].std(ddof=1) * np.sqrt(ann) if len(r) >= n else None
    q95 = np.quantile(simple, 0.05)
    peak = np.maximum.accumulate(c)
    return {"vol30": vol(w30), "vol90": vol(w90), "vol365": vol(wy),
            "mdd": (c / peak - 1).min(), "cur_dd": c[-1] / c.max() - 1,
            "var95": q95, "cvar95": simple[simple <= q95].mean(),
            "worst": simple.min(), "n": len(c)}


daily = risk(b, 252, 21, 63, 252)
monthly = risk(b[::21], 12, 6, 12, 36)     # one point per 21 days = monthly stand-in
print("[2] Same path B, same key names, different windows")
keys = ["n", "vol30", "vol90", "vol365", "mdd", "cur_dd", "var95", "cvar95", "worst"]
print("  " + " ".join(f"{k:>7s}" for k in keys))
for name, row in (("daily", daily), ("monthly", monthly)):
    cells = [f"{row['n']:7d}"] + [f"{row[k] * 100:6.1f}%" for k in keys[1:]]
    print(f"{name} " + " ".join(cells))


def episodes(close, k=3):
    """Same rule as derive_etf.py episodes (one run below zero = one episode)."""
    dd = close / np.maximum.accumulate(close) - 1
    eps, i, n = [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append({"depth": dd[t], "to_trough": t - s,
                        "recovery": (j - t) if j < n else None,
                        "under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    return sorted(eps, key=lambda e: e["depth"])[:k]


print("[3] B daily data, top 3 drawdown episodes (in trading days)")
for rk, e in enumerate(episodes(b), 1):
    rec = e["recovery"] if e["recovery"] is not None else "not yet"
    print(f"  {rk}  depth {e['depth'] * 100:6.1f}%  to trough {e['to_trough']:4d}"
          f"  to recover {rec!s:>7}  under {e['under']:4d}")

print("[4] Rise needed to win back a fall = 1/(1+depth) - 1")
for d in (-0.10, -0.20, -0.39, -0.50, -0.67, -0.84, -0.94):
    print(f"  {d * 100:5.0f}% -> +{(1 / (1 + d) - 1) * 100:7.0f}%")
