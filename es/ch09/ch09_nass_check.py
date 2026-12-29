"""Cap. 9: leer siete precios agrícolas mensuales de NASS y cotejar las cifras.

Arma las series como cm_loader._nass (último duplicado, sin <= 0), recalcula la
volatilidad de 36 meses y la caída máxima con rendimientos log mensuales y coteja
risk.json. Luego imprime correlaciones, la fila del maíz y la vol. por década.
"""
import json, os, sys
from itertools import combinations
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch09/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = ROOT / "data" / "cm_grain_us"
uni = json.load(open(ROOT / "pipeline" / "universe_cm_grain_us.json", encoding="utf-8"))
risk = json.load(open(D / "risk.json"))["assets"]
corr = json.load(open(D / "corr.json"))

S = {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "nass" / f"{s['src']['key']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["date"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    S[s["base"]] = x[x > 0]
px = pd.DataFrame(S).ffill()
ret = np.log(px).diff()
print(f"rango {px.index[0]:%Y-%m} ~ {px.index[-1]:%Y-%m}, {len(px)} meses, "
      f"min_rows {uni['min_rows']}")

print("\ngrano     vol-36m  sitio  caída-máx   sitio  hoy desde máximo")
for k in S:
    r = ret[k].dropna()
    v36 = r.iloc[-36:].std() * np.sqrt(12)
    c = px[k].dropna()
    mdd = (c / c.cummax() - 1).min()
    cur = c.iloc[-1] / c.max() - 1
    print(f"{k:<9}{v36:7.1%}{risk[k]['vol365']:9.1%}{mdd:10.1%}"
          f"{risk[k]['mdd']:9.1%}{cur:12.1%}")

C = ret.corr()
pairs = [C.loc[a, b] for a, b in combinations(S, 2)]
print(f"\ncorr. media de pares, todos los años: {np.mean(pairs):.2f} ({len(pairs)} pares)")
print("con maíz: " + "  ".join(f"{k}={C.loc['CORN', k]:.2f}" for k in S if k != "CORN"))

names = corr["assets"]
i = names.index("CORN")
for key, n in (("m365", 36), ("m90", 12)):
    mine = ret.iloc[-n:].corr()
    row = corr[key][i]
    same = all(abs(round(mine.loc["CORN", k], 2) - row[j]) < 0.011
               for j, k in enumerate(names))
    print(f"ventana {n} meses, fila maíz (sitio {key}): "
          + " ".join(f"{v:.2f}" for v in row) + f" -> {'igual' if same else 'difiere'}")

print("\nvolatilidad anualizada por década")
cuts = [("1990-01", "1999-12"), ("2000-01", "2009-12"),
        ("2010-01", "2019-12"), ("2020-01", "2026-12")]
print("grano     " + "".join(f"{a[:4]}~{b[2:4]}  " for a, b in cuts))
for k in S:
    v = [ret[k].loc[a:b].std() * np.sqrt(12) for a, b in cuts]
    print(f"{k:<9}" + "".join(f"{x:9.1%}" for x in v))
n = [ret["CORN"].loc[a:b].dropna().size for a, b in cuts]
print("cambios mensuales por periodo:", n)
