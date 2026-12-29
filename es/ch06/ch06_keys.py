"""Capítulo 6: abreviar nombres largos de ETF en claves de pantalla y la regla de niveles
de liquidez (nombres de juguete). MAP y la regla de clave siguen pipeline/make_universes_cm.py;
los niveles, derive_etf.py. Los fragmentos de nombre son coreanos, escritos como \\u.
Las gestoras aparecen como A-D y los códigos son inventados.
"""
import re

MAP = [
    ("KRX\uae08\ud604\ubb3c", "KRXGold"),
    ("\uad6d\uc81c\uae08\ucee4\ubc84\ub4dc\ucf5c\uc561\ud2f0\ube0c", "IntlGoldCC"),
    ("\uad6d\uc81c\uae08", "IntlGold"),
    ("\uae08\uc561\ud2f0\ube0c", "GoldAct"),
    ("\uae08\uc740\uc120\ubb3c", "GoldSilverF"),
    ("\uace8\ub4dc\uc120\ubb3c\ub808\ubc84\ub9ac\uc9c0", "GoldFLev"),
    ("\uace8\ub4dc\uc120\ubb3c\uc778\ubc84\uc2a4", "GoldFInv"),
    ("\uace8\ub4dc\uc120\ubb3c", "GoldF"),
    ("\uc740\uc120\ubb3c", "SilverF"),
    ("\uc740\uc561\ud2f0\ube0c", "SilverAct"),
    ("\ud314\ub77c\ub4d0\uc120\ubb3c\uc778\ubc84\uc2a4", "PalladiumInv"),
    ("\ud314\ub77c\ub4d0\uc120\ubb3c", "PalladiumF"),
    ("\uad6c\ub9ac\uc120\ubb3c", "CopperF"),
    ("\uad6c\ub9ac\uc2e4\ubb3c", "CopperSpot"),
    ("WTI\uc6d0\uc720\uc120\ubb3c\uc778\ubc84\uc2a4", "WTIInv"),
    ("WTI\uc6d0\uc720\uc120\ubb3c", "WTI"),
    ("\ubbf8\uad6d\ub2ec\ub7ec\uc120\ubb3c\uc778\ubc84\uc2a42X", "USDInv2X"),
    ("\ubbf8\uad6d\ub2ec\ub7ec\uc120\ubb3c\ub808\ubc84\ub9ac\uc9c0", "USDLev"),
    ("\ubbf8\uad6d\ub2ec\ub7ec\uc120\ubb3c\uc778\ubc84\uc2a4", "USDInv"),
    ("\ubbf8\uad6d\ub2ec\ub7ec\uc120\ubb3c", "USDF"),
]

TOY = {
    "100001": "A\uc0ac \uace8\ub4dc\uc120\ubb3c(H)",
    "100002": "B\uc0ac \uace8\ub4dc\uc120\ubb3c(H)",
    "100003": "A\uc0ac \uace8\ub4dc\uc120\ubb3c \ub808\ubc84\ub9ac\uc9c0(\ud569\uc131 H)",
    "100004": "A\uc0ac \uace8\ub4dc\uc120\ubb3c\uc778\ubc84\uc2a42X(H)",
    "100005": "A\uc0ac \uace8\ub4dc\uc120\ubb3c\uc778\ubc84\uc2a4(H)",
    "100006": "C\uc0ac \ubbf8\uad6d\ub2ec\ub7ec\uc120\ubb3c\uc778\ubc84\uc2a42X",
    "100007": "C\uc0ac \ubbf8\uad6d\ub2ec\ub7ec\uc120\ubb3c\uc778\ubc84\uc2a4",
    "100008": "D\uc0ac WTI\uc6d0\uc720\uc120\ubb3c(H)",
    "100009": "D\uc0ac WTI\uc6d0\uc720\uc120\ubb3c\uc778\ubc84\uc2a4(H)",
}

# Glosas en español de los nombres de juguete, para imprimir
GLOSS = {
    "100001": "A futuros de oro (H)",
    "100002": "B futuros de oro (H)",
    "100003": "A futuros de oro apalancado (sintético H)",
    "100004": "A futuros de oro inverso 2x (H)",
    "100005": "A futuros de oro inverso (H)",
    "100006": "C futuros del dólar de EE. UU. inverso 2x",
    "100007": "C futuros del dólar de EE. UU. inverso",
    "100008": "D futuros de crudo WTI (H)",
    "100009": "D futuros de crudo WTI inverso (H)",
}


def make_keys(names, table):
    """Orden de make_universes_cm.py líneas 13-20: gana la primera palabra de la tabla."""
    keys = {}
    for code, name in names.items():
        n0, b0 = name.replace(" ", ""), code
        for k0, v0 in table:
            if k0 in n0:
                b0 = name.split()[0] + v0
                break
        b0 = re.sub(r"[^A-Za-z0-9]", "", b0)
        if b0 in keys.values():        # si hay choque, se añaden 3 dígitos del código
            b0 += code[-3:]
        keys[code] = b0
    return keys


print("código  clave           nombre (glosa)")
for code, key in make_keys(TOY, MAP).items():
    print(f"{code}  {key:<15} {GLOSS[code]}")

# Si la palabra corta va primero, el apalancado recibe la clave 1x
GF = "\uace8\ub4dc\uc120\ubb3c"   # "futuros de oro"
bad = [(GF, "GoldF")] + [m for m in MAP if m[0] != GF]
print("\nTabla con 'futuros de oro' primero:", make_keys({"100003": TOY["100003"]}, bad))


def tier(median_value_30d, krw=True):
    """derive_etf.py: mediana de valor negociado a 30 días; KRW / 1300 aproxima dólares."""
    x = median_value_30d / 1300.0 if krw else median_value_30d
    return "A" if x >= 1e9 else "B" if x >= 1e8 else "C" if x >= 1e7 else "D"


print("\nmediana 30 días (KRW)      USD aprox.      nivel")
for v in (2.0e12, 2.0e11, 1.5e10, 1.3e10, 9.0e9):
    print(f"{v:>24,.0f}  {v / 1300:>14,.0f}  {tier(v)}")
