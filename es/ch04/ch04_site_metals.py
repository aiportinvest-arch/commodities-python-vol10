"""Capítulo 4: rehace las tablas de riesgo y caídas con los datos mensuales de metales y
las compara con los valores guardados del sitio. Lee raw/parsed/wb_monthly.parquet,
data/cm_metal_us/risk.json y drawdowns.json. No imprime niveles de precio.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch04/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]
WY = 36   # 'ventana larga' mensual (la clave sigue vol365, son 36 meses)

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
closes = {}
for k in METALS:   # como cm_loader._wb: fechas a fin de mes, solo positivos, desde 1990
    s = pd.to_numeric(wb[k], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    closes[k] = s[(s > 0) & (s.index >= "1990-01-01")]
C = pd.DataFrame(closes)
R = np.log(C).diff()


def episodes(close, k=3):
    """Misma regla que derive_etf.episodes: punto más bajo de cada tramo bajo el pico."""
    dd = (close / close.cummax() - 1).values
    eps, i, n = [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append((float(round(dd[t], 4)), str(close.index[s].date())[:7],
                        str(close.index[j].date())[:7] if j < n else "aún no",
                        (j if j < n else n - 1) - s))
            i = j
        else:
            i += 1
    return sorted(eps)[:k]


site_r = json.load(open(ROOT / "data/cm_metal_us/risk.json", encoding="utf-8"))
site_d = json.load(open(ROOT / "data/cm_metal_us/drawdowns.json", encoding="utf-8"))
print(f"datos {C.index[0]:%Y-%m}~{C.index[-1]:%Y-%m}, {len(C)} meses")
print("serie     vol 36m     desde pico  caída máx | ¿igual al guardado?")
bad = 0
for k in METALS:
    v = R[k].dropna().iloc[-WY:].std() * np.sqrt(12)
    cur = C[k].iloc[-1] / C[k].max() - 1
    mdd = (C[k] / C[k].cummax() - 1).min()
    s = site_r["assets"][k]
    same = all(abs(a - b) < 6e-5 for a, b in
               ((v, s["vol365"]), (cur, s["cur_dd"]), (mdd, s["mdd"])))
    bad += not same
    print(f"{k:<9} {v:>10.1%} {cur:>9.1%} {mdd:>9.1%} | {'igual' if same else 'DISTINTO'}")

print("\nTres caídas más profundas (profundidad, mes del pico, mes de recuperación, meses bajo)")
for k in ("Gold", "Copper", "Nickel"):
    mine = episodes(C[k])
    saved = [(e["depth"], e["days_under"]) for e in site_d["assets"][k][:3]]
    ok = [(a[0], a[3]) for a in mine] == saved
    bad += not ok
    print(f"{k}: {mine}  {'igual que' if ok else 'distinto de'} lo guardado")

# Tabla 4.4 del libro principal: correlación mensual de feb. 2006 a oct. 2026
for name, X in (("rend. logarítmicos", R), ("rendimientos simples", C.pct_change())):
    X = X.loc["2006-02-01":]
    m = X.corr()
    up = m.values[np.triu_indices(len(METALS), 1)]
    print(f"{name} ({len(X)} meses): oro-plata {m.loc['Gold', 'Silver']:.2f},"
          f" cobre-zinc {m.loc['Copper', 'Zinc']:.2f}, media de 21 pares {up.mean():.2f}")
print("valores que difieren:", bad)
