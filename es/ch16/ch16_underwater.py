"""Capítulo 16: tiempo más largo bajo el máximo según las curvas (underwater.json) y
un ejemplo de jubilado (supuestos) con la caída máxima de la tabla (risk.json).

Bajo el máximo = meses desde el pico hasta recuperarlo (o hasta el fin de los datos).
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch16/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load(grp, name):
    return json.load(open(ROOT / "data" / grp / f"{name}.json", encoding="utf-8"))

def longest_spell(dates, dd):
    """Tramo más largo con dd < 0: (pico, mes del fondo, caída, meses, recuperado)."""
    best, i, n = None, 0, len(dd)
    while i < n:
        if dd[i] is not None and dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] is not None and dd[j] < 0: j += 1
            t = min(range(i, j), key=lambda k: dd[k])
            months = (j if j < n else n - 1) - s
            if best is None or months > best[3]:
                best = (dates[s], dates[t], dd[t], months, j < n)
            i = j
        else:
            i += 1
    return best

print("Tramo más largo (pico → fondo), meses (años), recuperado, pérdida por $10,000")
for grp in ("cm_metal_us", "cm_grain_us"):
    uw, risk = load(grp, "underwater"), load(grp, "risk")
    for k, dd in uw["series"].items():
        pk, tr, depth, m, rec = longest_spell(uw["dates"], dd)
        mdd = risk["assets"][k]["mdd"]
        print(f"{k:9}{mdd:7.1%} | {pk[:7]}→{tr[:7]}{depth:7.1%} |"
              f"{m:4d}({m / 12:4.1f}) {'sí' if rec else 'no':3}|{10_000 * -depth:6,.0f}")

print("\nSupuesto: casilla 3% de $500,000 ($15,000), retiros de $20,000 al año")
picks = [("cm_metal_us", "Gold"), ("cm_metal_us", "Copper"), ("cm_grain_us", "CORN"),
         ("cm_energy_us", "WTI"), ("cm_fx_us", "BROAD")]
for grp, k in picks:
    mdd = load(grp, "risk")["assets"][k]["mdd"]
    loss = 15_000 * -mdd
    print(f"{k:6} caída {mdd:6.1%}  pérd. ${loss:6,.0f}"
          f"  {loss / 20_000:4.0%} de un año de retiros")

print("\nSupuesto: $400,000, límite de pérdida 3% ($12,000), casilla de oro")
gm = load("cm_metal_us", "risk")["assets"]["Gold"]["mdd"]
cap = 0.03 / abs(gm)
print(f"tope oro {cap:.1%} = ${400_000 * cap:,.0f},"
      f" pérdida si se repite el récord ${400_000 * cap * -gm:,.0f}")
