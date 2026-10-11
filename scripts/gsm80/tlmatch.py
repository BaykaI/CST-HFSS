# -*- coding: utf-8 -*-
"""Печатная согласующая цепь из микрополосковых отрезков и шлейфов (только медь), расчёт по импедансу антенны.
FR4 1,0 мм: eps 4,5, tanδ 0,022; линии Z0 30..110 Ом. Элементы (от порта к антенне):
  'L'  — последовательный отрезок линии (Z0, длина);
  'So' — параллельный разомкнутый шлейф;  'Ss' — параллельный короткозамкнутый шлейф (через отверстие на землю)."""
import itertools
import sys

import numpy as np
from scipy.optimize import differential_evolution

H, ER, TD = 1.0, 4.5, 0.022
FB = np.r_[np.arange(0.880, 0.9601, 0.005), np.arange(1.710, 1.8801, 0.005)] * 1e9


def ms(z0):
    """Ширина и eps_eff микрополоски с заданным Z0 (Хаммерстад, h=1 мм)."""
    A = z0 / 60 * np.sqrt((ER + 1) / 2) + (ER - 1) / (ER + 1) * (0.23 + 0.11 / ER)
    wh = 8 * np.exp(A) / (np.exp(2 * A) - 2)
    if wh > 2:
        B = 377 * np.pi / (2 * z0 * np.sqrt(ER))
        wh = 2 / np.pi * (B - 1 - np.log(2 * B - 1) + (ER - 1) / (2 * ER) * (np.log(B - 1) + 0.39 - 0.61 / ER))
    ee = (ER + 1) / 2 + (ER - 1) / 2 / np.sqrt(1 + 12 / wh)
    return wh * H, ee


def gam(z0, f):
    w, ee = ms(z0)
    beta = 2 * np.pi * f * np.sqrt(ee) / 3e8
    alpha_d = beta / 2 * TD * ER * (ee - 1) / (ee * (ER - 1))   # диэлектрические потери
    return alpha_d + 1j * beta


def apply(topo, p, Za, f):
    """p: по 2 числа на элемент (Z0, длина мм). Каскад от антенны к порту."""
    Z = Za.copy()
    for k, (kind) in enumerate(reversed(topo)):
        z0, l = p[2 * (len(topo) - 1 - k)], p[2 * (len(topo) - 1 - k) + 1] * 1e-3
        g = gam(z0, f); t = np.tanh(g * l)
        if kind == "L":
            Z = z0 * (Z + z0 * t) / (z0 + Z * t)
        else:
            zs = z0 / t if kind == "So" else z0 * t
            Z = 1 / (1 / Z + 1 / zs)
    return Z


def vswr(Z):
    g = np.abs((Z - 50) / (Z + 50)); return (1 + g) / (1 - np.minimum(g, 0.999))


def fit(topo, Zb, seed=0):
    b = []
    for k in topo:
        b += [(30.0, 110.0), (1.0, 120.0)]
    r = differential_evolution(lambda p: vswr(apply(topo, p, Zb, FB)).max(), b, seed=seed, popsize=20, maxiter=500, tol=1e-8, polish=True)
    return r.fun, r.x


if __name__ == "__main__":
    tag = sys.argv[1]
    d = np.load(r"C:\WORK\gsm80\dip\runs\%s\s11.npz" % tag); f = d["f"] * 1e9; s = d["s11"]; Za = 50 * (1 + s) / (1 - s)
    Zb = np.interp(FB, f, Za.real) + 1j * np.interp(FB, f, Za.imag)
    v0 = vswr(Zb); print("%s без цепи: B8 %.2f  B3 %.2f" % (tag, v0[FB < 1.3e9].max(), v0[FB > 1.3e9].max()), flush=True)
    topos = [("So", "L", "So"), ("Ss", "L", "So"), ("So", "L", "Ss"), ("L", "So", "L", "So"), ("So", "L", "So", "L", "So"),
             ("L", "So", "L", "Ss"), ("Ss", "L", "So", "L", "So"), ("So", "So", "L", "So")]
    rows = []
    for t in topos:
        c, p = fit(list(t), Zb)
        vv = vswr(apply(list(t), p, Zb, FB))
        desc = " → ".join("%s(%.0f Ом, %.1f мм, ш.%.2f)" % (k, p[2 * i], p[2 * i + 1], ms(p[2 * i])[0]) for i, k in enumerate(t))
        rows.append((c, desc))
        print("%.3f  B8 %.2f  B3 %.2f :: %s" % (c, vv[FB < 1.3e9].max(), vv[FB > 1.3e9].max(), desc), flush=True)
    print("DONE")
