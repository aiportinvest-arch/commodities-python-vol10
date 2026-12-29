"""Chapter 1, try it: toy registry hash, evaluation status, multiple-testing
arithmetic and the no-price check. Synthetic data, standard library only."""
import datetime as dt
import hashlib
import json


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dump(reg, crlf=False):
    s = json.dumps(reg, ensure_ascii=False, indent=1) + "\n"
    return s.replace("\n", "\r\n") if crlf else s


# 1) Hash: one character, key order or line ending alone gives a different code
reg = {"registered": "2026-11-15", "evaluation_months": 24,
       "studies": [{"id": "H1", "rule": "voltarget",
                    "params": {"target": 0.09, "lookback_days": 21}}]}
cases = {"original registry (target 0.09)": dump(reg)}
changed = json.loads(dump(reg))
changed["studies"][0]["params"]["target"] = 0.10
cases["target changed to 0.10"] = dump(changed)
reordered = {k: reg[k] for k in ("evaluation_months", "registered", "studies")}
cases["key order changed"] = dump(reordered)
cases["line endings CRLF"] = dump(reg, crlf=True)
print("[1] Registry hash (first 16 characters)")
for name, text in cases.items():
    same = json.loads(text) == reg
    print(f"  {sha(text)[:16]}  same content={same!s:5}  {name}")

# 2) Status: pending while obs. after registration < 24 x 21 (daily) or 24 x 1
def status(n_after, months, monthly):
    need = months * (1 if monthly else 21)
    return n_after, need, "evaluation pending" if n_after < need else "due"


reg_day = dt.date(2026, 11, 15)
asof = dt.date(2026, 12, 11)
days = [reg_day + dt.timedelta(d) for d in range(1, (asof - reg_day).days + 1)]
weekdays = sum(1 for d in days if d.weekday() < 5)
month_ends = 0   # assume the 30 November month-end value arrives after mid-December
print("[2] Evaluation status (as of", asof, ")")
print("  daily data:   obs %d / needed %d -> %s" % status(weekdays, 24, False))
print("  monthly data: obs %d / needed %d -> %s" % status(month_ends, 24, True))
print("  daily data needs %d more weekdays to become 'due'" % (24 * 21 - weekdays))

# 3) Multiple testing: 27 studies, each judged at a 5% level
for k in (1, 3, 9, 27):
    print(f"[3] studies {k:2d}, chance at least one passes by luck {1 - 0.95 ** k:.3f}")

# 4) No-price check (same rule as walk_keys and chk_index in build.py)
FORBID = {"close", "price", "ohlc", "open", "high", "low", "o", "h", "l",
          "adj_close", "last_price"}


def walk_keys(o, where, found):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in FORBID:
                found.append(f"{where}:{k}")
            walk_keys(v, where, found)
    elif isinstance(o, list):
        for v in o:
            walk_keys(v, where, found)


files = {"risk.json": {"assets": {"WTI": {"vol30": 0.31, "mdd": -0.94}}},
         "bad.json": {"assets": {"WTI": {"close": 58.2}}},
         "lab.json": {"assets": {"GOLD": {"c": [100.0, 101.2]},
                                 "WTI": {"c": [97.0, 99.5]}}}}
leak = []
for name, obj in files.items():
    walk_keys(obj, name, leak)
for a, v in files["lab.json"]["assets"].items():
    f = next((x for x in v["c"] if x is not None), None)
    if f is None or abs(f - 100) > 1e-6:
        leak.append(f"lab.json:{a}: first value {f} is not 100")
print("[4] No-price check:", leak)
