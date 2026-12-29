"""Ch 8: how much a few big days dominate a window volatility (synthetic data).

Make a 300-day path moving 3.5% a day and put log returns of +62%, -30%, +25%
on three days about 30 days before the end. As in the derive_etf risk table,
volatility = std of the last n log returns x sqrt(252), for 21, 63, 252 days.
Synthetic data: the numbers show the method, not real energy series.
"""
import numpy as np

rng = np.random.default_rng(8)
r = rng.normal(0.0, 0.035, 300)
BIG = {222: 0.62, 223: -0.30, 226: 0.25}   # 0-based positions, 77~74 days from end
for i, x in BIG.items():
    r[i + 50] = x                          # moved to about 30 days before the end
ANN = 252


def vol(x, n):
    w = x[-n:]
    return float(w.std(ddof=1) * np.sqrt(ANN))


print("window (days)   annualized volatility")
for n in (21, 63, 252):
    print(f"{n:>9}   {vol(r, n):9.0%}")

w = r[-252:]
dev2 = (w - w.mean()) ** 2
share = dev2 / dev2.sum()
top = np.argsort(share)[::-1][:3]
print("\npos in window  daily log ret  share of 252-day variance")
for i in sorted(top):
    print(f"{i + 1:>9}   {w[i]:+11.1%}   {share[i]:14.1%}")

mask = np.ones(len(w), bool)
mask[top] = False
print(f"\n252-day vol without the 3 big days: {w[mask].std(ddof=1) * np.sqrt(ANN):.0%}")
print(f"share of the single biggest day: {share.max():.1%}")

# find when the same three days leave the 21-day window
first_big = len(r) - 1 - max(BIG) - 50
print(f"last big day is {first_big} days back: outside 21-day, inside 63-day window")

# vary the window length: how many big days are inside, and the volatility
print("\nwindow  big days inside   vol")
for n in (21, 42, 63, 126, 252):
    inside = sum(1 for i in BIG if i + 50 >= len(r) - n)
    print(f"{n:>6}   {inside:>14}   {vol(r, n):6.0%}")
