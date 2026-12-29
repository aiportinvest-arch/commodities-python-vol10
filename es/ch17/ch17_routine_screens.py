"""Capítulo 17: ¿está en el menú de cada grupo y modo cada pantalla de la rutina?

Sigue la lectura de menús de sets.py (modo internacional: <group>_us.json si existe,
si no, el menú de Corea). Revisa además si las pantallas de comisión, cobertura e
impuestos de la edición de valores (ETF_PAGES) aparecen en un menú de materias primas.
"""
import ast
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch17/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MD = ROOT / "app" / "menus"

ORDER = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx"]   # sets.py línea 14
HAS_US = ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]            # sets.py línea 16
ROUTINE = [("1vc", "volcone"), ("2vt", "voltarget"), ("3lab", "lab"),
           ("4rb", "rebalance"), ("5dd", "drawdown"), ("5tl", "tail"), ("5cr", "corr")]
COST_TAX = ["etfcost", "fxhedge", "tax"]


def load(name):
    return json.load(open(MD / f"{name}.json", encoding="utf-8"))


menus = {}
for g in ORDER:
    menus[g] = load(g)
for g in HAS_US:
    f = MD / f"{g}_us.json"
    menus[g + "_us"] = load(g + "_us") if f.exists() else menus[g]

# lee la lista ETF_PAGES de valores en sets.py (se analiza, no se ejecuta)
tree = ast.parse((ROOT / "sets.py").read_text(encoding="utf-8"))
etf_pages = next(ast.literal_eval(n.value) for n in tree.body
                 if isinstance(n, ast.Assign) and n.targets[0].id == "ETF_PAGES")
print("pantallas edición de valores:", len(etf_pages), "| comisión/cobertura/impuesto:",
      [p for p in COST_TAX if p in etf_pages])
print()
print(f"{'datos':<13}" + "".join(f"{s:>5}" for s, _ in ROUTINE) + "  grupo vacío")
for name, d in menus.items():
    in_menu = {p for ps in d["menu"].values() for p in ps}
    row = "".join(f"{('O' if p in in_menu else '-'):>5}" for _, p in ROUTINE)
    empty = [k for k, ps in d["menu"].items() if not ps]
    print(f"{name:<13}{row}  {','.join(empty) or '-'}")

print()
for name, d in menus.items():
    in_menu = {p for ps in d["menu"].values() for p in ps}
    hidden = [p for p in d["pages"] if p not in in_menu]
    cost = [p for p in COST_TAX if p in in_menu or p in d["pages"]]
    if hidden or cost:
        print(f"{name}: hechas pero fuera del menú {hidden}, comisión/impuesto {cost}")
n_cost = sum(1 for d in menus.values()
             for p in COST_TAX if p in d["pages"])
print("pantallas de comisión, cobertura e impuesto en los 9 menús:", n_cost)
note = menus["cm_grain_us"].get("note", "")
print("el menú internacional de granos tiene nota:", bool(note), "| letras:", len(note))
