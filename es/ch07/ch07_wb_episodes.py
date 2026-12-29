"""Cap. 7: recontar las caídas de los metales con datos del Banco Mundial

Arma las series con la regla de cm_loader._wb (fin de mes, sin <= 0, desde 1990)
y cuenta los episodios más hondos con la misma regla que derive_etf.episodes.
Compara profundidad y fecha del máximo con data/cm_metal_us/drawdowns.json.
"""
import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch07/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
METALS = ["Gold", "Silver", "Platinum", "Copper", "Aluminum", "Nickel", "Zinc"]

wb = pd.read_parquet(ROOT / "raw" / "parsed" / "wb_monthly.parquet")
S = {}
for m in METALS:
    s = pd.to_numeric(wb[m], errors="coerce").dropna()
    s.index = pd.DatetimeIndex(s.index) + pd.offsets.MonthEnd(0)
    s = s[s > 0]
    S[m] = s[s.index >= "1990-01-01"]
print("observaciones:", sorted({len(s) for s in S.values()}), "meses (siete metales)")


def episodes(c, k=3):
    dd = (c / c.cummax() - 1).values
    idx, out, i, n = c.index, [], 0, len(c)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            out.append({"peak": idx[s], "trough": idx[t], "depth": dd[t],
                        "to_trough": t - s,
                        "rec": j - t if j < n else None,
                        "under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    return sorted(out, key=lambda e: e["depth"])[:k]


site = json.load(open(ROOT / "data" / "cm_metal_us" / "drawdowns.json"))
print("\nmetal    máximo~mínimo    caída  máximo-recuperación(meses)  igual al sitio")
for m in METALS:
    for e, se in zip(episodes(S[m]), site["assets"][m]):
        if e["rec"] is None:
            span = f"hasta hoy {e['under']}"
        else:
            span = str(e["to_trough"] + e["rec"])
        ok = abs(e["depth"] - se["depth"]) < 1e-4 and \
            str(e["peak"].date()) == se["peak"]
        print(f"{m:<9}{e['peak']:%Y-%m}~{e['trough']:%Y-%m} "
              f"{e['depth']:6.1%}  {span:>12}  {'sí' if ok else 'no'}")

gold = S["Gold"]
print("\noro frente a su último máximo:", f"{gold.iloc[-1] / gold.max() - 1:.1%}",
      "| última observación:", f"{gold.index[-1]:%Y-%m}")
lr = pd.DataFrame({m: np.log(S[m]).diff() for m in METALS}).dropna()
c = lr.corr()
print("\ncorrelación mensual de rend. log, historia completa (fila del oro):",
      " ".join(f"{m}={c.loc['Gold', m]:.2f}" for m in METALS[1:]))
print("cobre-aluminio:", f"{c.loc['Copper', 'Aluminum']:.2f}",
      "cobre-zinc:", f"{c.loc['Copper', 'Zinc']:.2f}")
