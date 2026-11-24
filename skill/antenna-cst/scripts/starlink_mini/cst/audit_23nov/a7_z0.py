# -*- coding: utf-8 -*-
"""Проверка 4: волновое сопротивление линии питания (полоска в однородном диэлектрике между L1 и L5/L3).
2D-уравнение Лапласа, конечные объёмы на неравномерной прямоугольной сетке, ёмкость через энергию.
Однородный диэлектрик -> ТЕМ: Z0 = sqrt(eps)/(c * C), C = eps * eps0 * (безразмерная ёмкость)."""
import math
import sys
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

sys.dont_write_bytecode = True
C0 = 299792458.0
EPS0 = 8.8541878128e-12
ETA0 = 376.730313668


def graded(a, b, h0, grow=1.12, toward="a"):
    """Узлы от a до b: шаг h0 у конца toward, геометрический рост к другому концу."""
    L = abs(b - a)
    hs = []
    h = h0
    s = 0.0
    while s + h < L:
        hs.append(h)
        s += h
        h *= grow
    if not hs:
        hs = [L]
    else:
        hs[-1] += L - s if (L - s) < 0.5 * hs[-1] else 0.0
        if (L - s) >= 0.5 * hs[-1] and sum(hs) < L - 1e-12:
            hs.append(L - sum(hs))
    hs = np.array(hs)
    x = np.concatenate([[0.0], np.cumsum(hs)])
    x *= L / x[-1]
    return (a + x) if toward == "a" else (b - x)[::-1]


def uniform(a, b, h):
    n = max(1, int(round((b - a) / h)))
    return np.linspace(a, b, n + 1)


def zline(w, t, g_up, g_dn, h0, xmax=2.5):
    """Полоска шириной w, толщиной t; зазор g_up до верхнего экрана, g_dn до нижнего. Размеры в мм. Возвращает C/eps (безразм.)."""
    # x: половина, симметрия (Нейман) при x = 0
    xa = graded(0.0, w / 2, h0, 1.10, toward="b")
    xb = graded(w / 2, xmax, h0, 1.10, toward="a")
    x = np.concatenate([xa, xb[1:]])
    # z: 0 - низ (нижний экран), g_dn .. g_dn + t - полоска, g_dn + t + g_up - верхний экран
    z1 = graded(0.0, g_dn, h0, 1.10, toward="b")
    z2 = uniform(g_dn, g_dn + t, min(h0, t / 8))
    # зазор: сгущение к обоим концам
    za = graded(g_dn + t, g_dn + t + g_up / 2, h0, 1.10, toward="a")
    zb = graded(g_dn + t + g_up / 2, g_dn + t + g_up, h0, 1.10, toward="b")
    z = np.concatenate([z1, z2[1:], za[1:], zb[1:]])
    nx, nz = len(x), len(z)
    hx = np.diff(x); hz = np.diff(z)
    dxd = np.zeros(nx); dxd[:-1] += hx / 2; dxd[1:] += hx / 2       # двойственные ширины
    dzd = np.zeros(nz); dzd[:-1] += hz / 2; dzd[1:] += hz / 2
    idx = np.arange(nx * nz).reshape(nx, nz)
    X, Z = np.meshgrid(x, z, indexing="ij")
    strip = (X <= w / 2 + 1e-12) & (Z >= g_dn - 1e-12) & (Z <= g_dn + t + 1e-12)
    gnd = (Z <= 1e-12) | (Z >= z[-1] - 1e-12)
    # рёбра по x
    gx = (dzd[None, :] / hx[:, None])            # (nx-1, nz)
    gz = (dxd[:, None] / hz[None, :])            # (nx, nz-1)
    i1 = idx[:-1, :].ravel(); i2 = idx[1:, :].ravel(); g1 = gx.ravel()
    j1 = idx[:, :-1].ravel(); j2 = idx[:, 1:].ravel(); g2 = gz.ravel()
    rows = np.concatenate([i1, i2, i1, i2, j1, j2, j1, j2])
    cols = np.concatenate([i1, i2, i2, i1, j1, j2, j2, j1])
    vals = np.concatenate([g1, g1, -g1, -g1, g2, g2, -g2, -g2])
    K = sp.csr_matrix((vals, (rows, cols)), shape=(nx * nz, nx * nz))
    phi = np.zeros(nx * nz)
    fixed = (strip | gnd).ravel()
    phi[strip.ravel()] = 1.0
    free = ~fixed
    Kff = K[free][:, free].tocsc()
    rhs = -K[free][:, fixed] @ phi[fixed]
    phi[free] = spl.spsolve(Kff, rhs)
    W2 = phi @ (K @ phi)          # = C_half/eps (на половину сечения)
    return 2 * W2, nx * nz


