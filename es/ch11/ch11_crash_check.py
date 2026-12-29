"""Cap. 11: leer las tablas de caída conjunta (crash.json) y recontar los mensuales.
Revisa además de dónde sale el umbral (la marca monthly de run_cm_data.py).
"""
import ast, json, os, sys
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch11/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = ["cm_energy_us", "cm_metal_us", "cm_grain_us", "cm_fx_us",
          "cm_metal", "cm_energy", "cm_grain", "cm_fx"]

# 1) grupos con marca monthly en SETS del ejecutor (reciben el umbral -10%)
src = (ROOT / "pipeline" / "run_cm_data.py").read_text(encoding="utf-8")
sets = next(n.value for n in ast.parse(src).body
            if isinstance(n, ast.Assign) and n.targets[0].id == "SETS")
monthly = [k.value for k, v in zip(sets.keys, sets.values)
           if any(kw.arg == "monthly" for kw in v.keywords)]
print("grupos marcados como mensuales:", monthly)

def J(g, name):
    return json.load(open(ROOT / "data" / g / f"{name}.json", encoding="utf-8"))

# 2) resumen de las tablas guardadas de caída conjunta
print("\ngrupo          umbral    obs  conjuntas parte")
for g in GROUPS:
    c, r = J(g, "crash"), J(g, "risk")["assets"]
    n_obs = r[c["ref"]]["days"]
    tot = sum(c["days_half_or_more_by_year"].values())
    print(f"{g:<14} {c['threshold']:+.2f} {n_obs:>7} {tot:>8} {tot / n_obs:6.1%}")

# 3) energía (diario): conteo por año y días principales
c = J("cm_energy_us", "crash")
yrs = c["days_half_or_more_by_year"]
print("\nenergía por año:", ", ".join(f"{y} {n}" for y, n in yrs.items()))
big = {y: n for y, n in yrs.items() if n >= 20}
print(f"años con 20+ días {list(big)} suman {sum(big.values())} días "
      f"/ total {sum(yrs.values())} días")
print("días principales (primeros 6):")
for d in c["top_days"][:6]:
    print(f"  {d['date']} parte {d['share']:.0%} WTI {d['ref']:+.1%} n={d['n']}")

# 4) recontar los grupos mensuales desde monthly.json con la misma regla
for g in ("cm_metal_us", "cm_grain_us"):
    m = J(g, "monthly")
    R = pd.DataFrame(m["returns"], index=pd.PeriodIndex(m["months"], freq="M"),
                     dtype=float)
    th = J(g, "crash")["threshold"]
    live = R.notna().sum(axis=1)
    share = (R <= th).sum(axis=1) / live.where(live >= min(10, R.shape[1]))
    hit = share[share >= 0.5]
    print(f"\n{g}, meses recontados ({th:+.0%}): " +
          ", ".join(f"{p} {s:.0%}" for p, s in hit.items()))
    for th2 in (-0.03, -0.05, -0.10):
        k = int(((R <= th2).sum(axis=1) / live >= 0.5).sum())
        print(f"  con umbral {th2:+.0%}: {k} meses")
    saved = sum(J(g, "crash")["days_half_or_more_by_year"].values())
    print(f"  guardados {saved} meses, recontados {len(hit)} meses ->",
          "igual" if saved == len(hit) else "difiere")
