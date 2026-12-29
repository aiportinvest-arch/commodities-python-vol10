"""Chapter 19: mimic build.py's manifest (sha256 per file) and compare two file bundles.

AIPORT_ROOT  = site source (before the build)
AIPORT_BUILT = bundle folder made by the build (if any; its manifest.json is read)
The build copies data/ as is and rewrites some screen code, so splitting into
same / different / build-only files shows what changed.
"""
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Without the site source, read the output files in ch19/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def manifest(base, parts=("data", "app", "engine", "i18n")):
    """Build a {relative path: sha256} dictionary like build.py lines 167-169."""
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
print("Files on the source side:", len(src), "|", top(src))

# 1) practice: mimic a second bundle in which one data file changed
fake = dict(src)
k = "data/cm_etf/risk.json"
fake[k] = hashlib.sha256(b"new data").hexdigest()
s, c, a, r = diff(src, fake)
print("Practice: same", len(s), "| changed", c, "| added", len(a), "| removed", len(r))

# 2) real: compare with the manifest.json of the built bundle
if "AIPORT_BUILT" not in os.environ:
    print("AIPORT_BUILT is not set; the real comparison is skipped")
    sys.exit(0)
built = json.load(open(Path(os.environ["AIPORT_BUILT"]) / "manifest.json",
                       encoding="utf-8"))
print()
print("Build manifest: built_utc", built["built_utc"], "| data_asof", built["data_asof"])
print("  missing translations", len(built["missing_i18n"]),
      "| forbidden terms", len(built["forbidden_terms"]),
            "| price-key leaks", len(built["price_key_leak"]),
            "| files", len(built["files"]))
s, c, a, r = diff(src, built["files"])
print("  byte-identical to source", len(s), "|", top(s))
print("  same name, different content", len(c), "|", top(c))
print("  only in the build", len(a), "|", dict(list(top(a).items())[:5]))
data_changed = [x for x in c if x.startswith("data/")]
print("  of which differ under data/:", len(data_changed))
