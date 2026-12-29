"""Chapter 6: shortening long ETF names to screen keys, and the liquidity tier rule
(toy names). MAP and the key rule follow pipeline/make_universes_cm.py, the tier rule
derive_etf.py. Name fragments are Korean, written as \\u escapes. Issuers are masked
as A-D and the codes are made up.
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

# English glosses of the toy names, for printing
GLOSS = {
    "100001": "A gold futures (H)",
    "100002": "B gold futures (H)",
    "100003": "A gold futures leveraged (synthetic H)",
    "100004": "A gold futures inverse 2x (H)",
    "100005": "A gold futures inverse (H)",
    "100006": "C US dollar futures inverse 2x",
    "100007": "C US dollar futures inverse",
    "100008": "D WTI crude futures (H)",
    "100009": "D WTI crude futures inverse (H)",
}


def make_keys(names, table):
    """Order as make_universes_cm.py lines 13-20: the first table word wins."""
    keys = {}
    for code, name in names.items():
        n0, b0 = name.replace(" ", ""), code
        for k0, v0 in table:
            if k0 in n0:
                b0 = name.split()[0] + v0
                break
        b0 = re.sub(r"[^A-Za-z0-9]", "", b0)
        if b0 in keys.values():        # on a clash append the last 3 code digits
            b0 += code[-3:]
        keys[code] = b0
    return keys


print("code    screen key      name (gloss)")
for code, key in make_keys(TOY, MAP).items():
    print(f"{code}  {key:<15} {GLOSS[code]}")

# If the short word comes first, the leveraged product gets the 1x key
GF = "\uace8\ub4dc\uc120\ubb3c"   # "gold futures"
bad = [(GF, "GoldF")] + [m for m in MAP if m[0] != GF]
print("\nTable with 'gold futures' first:", make_keys({"100003": TOY["100003"]}, bad))


def tier(median_value_30d, krw=True):
    """derive_etf.py: 30-day median traded value; KRW / 1300 approximates dollars."""
    x = median_value_30d / 1300.0 if krw else median_value_30d
    return "A" if x >= 1e9 else "B" if x >= 1e8 else "C" if x >= 1e7 else "D"


print("\n30-day median value (KRW)  approx. USD     tier")
for v in (2.0e12, 2.0e11, 1.5e10, 1.3e10, 9.0e9):
    print(f"{v:>24,.0f}  {v / 1300:>14,.0f}  {tier(v)}")
