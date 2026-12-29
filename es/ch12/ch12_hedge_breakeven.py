"""Cap. 12: la fórmula de escenario de cobertura (calc de app/fxhedge.html) en Python
y una prueba sintética de que cubrir puede mover la volatilidad en ambos sentidos.
No requiere el código del sitio. Todo son supuestos y datos sintéticos.
"""
import numpy as np

def calc(A, Y, r, h, fx0, fx1):
    """Igual que fxhedge.html líneas 38-45. Sin cubrir = rend. local x FX; cubierto = r-h."""
    fx_at = lambda y: fx0 * (fx1 / fx0) ** (y / Y)
    un = [A * (1 + r) ** y * fx_at(y) / fx0 for y in range(Y + 1)]
    he = [A * (1 + r - h) ** y for y in range(Y + 1)]
    be_fx = fx0 * ((1 + r - h) / (1 + r)) ** Y      # tipo final en que ambos empatan
    return un, he, be_fx

A, Y, r, h, fx0 = 10_000_000, 5, 0.07, 0.005, 1350   # datos por defecto de la pantalla
print(f"[supuesto] KRW {A:,}, {Y} años, local {r:.0%}/año, cobertura {h:.1%}/año,"
      f" tipo inicial {fx0}")
_, _, be = calc(A, Y, r, h, fx0, fx0)
print(f"tipo de equilibrio {be:,.0f} ({be / fx0 - 1:+.1%} desde el inicio)")
print("\ncambio final     final sin cubrir  final cubierto    diferencia")
for c in (-0.2, -0.1, 0.0, 0.1, 0.2):
    un, he, _ = calc(A, Y, r, h, fx0, fx0 * (1 + c))
    print(f"{c:+5.0%} ({fx0 * (1 + c):5.0f}) {un[-1]:14,.0f} {he[-1]:14,.0f}"
          f" {un[-1] - he[-1]:+13,.0f}")

# -- sintético: rend. mensual del oro en dólares y won/dólar; varía la correlación --
rng = np.random.default_rng(12)
T, vol_g, vol_fx = 240, 0.15 / np.sqrt(12), 0.10 / np.sqrt(12)
print(f"\n[sintético {T} meses] vol. oro 15%, won/dólar 10%, cobertura 1% al año")
print("corr      vol sin cubrir  vol cubierta  diferencia")
for rho in (-0.6, -0.3, 0.0, 0.3):
    z = rng.standard_normal((T, 2))
    g = 0.005 + vol_g * z[:, 0]
    fx = vol_fx * (rho * z[:, 0] + np.sqrt(1 - rho ** 2) * z[:, 1])
    un = (1 + g) * (1 + fx) - 1            # rend. en wones sin cubrir
    he = g - 0.01 / 12                     # cubierto: sin FX, paga el costo
    vu, vh = un.std() * np.sqrt(12), he.std() * np.sqrt(12)
    print(f"{rho:+4.1f} {vu:16.1%} {vh:13.1%} {(vu - vh) * 100:+9.1f} pp")

print("\nteoría: var sin cubrir ~ var oro + var FX + 2 x corr x ambas vol.")
for rho in (-0.6, -0.3, 0.0, 0.3):
    v = np.sqrt(0.15 ** 2 + 0.10 ** 2 + 2 * rho * 0.15 * 0.10)
    print(f"corr {rho:+.1f}: sin cubrir {v:.1%}, cubierto 15.0%")
print(f"sin cubrir es más tranquilo si corr < -(vol FX)/(2 x vol oro)"
      f" = {-0.10 / (2 * 0.15):+.2f}")
