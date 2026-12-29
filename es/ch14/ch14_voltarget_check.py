"""Capítulo 14: recalcula la exploración de objetivo de volatilidad y los objetivos
registrados a partir de los datos públicos.
Lee WTI (diario) y oro (mensual) en raw/ del código del sitio (AIPORT_ROOT),
adapta voltarget_bt de derive_etf.py y compara con data/<group>/prereg.json.
"""
import json, math, os, sys
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch14/out/"); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
DESIGN_END = "2023-12-31"

def eia_closes():
    """Siete series de energía: forman el calendario los días con valor en la mitad o más."""
    uni = json.load(open(ROOT / "pipeline/universe_cm_energy_us.json", encoding="utf-8"))
    cols = {}
    for s in uni["symbols"]:
        d = pd.read_parquet(ROOT / "raw/eia" / f"{s['src']['id']}.parquet")
        x = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
        x = x[~x.index.duplicated(keep="last")].sort_index()
        cols[s["base"]] = x[x > 0]
    df = pd.concat(cols, axis=1)
    cal = df.index[df.notna().sum(axis=1) >= (len(cols) + 1) // 2]
    out = {}
    for k, x in cols.items():
        y = x.reindex(cal).ffill()
        out[k] = y[y.index >= x.index[0]].dropna()
    return pd.DataFrame(out).ffill(), 252, 21

def wb_closes():
    """Metales mensuales (Banco Mundial): observación = fin de mes, desde 1990."""
    w = pd.read_parquet(ROOT / "raw/parsed/wb_monthly.parquet")
    uni = json.load(open(ROOT / "pipeline/universe_cm_metal_us.json", encoding="utf-8"))
    out = {}
    for s in uni["symbols"]:
        x = pd.to_numeric(w[s["src"]["col"]], errors="coerce").dropna()
        x.index = pd.DatetimeIndex(x.index) + pd.offsets.MonthEnd(0)
        out[s["base"]] = x[(x > 0) & (x.index >= "1990-01-01")]
    return pd.DataFrame(out).ffill(), 12, 6

def voltarget_bt(rets, k, target, ann, look, cap=1.0, bps=5, end=DESIGN_END):
    r = np.expm1(rets[k]).dropna()
    r = r[r.index <= pd.Timestamp(end)]
    v = rets[k].rolling(look).std().shift(1).reindex(r.index) * math.sqrt(ann)
    w = (target / v).clip(upper=cap).fillna(0)
    cost = w.diff().abs().fillna(w.iloc[0]) * bps / 1e4
    pr = w * r - cost
    def st(x):
        eq = (1 + x).cumprod()
        return dict(vol=x.std() * math.sqrt(ann), mdd=(eq / eq.cummax() - 1).min(),
                    sharpe=x.mean() / x.std() * math.sqrt(ann))
    a, b = st(pr.iloc[look:]), st(r.iloc[look:])
    a["w"] = w.iloc[look:].mean()
    return a, b

print("== 1. Periodo de diseño: recalculado vs prereg.json ==")
print("    obj. | mantener v c.m.| regla vol c.m. |  peso | Sharpe")
print("(un = final: igual al valor guardado en prereg.json; X: distinto)")
for grp, load, k in (("cm_energy_us", eia_closes, "WTI"),
                     ("cm_metal_us", wb_closes, "Gold")):
    closes, ann, look = load()
    rets = np.log(closes).diff()
    saved = json.load(open(ROOT / "data" / grp / "prereg.json", encoding="utf-8"))
    for t in (0.10, 0.15):
        a, b = voltarget_bt(rets, k, t, ann, look)
        s = saved["exploratory_in_sample"][k][f"t{int(t * 100)}"]
        same = (round(a["mdd"], 4) == s["strategy"]["mdd"]
                and round(a["w"], 3) == s["strategy"]["avg_weight"]
                and round(b["vol"], 4) == s["buy_hold"]["vol"])
        print(f"{k:4} {t:3.0%} |{b['vol']:6.1%}{b['mdd']:7.1%} |{a['vol']:6.1%}"
              f"{a['mdd']:7.1%} |{a['w']:6.1%} |{a['sharpe']:5.2f}/{b['sharpe']:.2f}"
              f" {'=' if same else 'X'}")

print("\n== 2. Objetivo registrado = round(0.6 x mediana de vol. de diseño, 2) ==")
for grp, load, k, win in (("cm_energy_us", eia_closes, "WTI", 252),
                          ("cm_metal_us", wb_closes, "Gold", 12)):
    closes, ann, _ = load()
    c = closes[k].dropna()
    des = c[c.index <= DESIGN_END]
    v = np.log(des).diff().dropna().rolling(win).std() * math.sqrt(ann)
    med = float(v.dropna().median())
    reg = json.load(open(ROOT / "sealed" / f"registry_{grp}.json", encoding="utf-8"))
    tgt = reg["studies"][0]["params"]["target"]
    print(f"{k:4} vent {win:3} mediana {med:5.1%} -> x0.6 {0.6 * med:6.2%}"
          f" -> {round(0.6 * med, 2):.2f} | sellado {tgt:.2f}")

print("\n== 3. Registro de pantalla (prereg.json) vs registro sellado (sealed/) ==")
same = 0
for f in sorted((ROOT / "sealed").glob("registry_*.json")):
    g = f.stem[len("registry_"):]
    sealed = json.load(open(f, encoding="utf-8"))
    shown = json.load(open(ROOT / "data" / g / "prereg.json",
                           encoding="utf-8"))["registry"]
    same += sealed == shown
    tgt = sealed["studies"][0]["params"]["target"]
    print(f"{g:13} {sealed['reference']:13} objetivo {tgt:.2f}"
          f"  {'igual' if sealed == shown else 'DISTINTO'}")
n = len(list((ROOT / "sealed").glob("registry_*.json")))
print(f"grupos idénticos: {same} de {n}")
