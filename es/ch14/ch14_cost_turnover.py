"""Capítulo 14: rotación y lastre de costo de un objetivo de volatilidad con datos
sintéticos (no son datos reales).
Costo anual = rotación anual x costo por lado. Rotación = suma de |cambio de peso|.
"""
import math, random

random.seed(14)
ANN, YEARS, LOOK, TARGET = 252, 12, 21, 0.10

# rendimientos sintéticos tipo petróleo: tramos calmos (30%) y bravos (80%) alternos
r, storm = [], False
for t in range(ANN * YEARS):
    if random.random() < 1 / 120:
        storm = not storm
    sd = (0.80 if storm else 0.30) / math.sqrt(ANN)
    r.append(random.gauss(0.0002, sd))

def weights(rets, every):
    """Fija el peso cada `every` días de negociación (1 = diario, 21 = mensual)."""
    w, cur = [0.0] * len(rets), 0.0
    for t in range(LOOK, len(rets)):
        if (t - LOOK) % every == 0:
            x = rets[t - LOOK:t]
            m = sum(x) / LOOK
            sd = math.sqrt(sum((v - m) ** 2 for v in x) / (LOOK - 1)) * math.sqrt(ANN)
            cur = min(1.0, TARGET / sd)
        w[t] = cur
    return w

def run(w, bps):
    eq, peak, mdd, turn = 1.0, 1.0, 0.0, 0.0
    for t in range(LOOK, len(r)):
        dw = abs(w[t] - (w[t - 1] if t > LOOK else 0.0))
        turn += dw
        eq *= 1 + w[t] * r[t] - dw * bps / 1e4
        peak = max(peak, eq); mdd = min(mdd, eq / peak - 1)
    yrs = (len(r) - LOOK) / ANN
    return eq ** (1 / yrs) - 1, mdd, turn / yrs

print(f"{YEARS} años sintéticos, objetivo {TARGET:.0%}, ventana {LOOK}d, tope 100%")
print("cambio   costo    crec./año   caída m.   rotación/año  costo/año")
for name, every in (("diario ", 1), ("mensual", 21)):
    w = weights(r, every)
    for bps in (0, 5, 10, 30):
        g, mdd, tv = run(w, bps)
        drag = tv * bps / 1e4
        print(f"{name}  {bps:3d}bp   {g:8.2%}   {mdd:8.1%}   {tv:8.0%}   {drag:9.2%}")

print("\nTabla de costo (rotación supuesta x costo por lado)")
print("rotación  0.05%   0.10%   0.30%   | USD 10,000, 0.05%")
for tv in (0.5, 2.0, 5.0):
    cells = "  ".join(f"{tv * c:6.2%}" for c in (0.0005, 0.0010, 0.0030))
    print(f"{tv:5.0%}   {cells}   | ${10_000 * tv * 0.0005:6.2f}")

edge, tv = 0.004, 2.0
print(f"\nCosto por lado de equilibrio: {edge:.1%} / {tv:.0%} = {edge / tv:.2%}")

print("\nEjemplo supuesto: casilla de USD 10,000, objetivo 10%")
prev = None
for m, vol in enumerate((0.40, 0.60, 1.00, 0.20), 1):
    w = min(1, TARGET / vol); amt = 10_000 * w
    trade = "(inicio)" if prev is None else f"{amt - prev:+,.0f}"
    print(f"m{m} vol {vol:4.0%} peso {w:5.1%} serie {amt:5,.0f}"
          f" caja {10_000 - amt:5,.0f} orden {trade}")
    prev = amt
