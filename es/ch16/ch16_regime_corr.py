"""Capítulo 16: correlación en tormentas, grupo por grupo, a partir de regime.json.

derive_etf.py guarda la correlación media de los 10 primeros (avg_corr_top10) por
régimen; aquí se juntan alza y baja en calma y tormenta, ponderando por días.
Historia completa; no es la prueba H3.
"""
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch16/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
GROUPS = ["cm_etf", "cm_metal", "cm_metal_us", "cm_energy", "cm_energy_us",
          "cm_grain", "cm_grain_us", "cm_fx", "cm_fx_us"]

def pooled(stats, vol):
    """Promedio de alza y baja, ponderado por días, en una clase de volatilidad."""
    parts = [s for k, s in stats.items() if k.startswith(vol + "_")]
    n = sum(s["days"] for s in parts)
    c = sum(s["avg_corr_top10"] * s["days"] for s in parts) / n
    v = sum(s["vol_ann"] * s["days"] for s in parts) / n
    return n, c, v

print("grupo       unidad | corr calma (n) | corr torm. (n)  | dif.")
for g in GROUPS:
    d = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))
    reg = json.load(open(ROOT / "sealed" / f"registry_{g}.json", encoding="utf-8"))
    unit = "m" if reg.get("calendar") == "monthly" else "d"
    nc, cc, vc = pooled(d["stats"], "calm")
    ns, cs, vs = pooled(d["stats"], "stormy")
    print(f"{g:13} {unit} | {cc:5.2f} ({nc:5d}) |"
          f" {cs:6.2f} ({ns:5d})  | {cs - cc:+.2f}")

print("\nUna celda (calm_down vs la mayor de las dos celdas de tormenta)")
for g in ("cm_metal_us", "cm_energy_us", "cm_grain_us", "cm_fx_us", "cm_etf"):
    st = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))["stats"]
    hi = max(("stormy_up", "stormy_down"), key=lambda k: st[k]["avg_corr_top10"])
    c0, c1 = st["calm_down"]["avg_corr_top10"], st[hi]["avg_corr_top10"]
    print(f"{g:13} {c0:5.2f} → {c1:5.2f} ({hi})  dif. {c1 - c0:+.2f}")

print("\nSeis regímenes: granos internacional (mensual) y oro de Corea (diario)")
for g in ("cm_grain_us", "cm_metal"):
    d = json.load(open(ROOT / "data" / g / "regime.json", encoding="utf-8"))
    print(f"[{g}] régimen actual {d['current']}, al {d['asof']}")
    print("  régimen      parte  obs     vol  corr  peor caída después (mediana)")
    for k in sorted(d["stats"]):
        s = d["stats"][k]
        print(f"  {k:12} {s['share']:5.1%} {s['days']:5d}  {s['vol_ann']:5.1%}"
              f"  {s['avg_corr_top10']:.2f}  {s['worst_30d_dd_median']:+.1%}")

print("\nParámetros registrados de H3 y zona de veredicto")
for g in ("cm_metal", "cm_metal_us"):
    h3 = [s for s in json.load(open(ROOT / "sealed" / f"registry_{g}.json",
                                    encoding="utf-8"))["studies"] if s["id"] == "H3"][0]
    print(f"  {g}: zonas de veredicto {h3['zones']}")
    for k, v in h3["params"].items():
        print(f"    {k} = {v}")
