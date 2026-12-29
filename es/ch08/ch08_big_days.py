"""Cap. 8: cuánto dominan unos pocos días grandes la volatilidad (sintético).

Trayectoria de 300 días que se mueve 3.5% al día, con rendimientos log de +62%,
-30% y +25% en tres días unos 30 días antes del final. Como en la tabla de
derive_etf: volatilidad = desv. de los últimos n rend. log x raíz(252), 21/63/252.
Datos sintéticos: las cifras muestran el método, no series reales de energía.
"""
import numpy as np

rng = np.random.default_rng(8)
r = rng.normal(0.0, 0.035, 300)
BIG = {222: 0.62, 223: -0.30, 226: 0.25}   # posiciones desde 0, a 77~74 días del final
for i, x in BIG.items():
    r[i + 50] = x                          # se mueven a unos 30 días del final
ANN = 252


def vol(x, n):
    w = x[-n:]
    return float(w.std(ddof=1) * np.sqrt(ANN))


print("ventana (días)  volatilidad anualizada")
for n in (21, 63, 252):
    print(f"{n:>9}   {vol(r, n):9.0%}")

w = r[-252:]
dev2 = (w - w.mean()) ** 2
share = dev2 / dev2.sum()
top = np.argsort(share)[::-1][:3]
print("\nposición       rend. log día  parte de la varianza de 252 días")
for i in sorted(top):
    print(f"{i + 1:>9}   {w[i]:+11.1%}   {share[i]:14.1%}")

mask = np.ones(len(w), bool)
mask[top] = False
print(f"\nvol. de 252 días sin los 3 días grandes: {w[mask].std(ddof=1) * np.sqrt(ANN):.0%}")
print(f"parte del día más grande: {share.max():.1%}")

# ver cuándo esos tres días salen de la ventana de 21 días
first_big = len(r) - 1 - max(BIG) - 50
print(f"el último día grande fue hace {first_big} días: fuera de 21, dentro de 63")

# variar la ventana: cuántos días grandes caben y la volatilidad
print("\nventana días grandes      vol")
for n in (21, 42, 63, 126, 252):
    inside = sum(1 for i in BIG if i + 50 >= len(r) - n)
    print(f"{n:>6}   {inside:>14}   {vol(r, n):6.0%}")
