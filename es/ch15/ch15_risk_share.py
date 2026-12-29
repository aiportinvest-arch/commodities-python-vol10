"""Capítulo 15: la aritmética frente a una casilla en cero. Supuestos, sin datos.

Volatilidad = raíz(w'Sw); parte de la casilla en el riesgo = w_i (Sw)_i / w'Sw.
La segunda parte adapta maxCryptoWeight de la pantalla de objetivo de volatilidad.
"""
import math

def port(w, vols, corr):
    n = len(w)
    cov = [[vols[i] * vols[j] * corr[i][j] for j in range(n)] for i in range(n)]
    s = [sum(w[j] * cov[i][j] for j in range(n)) for i in range(n)]
    var = sum(w[i] * s[i] for i in range(n))
    return math.sqrt(var), [w[i] * s[i] / var for i in range(n)]

def two(slot_vol, rho, w, rest_vol=0.12):
    """Cartera del resto (12% de volatilidad) y una casilla."""
    return port([1 - w, w], [rest_vol, slot_vol], [[1, rho], [rho, 1]])

print("casilla          vol  corr peso   | vol. cartera     parte del riesgo")
cases = [("ninguna (base)", 0.15, 0.2, 0.00), ("tipo oro", 0.15, 0.2, 0.05),
         ("tipo oro", 0.15, 0.2, 0.10), ("tipo petróleo", 0.60, 0.3, 0.05),
         ("tipo petróleo", 0.60, 0.3, 0.10), ("tipo petróleo", 0.60, 0.0, 0.05),
         ("tipo petróleo", 0.60, 0.6, 0.05), ("vol. media", 0.30, 0.3, 0.05),
         ("tipo oro", 0.15, 0.3, 0.05), ("tipo oro", 0.15, -0.2, 0.05)]
for name, sv, rho, w in cases:
    v, rc = two(sv, rho, w)
    pad = " " * (15 - len(name))
    print(f"{name}{pad} {sv:4.0%} {rho:5.1f} {w:6.0%} | {v:13.2%} {rc[1]:10.1%}")

print("\nPeso que da 5% del riesgo (tipo petróleo, 60%, corr 0.3): bisección")
lo, hi = 0.0, 0.10
for _ in range(60):
    mid = (lo + hi) / 2
    if two(0.60, 0.3, mid)[1][1] < 0.05: lo = mid
    else: hi = mid
print(f"peso {lo:.2%} -> parte del riesgo {two(0.60, 0.3, lo)[1][1]:.2%}")

# volatility-target screen: largest asset weight c, stock/bond ratio fixed, at target
def weight_for(c, a):
    w = [c, (1 - c) * a["ss"], (1 - c) * (1 - a["ss"])]
    corr = [[1, a["ccs"], a["ccb"]], [a["ccs"], 1, a["csb"]], [a["ccb"], a["csb"], 1]]
    return port(w, [a["cv"], a["sv"], a["bv"]], corr)

def max_weight(a, cap=1.0):
    best, bv = 0.0, float("inf")
    for i in range(int(cap * 1000) + 1):
        v = weight_for(i / 1000, a)[0]
        if v < bv: bv, best = v, i / 1000
    if bv > a["target"]: return None
    if weight_for(cap, a)[0] <= a["target"]: return cap
    lo, hi = best, cap
    for _ in range(60):
        m = (lo + hi) / 2
        if weight_for(m, a)[0] <= a["target"]: lo = m
        else: hi = m
    return lo

screen = dict(target=0.12, cv=0.28, sv=0.16, bv=0.06, ss=0.60,
              ccs=0.3, ccb=0.05, csb=0.1)       # valores de pantalla, activo con vol. 28%
c = max_weight(screen)
print("\nPantalla de objetivo de vol. por defecto (objetivo 12%, activo con 28%)")
print(f"peso máximo {c:.1%}, sin el activo {weight_for(0, screen)[0]:.1%}, "
      f"parte del riesgo ahí {weight_for(c, screen)[1][0]:.0%}")
for x in (0, 0.03, 0.05, 0.10, 0.20):
    v, rc = weight_for(x, screen)
    print(f"  peso del activo {x:4.0%}  vol. {v:5.1%}  riesgo {rc[0]:4.0%}")
