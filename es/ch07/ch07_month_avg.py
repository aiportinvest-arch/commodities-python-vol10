"""Cap. 7: el promedio mensual muestra caída y volatilidad menores que el diario

Datos sintéticos. Crea trayectorias diarias de 20 años parecidas al oro y la
plata (252 x 20) y toma el promedio de cada mes (21 días) como 'promedio mensual'.
Las cifras solo muestran el método; no son valores reales de metales.
"""
import numpy as np

rng = np.random.default_rng(7)
DAYS, M = 252 * 20, 21
# volatilidad diaria 16% y 28%, correlación diaria 0.8 (valores inventados)
vol = np.array([0.16, 0.28]) / np.sqrt(252)
cov = np.array([[1, 0.8], [0.8, 1]]) * np.outer(vol, vol)
r = rng.multivariate_normal([0.0002, 0.0002], cov, size=DAYS)
# insertar una caída larga a la mitad (4 años a -0.06% diario en promedio)
r[1500:2500] -= 0.0006
px = 100 * np.exp(np.cumsum(r, axis=0))


def mdd(x):
    return float((x / np.maximum.accumulate(x) - 1).min())


def ann_vol(x, per_year):
    lr = np.diff(np.log(x))
    return float(lr.std(ddof=1) * np.sqrt(per_year))


def months_under(x):
    """Meses desde el máximo previo al mínimo más hondo hasta recuperarse (o None)."""
    dd = x / np.maximum.accumulate(x) - 1
    t = int(np.argmin(dd))
    s = int(np.argmax(x[: t + 1]))
    after = np.nonzero(x[t:] >= x[s])[0]
    return (t + int(after[0]) - s) if len(after) else None


names = ["Oro sint", "Plata sin"]
print("serie     caída-d  caída-men  vol-diaria  vol-mens.  bajo agua(meses)")
for c, nm in enumerate(names):
    d = px[:, c]
    mavg = d.reshape(-1, M).mean(axis=1)      # promedio de 21 días para un mes
    print(f"{nm:<8} {mdd(d):7.1%} {mdd(mavg):9.1%} "
          f"{ann_vol(d, 252):8.1%} {ann_vol(mavg, 12):10.1%}"
          f"  {months_under(mavg)}")

lr = np.diff(np.log(px.reshape(-1, M, 2).mean(axis=1)), axis=0)
print(f"\ncorr. de rend. del promedio mensual (oro, plata): {np.corrcoef(lr.T)[0, 1]:.2f}")
need = [0.21, 0.39, 0.67, 0.84]
print("alza necesaria para recuperar: " + ", ".join(
    f"-{x:.0%} -> +{1 / (1 - x) - 1:.0%}" for x in need))
