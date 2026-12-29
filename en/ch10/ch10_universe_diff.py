"""Ch 10: match three definitions of the FX set (generator, set file, source columns).

Pull the h10(...) calls as text from the cm_fx_us block of make_universes_cm.py,
compare with universe_cm_fx_us.json, then check that the columns marked '$US'
(dollars per unit) in the H.10 source agree with the invert flags.
The generator script is read as text, not run.
"""
import json, os, re, sys
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch10/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "pipeline" / "make_universes_cm.py").read_text(encoding="utf-8")
block = src[src.index('"cm_fx_us"'):src.index('"cm_energy"')]
pat = re.compile(r'h10\("(\w+)", "([^"]+)", "[^"]*"(, True)?\)')
made = {m.group(1): (m.group(2), bool(m.group(3))) for m in pat.finditer(block)}

uni = json.load(open(ROOT / "pipeline" / "universe_cm_fx_us.json", encoding="utf-8"))
used = {s["base"]: (s["src"]["key"], s["src"].get("invert", False))
        for s in uni["symbols"]}
print(f"cm_fx_us in generator: {len(made)}, in set file: {len(used)}")
print("only in set file:", [k for k in used if k not in made])
print("only in generator:", [k for k in made if k not in used] or "-")
diff = [k for k in made if k in used and made[k] != used[k]]
print("in both, key or invert differs:", diff or "-")

cols = list(pd.read_parquet(ROOT / "raw" / "parsed" / "h10_daily.parquet").columns)
print("\nkey   source column prefix  $US mark  invert  match")
bad = 0
for k, (key, inv) in used.items():
    col = [c for c in cols if c.startswith(key)][0]
    usd_per = "$US" in col.split("|")[1]
    ok = usd_per == inv
    bad += not ok
    print(f"{k:<5} {key:<22}{str(usd_per):>8}{str(inv):>8}  {'yes' if ok else 'no'}")
print(f"symbols with wrong direction: {bad}")
print("symbols whose key prefix differs from name:",
      [k for k, (key, _) in used.items() if not key.startswith(k)
       and k not in ("BROAD",)])

taken = {[c for c in cols if c.startswith(key)][0] for key, _ in used.values()}
rest = [c.split("|")[0] for c in cols if c not in taken]
print("\ncolumns in the source but unused:", rest)
