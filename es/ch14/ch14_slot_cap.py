"""Capítulo 14: topes de casilla y pesos de hoy a partir de la caída máxima y la
volatilidad reciente de las tablas de riesgo (risk.json).
Tope = límite de pérdida / |caída máxima| (un techo, no una asignación)
Peso de hoy = min(1, 10% / volatilidad reciente)
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch14/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = [("Metales (mensual)", "cm_metal_us"), ("Energía (diario)", "cm_energy_us"),
          ("Granos (mensual)", "cm_grain_us"), ("Divisas (diario)", "cm_fx_us")]
LIMITS = (0.02, 0.03, 0.05)

def cap(limit, mdd):
    return limit / abs(mdd)

rows = {}
for label, grp in GROUPS:
    risk = json.load(open(ROOT / "data" / grp / "risk.json", encoding="utf-8"))
    print(f"\n[{label}] al {risk['asof']}")
    print("serie        desde caída   | tope 2% 3%    5% | peso 10%")
    for k, a in risk["assets"].items():
        m, v = a["mdd"], a["vol365"]
        caps = " ".join(f"{cap(L, m):5.1%}" for L in LIMITS)
        print(f"{k:12} {a['first'][:4]} {m:8.1%} | {caps} | {min(1, 0.10 / v):5.0%}")
        rows[k] = a

# tope más bajo y más alto con el límite de 3%
c3 = {k: cap(0.03, a["mdd"]) for k, a in rows.items()}
lo, hi = min(c3, key=c3.get), max(c3, key=c3.get)
print(f"\nRango de topes al 3%: {lo} {c3[lo]:.1%} a {hi} {c3[hi]:.1%}")

print("\nSi la próxima caída es más honda que el récord (límite 3%)")
print("serie  récord  igual   x1.25   x1.5")
for k in ("Gold", "Copper", "WTI", "CORN", "BROAD"):
    m = rows[k]["mdd"]
    caps = "  ".join(f"{cap(0.03, m * x):6.1%}" for x in (1, 1.25, 1.5))
    print(f"{k:8} {m:7.1%}  {caps}")

print("\nCaso supuesto: cartera $250,000, límite de pérdida 3% = $7,500")
for k in ("Gold", "WTI", "BROAD"):
    m = rows[k]["mdd"]
    amt = 250_000 * cap(0.03, m)
    print(f"{k:6} tope {cap(0.03, m):5.1%} = ${amt:7,.0f}, pérdida si se repite el récord "
          f"${amt * abs(m):5,.0f}")
