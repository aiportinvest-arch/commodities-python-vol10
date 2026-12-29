"""Capítulo 18: recalcula el hash de los nueve registros sellados y compara copias.

sealed/registry_cm_*.json es el original sellado; "registry" en
data/<group>/prereg.json es la copia de pantalla. Se coteja con la tabla del libro.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch18/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

BOOK = {  # primeros 16 caracteres del hash, tabla 18.1 del libro principal
    "cm_etf": "81b8930132a4a0bb", "cm_metal": "802c8717091e424c",
    "cm_metal_us": "31fda77ba2a41153", "cm_energy": "315bba361a55a17e",
    "cm_energy_us": "e78c26a8ac0b3ca5", "cm_grain": "05ad8e65fe9ec66b",
    "cm_grain_us": "b74f05992866cf25", "cm_fx": "d3b01d80f2c14ba0",
    "cm_fx_us": "7fb46e0caa12290f"}
FIRST6 = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx", "cm_fx_us"]
BOOK_COMB = "c2fbc2a1d49d3556"

sums, rows, studies, same_copy = {}, [], 0, 0
for ds in BOOK:
    p = ROOT / "sealed" / f"registry_{ds}.json"
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    sums[p.name] = h
    reg = json.loads(p.read_text(encoding="utf-8"))
    pr = reg["studies"][0]["params"]
    look = pr.get("lookback_days", pr.get("lookback_months"))
    unit = "d" if "lookback_days" in pr else "mo"
    cal = reg.get("calendar", "(ninguno)")
    start = reg["zones"]["design"][:10]
    rows.append((ds, h[:16], h[:16] == BOOK[ds], reg["reference"],
                 pr["target"], f"{look}{unit}", cal, start,
                 len(reg["top10_assets"]), len(reg["fixed_rules"])))
    studies += len(reg["studies"])
    copy = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    same_copy += copy["registry"] == reg

print(f"{'grupo':<12} {'hash (16)':<17}ref. libro    obj. ventana calendario")
for r in rows:
    print(f"{r[0]:<13} {r[1]} {'O' if r[2] else 'X'}  {r[3]:<13} {r[4]:.2f}"
          f" {r[5]:<5} {r[6]}")
print()
print(f"{'grupo':<12} diseño desde series H3 reglas fijas")
for r in rows:
    print(f"{r[0]:<13} {r[7]}  {r[8]:>9}  {r[9]:>11}")

comb_src = "".join(f"{k}:{sums[k]}\n"
                   for k in sorted(f"registry_{d}.json" for d in FIRST6))
comb = hashlib.sha256(comb_src.encode()).hexdigest()
print()
print("sha256 combinado de los 6 primeros (16):", comb[:16],
      "| como en el libro" if comb[:16] == BOOK_COMB else "| difiere del libro")
all9 = "".join(f"{k}:{v}\n" for k, v in sorted(sums.items()))
print("Los 9 combinados igual, primeros 16:",
      hashlib.sha256(all9.encode()).hexdigest()[:16])
print("Estudios:", studies, "| copia de pantalla (prereg.json) igual a la sellada:",
      f"{same_copy}/{len(BOOK)}")
for ds in ("cm_etf", "cm_energy_us", "cm_metal_us"):
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    ref, ex = next(iter(p["exploratory_in_sample"].items()))
    print(f"{ds}: estado={p['status']}, fuera de muestra={p['out_of_sample_days_so_far']},"
          f" objetivos exploratorios={sorted(ex)}")
    t10 = ex["t10"]
    for side in ("strategy", "buy_hold"):     # the screen table shows strategy rows only
        r = t10[side]
        print(f"    {ref} t10 {side:<8} caída {r['mdd']:+.1%} Sharpe {r['sharpe0']:.2f}"
              f" ({t10['from']}~{t10['to']})")
