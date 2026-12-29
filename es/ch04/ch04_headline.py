"""Capítulo 4: rehace la primera frase y las fichas de la pantalla de resumen desde los JSON.
Traslada a Python los cálculos de overview.html (series a más de 50% bajo su pico, correlación
media de 63 días de las 10 primeras, régimen del activo de referencia y cuánto dura) y rellena
las plantillas de texto de i18n/es.json más cm_<grupo>.es.json.
"""
import json
import os
import re
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Sin el código fuente del sitio, lea los archivos de salida en ch04/out/")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])


def load(p):
    return json.load(open(ROOT / p, encoding="utf-8"))


def josa(word, with_batchim, without_batchim):
    """Misma regla que josa de i18n/make_cm_i18n.py (partícula coreana tras una palabra)."""
    for ch in reversed(word):
        if "\uac00" <= ch <= "\ud7a3":
            return with_batchim if (ord(ch) - 0xAC00) % 28 else without_batchim
        if ch.isalnum():
            return with_batchim if ch.upper() in "LMNR013678" else without_batchim
    return without_batchim


WORDS = {"precio del oro": "\uae08 \uac00\uaca9", 
         "ETF de futuros de oro": "\uae08 \uc120\ubb3c ETF",
         "WTI": "WTI", "maíz": "\uc625\uc218\uc218"}
print("Partícula coreana de tema:", ", ".join(
    f"{k} -> {'eun' if josa(w, 'eun', 'neun') == 'eun' else 'neun'}"
    for k, w in WORDS.items()))

for g in ("cm_metal_us", "cm_energy_us", "cm_etf", "cm_fx"):
    T = {**load("i18n/es.json"), **load(f"i18n/{g}.es.json")}
    t = lambda k, **v: re.sub(r"\{(\w+)\}", lambda m: str(v.get(m[1], m[0])), T[k])
    meta, risk = load(f"data/{g}/meta.json"), load(f"data/{g}/risk.json")["assets"]
    corr, reg = load(f"data/{g}/corr.json"), load(f"data/{g}/regime.json")
    names = [a["base"] for a in meta["assets"]]
    deep = sum(1 for k in names
               if risk[k]["cur_dd"] is not None and risk[k]["cur_dd"] <= -0.5)
    m = corr["m90"][:10]
    off = [v for i, r in enumerate(m) for j, v in enumerate(r[:10])
           if j > i and v is not None]
    run = 0
    for lab in reversed(reg["labels"]):
        if lab != reg["current"]:
            break
        run += 1
    ref = risk[meta["ref"]]
    print(f"\n[{g}] calendario {meta['calendar']}, {len(names)} series")
    print(" ", t("home.concl", regime=t("regime." + reg["current"]), deep=deep,
                 total=len(names), corr=f"{sum(off) / len(off):.2f}"))
    print(f"  {t('home.k.btcvol')}: {ref['vol90']:.0%}"
          f" ({t('home.k.vs1y', v=format(ref['vol365'], '.0%'))})")
    print(f"  {t('home.k.regime')}: {t('regime.' + reg['current'])},"
          f" {t('home.k.for', n=run)}")
    print("  Nombres de columnas de rendimiento:", " / ".join(t("home.per." + p)
                                    for p in ("ret7", "ret30", "ret90", "ret1y")))
