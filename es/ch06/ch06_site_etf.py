"""Capítulo 6: agrupa los 40 ETF de materias primas y divisas de Corea por la estructura
que se lee en sus nombres y resume los valores guardados. Lee pipeline/universe_cm_etf.json
(nombre, grupo), data/cm_etf/risk.json, liquidity.json y raw/etf_kr/<code>.parquet
(cierres diarios). No imprime nombres de productos, gestoras ni precios, solo estadísticas.
"""
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch06/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
uni = json.load(open(ROOT / "pipeline/universe_cm_etf.json", encoding="utf-8"))
risk = json.load(open(ROOT / "data/cm_etf/risk.json", encoding="utf-8"))["assets"]
liq = json.load(open(ROOT / "data/cm_etf/liquidity.json", encoding="utf-8"))["assets"]


# Etiquetas coreanas de grupo del archivo de series -> español
GROUPS = {
    "\uae08": "Oro",
    "\uae08\u00b7\uc740 \ud63c\ud569 \uadc0\uae08\uc18d": "Oro+plata",
    "\uc740": "Plata",
    "\ud314\ub77c\ub4d0": "Paladio",
    "\uad6c\ub9ac": "Cobre",
    "\uc6d0\uc720": "Crudo",
    "\ub18d\uc0b0\ubb3c": "Agrícolas",
    "\ud0c4\uc18c\ubc30\ucd9c\uad8c": "Carbono",
    "\ub2ec\ub7ec": "Dólar",
    "\uc5d4\ud654": "Yen",
}


def structure(name):
    """Lee la estructura en las palabras del nombre coreano (las largas primero);
    sin palabra, es un fondo de futuros 1x."""
    n = name.replace(" ", "")
    words = (
        ("\uc778\ubc84\uc2a42X", "inverso 2x"),
        ("\ub808\ubc84\ub9ac\uc9c0", "apalanc. 2x"),
        ("\uc778\ubc84\uc2a4", "inverso 1x"),
        ("\ucee4\ubc84\ub4dc\ucf5c", "call cubierta"),
        ("\uc561\ud2f0\ube0c", "spot/activo"),
        ("\ud604\ubb3c", "spot/activo"),
        ("\uc2e4\ubb3c", "spot/activo"),
        ("\uad6d\uc81c\uae08", "spot/activo"),
    )
    for word, label in words:
        if word in n:
            return label
    return "futuros 1x"


rows = []
for s in uni["symbols"]:
    a = risk[s["base"]]
    rows.append(dict(group=GROUPS[s["group"].split("(")[0]], st=structure(s["name"]),
                     code=s["code"], days=a["days"], vol=a["vol365"], mdd=a["mdd"],
                     cagr=a["cagr_all"], tier=liq[s["base"]]["tier"]))
df = pd.DataFrame(rows)
print(f"ETF {len(df)}, por grupo:", dict(Counter(df.group)))
print("Por estructura:", dict(Counter(df.st)))
print("Niveles de liquidez:", dict(Counter(df.tier)))
print(f"Historia de menos de 1,000 días: {int((df.days < 1000).sum())},"
      f" vol. 252 días sobre 50%: {int((df.vol > 0.5).sum())},"
      f" caída máxima peor que -50%: {int((df.mdd < -0.5).sum())}")

print("\ngrupo    /estructura   n  vol252  caída máx.  crec. anual")
for (g, st), d in df.groupby(["group", "st"], sort=False):
    v = d.vol.dropna()
    vr = f"{v.min():.0%}~{v.max():.0%}" if len(v) else "—"
    c = d.cagr.dropna()
    cr = f"{c.min():+.1%}~{c.max():+.1%}" if len(c) else "—"
    mr = f"{d.mdd.max():.0%}~{d.mdd.min():.0%}"
    print(f"{g:<9}/{st:<12}{len(d):>2} {vr:>7} {mr:>9} {cr:>13}")

inv = df[(df.group == "Crudo") & (df.st == "inverso 1x")].sort_values("cagr")
first_of = {s["code"]: risk[s["base"]]["first"] for s in uni["symbols"]}
print()
for _, r in inv.iterrows():
    yrs = (pd.Timestamp("2026-11-12") - pd.Timestamp(first_of[r.code])).days / 365.25
    print(f"Crudo inverso: {r.cagr:+.1%} al año, {yrs:.2f} años compuestos ->"
          f" {(1 + r.cagr) ** yrs:.2f}x del inicio")

print("\nFondos donde dos días dan más de 50% de la varianza de 252 días")
for _, r in df.iterrows():
    d = pd.read_parquet(ROOT / "raw" / "etf_kr" / f"{r.code}.parquet")
    c = pd.to_numeric(d.set_index(pd.to_datetime(d.basDt.astype(str)))["clpr"])
    x = np.log(c.sort_index()).diff().dropna().iloc[-252:]
    if len(x) < 252:
        continue
    dev = (x - x.mean()) ** 2
    share = dev.nlargest(2).sum() / dev.sum()
    if share > 0.5:
        rest = x.drop(dev.nlargest(2).index).std() * np.sqrt(252)
        days = ", ".join(str(t.date()) for t in dev.nlargest(2).index)
        print(f"  {r.group} / {r.st}: vol {r.vol:.1%}, dos días ({days}) {share:.0%},"
              f" sin ellos {rest:.1%}")
