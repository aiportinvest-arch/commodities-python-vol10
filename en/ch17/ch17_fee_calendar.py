"""Chapter 17: fee arithmetic, turnover cost, a check calendar fixed before looking,

All numbers are assumed (synthetic). No site source needed (standard library only).
"""
import datetime as dt
import json

FEES = [0.0010, 0.0025, 0.0050, 0.0100]   # assumed annual fees
YEARS = (5, 10)

print("[1] Share of fund value an annual fee removes (assumed fees, returns ignored)")
print(f"{'fee/yr':>8} {'left, 5 yrs':>14} {'left, 10 yrs':>15} {'10 x fee':>11}")
for f in FEES:
    left = [(1 - f) ** y for y in YEARS]
    print(f"{f:>8.2%} {left[0]:>14.2%} {left[1]:>15.2%} {10 * f:>11.2%}")

print()
print("[2] The portfolio feels the fee only by the slot's size (0.50% a year assumed)")
for slot in (0.05, 0.10, 0.20):
    print(f"  slot {slot:>4.0%} -> {0.005 * slot:.3%} a year on the portfolio")

print()
print("[3] Turnover cost: weight changes 0.10 a day, 0.05% one way")
turn, oneway, days = 0.10, 0.0005, 252
print(f"  0.10 x 0.05% x 252 = {turn * oneway * days:.2%} a year")
print(f"  same cost for one change = {turn * oneway:.4%} of capital")


def next_weekday(d):
    """Move d to Monday if it falls on a weekend (holidays are not handled)."""
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def review_days(year):
    """Check day: the day after each quarter end (Monday if a weekend)."""
    firsts = [dt.date(year, m, 1) for m in (4, 7, 10)] + [dt.date(year + 1, 1, 1)]
    return [next_weekday(d) for d in firsts]


print()
print("[4] Quarterly check days fixed in advance (first weekday after quarter end)")
for d in review_days(2027):
    print(f"  {d.isoformat()} ({d.strftime('%a')})")

print()
print("[5] One six-step record (blanks are filled from the screens that day)")
STEPS = [
    ("1 estimate volatility", "volcone"),
    ("2 set the weight", "voltarget"),
    ("3 count the cost", "lab"),
    ("4 rebalance by rule", "rebalance"),
    ("5 check the risk", "drawdown"),
    ("6 record", "note"),
]
first = review_days(2027)[0].isoformat()
cap = 0.03 / 0.39            # loss limit 3% / max drawdown 39% (assumed)
rec = {"date": first, "asof": "", "slot": "gold (assumed)", "cap": f"{cap:.1%}",
       "steps": {f"{s} ({p})": "" for s, p in STEPS}, "rule_change": "none"}
print(json.dumps(rec, ensure_ascii=False, indent=1))
print(f"  {len(rec['steps'])} record fields, stored as one line: "
      f"{len(json.dumps(rec, ensure_ascii=False))} characters")
