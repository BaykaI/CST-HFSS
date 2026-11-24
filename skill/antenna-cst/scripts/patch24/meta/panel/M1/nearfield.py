# -*- coding: utf-8 -*-
"""Ближнее поле моды патча над ним: заданный ток резонаторной модели TM10 на квадратной пластине a = 40,1 на высоте h = 8
над бесконечной землёй (зеркальный ток -J на -h), полная функция Грина e^{-jkR}/(4 pi R).
E = -j w A - grad(phi): печать E_x вдоль оси x на высотах МП, по отдельности вклад тока (A) и зарядов (phi).
Фаза относительно тока в центре: если E_x ~ -j (вклад A сильнее), ёмкостное кольцо (I = j w alpha E) получает ток в фазе
с патчем (излучение складывается, Q ниже); если E_x ~ +j (заряды сильнее), ток в противофазе."""
import numpy as np

c0 = 299.792458  # мм*ГГц
f = 2.45
k = 2 * np.pi * f / c0
a = 40.1
h = 8.0
n = 80
xs = (np.arange(n) + 0.5) / n * a - a / 2
X, Y = np.meshgrid(xs, xs, indexing="ij")
dA = (a / n) ** 2
# ток TM10: J_x = cos(pi x / a); заряд sigma = -div J / (j w) = -(1/(j w)) * (-(pi/a) sin(pi x/a)) = (pi/a) sin / (j w)
Jx = np.cos(np.pi * X / a)
# в единицах: w = 1 (общий множитель); sigma_jw = j w sigma = (pi/a) sin(pi x/a)
s_jw = (np.pi / a) * np.sin(np.pi * X / a)


def field(px, py, pz):
    """E_x (с точностью до общего множителя j*w*mu/(4pi)): вклад A и phi. Ток J_x на z = h и зеркальный -J_x на z = -h,
    заряды sigma на h и -sigma на -h. E = -j w mu A - grad(phi)/eps; приведём к k^2: E_A ~ -j k^2 G J, E_phi ~ -grad(G sigma)/(j)."""
    EA = 0j
    Ep = 0j
    for zs, sg in ((h, 1.0), (-h, -1.0)):
        dx, dy, dz = px - X, py - Y, pz - zs
        R = np.sqrt(dx * dx + dy * dy + dz * dz)
        G = np.exp(-1j * k * R) / R
        dG = (-1j * k - 1 / R) * G / R      # dG/dR
        # A_x ~ sum J G dA ; E_A = -j k^2 * A (в единицах j w mu / 4pi при w = 1, k^2 = w^2 mu eps)
        EA += sg * np.sum(Jx * G) * dA
        # phi ~ sum sigma G dA, sigma = s_jw / (j w) -> E_phi_x = -d/dx phi = -sum sigma dG * dx/R
        Ep += sg * np.sum(s_jw * dG * dx / R) * dA
    # приведение: E_A = -j k^2 * EA_sum, E_phi = -(1/j) * Ep_sum (обе со множителем 1/(4 pi eps w) ) -> общий множитель опущен
    return -1j * k ** 2 * EA, -(1 / 1j) * Ep


print("k = %.4f 1/мм; патч %.1f, h %.1f" % (k, a, h))
for gm in (3, 5, 8, 10, 13, 16):
    z = h + gm + 1.5
    print("\nвысота над землёй %.1f (gm %d, медь сверху платы 1,5)" % (z, gm))
    print("   x    |E_A|  arg   |E_phi| arg   |E| arg(E)  в фазе с патчем?")
    for x in (0, 5, 10, 14, 17, 20, 23, 26, 30, 35):
        ea, ep = field(x, 0.0, z)
        e = ea + ep
        ph = np.degrees(np.angle(e))
        # ток кольца I = j w alpha E -> фаза +90 к E; ток патча в фазе 0. В фазе, если arg(jE) ~ 0, т.е. arg E ~ -90
        inph = np.cos(np.angle(1j * e))
        print("  %4.0f  %6.3f %+5.0f  %6.3f %+5.0f  %6.3f %+5.0f   %+.2f" % (
            x, abs(ea), np.degrees(np.angle(ea)), abs(ep), np.degrees(np.angle(ep)), abs(e), ph, inph))
