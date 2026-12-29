"""Capítulo 6: dependencia de la trayectoria en fondos de reinicio diario (apalancados e
inversos), sintético. El rendimiento simple diario r del subyacente por L se compone día a día.
Sin comisiones, costos de renovación ni de financiamiento. Todas las cifras son sintéticas.
"""
import numpy as np


def grow(daily):
    """Lista de rendimientos diarios -> trayectoria de valor que empieza en 1."""
    return np.concatenate([[1.0], np.cumprod(1 + np.asarray(daily))])


def stats(path, ann=252):
    r = path[1:] / path[:-1] - 1
    mdd = (path / np.maximum.accumulate(path) - 1).min()
    return r.std(ddof=1) * np.sqrt(ann), mdd, path[-1] - 1


# 1) Ejemplos de dos días: sube y baja, y movimientos en un sentido
print("dos días        1x      2x     -1x     -2x")
for name, days in (("+10%, -10%", [0.10, -0.10]), ("+10%, +10%", [0.10, 0.10]),
                   ("-10%, -10%", [-0.10, -0.10])):
    out = [grow(L * np.array(days))[-1] - 1 for L in (1, 2, -1, -2)]
    print(f"{name:<12}" + "".join(f"{x:>8.1%}" for x in out))

# 2) Trayectoria sintética de 4 años (1,008 días): volatilidad 10% anual, alza suave
rng = np.random.default_rng(6)
r = rng.normal(0.0005, 0.10 / np.sqrt(252), 1008)
print("\nestructura    vol. an.  caída máx total 4 años")
res = {}
for name, L in (("1x", 1), ("2x apalanc.", 2), ("-1x inverso", -1),
                ("-2x inverso", -2)):
    res[L] = stats(grow(L * r))
    v, mdd, tot = res[L]
    print(f"{name:<12} {v:>7.1%} {mdd:>9.1%} {tot:>9.1%}")

# 3) Distancia al múltiplo: la volatilidad es |L|x; la caída y el total, no
print("\nMúltiplo de 1x: volatilidad / caída máxima / total a 4 años")
for L in (2, -1, -2):
    print(f"  L={L:>2}: {res[L][0] / res[1][0]:.2f} / {res[L][1] / res[1][1]:.2f}"
          f" / {res[L][2] / res[1][2]:+.2f}")

# 4) Cuánto yerra 'total a 4 años del subyacente x L' en la misma trayectoria
base_tot = res[1][2]
for L in (2, -1, -2):
    print(f"  L={L:>2}: estimación por múltiplo simple {L * base_tot:+.1%},"
          f" real {res[L][2]:+.1%}")
