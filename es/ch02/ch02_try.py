"""Capítulo 2, pruébelo: convierte dos series sintéticas en índice y trata una misma
trayectoria como datos diarios y mensuales (uno de cada 21 días; sintético, numpy)."""
import numpy as np

rng = np.random.default_rng(11)
N = 1260                                    # 5 años de días de negociación
lr_a = rng.normal(0.0001, 0.012, N)        # rendimientos logarítmicos sintéticos
lr_b = rng.standard_t(4, N) * 0.011 + 0.0002
a = 85000.0 * np.exp(np.concatenate([[0], np.cumsum(lr_a)]))
b = 12.5 * np.exp(np.concatenate([[0], np.cumsum(lr_b)]))

print("[1] Dos series de niveles distintos y su índice (primer valor = 100)")
for name, s in (("A (nivel alto)", a), ("B (nivel bajo)", b)):
    idx = s / s[0] * 100
    print(f"  {name:14s} primero {s[0]:>10,.2f}  último {s[-1]:>10,.2f}"
          f"  índice {idx[-1]:6.1f}")


def risk(c, ann, w30, w90, wy):
    """Parte de la tabla de riesgo de derive_etf.py, mismas fórmulas (desv. x sqrt(ann))."""
    r = np.diff(np.log(c))
    simple = np.expm1(r)
    vol = lambda n: r[-n:].std(ddof=1) * np.sqrt(ann) if len(r) >= n else None
    q95 = np.quantile(simple, 0.05)
    peak = np.maximum.accumulate(c)
    return {"vol30": vol(w30), "vol90": vol(w90), "vol365": vol(wy),
            "mdd": (c / peak - 1).min(), "cur_dd": c[-1] / c.max() - 1,
            "var95": q95, "cvar95": simple[simple <= q95].mean(),
            "worst": simple.min(), "n": len(c)}


daily = risk(b, 252, 21, 63, 252)
monthly = risk(b[::21], 12, 6, 12, 36)     # un punto cada 21 días = sustituto mensual
print("[2] Misma trayectoria B, mismos nombres de clave, ventanas distintas")
keys = ["n", "vol30", "vol90", "vol365", "mdd", "cur_dd", "var95", "cvar95", "worst"]
print("    " + " ".join(f"{k:>7s}" for k in keys))
for name, row in (("diario ", daily), ("mensual", monthly)):
    cells = [f"{row['n']:7d}"] + [f"{row[k] * 100:6.1f}%" for k in keys[1:]]
    print(f"{name} " + " ".join(cells))


def episodes(close, k=3):
    """Misma regla que episodes de derive_etf.py (un tramo bajo cero = un episodio)."""
    dd = close / np.maximum.accumulate(close) - 1
    eps, i, n = [], 0, len(close)
    while i < n:
        if dd[i] < 0:
            s, j = i - 1, i
            while j < n and dd[j] < 0:
                j += 1
            t = i + int(np.argmin(dd[i:j]))
            eps.append({"depth": dd[t], "to_trough": t - s,
                        "recovery": (j - t) if j < n else None,
                        "under": (j if j < n else n - 1) - s})
            i = j
        else:
            i += 1
    return sorted(eps, key=lambda e: e["depth"])[:k]


print("[3] B con datos diarios, 3 mayores episodios de caída (en días de negociación)")
for rk, e in enumerate(episodes(b), 1):
    rec = e["recovery"] if e["recovery"] is not None else "aún no"
    print(f"  {rk}  profundidad {e['depth'] * 100:6.1f}%  al fondo {e['to_trough']:4d}"
          f"  recuperación {rec!s:>5}  bajo pico {e['under']:4d}")

print("[4] Subida necesaria para recuperar una caída = 1/(1+profundidad) - 1")
for d in (-0.10, -0.20, -0.39, -0.50, -0.67, -0.84, -0.94):
    print(f"  {d * 100:5.0f}% -> +{(1 / (1 + d) - 1) * 100:7.0f}%")
