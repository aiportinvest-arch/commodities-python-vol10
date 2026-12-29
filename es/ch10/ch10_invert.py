"""Cap. 10: qué cambia al invertir un tipo y por qué la canasta es tranquila (sintético).

1) invierte unos valores de dólares por euro con 1/x; compara rend. simple y log.
2) convierte las mayores caídas del dólar en el alza de la otra moneda, 1/(1+d) - 1.
3) mezcla una parte común del dólar y partes propias en ocho pares y compara la
   volatilidad de cada par con la de la canasta de pesos iguales.
Datos sintéticos: las cifras muestran el método, no tipos de cambio reales.
"""
import numpy as np

eur = np.array([1.10, 1.12, 1.08, 1.05])          # dólares por unidad (inventado)
inv = 1.0 / eur                                   # unidades por dólar
print("día    simple orig.  invertido    log orig.    log inv.")
for t in range(1, len(eur)):
    s0, s1 = eur[t] / eur[t - 1] - 1, inv[t] / inv[t - 1] - 1
    l0, l1 = np.log(eur[t] / eur[t - 1]), np.log(inv[t] / inv[t - 1])
    print(f"{t:>2}  {s0:+10.2%}  {s1:+12.2%}  {l0:+9.4f}  {l1:+10.4f}")
print("El rend. log mantiene su tamaño y cambia de signo. El simple cambia de tamaño.")

print("\ncaída dólar  alza del otro lado")
for d in (-0.10, -0.194, -0.483, -0.539, -0.789, -0.831):
    print(f"{d:+10.1%}  {1 / (1 + d) - 1:+14.0%}")
up_down = 1.10 * 0.90
print(f"subir 10% y luego bajar 10%: {up_down:.2f} veces")

rng = np.random.default_rng(10)
N, K = 252 * 10, 8
common = rng.normal(0, 0.035 / np.sqrt(252), N)        # parte común del dólar (3.5% anual)
own = rng.normal(0, 0.09 / np.sqrt(252), (N, K))       # parte propia (9% anual)
pairs = common[:, None] + own                          # rend. log diario, alza = dólar sube
vol = pairs.std(axis=0, ddof=1) * np.sqrt(252)
basket = pairs.mean(axis=1)                            # canasta de pesos iguales
vb = basket.std(ddof=1) * np.sqrt(252)
print(f"\nvolatilidad de {K} pares: mín {vol.min():.1%}, mediana {np.median(vol):.1%}, "
      f"máx {vol.max():.1%}")
print(f"volatilidad de la canasta de pesos iguales: {vb:.1%}")
c = np.corrcoef(pairs.T)
avg = c[np.triu_indices(K, 1)].mean()
print(f"correlación media entre pares: {avg:.2f}")
cb = [np.corrcoef(pairs[:, i], basket)[0, 1] for i in range(K)]
print(f"correlación par-canasta: {min(cb):.2f} ~ {max(cb):.2f}")
theory = np.sqrt(0.035 ** 2 + 0.09 ** 2 / K)
print(f"teoría raíz(común^2 + propia^2 / {K}) = {theory:.1%}")
