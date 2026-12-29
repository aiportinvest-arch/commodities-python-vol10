"""Capítulo 18: el ajuste de Holm de la pantalla de investigación, en Python.

[1][2] leen los valores p de data/<group>/seasonality.json (datos del sitio).
Si hay node, se llama a holm() de engine/engine2.js para comprobar que coinciden.
[3] es un experimento sintético: 27 estudios sin efecto, simulados muchas veces.
"""
import json
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch18/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def holm(ps):
    """Como engine2.js líneas 191-195: menor p primero, (m - rango) x p, monótono."""
    idx = sorted((p, i) for i, p in enumerate(ps) if p is not None)
    m, out, run = len(idx), [None] * len(ps), 0.0
    for r, (p, i) in enumerate(idx):
        run = max(run, min(1.0, (m - r) * p))
        out[i] = run
    return out


def holm_js(ps):
    if not shutil.which("node"):
        return None
    url = (ROOT / "engine" / "engine2.js").as_uri()
    code = (f"import {{ holm }} from '{url}';"
            "console.log(JSON.stringify(holm(JSON.parse(process.argv[1]))));")
    r = subprocess.run(["node", "--input-type=module", "-e", code, json.dumps(ps)],
                       capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


for n, (ds, asset) in enumerate([("cm_metal_us", "Gold"), ("cm_etf", "KODEXGoldF")], 1):
    S = json.load(open(ROOT / "data" / ds / "seasonality.json", encoding="utf-8"))
    a = S["assets"][asset]
    keys = [("lun mar mié jue vie sáb dom".split())[int(k)] for k in a["dow"]]
    keys += ["ene feb mar abr may jun jul ago sept oct nov dic".split()[int(k) - 1]
             for k in a["month"]]
    ps = [x["p"] for x in a["dow"].values()] + [x["p"] for x in a["month"].values()]
    adj, js = holm(ps), holm_js(ps)
    live = [p for p in ps if p is not None]
    print(f"[{n}] {ds} {asset}: {len(live)} pruebas ({len(ps) - len(live)} vacías),"
          f" p cruda<0.05: {sum(p < 0.05 for p in live)},"
          f" tras el ajuste: {sum(p is not None and p < 0.05 for p in adj)}")
    for k, p, q in zip(keys, ps, adj):
        if p is not None and (p < 0.2 or k == "vie"):
            print(f"    {k:<6} p={p:.3f} -> Holm {q:.3f}")
    print("    igual que engine2.holm ejecutado con node:",
          "node no encontrado" if js is None else
          all(abs((x or 0) - (y or 0)) < 1e-12 for x, y in zip(adj, js)))
    print("    campo del método, última parte:", S["method"].split("; ", 1)[1][:38])

print()
print("[3] Sintético: 27 estudios independientes sin efecto, 20,000 ensayos (semilla 7)")
rnd, K, T = random.Random(7), 27, 20000
raw_any = holm_any = 0
raw_cnt = 0
for _ in range(T):
    ps = [rnd.random() for _ in range(K)]
    hits = sum(p < 0.05 for p in ps)
    raw_cnt += hits
    raw_any += hits > 0
    holm_any += any(q < 0.05 for q in holm(ps))
print(f"    fórmula: 1 - 0.95^27 = {1 - 0.95 ** K:.3f}; "
      f"aprobados esperados 27 x 0.05 = {K * 0.05:.2f}")
print(f"    simulado: al menos uno {raw_any / T:.3f}, media {raw_cnt / T:.2f}")
print(f"    uno o más tras Holm: {holm_any / T:.3f}")
