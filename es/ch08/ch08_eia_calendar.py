"""Cap. 8: leer las siete series de la EIA con las reglas del sitio y alinearlas.

Sigue cm_loader._eia (quita valores <= 0) y el calendario EIA de load_cm (fechas
con dato en la mitad o más de las series; los huecos repiten el último valor),
recalcula celdas de riesgo y coteja risk.json. Solo se imprimen rendimientos.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch08/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json", encoding="utf-8"))
site = json.load(open(ROOT / "data" / "cm_energy_us" / "risk.json"))["assets"]

raw, dropped = {}, {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{s['src']['id']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    dropped[s["base"]] = x[x <= 0].index.strftime("%Y-%m-%d").tolist()
    raw[s["base"]] = x[x > 0]
print("días quitados (valor <= 0):", {k: v for k, v in dropped.items() if v})

# load_cm líneas 157-169: fecha con dato en la mitad o más (4 de 7) series
cnt = pd.concat(raw, axis=1).notna().sum(axis=1)
need = (len(raw) + 1) // 2
cal = cnt[cnt >= need].index
print(f"calendario común: {len(cal)} días (fechas con dato en {need}+ series)")
C = {}
for k, x in raw.items():
    r = x.reindex(cal.union(x.index[:0])).ffill()
    C[k] = r[r.index >= x.index[0]].dropna()
print("\nserie      filas fuente  filas cal.")
for k in raw:
    print(f"{k:<13}{len(raw[k]):8d}{len(C[k]):9d}")

px = pd.DataFrame(C).ffill()
ret = np.log(px).diff()
w = ret.loc["2020-04-15":"2020-04-23", "WTI"]
print("\nWTI, rendimiento simple diario, mediados de abril de 2020")
for d, v in w.items():
    print(f"  {d:%Y-%m-%d}  {np.expm1(v):+7.1%}")

print("\nserie          vol21  vol63  vol252  sitio252  peor día")
for k in raw:
    r = ret[k].dropna()
    v = [r.iloc[-n:].std() * np.sqrt(252) for n in (21, 63, 252)]
    s = np.expm1(r)
    ok = abs(round(v[2], 4) - site[k]["vol365"]) < 1e-4
    print(f"{k:<13}{v[0]:6.1%}{v[1]:7.1%}{v[2]:8.1%}{site[k]['vol365']:10.1%}"
          f"  {s.min():+.1%} {s.idxmin():%Y-%m-%d} {'igual' if ok else 'difiere'}")

s = np.expm1(ret["WTI"].dropna())
print(f"\nWTI, curtosis en exceso: {s.kurt():.1f} (sitio {site['WTI']['kurt']})")
s2 = s.drop(pd.Timestamp("2020-04-21"))
print(f"sin solo el 2020-04-21: {s2.kurt():.1f}")
