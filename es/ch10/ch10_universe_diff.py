"""Cap. 10: cotejar tres definiciones del conjunto de divisas.

Extrae como texto las llamadas h10(...) del bloque cm_fx_us de
make_universes_cm.py, compara con universe_cm_fx_us.json y revisa que las
columnas con '$US' (dólares por unidad) de la H.10 coincidan con invert.
El generador se lee como texto; no se ejecuta.
"""
import json, os, re, sys
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch10/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
src = (ROOT / "pipeline" / "make_universes_cm.py").read_text(encoding="utf-8")
block = src[src.index('"cm_fx_us"'):src.index('"cm_energy"')]
pat = re.compile(r'h10\("(\w+)", "([^"]+)", "[^"]*"(, True)?\)')
made = {m.group(1): (m.group(2), bool(m.group(3))) for m in pat.finditer(block)}

uni = json.load(open(ROOT / "pipeline" / "universe_cm_fx_us.json", encoding="utf-8"))
used = {s["base"]: (s["src"]["key"], s["src"].get("invert", False))
        for s in uni["symbols"]}
print(f"cm_fx_us en el generador: {len(made)}, en el archivo: {len(used)}")
print("solo en el archivo:", [k for k in used if k not in made])
print("solo en el generador:", [k for k in made if k not in used] or "-")
diff = [k for k in made if k in used and made[k] != used[k]]
print("en ambos, clave o invert distintos:", diff or "-")

cols = list(pd.read_parquet(ROOT / "raw" / "parsed" / "h10_daily.parquet").columns)
print("\nclave columna de origen     marca $US invert  coincide")
bad = 0
for k, (key, inv) in used.items():
    col = [c for c in cols if c.startswith(key)][0]
    usd_per = "$US" in col.split("|")[1]
    ok = usd_per == inv
    bad += not ok
    print(f"{k:<5} {key:<22}{str(usd_per):>8}{str(inv):>8}  {'sí' if ok else 'no'}")
print(f"símbolos con dirección errónea: {bad}")
print("símbolos cuyo prefijo de clave no es su nombre:",
      [k for k, (key, _) in used.items() if not key.startswith(k)
       and k not in ("BROAD",)])

taken = {[c for c in cols if c.startswith(key)][0] for key, _ in used.values()}
rest = [c.split("|")[0] for c in cols if c not in taken]
print("\ncolumnas de la fuente sin usar:", rest)
