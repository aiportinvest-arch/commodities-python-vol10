"""Cap. 11: leer las tablas de régimen (regime.json) y cuánto duran las etiquetas.
En regime.json hay una etiqueta por mes (grupos mensuales) o por semana (diarios).
"""
import json, os, sys
from itertools import groupby
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch11/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
KO = {"calm": "calma", "normal": "norm", "stormy": "agitado", "up": "alza", "down": "baja"}
ORDER = ["calm_down", "calm_up", "normal_down", "normal_up",
         "stormy_down", "stormy_up"]

def ko(lab):
    a, b = lab.split("_")
    return f"{KO[a]},{KO[b]}"

def J(g):
    return json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))

# 1) tabla por régimen: parte, volatilidad de referencia, corr. media de 10
for g in ("cm_energy_us", "cm_metal_us", "cm_grain_us", "cm_fx_us", "cm_metal"):
    r = J(g)
    print(f"\n[{g}] referencia {r['asset']}, actual {ko(r['current'])}")
    print("  régimen       parte    vol    corr-media")
    for L in ORDER:
        s = r["stats"].get(L)
        if s:
            print(f"  {ko(L):<13}{s['share']:6.1%} {s['vol_ann']:7.1%} "
                  f"{s['avg_corr_top10']:8.2f}")
    cs = [r["stats"][L]["avg_corr_top10"] for L in ORDER if L in r["stats"]]
    print(f"  rango de corr. media {min(cs):.2f} ~ {max(cs):.2f}")

# 2) grupos mensuales: rachas seguidas de la misma etiqueta
for g in ("cm_metal_us", "cm_grain_us"):
    labs = J(g)["labels"]
    named = [x for x in labs if x]
    runs = [(k, len(list(v))) for k, v in groupby(named)]
    print(f"\n[{g}] meses con etiqueta {len(named)}, sin etiqueta {len(labs) - len(named)}")
    print("  régimen     rachas media(meses)  máxima")
    for L in ORDER:
        ln = [n for k, n in runs if k == L]
        if ln:
            print(f"  {ko(L):<13}{len(ln):4} {sum(ln) / len(ln):10.1f} {max(ln):7}")
    same = sum(1 for a, b in zip(named, named[1:]) if a == b) / (len(named) - 1)
    print(f"  racha media total {len(named) / len(runs):.1f} meses, "
          f"misma etiqueta que el mes anterior {same:.0%}")
