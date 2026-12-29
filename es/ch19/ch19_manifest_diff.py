"""Capítulo 19: imita el manifiesto de build.py (sha256 por archivo) y compara paquetes.

AIPORT_ROOT  = código del sitio (antes del armado)
AIPORT_BUILT = carpeta del paquete armado (si existe; se lee su manifest.json)
El armado copia data/ tal cual y reescribe parte del código de pantalla, por eso
separar iguales / distintos / solo armado muestra qué cambió.
"""
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código del sitio, lea los archivos de salida en ch19/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest(base, parts=("data", "app", "engine", "i18n")):
    """Arma un diccionario {ruta relativa: sha256} como build.py líneas 167-169."""
    files = sorted(x for d in parts for x in (base / d).rglob("*") if x.is_file())
    return {str(x.relative_to(base)).replace("\\", "/"): sha(x) for x in files}


def diff(old, new):
    same = [k for k in new if old.get(k) == new[k]]
    changed = [k for k in new if k in old and old[k] != new[k]]
    added = [k for k in new if k not in old]
    removed = [k for k in old if k not in new]
    return same, changed, added, removed


def top(paths):
    return dict(Counter("/".join(k.split("/")[:2]) if k.startswith("app/reel")
                        else k.split("/")[0] for k in paths).most_common())


src = manifest(ROOT)
print("Archivos del lado del código:", len(src), "|", top(src))

# 1) práctica: imita un segundo paquete en que cambió un archivo de datos
fake = dict(src)
k = "data/cm_etf/risk.json"
fake[k] = hashlib.sha256(b"new data").hexdigest()
s, c, a, r = diff(src, fake)
print("Práctica: iguales", len(s), "| cambiados", c, "| nuevos", len(a), "| quitados", len(r))

# 2) real: compara con el manifest.json del paquete armado
if "AIPORT_BUILT" not in os.environ:
    print("AIPORT_BUILT no está definido; se omite la comparación real")
    sys.exit(0)
built = json.load(open(Path(os.environ["AIPORT_BUILT"]) / "manifest.json",
                       encoding="utf-8"))
print()
print("Manifiesto del armado: built_utc", built["built_utc"], "| data_asof", built["data_asof"])
print("  textos faltantes", len(built["missing_i18n"]),
      "| términos prohibidos", len(built["forbidden_terms"]),
            "| fugas de clave de precio", len(built["price_key_leak"]),
            "| archivos", len(built["files"]))
s, c, a, r = diff(src, built["files"])
print("  idénticos byte a byte", len(s), "|", top(s))
print("  mismo nombre, distinto contenido", len(c), "|", top(c))
print("  solo en el paquete", len(a), "|", dict(list(top(a).items())[:5]))
data_changed = [x for x in c if x.startswith("data/")]
print("  de ellos, distintos en data/:", len(data_changed))
