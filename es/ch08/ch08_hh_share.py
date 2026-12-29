"""Cap. 8: cuántos días forman la volatilidad de 252 días del gas; relación con crudo.

Lee la fuente EIA del sitio, toma los últimos 252 rendimientos log de Henry Hub,
calcula la parte de cada día en la varianza y la volatilidad sin los días grandes.
Luego imprime la fila del WTI de las correlaciones de fin de mes.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch08/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data" / "cm_energy_us" / "risk.json"))["assets"]

S = {}
for s in uni["symbols"]:
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{s['src']['id']}.parquet")
    x = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    S[s["base"]] = x[x > 0]
cnt = pd.concat(S, axis=1).notna().sum(axis=1)
cal = cnt[cnt >= 4].index
px = {}
for k, x in S.items():
    r = x.reindex(cal.union(x.index[:0])).ffill()
    px[k] = r[r.index >= x.index[0]]
px = pd.DataFrame(px).ffill()
ret = np.log(px).diff()

w = ret["HenryHub"].dropna().iloc[-252:]
dev2 = (w - w.mean()) ** 2
share = (dev2 / dev2.sum()).sort_values(ascending=False)
print(f"Henry Hub, ventana de 252 días: {w.index[0]:%Y-%m-%d} ~ {w.index[-1]:%Y-%m-%d}")
print(f"vol. 252 días {w.std() * np.sqrt(252):.1%} (sitio {risk['HenryHub']['vol365']:.1%})")
print("\ncinco días de mayor peso  rend. simple  peso  acum.")
acc = 0.0
for d in share.index[:5]:
    acc += share[d]
    print(f"  {d:%Y-%m-%d}        {np.expm1(w[d]):+9.1%}   {share[d]:5.1%}  {acc:5.1%}")
for n in (1, 3, 5):
    rest = w.drop(share.index[:n])
    print(f"vol. 252 días sin los {n} mayores: {rest.std() * np.sqrt(252):.1%}")
for n, key in ((21, "vol30"), (63, "vol90")):
    v = ret["HenryHub"].dropna().iloc[-n:].std() * np.sqrt(252)
    print(f"vol. {n} días: {v:.1%} (sitio {risk['HenryHub'][key]:.1%})")
worst = np.expm1(ret["HenryHub"]).idxmin()
print(f"peor día {worst:%Y-%m-%d} en la ventana: {'sí' if worst in w.index else 'no'}")

m = np.log(px.resample("ME").last()).diff().dropna(how="all")
c = m.corr()
print("\ncorr. de rend. log a fin de mes, historia completa (fila WTI)")
print("  " + "  ".join(f"{k}={c.loc['WTI', k]:.2f}" for k in c.columns if k != "WTI"))
print(f"diésel-queroseno de avión {c.loc['NYHDiesel', 'GulfJet']:.2f}, "
      f"promedio del gas natural {c['HenryHub'].drop('HenryHub').mean():.2f}")
