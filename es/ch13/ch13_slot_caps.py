"""Capítulo 13: rango de los contenidos de cada casilla y el tope
'límite de pérdida / caída máxima'. Solo lee las tablas de riesgo públicas
(data/<group>/risk.json).
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch13/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
SLOTS = {"Metales": "cm_metal_us", "Energía": "cm_energy_us",
         "Granos": "cm_grain_us", "Dólar": "cm_fx_us"}
risk = {s: json.load(open(ROOT / "data" / g / "risk.json", encoding="utf-8"))["assets"]
        for s, g in SLOTS.items()}

print("[Contenidos] vol365 = 252 días (diario), 36 meses (mensual)")
print("Casilla   N  Inicio     Rango de volatilidad Rango de caída máx.")
for s, A in risk.items():
    v = [a["vol365"] for a in A.values()]; d = [a["mdd"] for a in A.values()]
    first = sorted(a["first"][:4] for a in A.values())
    yrs = first[0] if first[0] == first[-1] else f"{first[0]}~{first[-1]}"
    print(f"{s:<5} {len(A):4}  {yrs:<10} {min(v):6.1%} ~ {max(v):6.1%}"
          f"   {max(d):6.1%} ~ {min(d):6.1%}")

def mdd(slot, key):
    return -risk[slot][key]["mdd"]

LIMIT = 0.03                  # límite de pérdida (toda la cartera), supuesto
ONE = [("Metales", "Gold", "Oro"), ("Energía", "WTI", "WTI"),
       ("Granos", "CORN", "Maíz"), ("Dólar", "BROAD", "USD amplio")]
print(f"\n[Tope = límite / caída] límite {LIMIT:.0%}, entre cuatro {LIMIT / 4:.2%}")
tot_full = tot_split = 0.0
for slot, key, name in ONE:
    full, split = LIMIT / mdd(slot, key), LIMIT / 4 / mdd(slot, key)
    tot_full += full; tot_split += split
    print(f"{name:<10} caída {-mdd(slot, key):6.1%}  tope {full:5.1%}  dividido {split:4.1%}")
print(f"{'Suma':<10} {'':12} tope {tot_full:5.1%}  dividido {tot_split:4.1%}")

PF = 200_000                           # cartera de la ficha (USD), supuesto
print(f"\n[Ficha] cartera ${PF:,}, límite {LIMIT:.0%} = ${PF * LIMIT:,.0f}")
for label, keys in (("Solo oro", ["Gold"]), ("Oro+plata", ["Gold", "Silver"]),
                    ("Siete metales", list(risk["Metales"]))):
    worst = max(keys, key=lambda k: mdd("Metales", k))
    cap = LIMIT / mdd("Metales", worst)
    print(f"{label:<13} peor caída {worst} {-mdd('Metales', worst):6.1%}"
          f" -> tope {cap:4.1%} = ${PF * cap:,.0f}")

print("\n[Pérdida de la cartera si una casilla de 5% sufre su caída máxima]")
for k in ("Gold", "Silver", "Nickel"):
    print(f"{k:<7} 5% x {mdd('Metales', k):.1%} = {0.05 * mdd('Metales', k):.2%}")
