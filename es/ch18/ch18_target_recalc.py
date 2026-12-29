"""Capítulo 18: reconstruye objetivo = round(0.6 x mediana de vol. de diseño, 0.01).

Las nueve series de referencia vienen de las copias públicas en raw/. No se imprimen
niveles de precio, solo la mediana de volatilidad móvil y el número de observaciones.
El registro usó el cargador del sitio (cm_loader); aquí se leen las fuentes directas.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch18/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
RAW = ROOT / "raw"
DESIGN_END, HOLD_START, RATIO = "2023-12-31", "2024-01-01", 0.6


def s(idx, val):
    x = pd.Series(pd.to_numeric(val, errors="coerce").values,
                  index=pd.to_datetime(idx.astype(str)))
    x = x[~x.index.duplicated(keep="last")].sort_index()
    return x[x > 0]                       # descarta cero o menos (WTI el 2020-04-20)


def etf(code):
    d = pd.read_parquet(RAW / "etf_kr" / f"{code}.parquet")
    return s(d["basDt"], d["clpr"])


def gold_krx():
    d = pd.read_parquet(RAW / "commodity_cache" / "gold.parquet")
    d = d[d["srtnCd"] == "04020000"]      # oro 99.99, 1 kg
    return s(d["date"], d["clpr"])


def ecos():
    d = pd.read_parquet(RAW / "ecos_731Y003.parquet")
    return s(d["TIME"], d["DATA_VALUE"])


def h10():
    d = pd.read_parquet(RAW / "parsed" / "h10_daily.parquet")
    col = [c for c in d.columns if c.startswith("BRD|JRXWTFB_N.B")][0]
    return s(d.index, d[col])


def eia(sid):
    d = pd.read_parquet(RAW / "eia" / f"{sid}.parquet")
    return s(d["period"], d["value"])


def nass(key):
    d = pd.read_parquet(RAW / "nass" / f"{key}.parquet")
    return s(d["date"], d["value"])


def wb(col):
    d = pd.read_parquet(RAW / "parsed" / "wb_monthly.parquet")
    x = pd.to_numeric(d[col], errors="coerce").dropna()
    x.index = pd.DatetimeIndex(x.index) + pd.offsets.MonthEnd(0)
    return x[(x > 0) & (x.index >= "1990-01-01")]


SERIES = [("cm_etf", lambda: etf("132030"), False),
          ("cm_metal", gold_krx, False),
          ("cm_energy", lambda: etf("261220"), False),
          ("cm_grain", lambda: etf("271060"), False),
          ("cm_fx", ecos, False), ("cm_fx_us", h10, False),
          ("cm_energy_us", lambda: eia("RWTC"), False),
          ("cm_grain_us", lambda: nass("CORN"), True),
          ("cm_metal_us", lambda: wb("Gold"), True)]

print(f"{'grupo':<12} n diseño vent mediana objet. sellado n reserv.")
hit = 0
for ds, load, monthly in SERIES:
    c = load()
    des = c[c.index <= DESIGN_END]
    win = 12 if monthly else 252
    v = np.log(des).diff().dropna().rolling(win).std() * np.sqrt(win)
    med = float(v.dropna().median())
    target = round(RATIO * med, 2)
    reg = json.load(open(ROOT / "sealed" / f"registry_{ds}.json", encoding="utf-8"))
    sealed = reg["studies"][0]["params"]["target"]
    hit += target == sealed
    n_hold = int((c.index >= HOLD_START).sum())
    print(f"{ds:<13}{len(des):>6} {win:>4} {med:>7.4f} {target:>6.2f}"
          f" {sealed:>7.2f} {n_hold:>7}")
print(f"grupos cuyo objetivo reconstruido iguala al sellado: {hit}/{len(SERIES)}")
print("las cuentas del holdout llegan a la fecha de la copia: pueden diferir")
