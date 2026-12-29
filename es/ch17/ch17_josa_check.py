"""Capítulo 17: prueba josa(), que elige la partícula de tema del coreano (eun o neun).

josa() está en i18n/make_cm_i18n.py. Ejecutar ese archivo reescribiría los textos,
por eso no se importa: se toma una función del árbol sintáctico y se ejecuta.
"""
import ast
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch17/out/")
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
print("[1] Partícula pegada al titular del resumen (home.concl), por grupo")
ok = 0
for g in GROUPS:
    d = json.load(open(I18N / f"{g}.ko.json", encoding="utf-8"))
    m = re.match(r"(.+)(\uc740|\ub294) \{regime\}", d["home.concl"])
    ref, used = m.group(1), m.group(2)
    again = josa(ref, "\uc740", "\ub294")
    ok += used == again
    a, b = ("eun" if x == "\uc740" else "neun" for x in (used, again))
    print(f"  {g:<13} texto del sitio {a:<5} recalculado {b}")
print(f"  coinciden {ok}/{len(GROUPS)}")

print()
print("[2] La misma función con nombres de series (nombres cortos en inglés)")
names = []
for g in GROUPS:
    uni = ROOT / "pipeline" / f"universe_{g}.json"
    names += [s["base"] for s in json.load(open(uni, encoding="utf-8-sig"))["symbols"]]
names = sorted(set(names))
eun = [n for n in names if josa(n, "\uc740", "\ub294") == "\uc740"]
print(f"  {len(eun)} de {len(names)} nombres reciben 'eun':")
for i in range(0, len(eun), 6):
    print("   ", ", ".join(eun[i:i + 6]))
er = [n for n in eun if n.lower().endswith("er")]
print(f"  nombres terminados en -er, leídos sin consonante final: {er}")

print()
print("[3] El texto de la máquina del tiempo (tm.short) no necesita partícula")
for g in ("cm_etf", "cm_metal_us"):
    d = json.load(open(I18N / f"{g}.ko.json", encoding="utf-8"))
    t = d["tm.short"]
    print(f"  {g}: la lista de nombres va seguida de un punto: {'{list}.' in t}")
en = json.load(open(I18N / "en.json", encoding="utf-8"))["tm.short"]
print("  Texto en inglés:", en[:56])
print("   ", en[56:])
