"""Capítulo 3, datos reales: lee tamaño, fecha de corte y rezago de los nueve conjuntos
en meta.json, reaplica las reglas de calendario de cm_loader.py (días de ECOS, regla de
la mitad de EIA) a las copias fuente y verifica los conteos publicados. Sin precios."""
import collections
import json
import os
import sys
from pathlib import Path

import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch03/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
CUT = pd.Timestamp("2026-11-16")
SETS = ["cm_etf", "cm_metal", "cm_metal_us", "cm_energy", "cm_energy_us",
        "cm_grain", "cm_grain_us", "cm_fx", "cm_fx_us"]
meta = {s: json.load(open(ROOT / "data" / s / "meta.json", encoding="utf-8"))
        for s in SETS}

print("[1] conjunto  calendario series obs mín/máx  corte  días al 11-16  peor día (compartido)")
for s in SETS:
    m = meta[s]
    days = [a["days"] for a in m["assets"]]
    risk = json.load(open(ROOT / "data" / s / "risk.json", encoding="utf-8"))
    top = collections.Counter(v["worst_day_date"]
                              for v in risk["assets"].values()).most_common(1)[0]
    lag = (CUT - pd.Timestamp(m["asof"])).days
    print(f"  {s:13s}{m['calendar']:8s}{len(days):3d} {min(days):6,d}/{max(days):6,d}"
          f"  {m['asof']} {lag:4d} d  {top[0]} ({top[1]})")


def eia(sid):                        # mismo proceso que _eia en cm_loader.py
    d = pd.read_parquet(ROOT / "raw" / "eia" / f"{sid}.parquet")
    s = pd.Series(d["value"].values, index=pd.to_datetime(d["period"]))
    s = s[~s.index.duplicated(keep="last")].sort_index()
    return s[s > 0]


uni = json.load(open(ROOT / "pipeline" / "universe_cm_energy_us.json",
                     encoding="utf-8"))["symbols"]
asof = pd.Timestamp(meta["cm_energy_us"]["asof"])
raw = {u["base"]: eia(u["src"]["id"]) for u in uni}
raw = {k: v[v.index <= asof] for k, v in raw.items()}
cnt = pd.concat([v.rename(k) for k, v in raw.items()], axis=1).notna().sum(axis=1)
cal = cnt[cnt >= (len(raw) + 1) // 2].index
pub = {a["base"]: a["days"] for a in meta["cm_energy_us"]["assets"]}
print(f"[2] 7 series EIA: días con algún valor {len(cnt)}, calendario común {len(cal)},"
      f" descartados (menos de 4 series) {len(cnt) - len(cal)}")
for k, s in raw.items():
    on_cal = s.reindex(cal).ffill()
    on_cal = on_cal[on_cal.index >= s.index[0]].dropna()
    lost = int((~s.index.isin(cal)).sum())
    print(f"  {k:12s} fuente {len(s):5d}  en calendario {len(on_cal):5d}"
          f"  público {pub[k]:5d}"
          f"  perdidos {lost:3d}  arrastrados {len(on_cal) - len(s) + lost:3d}")
w = pd.read_parquet(ROOT / "raw" / "eia" / "RWTC.parquet")
neg = w[w["value"] <= 0]
print("  Valores de 0 o menos en la fuente WTI:",
      ", ".join(f"{p:%Y-%m-%d}" for p in neg["period"]))

e = pd.read_parquet(ROOT / "raw" / "ecos_731Y003.parquet")
ecos = pd.Series(pd.to_numeric(e["DATA_VALUE"], errors="coerce").values,
                 index=pd.to_datetime(e["TIME"].astype(str)))
fx = json.load(open(ROOT / "pipeline" / "universe_cm_fx.json", encoding="utf-8"))
kr_days = None
for u in fx["symbols"]:
    if u["src"]["type"] != "etf_kr":
        continue
    d = pd.read_parquet(ROOT / "raw" / "etf_kr" / f"{u['src']['code']}.parquet")
    ix = pd.DatetimeIndex(pd.to_datetime(d["basDt"].astype(str)))
    kr_days = ix if kr_days is None else kr_days.union(ix)
asof_fx = pd.Timestamp(meta["cm_fx"]["asof"])
ecos = ecos[(ecos > 0) & (ecos.index <= asof_fx)]
extra = ecos.index[~ecos.index.isin(kr_days)]
kept = int(ecos.index.isin(kr_days).sum())
pub_fx = {a["base"]: a["days"] for a in meta["cm_fx"]["assets"]}["USDKRW"]
print(f"[3] ECOS won/dólar {len(ecos)} filas, días sin negociación de ETF {len(extra)},"
      f" filas conservadas {kept}, público {pub_fx}")
print("  descartados:", ", ".join(f"{x:%Y-%m-%d}" for x in extra))
