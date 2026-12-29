"""Ch 9: survey (monthly) averages and month-end values show risk differently.

Make three grain-like daily paths over 37 years (252 x 37). From the same paths
take two monthly series: the month-end value and the monthly average (like the
price farmers received in a month). Compare volatility, drawdown, correlation,
and rough vs calm months. Synthetic data: it shows the method, not real grain.
"""
import numpy as np

rng = np.random.default_rng(9)
M, YEARS = 21, 37
N = 252 * YEARS
names = ["cornlike", "soylike", "whtlike"]
# base vol 16%, corr 0.45. Three years in ten are 'rough' (vol 2.5x, corr 0.75)
base = np.array([0.16, 0.16, 0.16]) / np.sqrt(252)
calm = np.full((3, 3), 0.45) + np.eye(3) * 0.55
rough = np.full((3, 3), 0.75) + np.eye(3) * 0.25
r = np.empty((N, 3))
rough_day = np.zeros(N, bool)
for y in range(YEARS):
    sl = slice(y * 252, (y + 1) * 252)
    is_rough = y % 10 in (3, 6, 8)
    cov = (rough if is_rough else calm) * np.outer(base, base) * (6.25 if is_rough else 1)
    r[sl] = rng.multivariate_normal([0.0001] * 3, cov, size=252)
    rough_day[sl] = is_rough
px = 100 * np.exp(np.cumsum(r, axis=0))

end = px[M - 1::M]                              # month-end value
avg = px.reshape(-1, M, 3).mean(axis=1)         # monthly average (survey-like)


def stats(x):
    lr = np.diff(np.log(x), axis=0)
    vol = lr.std(axis=0, ddof=1) * np.sqrt(12)
    mdd = (x / np.maximum.accumulate(x, axis=0) - 1).min(axis=0)
    return lr, vol, mdd


lr_e, v_e, d_e = stats(end)
lr_a, v_a, d_a = stats(avg)
print("series    end-vol     avg-vol     end-MDD   avg-MDD")
for i, n in enumerate(names):
    print(f"{n:<8}{v_e[i]:10.1%}{v_a[i]:12.1%}{d_e[i]:10.1%}{d_a[i]:10.1%}")

rough_m = rough_day.reshape(-1, M).all(axis=1)[1:]
print(f"\nmonths {len(lr_a)}, rough {rough_m.sum()}, calm {(~rough_m).sum()}")
print("pair (mthly avg)      all      calm    rough")
for i, j in ((0, 1), (0, 2), (1, 2)):
    c_all = np.corrcoef(lr_a[:, i], lr_a[:, j])[0, 1]
    c_q = np.corrcoef(lr_a[~rough_m, i], lr_a[~rough_m, j])[0, 1]
    c_r = np.corrcoef(lr_a[rough_m, i], lr_a[rough_m, j])[0, 1]
    print(f"{names[i]}-{names[j]:<6}{c_all:7.2f}{c_q:10.2f}{c_r:9.2f}")

# neighbouring monthly averages share information, so autocorrelation appears
ac = [np.corrcoef(x[:-1, 0], x[1:, 0])[0, 1] for x in (lr_e, lr_a)]
print(f"\ncornlike lag-1 autocorrelation: month-end {ac[0]:.2f}, average {ac[1]:.2f}")
