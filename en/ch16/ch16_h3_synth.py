"""Chapter 16: run the verdict procedure of registered H3 on synthetic data (not real).

H3: one point a week (last trading day). Expanding terciles of the reference series'
63-day volatility give calm, normal, stormy. Success if mean(C | stormy) > mean(C | calm),
C = mean pairwise 63-day correlation (at least 10 weeks per class, a tie fails).
"""
import numpy as np, pandas as pd

N_ASSET, DAYS, W3, WY = 5, 1500, 63, 252

def make(seed, linked):
    """Synthetic series; common-factor weight rises in storms if linked, else constant."""
    g = np.random.default_rng(seed)
    storm = np.zeros(DAYS, bool); s = False
    for t in range(DAYS):
        if g.random() < 1 / 90: s = not s
        storm[t] = s
    sd = np.where(storm, 0.025, 0.010)
    beta = np.where(storm, 0.8, 0.4) if linked else np.full(DAYS, 0.6)
    f = g.normal(0, 1, DAYS)
    e = g.normal(0, 1, (DAYS, N_ASSET))
    r = sd[:, None] * (beta[:, None] * f[:, None] + np.sqrt(1 - beta[:, None] ** 2) * e)
    return pd.DataFrame(r, index=pd.bdate_range("2020-01-01", periods=DAYS))

def h3(r):
    v = r[0].rolling(W3).std() * np.sqrt(252)            # reference = first column
    lo, hi = v.expanding(WY).quantile(1 / 3), v.expanding(WY).quantile(2 / 3)
    cls = pd.Series(np.where(v <= lo, "calm", np.where(v >= hi, "stormy", "normal")),
                    index=r.index).where(lo.notna())
    pairs = [(i, j) for i in range(N_ASSET) for j in range(i + 1, N_ASSET)]
    C = pd.concat([r[i].rolling(W3, min_periods=int(W3 * 0.9)).corr(r[j])
                   for i, j in pairs], axis=1).mean(axis=1)
    wk = r.index.to_series().groupby(r.index.to_period("W")).last().values
    tab = pd.DataFrame({"cls": cls.reindex(wk), "C": C.reindex(wk)}).dropna()
    m = tab.groupby("cls")["C"].agg(["count", "mean"])
    ok = all(m.loc[k, "count"] >= 10 for k in ("calm", "stormy") if k in m.index)
    win = ok and m.loc["stormy", "mean"] > m.loc["calm", "mean"]
    return m, ok, win

m, ok, win = h3(make(16, linked=True))
print("One trial (5 series, 1,500 days, common factor stronger in storms)")
for k in ("calm", "normal", "stormy"):
    print(f"  {k:7} weeks {int(m.loc[k, 'count']):3d}  corr {m.loc[k, 'mean']:.2f}")
print(f"  10+ weeks per class: {ok}  ->  verdict: {'success' if win else 'failure'}")

print("\nShare of successes over 100 runs (only the seed changes)")
for linked, name in ((True, "effect (0.8 in storms)"), (False, "no effect (always 0.6)")):
    wins = [h3(make(s, linked))[2] for s in range(100)]
    print(f"  {name:30} success {np.mean(wins):5.1%}")
