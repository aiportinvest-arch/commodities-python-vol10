"""Capítulo 19: repite parte de la revisión de textos y busca redacción de datos diarios.

El texto de pantalla tiene tres capas (build.py línea 99): común <lang>.json,
site.<lang>.json, <group>.<lang>.json. Las celdas de fórmulas de Datos y métodos
"""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch19/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
I = ROOT / "i18n"
LANGS = ["en", "es", "ko"]
DATASETS = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx",
            "cm_fx_us", "cm_energy_us", "cm_grain_us", "cm_metal_us"]


def j(name):
    p = I / name
    return json.load(open(p, encoding="utf-8")) if p.exists() else {}


en = j("en.json")
missing = unit = hanzi = 0
for l in LANGS:
    d = j(f"{l}.json")
    missing += sum(k not in d for k in en)                       # línea 87
    if l == "ko":
        pat = (r"%\s*(\uac1c\uc6d4|\uac1c)"
               r"(?=[\uc5d0\ub97c\uc740\ub294\uc774\uac00])")
        unit += sum(bool(re.search(pat, v)) for v in d.values())    # línea 90 (parte)
        hanzi += sum(bool(re.search(r"[\u4e00-\u9fff]", v))
                     for v in d.values())                        # línea 91
print(f"Texto común: faltan {missing}, unidades repetidas {unit}, "
      f"caracteres chinos {hanzi}")

gmiss = 0
for ds in DATASETS:
    ov = {l: j(f"{ds}.{l}.json") for l in LANGS}
    gmiss += sum(k not in ov[l] for l in LANGS for k in ov["en"])  # línea 81
print(f"{len(DATASETS)} capas de grupo x 3 idiomas: textos faltantes {gmiss}")

print()
print("Tabla de fórmulas de Datos y métodos (diez celdas, data.html línea 17)")
KEYS = ["vol", "park", "mdd", "var", "cvar", "amihud", "taker", "corr", "regime", "crash"]
base = {**j("en.json"), **j("site_cm.en.json")}
for ds in ("cm_etf", "cm_grain_us", "cm_metal_us"):
    d = {**base, **j(f"{ds}.en.json")}
    left = [k for k in KEYS if re.search(r"252|trading[- ]day|H/L", d["data.f." + k])]
    print(f"  {ds}: celdas con redacción diaria (252, sesión, H/L): {len(left)}")
    if ds.endswith("_us"):
        for k in left:
            print(f"    {d['data.m.' + k]}:")
            for part in d["data.f." + k].split("; "):
                print(f"      {part}")
        own = [k for k in KEYS if "data.f." + k in j(f"{ds}.en.json")]
        print(f"    celdas de fórmula propias del grupo: {len(own)}/{len(KEYS)}")
