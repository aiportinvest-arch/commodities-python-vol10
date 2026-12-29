"""Capítulo 15: compara cinco reglas de rebalanceo con rendimientos mensuales y las
coteja con el motor de la pantalla (engine.js).
Versión de simulateRebalance. Negociado = suma de brechas / 2; costo = neg. x 2 x lado.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch15/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
MODES = ("none", "monthly", "quarterly", "annual", "band")
NOMBRE = {"none": "ninguna", "monthly": "mensual", "quarterly": "trimestral",
          "annual": "anual", "band": "banda"}

def simulate(rets, target, mode, band=0.10, cost_bps=10):
    T = len(rets[0]); hold = list(target); values = [1.0]; turnover = 0.0; trades = 0
    for t in range(T):
        hold = [h * (1 + rets[i][t]) for i, h in enumerate(hold)]
        V = sum(hold); w = [h / V for h in hold]; m = t + 1
        due = (mode == "monthly" or (mode == "quarterly" and m % 3 == 0)
               or (mode == "annual" and m % 12 == 0)
               or (mode == "band" and any(abs(wi - target[i]) > band
                                          for i, wi in enumerate(w))))
        if due and mode != "none":
            traded = sum(abs(h - target[i] * V) for i, h in enumerate(hold)) / 2
            cost = traded * 2 * cost_bps / 1e4
            V -= cost; hold = [wi * V for wi in target]
            turnover += traded / (V + cost); trades += 1
        values.append(V)
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v); mdd = min(mdd, v / peak - 1)
    return dict(end=values[-1], cagr=values[-1] ** (12 / T) - 1, mdd=mdd,
                turn=turnover / (T / 12), trades=trades)

M = json.load(open(ROOT / "data/cm_etf/monthly.json", encoding="utf-8"))
basket = {"KODEXGoldF": 0.40, "KODEXWTI": 0.30, "KODEXGrains3F": 0.30}
series = [M["returns"][k] for k in basket]
s0 = len(series[0])                       # commonWindow: last run with all values
for t in range(len(series[0]) - 1, -1, -1):
    if any(x[t] is None for x in series): break
    s0 = t
rets = [x[s0:] for x in series]; target = list(basket.values())
print("canasta " + ", ".join(f"{k} {w:.0%}" for k, w in basket.items()))
print(f"ventana {M['months'][s0]} a {M['months'][-1]} ({len(rets[0])} m), 10pb")
print("regla     valor final crec./año  caída m.  rotac./año  operac.")
res = {}
for mode in MODES:
    r = res[mode] = simulate(rets, target, mode)
    print(f"{NOMBRE[mode]:10} {r['end']:7.3f}  {r['cagr']:8.2%}  {r['mdd']:7.1%}"
          f"  {r['turn']:8.1%}  {r['trades']:5d}")

print("\nCambiando el ancho de la banda (10pb por lado)")
for b in (0.02, 0.05, 0.10, 0.20):
    r = simulate(rets, target, "band", band=b)
    print(f"+/-{b * 100:2.0f}pt  valor final {r['end']:.3f}  operac. {r['trades']:3d}"
          f"  rotac./año {r['turn']:.1%}")

# run the same inputs through the screen engine with node (skipped without node)
node = shutil.which("node")
if node:
    js = ("import * as E from " + json.dumps((ROOT / "engine/engine.js").as_uri()) + ";"
          "const d=JSON.parse(require_stdin);"
          "console.log(JSON.stringify(d.modes.map(m=>E.simulateRebalance(d.rets,d.target,"
          "{mode:m,band:0.10,costBps:10}).end)));")
    js = js.replace("require_stdin", "(await new Promise(r=>{let s='';process.stdin.on("
                    "'data',c=>s+=c);process.stdin.on('end',()=>r(s));}))")
    p = subprocess.run([node, "--input-type=module", "-e", js], capture_output=True,
                       text=True, input=json.dumps(dict(rets=rets, target=target,
                                                        modes=list(MODES))))
    ends = json.loads(p.stdout)
    diff = max(abs(a - res[m]["end"]) for a, m in zip(ends, MODES))
    print(f"\nmayor diferencia de valor final con engine.js en node: {diff:.1e}")
else:
    print("\nnode no encontrado: se omite la comprobación con el motor")
