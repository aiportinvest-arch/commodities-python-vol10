"""Capítulo 4: cambie la ventana y cambia el ranking de riesgo (datos sintéticos).
Cinco series de rendimientos logarítmicos diarios; la volatilidad de 21, 63 y 252 días se anualiza
y se ordena, como la tabla de riesgo del sitio. La correlación usa 63 y 252 días y deja
vacía una celda con menos de 80% de observaciones (misma regla que corr.json del sitio).
Todas las cifras son sintéticas, no datos reales de mercado.
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(4)
N, ANN = 600, 252
idx = pd.bdate_range("2024-01-01", periods=N)

# Un factor común más ruido propio: oro, plata y cobre comparten el factor
common = rng.normal(0, 0.012, N)
spec = {"GOLD": (0.6, 0.006), "SILVER": (0.9, 0.011), "COPPER": (0.5, 0.011),
        "WTI": (0.0, 0.017), "CORN": (0.1, 0.017)}
rets = pd.DataFrame({k: b * common + rng.normal(0, s, N)
                     for k, (b, s) in spec.items()}, index=idx)
# El petróleo se agita (oscilaciones 4x) solo entre 80 y 40 días antes del final
rets.iloc[N - 80:N - 40, rets.columns.get_loc("WTI")] *= 4.0
# Una serie listada hace 40 días de negociación: sin observaciones antes
rets["NEW"] = 0.8 * common + rng.normal(0, 0.010, N)
rets.iloc[:N - 40, rets.columns.get_loc("NEW")] = np.nan


def vol(r, n):
    """Desv. de las últimas n observaciones x sqrt(252). None si hay menos de n."""
    x = r.dropna().iloc[-n:]
    return x.std() * np.sqrt(ANN) if len(x) >= n else None


print("Ranking de volatilidad por ventana (mayor primero, anualizada)")
for n in (21, 63, 252):
    v = {k: vol(rets[k], n) for k in spec}
    order = sorted(v, key=v.get, reverse=True)
    print(f"  {n:>3} días:", " > ".join(f"{k} {v[k]:.0%}" for k in order))
print("  NEW, volatilidad de 252 días:", vol(rets["NEW"], 252))


def corr_matrix(n, cols):
    """cm() de derive_etf.py del sitio: últimas n filas, mínimo int(n*0.8) obs."""
    return rets[cols].iloc[-n:].corr(min_periods=int(n * 0.8))


cols = list(spec) + ["NEW"]
for n in (63, 252):
    m = corr_matrix(n, cols)
    print(f"\nMatriz de correlación de {n} días (tres primeras filas, mín. obs {int(n * 0.8)})")
    print(m.iloc[:3].round(2).to_string())

m63, m252 = corr_matrix(63, cols), corr_matrix(252, cols)
for a, b in (("GOLD", "SILVER"), ("GOLD", "COPPER")):
    print(f"{a}-{b}: 63d {m63.loc[a, b]:.2f}, 252d {m252.loc[a, b]:.2f}")

# Curva bajo el agua semanal: solo el último día de negociación de cada semana
wk = idx.to_series().groupby(idx.to_period("W")).last().values
level = np.exp(rets["WTI"].cumsum())
uw = (level / level.cummax() - 1).reindex(pd.DatetimeIndex(wk))
print(f"\nPuntos de la curva bajo el agua de WTI {len(uw)}, peor semana {uw.min():.1%}")
