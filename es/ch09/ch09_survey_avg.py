"""Cap. 9: el promedio mensual y el valor de fin de mes muestran riesgo distinto.

Tres trayectorias diarias tipo grano de 37 años (252 x 37). De ellas salen dos
series mensuales: valor de fin de mes y promedio del mes (como el precio que
recibe el agricultor). Compara volatilidad, caída, correlación y meses duros o
tranquilos. Datos sintéticos: muestran el método, no granos reales.
"""
import numpy as np

rng = np.random.default_rng(9)
M, YEARS = 21, 37
N = 252 * YEARS
names = ["tipomaíz", "tiposoja", "tipotrigo"]
# vol. base 16%, corr. 0.45. Tres de cada diez años son 'duros' (vol. 2.5x, corr. 0.75)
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

end = px[M - 1::M]                              # valor de fin de mes
avg = px.reshape(-1, M, 3).mean(axis=1)         # promedio mensual (tipo encuesta)


def stats(x):
    lr = np.diff(np.log(x), axis=0)
    vol = lr.std(axis=0, ddof=1) * np.sqrt(12)
    mdd = (x / np.maximum.accumulate(x, axis=0) - 1).min(axis=0)
    return lr, vol, mdd


lr_e, v_e, d_e = stats(end)
lr_a, v_a, d_a = stats(avg)
print("serie      vol-fin    vol-prom   caída-fin caída-prom")
for i, n in enumerate(names):
    print(f"{n:<9}{v_e[i]:9.1%}{v_a[i]:12.1%}{d_e[i]:10.1%}{d_a[i]:10.1%}")

rough_m = rough_day.reshape(-1, M).all(axis=1)[1:]
print(f"\nmeses {len(lr_a)}, duros {rough_m.sum()}, tranquilos {(~rough_m).sum()}")
print("par (prom. mensual)   todos  tranq.  duros")
for i, j in ((0, 1), (0, 2), (1, 2)):
    c_all = np.corrcoef(lr_a[:, i], lr_a[:, j])[0, 1]
    c_q = np.corrcoef(lr_a[~rough_m, i], lr_a[~rough_m, j])[0, 1]
    c_r = np.corrcoef(lr_a[rough_m, i], lr_a[rough_m, j])[0, 1]
    print(f"{names[i] + '-' + names[j]:<20}{c_all:7.2f}{c_q:8.2f}{c_r:7.2f}")

# promedios vecinos comparten información, así surge autocorrelación
ac = [np.corrcoef(x[:-1, 0], x[1:, 0])[0, 1] for x in (lr_e, lr_a)]
print(f"\nautocorr. de rezago 1, tipomaíz: fin de mes {ac[0]:.2f}, promedio {ac[1]:.2f}")
