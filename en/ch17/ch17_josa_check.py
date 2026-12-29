"""Chapter 17: test josa(), which picks the Korean topic particle (eun or neun) for

josa() lives in i18n/make_cm_i18n.py. Running that file would rewrite the text files,
so it is not imported: one function is taken from the syntax tree and executed.
"""
import ast
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch17/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
I18N = ROOT / "i18n"

src = (I18N / "make_cm_i18n.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src).body
          if isinstance(n, ast.FunctionDef) and n.name == "josa")
ns = {}
exec(compile(ast.Module([fn], []), "josa", "exec"), ns)
josa = ns["josa"]
print(f"josa() = make_cm_i18n.py lines {fn.lineno}-{fn.end_lineno}")

GROUPS = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx",
          "cm_fx_us", "cm_energy_us", "cm_grain_us", "cm_metal_us"]
print()
print("[1] Particle attached to the overview headline (home.concl), by group")
ok = 0
for g in GROUPS:
    d = json.load(open(I18N / f"{g}.ko.json", encoding="utf-8"))
    m = re.match(r"(.+)(\uc740|\ub294) \{regime\}", d["home.concl"])
    ref, used = m.group(1), m.group(2)
    again = josa(ref, "\uc740", "\ub294")
    ok += used == again
    a, b = ("eun" if x == "\uc740" else "neun" for x in (used, again))
    print(f"  {g:<13} site text {a:<5} recomputed {b}")
print(f"  matches {ok}/{len(GROUPS)}")

print()
print("[2] The same function on series names (English short names)")
names = []
for g in GROUPS:
    uni = ROOT / "pipeline" / f"universe_{g}.json"
    names += [s["base"] for s in json.load(open(uni, encoding="utf-8-sig"))["symbols"]]
names = sorted(set(names))
eun = [n for n in names if josa(n, "\uc740", "\ub294") == "\uc740"]
print(f"  {len(eun)} of {len(names)} names get 'eun':")
for i in range(0, len(eun), 6):
    print("   ", ", ".join(eun[i:i + 6]))
er = [n for n in eun if n.lower().endswith("er")]
print(f"  names among them ending in -er, read aloud without a final consonant: {er}")

print()
print("[3] The time-machine text that lists names (tm.short) needs no particle")
for g in ("cm_etf", "cm_metal_us"):
    d = json.load(open(I18N / f"{g}.ko.json", encoding="utf-8"))
    t = d["tm.short"]
    print(f"  {g}: name list is followed by a period: {'{list}.' in t}")
en = json.load(open(I18N / "en.json", encoding="utf-8"))["tm.short"]
print("  English text:", en[:56])
print("   ", en[56:])
