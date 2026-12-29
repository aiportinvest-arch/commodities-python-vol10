"""Chapter 13: redo the portfolio screen (app/portfolio.html) in Python and,
if node exists, check against engine/engine.js. Reads risk.json and corr.json.
"""
import json, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch13/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda g, f: json.load(open(ROOT / "data" / g / f"{f}.json", encoding="utf-8"))

def cov_from(vols, corr):                    # engine.js covFrom
    v = np.asarray(vols); return np.outer(v, v) * np.asarray(corr)

def port_vol(w, cov):                        # engine.js portVol
    w = np.asarray(w); return float(np.sqrt(max(w @ cov @ w, 0)))

def risk_contrib(w, cov):                    # engine.js riskContrib (sum = 1)
    w = np.asarray(w); s = cov @ w; v = w @ s
    return w * s / v if v > 0 else np.zeros_like(w)

def screen(group, picks, ws=0.55, wb=0.40, sv=0.16, bv=0.06,
           ccs=0.3, ccb=0.05, csb=0.1, amount=100_000_000):
    """Same order as run() in portfolio.html: picked assets + stocks + bonds."""
    risk, C = J(group, "risk")["assets"], J(group, "corr")
    pool = C["assets_all"]; m365, m90 = C["m365_all"], C["m90_all"]
    n = len(picks); w = [p[1] for p in picks] + [ws, wb]
    vols = [risk[a]["vol365"] if risk[a]["vol365"] is not None else risk[a]["vol90"]
            for a, _ in picks] + [sv, bv]
    corr = np.eye(n + 2)
    for i in range(n + 2):
        for j in range(n + 2):
            if i == j: continue
            if i < n and j < n:
                a, b = pool.index(picks[i][0]), pool.index(picks[j][0])
                corr[i, j] = m365[a][b] if m365[a][b] is not None else m90[a][b]
            elif i < n or j < n:
                corr[i, j] = ccs if n in (i, j) else ccb
            else:
                corr[i, j] = csb
    cov = cov_from(vols, corr); rc = risk_contrib(w, cov)
    stress = sum(wt * (risk[a]["worst_week"] or 0) for a, wt in picks) * amount
    return w, vols, corr, port_vol(w, cov), rc, stress

picks = [("GOLD", 0.03), ("GOLD100", 0.015), ("KODEXGoldAct", 0.005)]   # defaults
w, vols, corr, v, rc, stress = screen("cm_metal", picks)
print("[KR metals, default inputs] weights:", ", ".join(f"{a} {x:.1%}" for a, x in picks))
print("volatility:", ", ".join(f"{x:.1%}" for x in vols))
print(f"ETF weight {sum(w[:3]):.1%}, portfolio volatility {v:.1%}, "
      f"ETF risk share {rc[:3].sum():.0%}, stress KRW {stress:,.0f}")
print("risk shares:", ", ".join(f"{x:.0%}" for x in rc))

node = shutil.which("node")
if node:
    eng = (ROOT / "engine" / "engine.js").resolve().as_uri()
    js = (f"const E = await import('{eng}'); const [w,c] = JSON.parse(process.argv[1]);"
          "const k = E.covFrom(c.vols, c.corr);"
          "console.log(JSON.stringify([E.portVol(w,k), E.riskContrib(w,k)]));")
    arg = json.dumps([w, {"vols": vols, "corr": corr.tolist()}])
    out = subprocess.run([node, "--input-type=module", "-e", js, arg],
                         capture_output=True, text=True).stdout
    jv, jrc = json.loads(out)
    print(f"node engine.js: volatility {jv:.6f}, Python {v:.6f}, "
          f"largest risk-share gap {np.abs(np.array(jrc) - rc).max():.1e}")
else:
    print("node not found: the engine.js check is skipped")

print("\n[Slot cap vs risk share] Korea metals GOLD alone, other inputs default")
for wt in (0.019, 0.05, 0.076, 0.15):
    rest = (1 - wt) / 0.95                   # keep stocks:bonds = 55:40, total 1
    w, vols, corr, v, rc, _ = screen("cm_metal", [("GOLD", wt)],
                                     ws=0.55 * rest, wb=0.40 * rest)
    print(f"GOLD {wt:5.1%}: portfolio volatility {v:.2%}, GOLD risk share {rc[0]:5.1%}")
