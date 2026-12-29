"""Capítulo 19: lee la fecha de corte de cada conjunto y cuenta su edad en dos fechas.

La fecha de corte es asof en data/<group>/meta.json (la que muestra la barra lateral).
Los límites se suponen según la publicación: diario 5 días, semanal (H.10) 10, mensual 62.
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch19/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

ORDER = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx"]
DATASETS = ORDER + [g + "_us" for g in ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]]
LIMIT = {"trading": 5, "weekly": 10, "monthly": 62}
BOOK_DAY = dt.date(2026, 11, 16)       # el día que contó la tabla 19.2 del libro
TODAY = dt.date(2026, 12, 21)          # una fecha de revisión posterior
REG = dt.date(2026, 11, 15)            # fecha de registro

print(f"{'grupo':<12} calend.  al         ser. libro revis. estado")
rows = []
for ds in DATASETS:
    m = json.load(open(ROOT / "data" / ds / "meta.json", encoding="utf-8"))
    asof = dt.date.fromisoformat(m["asof"])
    kind = m["calendar"] if ds != "cm_fx_us" else "weekly"
    a1, a2 = (BOOK_DAY - asof).days, (TODAY - asof).days
    verdict = "ok" if a2 <= LIMIT[kind] else "revisar"
    rows.append((ds, asof))
    print(f"{ds:<13}{kind:<8} {asof}  {len(m['assets']):>3}  {a1:>4}  {a2:>5}  {verdict}")

print()
first = rows[0]
oldest = min(rows, key=lambda r: r[1])
print("data_asof del manifiesto es solo DATASETS[0]:", first[0], first[1])
print("Conjunto más antiguo:", oldest[0], oldest[1],
      f"({(first[1] - oldest[1]).days} días antes del valor del manifiesto)")

print()
print("Pantalla de investigación preregistrada (prereg.json)")
for ds in ("cm_etf", "cm_grain_us"):
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    asof = dt.date.fromisoformat(p["asof"])
    monthly = p["registry"].get("calendar") == "monthly"
    need = p["registry"]["evaluation_months"] * (1 if monthly else 21)
    print(f"  {ds}: al {asof} < registro {REG} -> {asof < REG},"
          f" fuera de muestra {p['out_of_sample_days_so_far']}, necesita {need}")
live_end = REG.replace(year=REG.year + 2)
print("  Los 24 meses en vivo se completan el:", live_end.isoformat(),
      f"({(live_end - REG).days} días; los datos diarios exigen además 504 sesiones)")
