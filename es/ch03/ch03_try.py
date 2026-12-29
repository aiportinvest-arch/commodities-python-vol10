"""Capítulo 3, pruébelo: aplica las reglas de calendario de cm_loader.py y derive_etf.py
a datos de juguete. Solo datos sintéticos (pandas)."""
import pandas as pd

D = pd.to_datetime
# 1) ECOS conserva solo los días de negociación de los instrumentos de Corea
ecos = pd.Series(1.0, index=D(["2026-02-13", "2026-02-16", "2026-02-17",
                               "2026-02-18", "2026-02-19", "2026-02-20"]))
etf_days = D(["2026-02-13", "2026-02-19", "2026-02-20"])
kept = ecos[ecos.index.isin(etf_days)]
print(f"[1] ECOS {len(ecos)} días -> {len(kept)} días, descartados:",
      ", ".join(f"{x:%Y-%m-%d}" for x in ecos.index.difference(kept.index)))

# 2) Regla de la mitad de EIA: días en que la mitad o más tienen valor (2 de 3)
eia = {"WTI": pd.Series([100.0, 101.3, None, 99.1, 100.2]),
       "GAS": pd.Series([100.0, None, 106.5, 104.8, 109.7]),
       "PROP": pd.Series([None, None, 100.0, None, 102.8])}
days = D(["2026-03-02", "2026-03-03", "2026-03-04", "2026-03-05", "2026-03-06"])
out = {}
for k, s in eia.items():
    s.index = days
    out[k] = s.dropna()
cnt = pd.concat([v.rename(k) for k, v in out.items()], axis=1).notna().sum(axis=1)
cal = cnt[cnt >= (len(out) + 1) // 2].index
print("[2] fecha       series con valor  calendario    WTI    GAS   PROP")
fit = {}
for k, s in out.items():
    r = s.reindex(cal).ffill()
    fit[k] = r[r.index >= s.index[0]]
for d in days:
    cells = []
    for k in out:
        v = fit[k].get(d)
        cells.append(f"{v:6.1f}" if v is not None and pd.notna(v) else "     -")
    flag = "sí" if d in cal else "no"
    print(f"  {d:%Y-%m-%d}  {cnt.get(d, 0):5d}             {flag:4s}"
          + " ".join(cells))

# 3) Un precio de 0 o menos quita solo ese día: el cambio siguiente abarca dos días
p = pd.Series([20.0, -5.0, 10.0, 15.3],   # valores sintéticos
              index=D(["2020-04-17", "2020-04-20", "2020-04-21", "2020-04-22"]))
q = p[p > 0]
print("[3] Rendimientos simples tras quitar los valores de 0 o menos")
for (d0, a), (d1, b) in zip(q.items(), list(q.items())[1:]):
    print(f"  {d0:%Y-%m-%d} -> {d1:%Y-%m-%d}  {b / a - 1:+.1%}")
print("  si no se quitan:", ", ".join(f"{x:+.0%}" for x in p.pct_change().dropna()))

# 4) Datos mensuales: cada observación se fecha a fin de mes
m = D(["2024-02-01", "2025-12-01"]) + pd.offsets.MonthEnd(0)
print("[4] Fechado mensual:", ", ".join(f"{x:%Y-%m-%d}" for x in m))

# 5) Fecha de corte: el último día más temprano entre las series a 5 días de la más reciente
last = {"A": D("2026-12-11"), "B": D("2026-12-09"), "C": D("2026-11-28")}
lastmax = max(last.values())
asof = min(d for d in last.values() if d >= lastmax - pd.Timedelta(days=5))
print(f"[5] últimos días {', '.join(f'{k}={v:%m-%d}' for k, v in last.items())}"
      f" -> corte {asof:%Y-%m-%d}")
print("  C termina antes del corte, así que sus últimos",
      (asof - last["C"]).days, "días arrastran el valor anterior (rendimiento cero)")

# 6) Mezclar frecuencias: un valor mensual repetido todo el mes en un calendario diario
mon = pd.Series([100.0, 104.0, 99.0, 103.0, 101.0, 106.0],
                index=pd.period_range("2025-01", periods=6, freq="M"))
r_m = mon.pct_change().dropna()
spread = pd.Series([v for v in mon for _ in range(21)])
r_d = spread.pct_change().dropna()
print(f"[6] vol. anualizada: rendimientos mensuales {r_m.std() * 12 ** 0.5:.1%}, repartido en días"
      f" {r_d.std() * 252 ** 0.5:.1%}, proporción de días en cero {(r_d == 0).mean():.0%}")
