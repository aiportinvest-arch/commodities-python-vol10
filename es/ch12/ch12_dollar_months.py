"""Cap. 12: cambios mensuales de materias primas según subió o bajó el índice amplio.
Solo lee los archivos publicados de rendimientos mensuales (monthly.json).
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch12/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load(folder):
    d = json.load(open(ROOT / "data" / folder / "monthly.json", encoding="utf-8"))
    return pd.DataFrame(d["returns"], index=pd.PeriodIndex(d["months"], freq="M"),
                        dtype=float)

usd = load("cm_fx_us")["BROAD"].loc["2006-02":]
cm = pd.concat([load(g) for g in ("cm_metal_us", "cm_energy_us", "cm_grain_us")],
               axis=1).loc["2006-02":]
up = usd > 0                      # meses de dólar al alza; 0 o menos = baja
print(f"meses del dólar {usd.notna().sum()} ({usd.index[0]}~{usd.dropna().index[-1]}),"
      f" alza {int(up.sum())}, baja o sin cambio {int((~up & usd.notna()).sum())}")

print("\nserie         meses(al/ba)   al alza  a la baja  dif. % caída(al/ba)  corr")
rows = []
for c in cm:
    x = pd.concat([cm[c], usd], axis=1, keys=["x", "u"]).dropna()
    a, b = x.x[x.u > 0], x.x[x.u <= 0]
    gap = (b.mean() - a.mean()) * 100
    rows.append((c, gap))
    print(f"{c:<13} {len(x):3} ({len(a)}/{len(b)}) {a.mean():+7.2%} {b.mean():+7.2%}"
          f" {gap:5.1f}   {(a < 0).mean():4.0%} / {(b < 0).mean():4.0%}"
          f"  {x.x.corr(x.u):+.2f}")
print("cinco mayores diferencias:", ", ".join(c for c, g in sorted(rows, key=lambda r: -r[1])[:5]))

print("\n[cuartiles del cambio mensual del dólar] media (% de meses a la baja)")
q1, q3 = usd.quantile([0.25, 0.75])
print(f"cuartil más débil <= {q1:+.2%}, cuartil más fuerte >= {q3:+.2%}")
for c in ("Gold", "Copper", "WTI", "CORN"):
    x = pd.concat([cm[c], usd], axis=1, keys=["x", "u"]).dropna()
    parts = {"fuerte": x.x[x.u >= q3], "medio": x.x[(x.u > q1) & (x.u < q3)],
             "débil": x.x[x.u <= q1]}
    s = "  ".join(f"{k} {v.mean():+.2%}({(v < 0).mean():.0%})" for k, v in parts.items())
    print(f"{c:<7} {s}  todo {x.x.mean():+.2%}")

print("\n[dos mitades] correlación / diferencia (puntos)")
for c in ("Gold", "Silver", "Copper", "WTI", "HenryHub", "CORN", "WHEAT"):
    out = []
    for a, b in (("2006-02", "2014-12"), ("2015-01", "2026-12")):
        x = pd.concat([cm[c], usd], axis=1, keys=["x", "u"]).loc[a:b].dropna()
        gap = x.x[x.u <= 0].mean() - x.x[x.u > 0].mean()
        out.append(f"{x.x.corr(x.u):+.2f} / {gap * 100:4.1f}")
    print(f"{c:<9} primera {out[0]}   segunda {out[1]}")

print("\n[meses de los mayores movimientos del dólar]")
ext = usd.dropna().sort_values()
for p in list(ext.index[-6:][::-1]) + list(ext.index[:6]):
    v = cm.loc[p, ["Gold", "Copper", "WTI", "CORN"]]
    print(f"{p} USD {usd[p]:+.1%} | " + " ".join(f"{k} {x:+.1%}" for k, x in v.items()))
