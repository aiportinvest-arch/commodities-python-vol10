"""Chapter 19: read each data set's as-of date and count its age on two dates.

The as-of date is asof in data/<group>/meta.json (the date shown in the sidebar).
Limits are assumed from how data is published: daily 5 days, weekly (H.10) 10, monthly 62.
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch19/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

ORDER = ["cm_etf", "cm_metal", "cm_energy", "cm_grain", "cm_fx"]
DATASETS = ORDER + [g + "_us" for g in ["cm_fx", "cm_energy", "cm_grain", "cm_metal"]]
LIMIT = {"trading": 5, "weekly": 10, "monthly": 62}
BOOK_DAY = dt.date(2026, 11, 16)       # the day table 19.2 of the main book counted
TODAY = dt.date(2026, 12, 21)          # a later check date
REG = dt.date(2026, 11, 15)            # registration date

print(f"{'group':<12} calendar as of      series  to book  to check  verdict")
rows = []
for ds in DATASETS:
    m = json.load(open(ROOT / "data" / ds / "meta.json", encoding="utf-8"))
    asof = dt.date.fromisoformat(m["asof"])
    kind = m["calendar"] if ds != "cm_fx_us" else "weekly"
    a1, a2 = (BOOK_DAY - asof).days, (TODAY - asof).days
    verdict = "ok" if a2 <= LIMIT[kind] else "check for update"
    rows.append((ds, asof))
    print(f"{ds:<13}{kind:<8} {asof}  {len(m['assets']):>3}  {a1:>6}  {a2:>9}  {verdict}")

print()
first = rows[0]
oldest = min(rows, key=lambda r: r[1])
print("Build manifest data_asof is DATASETS[0] only:", first[0], first[1])
print("Oldest data set:", oldest[0], oldest[1],
      f"({(first[1] - oldest[1]).days} days before the manifest value)")

print()
print("Pre-registered research screen (prereg.json)")
for ds in ("cm_etf", "cm_grain_us"):
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    asof = dt.date.fromisoformat(p["asof"])
    monthly = p["registry"].get("calendar") == "monthly"
    need = p["registry"]["evaluation_months"] * (1 if monthly else 21)
    print(f"  {ds}: as of {asof} < registered {REG} -> {asof < REG},"
          f" out-of-sample {p['out_of_sample_days_so_far']}, needed {need}")
live_end = REG.replace(year=REG.year + 2)
print("  24 live months are complete on:", live_end.isoformat(),
      f"({(live_end - REG).days} days; daily data also need 504 trading days)")
