"""Chapter 18: the research screen's Holm adjustment in Python, checked against the site.

[1][2] read the p-values in data/<group>/seasonality.json (site data).
If node is present, holm() in engine/engine2.js is called to check the values match.
[3] is a synthetic experiment: 27 studies with no effect at all, simulated many times.
"""
import json
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch18/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def holm(ps):
    """As engine2.js lines 191-195: smallest p first, (m - rank) x p, monotone."""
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
    keys = [("Mon Tue Wed Thu Fri Sat Sun".split())[int(k)] for k in a["dow"]]
    keys += ["Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(k) - 1]
             for k in a["month"]]
    ps = [x["p"] for x in a["dow"].values()] + [x["p"] for x in a["month"].values()]
    adj, js = holm(ps), holm_js(ps)
    live = [p for p in ps if p is not None]
    print(f"[{n}] {ds} {asset}: {len(live)} tests ({len(ps) - len(live)} blank),"
          f" raw p<0.05: {sum(p < 0.05 for p in live)},"
          f" after adjustment: {sum(p is not None and p < 0.05 for p in adj)}")
    for k, p, q in zip(keys, ps, adj):
        if p is not None and (p < 0.2 or k == "Fri"):
            print(f"    {k:<6} p={p:.3f} -> Holm {q:.3f}")
    print("    same as engine2.holm run by node:",
          "node not found" if js is None else
          all(abs((x or 0) - (y or 0)) < 1e-12 for x, y in zip(adj, js)))
    print("    method field, last part:", S["method"].split("; ", 1)[1][:38])

print()
print("[3] Synthetic: 27 independent studies with no effect, 20,000 runs (seed 7)")
rnd, K, T = random.Random(7), 27, 20000
raw_any = holm_any = 0
raw_cnt = 0
for _ in range(T):
    ps = [rnd.random() for _ in range(K)]
    hits = sum(p < 0.05 for p in ps)
    raw_cnt += hits
    raw_any += hits > 0
    holm_any += any(q < 0.05 for q in holm(ps))
print(f"    formula: 1 - 0.95^27 = {1 - 0.95 ** K:.3f}; "
      f"expected passes 27 x 0.05 = {K * 0.05:.2f}")
print(f"    simulated: at least one {raw_any / T:.3f}, mean passes {raw_cnt / T:.2f}")
print(f"    one or more after Holm: {holm_any / T:.3f}")
