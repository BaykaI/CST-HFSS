# -*- coding: utf-8 -*-
"""Согласующая цепь в линии питания по рассчитанному S11 (без CST).
Плоскость отсчёта - начало участка wt (y = ys - lt). От порта (y=-By/2) до неё линия w (50 Ом).
Цепь от порта: линия w длиной L0, секция 2 (w2, l2), секция 1 (w1, l1) -> плоскость.
Микрополосковая линия: Хаммерстад-Йенсен (статическая, RO4003C 0,813).
  netopt.py run_tag  -> печать лучшей цепи и прогноз КСВН"""
import json
import sys

import numpy as np
from scipy.optimize import minimize

C0 = 299.792458  # мм*ГГц


def ms(w, h=0.813, er=3.38):
    u = w / h
    a = 1 + np.log((u ** 4 + (u / 52) ** 2) / (u ** 4 + 0.432)) / 49 + np.log(1 + (u / 18.1) ** 3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    ee = (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)
    f = 6 + (2 * np.pi - 6) * np.exp(-(30.666 / u) ** 0.7528)
    z01 = 60 * np.log(f / u + np.sqrt(1 + (2 / u) ** 2))
    return z01 / np.sqrt(ee), ee


def line(zl, z0, ee, l, f):
    bl = 2 * np.pi * f * np.sqrt(ee) / C0 * l
    t = np.tan(bl)
    return z0 * (zl + 1j * z0 * t) / (z0 + 1j * zl * t)


def main(tag):
    d = np.load(r"C:\WORK\bilet15\runs\%s\data.npz" % tag)
    P = json.load(open(r"C:\WORK\bilet15\runs\%s\metrics.json" % tag, encoding="utf-8"))["params"]
    f, s = d["f"], d["s11"]
    sel = (f > 1.25) & (f < 1.75)
    f, s = f[sel], s[sel]
    z0w, eew = ms(P["w"])
    Lp = P["By"] / 2 + P["yp"] + P["ys"] - P["lt"]           # порт -> плоскость
    # де-эмбеддинг: Г на плоскости (линия w, сопротивление нормировки 50 = линия ~50)
    zport = 50 * (1 + s) / (1 - s)
    # сдвиг плоскости вперёд по линии z0w на Lp: Zplane = line(zport, z0w, eew, -Lp)
    l1o, l2o = P.get("l1", 0.0), P.get("l2", 0.0)
    if l1o + l2o > 0:      # де-эмбеддинг через имеющуюся цепь
        z = line(zport, z0w, eew, -(Lp - l1o - l2o), f)
        z2o, e2o = ms(P["w2"])
        z = line(z, z2o, e2o, -l2o, f)
        z1o, e1o = ms(P["w1"])
        zpl = line(z, z1o, e1o, -l1o, f)
        # поправка на скачки: прогноз имеющейся цепи должен совпасть с расчётом (проверка)
    else:
        zpl = line(zport, z0w, eew, -Lp, f)
    print("линия w=%.2f: Z0=%.1f Ом, eeff=%.3f, порт->плоскость %.2f мм" % (P["w"], z0w, eew, Lp))
    band = (f >= 1.36) & (f <= 1.64)

    def resp(x):
        w1, l1, w2, l2 = x
        z1, e1 = ms(w1)
        z2, e2 = ms(w2)
        z = line(zpl, z1, e1, l1, f)
        z = line(z, z2, e2, l2, f)
        z = line(z, z0w, eew, Lp - l1 - l2, f)
        g = np.abs((z - 50) / (z + 50))
        return g

    def cost(x):
        w1, l1, w2, l2 = x
        if min(w1, w2) < 0.4 or max(w1, w2) > 6 or min(l1, l2) < 0 or l1 + l2 > Lp - 3:
            return 10
        g = resp(x)
        return g[band].max()

    g0 = np.abs(s)
    v = lambda g: (1 + g) / (1 - g)
    print("без цепи: КСВН max в 1360-1640 = %.3f" % v(g0[band].max()))
    best = None
    starts = [(P.get("w1", 1.85), P.get("l1", 10)), ]
    for w1 in (1.0, 1.5, 2.5, 3.5):
        for l1 in (10, 20, 30):
            for w2 in (1.0, 1.85, 3.0):
                for l2 in (5, 15, 25):
                    r = minimize(cost, [w1, l1, w2, l2], method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-3, fatol=1e-5))
                    if best is None or r.fun < best.fun:
                        best = r
    x = best.x
    g = resp(x)
    print("цепь: w1=%.3f l1=%.2f (Z %.1f), w2=%.3f l2=%.2f (Z %.1f)" % (x[0], x[1], ms(x[0])[0], x[2], x[3], ms(x[2])[0]))
    print("прогноз КСВН max в 1360-1640 = %.3f" % v(g[band].max()))
    for fx in np.arange(1.34, 1.67, 0.02):
        i = np.argmin(abs(f - fx))
        print("  %.3f  %.3f -> %.3f" % (fx, v(g0[i]), v(g[i])))
    json.dump(dict(w1=x[0], l1=x[1], w2=x[2], l2=x[3]), open(r"C:\WORK\bilet15\net_%s.json" % tag, "w"))


if __name__ == "__main__":
    main(sys.argv[1])
