"""Capítulo 15: cuenta invertir por partes frente a todo de una vez en cada mes
de inicio (monthly.json).
Versión de dcaVsLump de engine.js. De una vez = todo en el mes 0; por partes = 1/H
al mes, al inicio de cada mes. Sin interés ni costo. Razón = de una vez / por partes.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch15/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def quantile(a, q):                      # quantile de engine.js (lineal)
    s = sorted(a); p = (len(s) - 1) * q; i = int(p)
    return s[i] + (s[i + 1] - s[i]) * (p - i) if i + 1 < len(s) else s[i]

def dca_vs_lump(r, H):
    out = []
    for s in range(len(r) - H + 1):
        lump, dca = 1.0, 0.0
        for k in range(H):
            dca += 1 / H; lump *= 1 + r[s + k]; dca *= 1 + r[s + k]
        out.append((lump, dca))
    return out

def common_start(r):                     # commonWindow de engine.js (una serie)
    s = len(r)
    for t in range(len(r) - 1, -1, -1):
        if r[t] is None: break
        s = t
    return s

def load(grp):
    return json.load(open(ROOT / "data" / grp / "monthly.json", encoding="utf-8"))

print("== 1. Periodo de diseño (ventanas hasta 2023-12), 14 series mensuales ==")
print("ventanas, % en que ganó invertir por partes, cuantiles de una vez/por partes")
print("serie     | 36m: n gana med | 60m: n gana  10%  50%  90%")
for grp in ("cm_metal_us", "cm_grain_us"):
    M = load(grp)
    end = M["months"].index("2023-12") + 1
    for k, r in M["returns"].items():
        r = r[common_start(r):end]
        cells = []
        for H in (36, 60):
            w = dca_vs_lump(r, H)
            win = sum(d > l for l, d in w) / len(w)
            ratio = [l / d for l, d in w]
            qs = [quantile(ratio, q) for q in ((0.5,) if H == 36 else (0.1, 0.5, 0.9))]
            cells.append(f"{len(w):4d}{win:5.0%} " + " ".join(f"{x:.2f}" for x in qs))
        print(f"{k:9} | {cells[0]:>18} | {cells[1]:>27}")

print("\n== 2. Hasta el final de los datos (holdout incluido), ventanas de 36 meses ==")
for grp, k in (("cm_metal_us", "Gold"), ("cm_grain_us", "CORN")):
    M = load(grp); r = M["returns"][k]; s0 = common_start(r)
    w = dca_vs_lump(r[s0:], 36)
    win = sum(d > l for l, d in w) / len(w)
    print(f"{k:5} {M['months'][s0]}~{M['months'][-1]} n={len(w)}, ganó por partes {win:.0%}")

print("\n== 3. Pantalla reproducida: ETF de referencia, 12 meses, KRW 12,000,000")
M = load("cm_etf"); k = "KODEXGoldF"; r = M["returns"][k]; s0 = common_start(r)
w = dca_vs_lump(r[s0:], 12); amt = 12_000_000
print(f"datos {M['months'][s0]}~{M['months'][-1]}, {len(w)} meses de inicio")
print(f"meses de inicio donde ganó por partes {sum(d > l for l, d in w) / len(w):.0%}")
for name, xs, q in (("mediana de una vez", [l for l, _ in w], 0.5),
                    ("mediana por partes", [d for _, d in w], 0.5),
                    ("una vez pct 10", [l for l, _ in w], 0.1),
                    ("por partes pct 10", [d for _, d in w], 0.1)):
    print(f"{name:15} KRW {amt * quantile(xs, q):12,.0f}")
ratio = [d / l for l, d in w]
print(f"gráfico (por partes / de una vez): {min(ratio):.2f} a {max(ratio):.2f}")
