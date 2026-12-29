"""Capítulo 1, datos reales: recalcula el sha256 de los 9 registros sellados, los
compara con la tabla del libro principal y verifica que data/cm_* no tenga claves de precio."""
import hashlib
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch01/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

BOOK = {"cm_etf": "81b8930132a4a0bb", "cm_metal": "802c8717091e424c",
        "cm_metal_us": "31fda77ba2a41153", "cm_energy": "315bba361a55a17e",
        "cm_energy_us": "e78c26a8ac0b3ca5", "cm_grain": "05ad8e65fe9ec66b",
        "cm_grain_us": "b74f05992866cf25", "cm_fx": "d3b01d80f2c14ba0",
        "cm_fx_us": "7fb46e0caa12290f"}

print("[1] Registros sellados: hash (16), igual al libro, fin de línea, objetivo H1, objetivo/0.6")
n_studies = 0
for ds, book in BOOK.items():
    raw = (ROOT / "sealed" / f"registry_{ds}.json").read_bytes()
    h = hashlib.sha256(raw).hexdigest()[:16]
    lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()[:16]
    reg = json.loads(raw.decode("utf-8"))
    tgt = reg["studies"][0]["params"]["target"]
    n_studies += len(reg["studies"])
    eol = "CRLF" if b"\r\n" in raw else "LF"
    print(f"  {ds:13s} {h} {'igual' if h == book else 'DISTINTO'} {eol}"
          f"  objetivo {tgt:.2f}  mediana ~{tgt / 0.6:.2f}  (con LF {lf})")
print(f"  estudios {n_studies}, al menos uno pasa por azar {1 - 0.95 ** n_studies:.3f}")

print("[2] prereg.json público: ¿su copia del registro es igual al archivo sellado?, estado")
for ds in BOOK:
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    sealed = json.load(open(ROOT / "sealed" / f"registry_{ds}.json",
                            encoding="utf-8"))
    print(f"  {ds:13s} igual={p['registry'] == sealed!s:5} corte {p['asof']}"
          f"  obs tras registro {p['out_of_sample_days_so_far']}  {p['status']}")

FORBID = {"close", "price", "ohlc", "open", "high", "low", "o", "h", "l",
          "qv_med30", "qv_med365", "amihud90", "adj_close", "last_price"}


def walk_keys(o, where, found):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in FORBID:
                found.append(f"{where}:{k}")
            walk_keys(v, where, found)
    elif isinstance(o, list):
        for v in o:
            walk_keys(v, where, found)


print("[3] Control de no publicar precios (misma lista de claves que build.py)")
for ds in BOOK:
    leak, nfile = [], 0
    for g in sorted((ROOT / "data" / ds).glob("*.json")):
        nfile += 1
        walk_keys(json.loads(g.read_text(encoding="utf-8")), g.name, leak)
    firsts = []
    for name in ("lab.json", "replay.json"):
        obj = json.load(open(ROOT / "data" / ds / name, encoding="utf-8"))
        for a, v in obj["assets"].items():
            f = next((x for x in v["c"] if x is not None), None)
            firsts.append(f)
    bad = [f for f in firsts if f is None or abs(f - 100) > 1e-6]
    meta = json.load(open(ROOT / "data" / ds / "meta.json", encoding="utf-8"))
    print(f"  {ds:13s} archivos {nfile:2d}  claves prohibidas {len(leak)}"
          f"  series índice {len(firsts):2d}"
          f"  primero distinto de 100: {len(bad)}  price_mode={meta.get('price_mode')}")
