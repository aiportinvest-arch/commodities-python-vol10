"""Cap. 12: el mismo oro en wones de dos formas (contado, fondo cubierto) y won/dólar.
Solo lee los archivos derivados publicados (risk.json) y mensuales (monthly.json).
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch12/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
J = lambda g, f: json.load(open(ROOT / "data" / g / f"{f}.json", encoding="utf-8"))

def monthly(g):
    d = J(g, "monthly")
    return pd.DataFrame(d["returns"], index=pd.PeriodIndex(d["months"], freq="M"),
                        dtype=float)

ROWS = [("cm_metal", "GOLD", "cont. 1kg"), ("cm_metal", "GOLD100", "cont. 100g"),
        ("cm_metal", "KODEXGoldF", "cubierto A"), ("cm_metal", "TIGERGoldF", "cubierto B"),
        ("cm_fx", "USDKRW", "USD/KRW")]
print("[riesgo] vol 21/63/252 días, caída máx., crecimiento anual, peor día")
for g, k, name in ROWS:
    a = J(g, "risk")["assets"][k]
    print(f"{name:<10} {a['vol30']:5.1%} {a['vol90']:5.1%} {a['vol365']:5.1%}"
          f" {a['mdd']:5.0%} {a['cagr_all']:6.1%} {a['worst_day']:6.1%}"
          f" ({a['worst_day_date']}) curtosis {a['kurt']}")

M = pd.concat([monthly("cm_metal")[["GOLD", "GOLD100", "KODEXGoldF", "TIGERGoldF"]],
               monthly("cm_fx")["USDKRW"]], axis=1).dropna()
print(f"\ndatos mensuales: {len(M)} meses ({M.index[0]}~{M.index[-1]})")

print("\n[por año] contado, fondo A, fondo B, FX, A+FX, contado-(A+FX)")
Y = (1 + M).groupby(M.index.year).prod() - 1
Y["A+FX"] = (1 + Y.KODEXGoldF) * (1 + Y.USDKRW) - 1
for y, r in Y.iterrows():
    print(f"{y} {r.GOLD:+7.1%} {r.KODEXGoldF:+7.1%} {r.TIGERGoldF:+7.1%}"
          f" {r.USDKRW:+6.1%} {r['A+FX']:+7.1%} {(r.GOLD - r['A+FX']) * 100:+5.1f}")
sign = ((Y.GOLD - Y.KODEXGoldF) * Y.USDKRW > 0).sum()
print(f"años con diferencia contado-fondo y FX del mismo signo: {sign}/{len(Y)}")

print("\n[correlación mensual]")
C = M.corr()
for a, b in (("GOLD", "GOLD100"), ("KODEXGoldF", "TIGERGoldF"), ("GOLD", "KODEXGoldF"),
             ("GOLD", "TIGERGoldF"), ("GOLD", "USDKRW"), ("KODEXGoldF", "USDKRW")):
    print(f"{a}-{b}: {C.loc[a, b]:+.2f}")
d = M.GOLD - M.KODEXGoldF
print(f"contado - fondo A, dif. mensual: media {d.mean():+.2%}, desv. {d.std():.2%},"
      f" contado arriba en {(d > 0).mean():.0%} de meses")

print("\n[series mundial y nacional, mismos meses] vol. anual, corr. mensual")
W = {"Gold": ["GOLD", "KODEXGoldF"], "Silver": ["KODEXSilverF"],
     "Copper": ["KODEXCopperF", "TIGERCopperSpot"]}
world = monthly("cm_metal_us")
dom = monthly("cm_metal")
pairs = [(world[w], dom[k], w, k) for w, ks in W.items() for k in ks]
pairs.append((monthly("cm_energy_us")["WTI"], monthly("cm_energy")["KODEXWTI"],
              "WTI", "KODEXWTI"))
for ws, ds, wn, dn in pairs:
    x = pd.concat([ws, ds], axis=1, keys=["w", "d"]).loc["2020-02":"2026-10"].dropna()
    v = x.std() * np.sqrt(12)
    print(f"{wn:<7}{v.w:6.1%} | {dn:<16}{v.d:6.1%} | corr {x.w.corr(x.d):+.2f}"
          f" ({len(x)} meses)")
