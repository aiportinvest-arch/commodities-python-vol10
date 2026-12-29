"""Capítulo 17: comisiones, costo de rotación y calendario fijado antes de mirar.

Todos los números son supuestos (sintéticos). No requiere el código del sitio.
"""
import datetime as dt
import json

FEES = [0.0010, 0.0025, 0.0050, 0.0100]   # comisiones anuales supuestas
YEARS = (5, 10)

print("[1] Parte del fondo que quita una comisión anual (supuestas, sin rendimientos)")
print(f"{'com./año':>8} {'quita, 5 años':>14} {'quita, 10 años':>15} {'10 x com.':>11}")
for f in FEES:
    left = [(1 - f) ** y for y in YEARS]
    print(f"{f:>8.2%} {left[0]:>14.2%} {left[1]:>15.2%} {10 * f:>11.2%}")

print()
print("[2] La cartera siente la comisión según la casilla (supuesto 0.50% al año)")
for slot in (0.05, 0.10, 0.20):
    print(f"  casilla {slot:>4.0%} -> {0.005 * slot:.3%} al año en la cartera")

print()
print("[3] Costo de rotación: peso cambia 0.10 al día, 0.05% por lado")
turn, oneway, days = 0.10, 0.0005, 252
print(f"  0.10 x 0.05% x 252 = {turn * oneway * days:.2%} al año")
print(f"  mismo costo por un cambio = {turn * oneway:.4%} del capital")


def next_weekday(d):
    """Pasa d al lunes si cae en fin de semana (no maneja feriados)."""
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def review_days(year):
    """Día de revisión: el siguiente al fin de trimestre (lunes si cae en fin de semana)."""
    firsts = [dt.date(year, m, 1) for m in (4, 7, 10)] + [dt.date(year + 1, 1, 1)]
    return [next_weekday(d) for d in firsts]


print()
print("[4] Días de revisión trimestral fijados (primer día hábil tras el trimestre)")
for d in review_days(2027):
    print(f"  {d.isoformat()} ({['lun', 'mar', 'mié', 'jue', 'vie', 'sáb', 'dom'][d.weekday()]})")

print()
print("[5] Un registro de seis pasos (los blancos se llenan con las pantallas)")
STEPS = [
    ("1 estimar volatilidad", "volcone"),
    ("2 fijar el peso", "voltarget"),
    ("3 contar el costo", "lab"),
    ("4 rebalancear por regla", "rebalance"),
    ("5 revisar el riesgo", "drawdown"),
    ("6 registrar", "nota"),
]
first = review_days(2027)[0].isoformat()
cap = 0.03 / 0.39            # límite de pérdida 3% / caída máxima 39% (supuesto)
rec = {"date": first, "asof": "", "slot": "oro (supuesto)", "cap": f"{cap:.1%}",
       "steps": {f"{s} ({p})": "" for s, p in STEPS}, "rule_change": "none"}
print(json.dumps(rec, ensure_ascii=False, indent=1))
print(f"  {len(rec['steps'])} campos, guardados en una línea: "
      f"{len(json.dumps(rec, ensure_ascii=False))} caracteres")
