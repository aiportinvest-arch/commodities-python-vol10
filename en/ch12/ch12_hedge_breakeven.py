"""Ch 12: the hedge scenario formula (calc in app/fxhedge.html) in Python, and a
synthetic check that hedging can move volatility in either direction.
No site source needed. All numbers are assumptions and the data are synthetic.
"""
import numpy as np

def calc(A, Y, r, h, fx0, fx1):
    """Same as fxhedge.html lines 38-45. Unhedged = local return x FX; hedged = r-h."""
    fx_at = lambda y: fx0 * (fx1 / fx0) ** (y / Y)
    un = [A * (1 + r) ** y * fx_at(y) / fx0 for y in range(Y + 1)]
    he = [A * (1 + r - h) ** y for y in range(Y + 1)]
    be_fx = fx0 * ((1 + r - h) / (1 + r)) ** Y      # end rate where both are equal
    return un, he, be_fx

A, Y, r, h, fx0 = 10_000_000, 5, 0.07, 0.005, 1350   # the screen's default inputs
print(f"[assumed] KRW {A:,}, {Y} years, local {r:.0%}/yr, hedge cost {h:.1%}/yr,"
      f" start rate {fx0}")
_, _, be = calc(A, Y, r, h, fx0, fx0)
print(f"break-even rate {be:,.0f} ({be / fx0 - 1:+.1%} from start)")
print("\nend rate change  unhedged end      hedged end        difference")
for c in (-0.2, -0.1, 0.0, 0.1, 0.2):
    un, he, _ = calc(A, Y, r, h, fx0, fx0 * (1 + c))
    print(f"{c:+5.0%} ({fx0 * (1 + c):5.0f}) {un[-1]:14,.0f} {he[-1]:14,.0f}"
          f" {un[-1] - he[-1]:+13,.0f}")

# -- synthetic: dollar gold monthly returns and won/dollar changes; vary correlation --
rng = np.random.default_rng(12)
T, vol_g, vol_fx = 240, 0.15 / np.sqrt(12), 0.10 / np.sqrt(12)
print(f"\n[synthetic {T} months] gold vol 15%, won/dollar 10%, hedge cost 1% a year")
print("corr      unhedged vol  hedged vol  unhedged-hedged")
for rho in (-0.6, -0.3, 0.0, 0.3):
    z = rng.standard_normal((T, 2))
    g = 0.005 + vol_g * z[:, 0]
    fx = vol_fx * (rho * z[:, 0] + np.sqrt(1 - rho ** 2) * z[:, 1])
    un = (1 + g) * (1 + fx) - 1            # unhedged return in won
    he = g - 0.01 / 12                     # hedged: no FX, pay the cost
    vu, vh = un.std() * np.sqrt(12), he.std() * np.sqrt(12)
    print(f"{rho:+11.1f} {vu:13.1%} {vh:12.1%} {(vu - vh) * 100:+10.1f} pt")

print("\ntheory: unhedged var ~ gold var + FX var + 2 x corr x both vols")
for rho in (-0.6, -0.3, 0.0, 0.3):
    v = np.sqrt(0.15 ** 2 + 0.10 ** 2 + 2 * rho * 0.15 * 0.10)
    print(f"corr {rho:+.1f}: unhedged {v:.1%}, hedged 15.0%")
print(f"unhedged is quieter when corr < -(FX vol)/(2 x gold vol)"
      f" = {-0.10 / (2 * 0.15):+.2f}")
