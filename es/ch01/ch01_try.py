"""Capítulo 1, pruébelo: hash de un registro de juguete, estado de evaluación, aritmética
de pruebas múltiples y control de precios. Datos sintéticos, solo biblioteca estándar."""
import datetime as dt
import hashlib
import json


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dump(reg, crlf=False):
    s = json.dumps(reg, ensure_ascii=False, indent=1) + "\n"
    return s.replace("\n", "\r\n") if crlf else s


# 1) Hash: un carácter, el orden de claves o el fin de línea cambian el código
reg = {"registered": "2026-11-15", "evaluation_months": 24,
       "studies": [{"id": "H1", "rule": "voltarget",
                    "params": {"target": 0.09, "lookback_days": 21}}]}
cases = {"registro original (objetivo 0.09)": dump(reg)}
changed = json.loads(dump(reg))
changed["studies"][0]["params"]["target"] = 0.10
cases["objetivo cambiado a 0.10"] = dump(changed)
reordered = {k: reg[k] for k in ("evaluation_months", "registered", "studies")}
cases["orden de claves cambiado"] = dump(reordered)
cases["fines de línea CRLF"] = dump(reg, crlf=True)
print("[1] Hash del registro (primeros 16 caracteres)")
for name, text in cases.items():
    same = json.loads(text) == reg
    print(f"  {sha(text)[:16]}  mismo contenido={same!s:5}  {name}")

# 2) Estado: pendiente mientras las obs. tras el registro < 24 x 21 (diario) o 24 x 1
def status(n_after, months, monthly):
    need = months * (1 if monthly else 21)
    return n_after, need, "evaluación pendiente" if n_after < need else "vencida"


reg_day = dt.date(2026, 11, 15)
asof = dt.date(2026, 12, 11)
days = [reg_day + dt.timedelta(d) for d in range(1, (asof - reg_day).days + 1)]
weekdays = sum(1 for d in days if d.weekday() < 5)
month_ends = 0   # se supone que el valor del 30 de noviembre llega a mediados de diciembre
print("[2] Estado de la evaluación (al", asof, ")")
print("  datos diarios:    obs %d / necesarias %d -> %s" % status(weekdays, 24, False))
print("  datos mensuales:  obs %d / necesarias %d -> %s" % status(month_ends, 24, True))
print("  a los datos diarios les faltan %d días hábiles para quedar 'vencida'" % (24 * 21 - weekdays))

# 3) Pruebas múltiples: 27 estudios, cada uno juzgado al 5%
for k in (1, 3, 9, 27):
    print(f"[3] estudios {k:2d}, probabilidad de que al menos uno pase por azar {1 - 0.95 ** k:.3f}")

# 4) Control de precios (misma regla que walk_keys y chk_index de build.py)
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
        leak.append(f"lab.json:{a}: el primer valor {f} no es 100")
print("[4] Control de precios:", leak)
