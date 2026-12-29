"""Cap. 10: leer la H.10 de la Fed con la regla _h10 y revisar dirección y riesgo.

Busca las columnas de h10_daily por las claves de universe_cm_fx_us.json, quita
<= 0 y usa 1/x si invert. Revisa la dirección con la correlación diaria de rend.
log con el índice amplio, antes y después. Coteja vol. de 252 días y caída con
risk.json y pasa la caída al alza del otro lado. No imprime niveles de precio.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch10/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline" / "universe_cm_fx_us.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data" / "cm_fx_us" / "risk.json"))["assets"]
h10 = pd.read_parquet(ROOT / "raw" / "parsed" / "h10_daily.parquet")
print(f"H.10, último día: {h10.index[-1]:%Y-%m-%d}, {h10.shape[1]} columnas")

raw, S = {}, {}
for s in uni["symbols"]:
    key, inv = s["src"]["key"], s["src"].get("invert", False)
    col = [c for c in h10.columns if c.startswith(key)][0]
    x = h10[col].dropna()
    x = x[x > 0]
    raw[s["base"]] = x
    S[s["base"]] = 1.0 / x if inv else x
broad = np.log(S["BROAD"]).diff()

print("\nclave invert  corr. origen  corr. usada    252d     sitio   caída   otro lado")
for s in uni["symbols"]:
    k, inv = s["base"], s["src"].get("invert", False)
    lr = np.log(S[k]).diff()
    c_raw = np.log(raw[k]).diff().corr(broad)
    c_use = lr.corr(broad)
    v = lr.dropna().iloc[-252:].std() * np.sqrt(252)
    mdd = (S[k] / S[k].cummax() - 1).min()
    ok = "igual" if abs(round(v, 4) - risk[k]["vol365"]) < 1e-4 else "dif."
    print(f"{k:<5} {str(inv):<6}{c_raw:+12.2f}{c_use:+14.2f}  {v:6.1%} {ok}"
          f"  {mdd:7.1%}  {1 / (1 + mdd) - 1:+9.0%}")

k = "KRW"
s = np.expm1(np.log(S[k]).diff().dropna())
print(f"\nKRW, peor día {s.min():+.2%} ({s.idxmin():%Y-%m-%d}), "
      f"sitio {risk[k]['worst_day']:+.2%} ({risk[k]['worst_day_date']})")
first = {k: f"{x.index[0]:%Y}" for k, x in S.items()}
print("primer año:", " ".join(f"{k}={v}" for k, v in first.items()))
