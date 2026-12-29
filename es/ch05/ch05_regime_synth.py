"""Capítulo 5: etiquetas de régimen con datos mensuales (sintético).
La regla de régimen de derive_etf.py con ventanas mensuales, sobre una serie sintética.
  volatilidad: desv. móvil de 12 meses x sqrt(12)
  cortes: cuantiles 1/3 y 2/3 de la ventana expansiva (al menos 36 meses)
  tendencia: en alza si el índice supera su media de 12 meses; si no, en baja
También imprime los valores que applyCalendar del motor cambia según el calendario.
Todas las cifras son sintéticas.
"""
import math

import numpy as np
import pandas as pd

rng = np.random.default_rng(5)
N, ANN, W3, WY, MAW = 420, 12, 12, 36, 12
# Rendimientos mensuales cuya volatilidad varía despacio entre 6% y 24% anual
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
print(f"meses con etiqueta {int(named.sum())} / {N}, primera etiqueta {lab.dropna().index[0]}")
print("régimen        parte   meses   vol. anual.")
for L in sorted(lab.dropna().unique()):
    m = lab == L
    print(f"{L:<14} {m.sum() / named.sum():>6.1%} {int(m.sum()):>6}"
          f" {r[m].std() * math.sqrt(ANN):>12.1%}")

# Alternativa con anticipación: cortes con tercios de toda la historia
lo_all, hi_all = v.quantile(1 / 3), v.quantile(2 / 3)
band_all = np.where(v <= lo_all, "calm", np.where(v >= hi_all, "stormy", "normal"))
b_all = pd.Series(band_all, index=r.index)[named]
diff = b_all != pd.Series(band, index=r.index)[named]
print(f"\nMeses cuya banda cambia con tercios de toda la historia: {int(diff.sum())}"
      f" ({diff.mean():.0%})")

# applyCalendar de engine2.js: valores por calendario sobre el predeterminado (365 días)
base = dict(ann=365, rv=30, mo=30, ma=200, ma2=50, slope=20, warm=220)
cal = {"inicial(365)": {},
       "trading": dict(ann=252, rv=21, mo=21),
       "monthly": dict(ann=12, rv=6, mo=1, ma=12, ma2=3, slope=3, warm=14)}
print("\ncalendario    " + " ".join(f"{k:>5}" for k in base))
for name, upd in cal.items():
    row = {**base, **upd}
    print(f"{name:<12}" + " ".join(f"{row[k]:>5}" for k in base))
