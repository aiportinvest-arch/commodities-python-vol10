"""Cap. 9: repetir la regla del menú (modo nacional/internacional): qué va a overview.

sets.py (líneas 19-23) crea pantallas según pages de app/menus/<grupo>.json;
si existe <grupo>_us.json, su menu es el menú US (sus pages no se leen).
common.js (línea 105) envía a overview.html una dirección fuera del menú actual.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch09/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
M = ROOT / "app" / "menus"
HAS_US = ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]
NOTE_ES = {"cm_grain": "datos mensuales de NASS", "cm_metal": "datos mensuales del Banco Mundial"}

def flat(menu):
    return [p for g in menu.values() for p in g]


def load(name):
    f = M / f"{name}.json"
    return json.load(open(f, encoding="utf-8")) if f.exists() else None


for st in HAS_US:
    dom = load(st)
    us = load(st + "_us")
    built = dom["pages"]                       # pantallas que sí se crean
    menu_kr = flat(dom["menu"])
    menu_us = flat(us["menu"]) if us else menu_kr
    print(f"== {st}: {len(built)} pantallas, menú US propio: {'sí' if us else 'no'}")
    to_ov_kr = [p for p in built if p != "overview" and p not in menu_kr]
    to_ov_us = [p for p in built if p != "overview" and p not in menu_us]
    print("  a overview, nacional:", to_ov_kr or "-")
    print("  a overview, internacional:", to_ov_us or "-")
    missing = [p for p in menu_us if p not in built]
    if missing:
        print("  en el menú pero sin crear:", missing)
    if us and "pages" in us:
        extra = [p for p in us["pages"] if p not in built]
        print("  pages de _us.json que sets.py no usa:",
              extra or "-", f"(pages {len(us['pages'])})")
    if us and "note" in us:
        print("  nota (traducida):", NOTE_ES[st])

print("\nresultado por dirección (grains)")
for page in ("risk", "voltarget", "volcone", "food", "regimeview"):
    dom, us = load("cm_grain"), load("cm_grain_us")
    for mode, menu in (("nacional", flat(dom["menu"])), ("intern.", flat(us["menu"]))):
        if page not in dom["pages"]:
            res = "sin archivo de pantalla"
        elif page == "overview" or page in menu:
            res = "sin cambio"
        else:
            res = "pasa a overview.html"
        print(f"  grains/{page}.html  {mode}: {res}")