def z0(w, t, g_up, g_dn, eps, h0=0.001):
    cn, n = zline(w, t, g_up, g_dn, h0)
    return ETA0 / (math.sqrt(eps) * cn), n


def z0x(w, t, g_up, g_dn, eps):
    """Экстраполяция Ричардсона по шагу (особенность на рёбрах: порядок 4/3)."""
    a, n1 = z0(w, t, g_up, g_dn, eps, 0.002)
    b, n2 = z0(w, t, g_up, g_dn, eps, 0.001)
    c, n3 = z0(w, t, g_up, g_dn, eps, 0.0005)
    p = 4.0 / 3.0
    ext = c + (c - b) / (2 ** p - 1)
    return ext, (a, b, c), n3


def w_for(zt, t, g_up, g_dn, eps):
    from scipy.optimize import brentq
    f = lambda w: z0(w, t, g_up, g_dn, eps, 0.001)[0] - zt
    return brentq(f, 0.02, 0.8, xtol=1e-4)


if __name__ == "__main__":
    eps = 3.66
    t = 0.018
    t0 = time.time()
    # проверка решателя: симметричная полосковая линия, тонкая полоска: формула Кона Z0*sqrt(eps) = 30*pi*K(k')/K(k), k = sech(pi w / 2b)
    from scipy.special import ellipk
    w, b = 0.3, 0.6
    k = 1 / math.cosh(math.pi * w / (2 * b)); kp = math.tanh(math.pi * w / (2 * b))
    zc = 30 * math.pi * ellipk(kp ** 2 if False else 1 - kp ** 2) / ellipk(kp ** 2) if False else 30 * math.pi * ellipk(k ** 2) / ellipk(kp ** 2)
    zn, _, _ = z0x(w, 0.0005, b / 2 - 0.00025, b / 2 - 0.00025, 1.0)
    print("проверка решателя: симметричная полосковая линия w/b = 0,5, t -> 0: формула Кона %.3f Ом, расчёт %.3f Ом (t = 0,5 мкм)" % (zc, zn))
    cases = [
        ("как в модели cell.py: внутри резонатора, зазор до L1 0,082 (L1 толщиной 0,018 вниз от z=0), до L5 0,682", 0.18, 0.082, 0.682),
        ("зазор до L1 ровно 0,100 (диэлектрик L1-L2 0,1 мм), до L5 0,682", 0.18, 0.100, 0.682),
        ("вне резонатора (земля L3 на z=-0,45): зазор до L1 0,082, до L3 0,332", 0.18, 0.082, 0.332),
        ("вне резонатора: зазор до L1 0,100, до L3 0,332", 0.18, 0.100, 0.332),
    ]
    for name, w, gu, gd in cases:
        ze, (a, b_, c), n = z0x(w, t, gu, gd, eps)
        print("%s:\n    Z0 = %.2f Ом (шаги 2/1/0,5 мкм: %.2f / %.2f / %.2f; узлов %d); Г относительно 50 Ом = %+.3f, K = %.3f" % (
            name, ze, a, b_, c, n, (ze - 50) / (ze + 50), max(ze, 50) / min(ze, 50)))
    print("ширина линии для заданного Z0 (t = 0,018, шаг сетки 1 мкм, без экстраполяции):")
    for gu, gd, nm in ((0.082, 0.682, "зазор 0,082, внутри резонатора"), (0.100, 0.682, "зазор 0,100, внутри резонатора"),
                       (0.082, 0.332, "зазор 0,082, вне резонатора"), (0.100, 0.332, "зазор 0,100, вне резонатора")):
        row = "  %s:" % nm
        for zt in (30.0, 40.27, 50.0, 68.0, 80.0):
            try:
                row += "  %.1f Ом -> w = %.3f мм;" % (zt, w_for(zt, t, gu, gd, eps))
            except Exception as e:
                row += "  %.1f Ом -> вне 0,02..0,8;" % zt
        print(row)
    # чувствительность Z0 к допуску ширины и зазора
    for dw in (-0.02, 0.02):
        print("  w = %.2f, зазор 0,082: Z0 = %.2f Ом" % (0.18 + dw, z0(0.18 + dw, t, 0.082, 0.682, eps)[0]))
    for dg in (-0.01, 0.01):
        print("  w = 0,18, зазор %.3f: Z0 = %.2f Ом" % (0.082 + dg, z0(0.18, t, 0.082 + dg, 0.682, eps)[0]))
    print("время %.1f с" % (time.time() - t0))
