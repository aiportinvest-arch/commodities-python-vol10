"""Chapter 3, try it: apply the calendar rules of cm_loader.py and derive_etf.py
to toy data. Synthetic data only (pandas)."""
import pandas as pd

D = pd.to_datetime
# 1) ECOS keeps only the trading days of the Korea-listed instruments
ecos = pd.Series(1.0, index=D(["2026-02-13", "2026-02-16", "2026-02-17",
                               "2026-02-18", "2026-02-19", "2026-02-20"]))
etf_days = D(["2026-02-13", "2026-02-19", "2026-02-20"])
kept = ecos[ecos.index.isin(etf_days)]
print(f"[1] ECOS {len(ecos)} days -> {len(kept)} days, dropped:",
      ", ".join(f"{x:%Y-%m-%d}" for x in ecos.index.difference(kept.index)))

# 2) EIA half rule: common calendar = days where half or more have a value (2 of 3)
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
print("[2] date        series with value  calendar    WTI    GAS   PROP")
fit = {}
for k, s in out.items():
    r = s.reindex(cal).ffill()
    fit[k] = r[r.index >= s.index[0]]
for d in days:
    cells = []
    for k in out:
        v = fit[k].get(d)
        cells.append(f"{v:6.1f}" if v is not None and pd.notna(v) else "     -")
    flag = "yes" if d in cal else "no"
    print(f"  {d:%Y-%m-%d}  {cnt.get(d, 0):5d}              {flag:4s}"
          + " ".join(cells))

# 3) A price of 0 or less drops only that day: the next change spans two days
p = pd.Series([20.0, -5.0, 10.0, 15.3],   # synthetic values
              index=D(["2020-04-17", "2020-04-20", "2020-04-21", "2020-04-22"]))
q = p[p > 0]
print("[3] Simple returns after dropping values of 0 or less")
for (d0, a), (d1, b) in zip(q.items(), list(q.items())[1:]):
    print(f"  {d0:%Y-%m-%d} -> {d1:%Y-%m-%d}  {b / a - 1:+.1%}")
print("  if not dropped:", ", ".join(f"{x:+.0%}" for x in p.pct_change().dropna()))

# 4) Monthly data: date each observation at month end
m = D(["2024-02-01", "2025-12-01"]) + pd.offsets.MonthEnd(0)
print("[4] Monthly dating:", ", ".join(f"{x:%Y-%m-%d}" for x in m))

# 5) As-of date: earliest last day among series ending within 5 days of the latest
last = {"A": D("2026-12-11"), "B": D("2026-12-09"), "C": D("2026-11-28")}
lastmax = max(last.values())
asof = min(d for d in last.values() if d >= lastmax - pd.Timedelta(days=5))
print(f"[5] last days {', '.join(f'{k}={v:%m-%d}' for k, v in last.items())}"
      f" -> as of {asof:%Y-%m-%d}")
print("  C ends before the as-of date, so its last",
      (asof - last["C"]).days, "days carry the previous value (zero return)")

# 6) Mixing frequencies: a monthly value repeated all month on a daily calendar
mon = pd.Series([100.0, 104.0, 99.0, 103.0, 101.0, 106.0],
                index=pd.period_range("2025-01", periods=6, freq="M"))
r_m = mon.pct_change().dropna()
spread = pd.Series([v for v in mon for _ in range(21)])
r_d = spread.pct_change().dropna()
print(f"[6] annualized vol: monthly returns {r_m.std() * 12 ** 0.5:.1%}, spread to days"
      f" {r_d.std() * 252 ** 0.5:.1%}, share of zero days {(r_d == 0).mean():.0%}")
