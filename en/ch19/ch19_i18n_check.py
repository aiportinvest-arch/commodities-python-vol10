"""Chapter 19: redo part of the build's text check and find leftover daily-data wording.

Screen text is layered three deep (build.py line 99): common <lang>.json,
site.<lang>.json, <group>.<lang>.json. The merged formula cells on Data & methods
"""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch19/out/")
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
    missing += sum(k not in d for k in en)                       # line 87
    if l == "ko":
        pat = (r"%\s*(\uac1c\uc6d4|\uac1c)"
               r"(?=[\uc5d0\ub97c\uc740\ub294\uc774\uac00])")
        unit += sum(bool(re.search(pat, v)) for v in d.values())    # line 90 (part)
        hanzi += sum(bool(re.search(r"[\u4e00-\u9fff]", v))
                     for v in d.values())                        # line 91
print(f"Common text: missing {missing}, doubled units {unit}, "
      f"Chinese characters {hanzi}")

gmiss = 0
for ds in DATASETS:
    ov = {l: j(f"{ds}.{l}.json") for l in LANGS}
    gmiss += sum(k not in ov[l] for l in LANGS for k in ov["en"])  # line 81
print(f"{len(DATASETS)} group overlays x 3 languages: missing translations {gmiss}")

print()
print("Formula table on Data & methods (ten cells, data.html line 17), per group")
KEYS = ["vol", "park", "mdd", "var", "cvar", "amihud", "taker", "corr", "regime", "crash"]
base = {**j("en.json"), **j("site_cm.en.json")}
for ds in ("cm_etf", "cm_grain_us", "cm_metal_us"):
    d = {**base, **j(f"{ds}.en.json")}
    left = [k for k in KEYS if re.search(r"252|trading[- ]day|H/L", d["data.f." + k])]
    print(f"  {ds}: cells with daily-data wording (252, trading day, H/L): {len(left)}")
    if ds.endswith("_us"):
        for k in left:
            print(f"    {d['data.m.' + k]}:")
            for part in d["data.f." + k].split("; "):
                print(f"      {part}")
        own = [k for k in KEYS if "data.f." + k in j(f"{ds}.en.json")]
        print(f"    formula cells this group overrides itself: {len(own)}/{len(KEYS)}")
