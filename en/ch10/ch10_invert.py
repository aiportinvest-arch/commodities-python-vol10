"""Ch 10: what changes when a rate is inverted, and why the basket is quiet (synthetic).

1) invert a few dollar-per-euro values with 1/x; compare simple and log returns.
2) turn the dollar's biggest falls into the other currency's rise, 1/(1+d) - 1.
3) mix a common dollar part and per-currency parts into eight currency pairs and
   compare each pair's volatility with that of the equal-weight basket.
Synthetic data: the numbers show the method, not real exchange rates.
"""
import numpy as np

eur = np.array([1.10, 1.12, 1.08, 1.05])          # dollars per unit (made up)
inv = 1.0 / eur                                   # units per dollar
print("day    raw simple    inverted      raw log    inv. log")
for t in range(1, len(eur)):
    s0, s1 = eur[t] / eur[t - 1] - 1, inv[t] / inv[t - 1] - 1
    l0, l1 = np.log(eur[t] / eur[t - 1]), np.log(inv[t] / inv[t - 1])
    print(f"{t:>2}  {s0:+10.2%}  {s1:+12.2%}  {l0:+9.4f}  {l1:+10.4f}")
print("Log returns keep their size and flip sign. Simple returns change size too.")

print("\ndollar fall  rise on the other side")
for d in (-0.10, -0.194, -0.483, -0.539, -0.789, -0.831):
    print(f"{d:+10.1%}  {1 / (1 + d) - 1:+14.0%}")
up_down = 1.10 * 0.90
print(f"up 10% then down 10%: {up_down:.2f} times")

rng = np.random.default_rng(10)
N, K = 252 * 10, 8
common = rng.normal(0, 0.035 / np.sqrt(252), N)        # common dollar part (3.5% a year)
own = rng.normal(0, 0.09 / np.sqrt(252), (N, K))       # own part (9% a year)
pairs = common[:, None] + own                          # daily log ret, up = dollar up
vol = pairs.std(axis=0, ddof=1) * np.sqrt(252)
basket = pairs.mean(axis=1)                            # equal-weight basket
vb = basket.std(ddof=1) * np.sqrt(252)
print(f"\nvolatility of {K} pairs: min {vol.min():.1%}, median {np.median(vol):.1%}, "
      f"max {vol.max():.1%}")
print(f"equal-weight basket volatility: {vb:.1%}")
c = np.corrcoef(pairs.T)
avg = c[np.triu_indices(K, 1)].mean()
print(f"average pair correlation: {avg:.2f}")
cb = [np.corrcoef(pairs[:, i], basket)[0, 1] for i in range(K)]
print(f"pair vs basket correlation: {min(cb):.2f} ~ {max(cb):.2f}")
theory = np.sqrt(0.035 ** 2 + 0.09 ** 2 / K)
print(f"theory sqrt(common^2 + own^2 / {K}) = {theory:.1%}")
