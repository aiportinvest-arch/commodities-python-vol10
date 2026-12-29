"""Chapter 1, real data: recompute sha256 for the 9 sealed registries, check them
against the main book's table, and check that data/cm_* has no price key."""
import hashlib
import json
import os
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch01/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

BOOK = {"cm_etf": "81b8930132a4a0bb", "cm_metal": "802c8717091e424c",
        "cm_metal_us": "31fda77ba2a41153", "cm_energy": "315bba361a55a17e",
        "cm_energy_us": "e78c26a8ac0b3ca5", "cm_grain": "05ad8e65fe9ec66b",
        "cm_grain_us": "b74f05992866cf25", "cm_fx": "d3b01d80f2c14ba0",
        "cm_fx_us": "7fb46e0caa12290f"}

print("[1] Sealed registries: hash (16), matches book, EOL, H1 target, target/0.6")
n_studies = 0
for ds, book in BOOK.items():
    raw = (ROOT / "sealed" / f"registry_{ds}.json").read_bytes()
    h = hashlib.sha256(raw).hexdigest()[:16]
    lf = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()[:16]
    reg = json.loads(raw.decode("utf-8"))
    tgt = reg["studies"][0]["params"]["target"]
    n_studies += len(reg["studies"])
    eol = "CRLF" if b"\r\n" in raw else "LF"
    print(f"  {ds:13s} {h} {'same' if h == book else 'DIFF'} {eol}"
          f"  target {tgt:.2f}  median ~{tgt / 0.6:.2f}  (as LF {lf})")
print(f"  studies {n_studies}, at least one chance pass {1 - 0.95 ** n_studies:.3f}")

print("[2] Public prereg.json: is its registry copy equal to the sealed file, status")
for ds in BOOK:
    p = json.load(open(ROOT / "data" / ds / "prereg.json", encoding="utf-8"))
    sealed = json.load(open(ROOT / "sealed" / f"registry_{ds}.json",
                            encoding="utf-8"))
    print(f"  {ds:13s} equal={p['registry'] == sealed!s:5} as of {p['asof']}"
          f"  obs after reg. {p['out_of_sample_days_so_far']}  {p['status']}")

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


print("[3] No-price check (same key list as build.py)")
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
    print(f"  {ds:13s} files {nfile:2d}  banned keys {len(leak)}"
          f"  index series {len(firsts):2d}"
          f"  first not 100: {len(bad)}  price_mode={meta.get('price_mode')}")
