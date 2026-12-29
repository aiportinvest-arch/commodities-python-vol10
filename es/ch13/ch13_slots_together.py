"""Capítulo 13: ¿las peores caídas de las cuatro casillas llegaron juntas, y cuánto
se perdió de verdad con los pesos de tope? Solo lee drawdowns.json y monthly.json.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch13/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda g, f: json.load(open(ROOT / "data" / g / f"{f}.json", encoding="utf-8"))
ONE = [("cm_metal_us", "Gold"), ("cm_energy_us", "WTI"),
       ("cm_grain_us", "CORN"), ("cm_fx_us", "BROAD")]
LIMIT = 0.03

print("[Caída más profunda] pico -> fondo -> recuperación")
mdd = {}
for g, k in ONE:
    e = J(g, "drawdowns")["assets"][k][0]          # sorted by depth
    mdd[k] = -e["depth"]
    print(f"{k:<6} {e['depth']:6.1%}  {e['peak']} -> {e['trough']} -> {e['recovered']}")

R = pd.concat([pd.DataFrame(J(g, "monthly")["returns"],
                            index=pd.PeriodIndex(J(g, "monthly")["months"], freq="M"),
                            dtype=float)[k] for g, k in ONE], axis=1).dropna()
print(f"\n{len(R)} meses comunes ({R.index[0]} a {R.index[-1]})")

def sleeve(w, rebalance):
    """Cartera solo con las casillas; se supone que el resto no se mueve.
    rebalance=False: comprar una vez y mantener. True: reponer los pesos cada mes."""
    if rebalance:
        v = (1 + R @ pd.Series(w)).cumprod()
    else:
        v = 1 + ((1 + R).cumprod() - 1) @ pd.Series(w)
    dd = v / v.cummax() - 1
    return dd.min(), dd.idxmin()

for label, div in (("Límite completo (3% cada una)", 1),
                   ("Dividido en cuatro (0.75% cada una)", 4)):
    w = {k: LIMIT / div / mdd[k] for _, k in ONE}
    print(f"\n{label}: weights " + ", ".join(f"{k} {x:.1%}" for k, x in w.items()))
    print(f"  peor supuesto (todas en su caída máxima a la vez): {-LIMIT * 4 / div:.2%}")
    for rb, name in ((False, "comprar y mantener"), (True, "reponer cada mes")):
        worst, when = sleeve(w, rb)
        print(f"  {name}: caída máxima mensual {worst:.2%} ({when})")

print("\n[Caída máxima con datos mensuales] frente al valor diario")
for k in R:
    v = (1 + R[k]).cumprod(); d = (v / v.cummax() - 1).min()
    print(f"{k:<6} mensual {d:6.1%}  diario/tabla de riesgos {-mdd[k]:6.1%}")

print("\n[¿Hondas a la vez?] meses en que cada serie pasó de la mitad de su caída")
under = pd.DataFrame({k: ((1 + R[k]).cumprod() / (1 + R[k]).cumprod().cummax() - 1)
                      <= -mdd[k] / 2 for k in R})
print(", ".join(f"{k} {int(under[k].sum())}" for k in under))
print(f"meses con las cuatro: {int(under.all(axis=1).sum())}, "
      f"tres o más: {int((under.sum(axis=1) >= 3).sum())}")
