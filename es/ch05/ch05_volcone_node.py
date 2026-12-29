"""Capítulo 5: calcula el cono de volatilidad con el motor de la pantalla (engine2.js, node)
y con Python. La entrada es data/<grupo>/lab.json que usa la pantalla (series índice de
504 días de negociación o 120 meses). En grupos mensuales la primera ventana es de 1 mes.
"""
import json
import math
import os
import subprocess
import sys
import warnings
from pathlib import Path

import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch05/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

JS = """
import { pathToFileURL } from "node:url";
import { readFileSync } from "node:fs";
const R = process.env.AIPORT_ROOT, [g, k] = process.argv.slice(1);
const X = await import(pathToFileURL(R + "/engine/engine2.js").href);
const rd = p => JSON.parse(readFileSync(R + "/data/" + g + "/" + p, "utf8"));
X.applyCalendar(rd("meta.json"));
const c = rd("lab.json").assets[k].c;
console.log(JSON.stringify({ wins: X.CFG.wins, cone: X.volCone(c) }));
"""


def node_cone(group, asset):
    out = subprocess.run(["node", "--input-type=module", "-e", JS, group, asset],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def py_cone(c, wins, ann, qs=(0.05, 0.5, 0.95)):
    """Mismo cálculo que engine2.volCone (desv. muestral, cuantiles lineales)."""
    lr = np.diff(np.log(np.asarray(c, float)))
    rows = []
    for n in wins:
        if len(lr) <= n + 30:
            continue
        with warnings.catch_warnings():   # desv. muestral de 1 observación = NaN
            warnings.simplefilter("ignore")
            v = np.array([lr[i - n + 1:i + 1].std(ddof=1)
                          for i in range(n - 1, len(lr))]) * math.sqrt(ann)
        rows.append((n, [np.quantile(v, q) for q in qs], v[-1],
                     (v < v[-1]).mean()))
    return rows


for g, k in (("cm_energy_us", "Propane"), ("cm_energy_us", "HenryHub"),
             ("cm_metal_us", "Gold")):
    js = node_cone(g, k)
    ann = json.load(open(ROOT / "data" / g / "meta.json", encoding="utf-8"))["ann"]
    c = json.load(open(ROOT / "data" / g / "lab.json", encoding="utf-8"))
    mine = py_cone(c["assets"][k]["c"], js["wins"], ann)
    print(f"\n[{g} {k}] observaciones {len(c['assets'][k]['c'])}, ventanas {js['wins']}")
    print("  vent.  5%     50%    95%    ahora  parte bajo hoy | vs Python")
    for row, (n, q, now, rank) in zip(js["cone"], mine):
        jq = [x if x is not None else float("nan") for x in row["q"]]
        jn = row["now"] if row["now"] is not None else float("nan")
        same = np.allclose([jq[0], jq[2], jq[4], jn], [*q, now], equal_nan=True)
        cells = " ".join(f"{x:>6.0%}" if np.isfinite(x) else "   NaN"
                         for x in (jq[0], jq[2], jq[4], jn))
        print(f"  {n:>3} {cells} {row['rank']:>10.0%} | {'igual' if same else 'DISTINTO'}")
