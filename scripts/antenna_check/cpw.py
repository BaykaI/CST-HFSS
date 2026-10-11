# -*- coding: utf-8 -*-
"""CPW impedance by conformal mapping (Wen / Ghione-Naldi), finite substrate thickness."""
import math
def K(k):
    """Complete elliptic integral of the 1st kind via AGM."""
    a, b = 1.0, math.sqrt(max(0.0, 1.0 - k*k))
    for _ in range(60):
        a, b = (a+b)/2.0, math.sqrt(a*b)
    return math.pi/(2*a)
def ratio(k):
    kp = math.sqrt(max(0.0, 1.0 - k*k))
    return K(k)/K(kp)
def z0_cpw(W, G, h, eps_r):
    a, b = W/2.0, W/2.0 + G
    k1 = a/b
    k3 = math.tanh(math.pi*a/(2*h))/math.tanh(math.pi*b/(2*h))
    eeff = 1.0 + (eps_r-1.0)/2.0 * ratio(k3)/ratio(k1)
    z0 = 30.0*math.pi/math.sqrt(eeff) / ratio(k1)
    return z0, eeff
def z0_fgcpw(W, G, Wg, h, eps_r):
    """Finite-width ground planes (Ghione): narrow side strips raise Z0."""
    a, b = W/2.0, W/2.0 + G
    c = b + Wg
    k = (a/b)*math.sqrt((1-(b/c)**2)/(1-(a/c)**2))
    k3 = math.tanh(math.pi*a/(2*h))/math.tanh(math.pi*b/(2*h))
    eeff = 1.0 + (eps_r-1.0)/2.0 * ratio(k3)/ratio(a/b)
    return 30.0*math.pi/math.sqrt(eeff)/ratio(k), eeff

h, er = 1.6, 4.3
W, G, Wg = 1.6, 0.6, 2.0
print("=== ИСХОДНЫЙ макрос: w_feed=%.1f  gap_cpw=%.1f  w_gnd=%.1f ===" % (W, G, Wg))
z, e = z0_cpw(W, G, h, er);   print("  бесконечные боковики: Z0 = %5.1f Ом   eps_eff = %.2f" % (z, e))
z, e = z0_fgcpw(W, G, Wg, h, er); print("  реальные боковики 2 мм: Z0 = %5.1f Ом" % z)
print()
W, G = 1.6, 0.9
print("=== ТЕКУЩИЙ лидер: w_feed=%.1f  gap_cpw=%.1f  w_gnd=%.1f ===" % (W, G, Wg))
z, e = z0_cpw(W, G, h, er);   print("  бесконечные боковики: Z0 = %5.1f Ом   eps_eff = %.2f" % (z, e))
z, e = z0_fgcpw(W, G, Wg, h, er); print("  реальные боковики 2 мм: Z0 = %5.1f Ом" % z)
print()
print("=== какой зазор даёт 50 Ом при разной ширине жилы (боковики 2 мм) ===")
for W in (1.0, 1.6, 2.2, 3.0, 4.0):
    best = min(((abs(z0_fgcpw(W, g/100.0, Wg, h, er)[0]-50.0), g/100.0) for g in range(5, 600)))
    z, _ = z0_fgcpw(W, best[1], Wg, h, er)
    print("  w_feed=%.1f -> gap=%.2f мм  (Z0=%.1f Ом)" % (W, best[1], z))
print()
print("=== как Z0 зависит от зазора при жиле 1.6 мм ===")
for g in (0.35, 0.6, 0.7, 0.9, 1.1, 1.3):
    z, _ = z0_fgcpw(1.6, g, Wg, h, er)
    print("  gap=%.2f -> Z0 = %5.1f Ом" % (g, z))
