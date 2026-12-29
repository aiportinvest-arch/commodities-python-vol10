"""Cap. 7: cotejar las barras de arriba (navegador) con la tabla (pipeline)

La tarjeta 01 toma la volatilidad de 30 rendimientos log de lab.json (últimos
120 meses, app/risk.html línea 30). La tabla usa vol30, vol90, vol365 de
risk.json, que en datos mensuales son 6, 12 y 36 meses (derive_etf.py línea 42).
"""
import json, math, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch07/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = ROOT / "data" / "cm_metal_us"
lab = json.load(open(D / "lab.json"))
risk = json.load(open(D / "risk.json"))["assets"]
meta = json.load(open(D / "meta.json"))
ANN = meta["ann"]
print("calendario:", meta["calendar"], "| ann:", ANN, "| wins:", meta["wins"])
print("rango de lab:", lab["dates"][0], "~", lab["dates"][-1],
      f"({len(lab['dates'])} meses)")


def screen_stats(a, n_obs):
    """Líneas 28-31 de risk.html, trasladadas solo para la última fecha."""
    c = [None] * n_obs
    for j, v in enumerate(a["c"]):
        c[a["start"] + j] = v
    g = n_obs - 1
    hi = max(c[q] for q in range(max(a["start"], g - (ANN - 1)), g + 1))
    dd = c[g] / hi - 1
    r = [math.log(c[q] / c[q - 1]) for q in range(g - 29, g + 1)]
    m = sum(r) / 30
    vol = math.sqrt(sum((x - m) ** 2 for x in r) / 29 * ANN)
    return vol, dd, c[g] / c[g - 30] - 1


print("\nactivo    pant.30   tabla6m  tabla12m  tabla36m  caída(12)   rend.(30)")
for k, a in lab["assets"].items():
    v, dd, ret = screen_stats(a, len(lab["dates"]))
    x = risk[k]
    print(f"{k:<9}{v:7.1%}  {x['vol30']:7.1%}  {x['vol90']:7.1%}  "
          f"{x['vol365']:7.1%}  {dd:9.1%}  {ret:+10.1%}")

print("\n'rend. 36 meses' de la tabla = risk.json ret1y:",
      " ".join(f"{k}={risk[k]['ret1y']:+.1%}" for k in ["Gold", "Silver"]))
