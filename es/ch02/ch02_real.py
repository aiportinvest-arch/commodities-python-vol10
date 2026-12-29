"""Capítulo 2, datos reales: lee las 7 series mensuales de metales del Banco Mundial
con la misma regla que cm_loader._wb, rehace la tabla de riesgo y la compara con
data/cm_metal_us/risk.json. No imprime niveles de precio (solo índice y razones)."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch02/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
pub = json.load(open(ROOT / "data" / "cm_metal_us" / "risk.json", encoding="utf-8"))
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]


def series(col):                     # mismo proceso que _wb en cm_loader.py
    s = pd.to_numeric(wb[col], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    s = s[s > 0]
    return s[s.index >= "1990-01-01"]


asof = pd.Timestamp(pub["asof"])
closes = pd.DataFrame({m: series(m) for m in METALS}).ffill()
closes = closes[closes.index <= asof]
print(f"[1] corte {asof.date()}, {len(closes)} observaciones mensuales")
print("  serie    índice  cagr  vol36   MDD   VaR95  CVaR95  peor mes  curt | vs público")
diffs = []
for m in METALS:
    c = closes[m].dropna()
    r = np.log(c).diff().dropna()
    simple = np.expm1(r)
    q95 = simple.quantile(0.05)
    yrs = (c.index[-1] - c.index[0]).days / 365.25
    mine = {"cagr_all": (c.iloc[-1] / c.iloc[0]) ** (1 / yrs) - 1,
            "vol365": r.iloc[-36:].std() * np.sqrt(12),
            "mdd": (c / c.cummax() - 1).min(), "var95": q95,
            "cvar95": simple[simple <= q95].mean(), "worst_day": simple.min(),
            "kurt": simple.kurt()}
    p = pub["assets"][m]
    d = max(abs(round(mine[k], 4) - p[k]) for k in mine if k != "kurt")
    diffs.append(d)
    print(f"  {m:9s}{c.iloc[-1] / c.iloc[0] * 100:6.0f} {mine['cagr_all']:6.1%}"
          f" {mine['vol365']:6.1%} {mine['mdd']:6.0%} {mine['var95']:7.2%}"
          f" {mine['cvar95']:7.2%} {mine['worst_day']:6.1%} {simple.idxmin():%Y-%m}"
          f" {mine['kurt']:4.1f} | dif. máx. {d:.4f}")
print(f"  las siete series coinciden con los valores públicos a 4 decimales: {max(diffs) < 1e-9}")


def episodes(close, k=3):            # misma regla que episodes en derive_etf.py
    dd = (close / close.cummax() - 1).values
    idx, eps, i, n = close.index, [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append((dd[t], idx[s], idx[t], idx[j] if j < n else None, j - s))
            i = j
        else:
            i += 1
    return sorted(eps, key=lambda e: e[0])[:k]


print("[2] Los 3 episodios de caída más profundos (pico = índice 100)")
for m in ("Gold", "Copper"):
    c = closes[m]
    for depth, pk, tr, rec, under in episodes(c):
        r_txt = f"{rec:%Y-%m}" if rec is not None else "aún no"
        print(f"  {m:8s} pico {pk:%Y-%m}=100  fondo {tr:%Y-%m}={100 * (1 + depth):5.1f}"
              f"  regresa {r_txt}  bajo el pico {under} meses")
pd_ = json.load(open(ROOT / "data" / "cm_metal_us" / "drawdowns.json",
                     encoding="utf-8"))["assets"]["Gold"][0]
print("[3] La mayor caída del oro en drawdowns.json público:", pd_["peak"], pd_["trough"],
      pd_["depth"], pd_["recovered"], "al_fondo", pd_["to_trough_days"],
      "recuperación", pd_["recovery_days"], "bajo_pico", pd_["days_under"])
