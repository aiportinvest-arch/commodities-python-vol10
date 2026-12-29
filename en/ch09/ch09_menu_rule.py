"""Ch 9: replay the menu rule of domestic/international modes: what goes to overview.

sets.py (lines 19-23) builds screens from the pages of app/menus/<group>.json;
if <group>_us.json exists its menu is the US menu (its pages are not read).
common.js (line 105) sends an address not in the current menu to overview.html.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch09/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
M = ROOT / "app" / "menus"
HAS_US = ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]
NOTE_EN = {"cm_grain": "monthly NASS data", "cm_metal": "monthly World Bank data"}

def flat(menu):
    return [p for g in menu.values() for p in g]


def load(name):
    f = M / f"{name}.json"
    return json.load(open(f, encoding="utf-8")) if f.exists() else None


for st in HAS_US:
    dom = load(st)
    us = load(st + "_us")
    built = dom["pages"]                       # screens that are really built
    menu_kr = flat(dom["menu"])
    menu_us = flat(us["menu"]) if us else menu_kr
    print(f"== {st}: {len(built)} screens, US menu file: {'yes' if us else 'no'}")
    to_ov_kr = [p for p in built if p != "overview" and p not in menu_kr]
    to_ov_us = [p for p in built if p != "overview" and p not in menu_us]
    print("  to overview, domestic:", to_ov_kr or "-")
    print("  to overview, international:", to_ov_us or "-")
    missing = [p for p in menu_us if p not in built]
    if missing:
        print("  in the menu but not built:", missing)
    if us and "pages" in us:
        extra = [p for p in us["pages"] if p not in built]
        print("  _us.json pages that sets.py does not use:",
              extra or "-", f"(pages {len(us['pages'])})")
    if us and "note" in us:
        print("  note (translated):", NOTE_EN[st])

print("\nresult by address (grains)")
for page in ("risk", "voltarget", "volcone", "food", "regimeview"):
    dom, us = load("cm_grain"), load("cm_grain_us")
    for mode, menu in (("domestic", flat(dom["menu"])), ("intl", flat(us["menu"]))):
        if page not in dom["pages"]:
            res = "no screen file"
        elif page == "overview" or page in menu:
            res = "unchanged"
        else:
            res = "moves to overview.html"
        print(f"  grains/{page}.html  {mode}: {res}")
