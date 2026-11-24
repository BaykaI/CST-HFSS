# -*- coding: utf-8 -*-
"""Согласующая цепь на линии питания (идеальные отрезки линий без потерь) для активного коэффициента отражения линии.
Для раскладки XD (противофазная пара) активное отражение каждой линии равно S_eff11 = v_Aᵀ·S·v_A.
Цепь от нагрузки (порт у края резонатора) к источнику: секция 1 (z1, θ1), секция 2 (z2, θ2), ... ; θ - электрическая длина
на f0 = 12,6 ГГц, θ(f) = θ·f/f0. Цель: минимум max|Г_вх| в полосах 10,7-12,7 и 14,0-14,5 ГГц.
  match.py tag [nsec=2 zlo=30 zhi=80]   -> печать; функция best(f, G, ...) для оптимизатора."""
import sys

import numpy as np
from scipy.optimize import minimize

F0 = 12.6
BANDS = ((10.7, 12.7), (14.0, 14.5))


def line(zl, z0, th):
    t = np.tan(th)
    return z0 * (zl + 1j * z0 * t) / (z0 + 1j * zl * t)


def gin(x, f, zl, nsec):
    z = zl
    for k in range(nsec):
        z = line(z, x[2 * k], np.radians(x[2 * k + 1]) * f / F0)
    return (z - 50) / (z + 50)


def best(f, G, nsec=2, zlo=30.0, zhi=80.0, thmax=200.0, nstart=40, seed=1, weights=(1.0, 1.0)):
    """G - комплексное отражение на опорной плоскости (50 Ом). Возвращает (max|Г| в полосах, параметры, |Г| по полосам)."""
    sel = [(f >= a) & (f <= b) for a, b in BANDS]
    zl = 50 * (1 + G) / (1 - G)
    fs = [f[s][::4] for s in sel]
    zs = [zl[s][::4] for s in sel]

    def cost(x):
        pen = 0.0
        for k in range(nsec):
            z0, th = x[2 * k], x[2 * k + 1]
            pen += max(0, zlo - z0) + max(0, z0 - zhi) + max(0, -th) * 0.1 + max(0, th - thmax) * 0.1
        if pen > 0:
            return 1.0 + pen
        return max(w * np.abs(gin(x, ff, zz, nsec)).max() for ff, zz, w in zip(fs, zs, weights))

    rng = np.random.default_rng(seed)
    bx, bv = None, 9.0
    for i in range(nstart):
        x0 = []
        for k in range(nsec):
            x0 += [rng.uniform(zlo, zhi), rng.uniform(10, thmax - 10)]
        r = minimize(cost, np.array(x0), method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-3, fatol=1e-5))
        if r.fun < bv:
            bv, bx = r.fun, r.x
    per = [float(np.abs(gin(bx, f[s], zl[s], nsec)).max()) for s in sel]
    return float(max(per)), bx, per


def vs(g):
    return (1 + g) / (1 - min(g, 0.999))


if __name__ == "__main__":
    sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
    import post
    tag = sys.argv[1]
    A = dict(a.split("=", 1) for a in sys.argv[2:])
    o, m = post.analyze(tag)
    f, G = o["f"], o["s11"]
    rx, tx = (f >= 10.7) & (f <= 12.7), (f >= 14.0) & (f <= 14.5)
    print("%s без цепи: K приём %.2f, передача %.2f" % (tag, vs(abs(G[rx]).max()), vs(abs(G[tx]).max())))
    for ns in (1, 2, 3):
        v, x, per = best(f, G, nsec=ns, zlo=float(A.get("zlo", 30)), zhi=float(A.get("zhi", 80)))
        print("  %d секц.: K приём %.2f, передача %.2f | %s" % (
            ns, vs(per[0]), vs(per[1]), " ".join("%.0f Ом/%.0f°" % (x[2 * k], x[2 * k + 1]) for k in range(ns))))
