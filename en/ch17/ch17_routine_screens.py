"""Chapter 17: is each screen of the six-step routine in the menu of each group and mode?

Follows how sets.py reads menus (international mode: <group>_us.json if it exists,
else the Korea menu). Also checks whether the fee, hedge and tax screens that exist only
in the securities edition's page list (ETF_PAGES) appear in a commodity menu.
"""
import ast
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch17/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MD = ROOT / "app" / "menus"

ORDER = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx"]   # sets.py line 14
HAS_US = ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]            # sets.py line 16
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

# read the securities page list ETF_PAGES from sets.py (parsed, not executed)
tree = ast.parse((ROOT / "sets.py").read_text(encoding="utf-8"))
etf_pages = next(ast.literal_eval(n.value) for n in tree.body
                 if isinstance(n, ast.Assign) and n.targets[0].id == "ETF_PAGES")
print("securities edition screens:", len(etf_pages), "| fee, hedge, tax among them:",
      [p for p in COST_TAX if p in etf_pages])
print()
print(f"{'dataset':<13}" + "".join(f"{s:>5}" for s, _ in ROUTINE) + "  empty group")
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
        print(f"{name}: built but not in menu {hidden}, fee/tax screens {cost}")
n_cost = sum(1 for d in menus.values()
             for p in COST_TAX if p in d["pages"])
print("fee, hedge and tax screens in the 9 commodity menus:", n_cost)
note = menus["cm_grain_us"].get("note", "")
print("international grain menu has a note:", bool(note), "| characters:", len(note))
