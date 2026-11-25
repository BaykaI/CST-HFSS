# -*- coding: utf-8 -*-
"""Оценка укороченного моста с ёмкостями на концах по модам сечения (без CST).
Каждая мода: линия (Z, eps, L) с шунтирующей ёмкостью на обоих концах: чётная Cg, нечётная Cg + 2*Cm.
python mini_circ.py"""
import sys
import json
import math
import numpy as np
sys.path.insert(0, r"C:\WORK\lange")
import synth as sy
import langemetrics as lm

C0 = 299792458.0


def two_port(f, Z, e, L, Csh, Ls=0.0, Z0=50.0, a=0.0):
    """ABCD: шунт C, последовательная Ls, линия, Ls, шунт C -> (Г, T)."""
    w = 2 * np.pi * f
    g = a + 1j * w / C0 * np.sqrt(e)
    ch, sh = np.cosh(g * L), np.sinh(g * L)
    A, B, C, D = ch, Z * sh, sh / Z, ch
    def mul(m, n):
        return (m[0] * n[0] + m[1] * n[2], m[0] * n[1] + m[1] * n[3], m[2] * n[0] + m[3] * n[2], m[2] * n[1] + m[3] * n[3])
    one, zero = np.ones_like(w, complex), np.zeros_like(w, complex)
    sc = (one, zero, 1j * w * Csh, one)
    sl = (one, 1j * w * Ls, zero, one)
    m = mul(sc, mul(sl, mul((A, B, C, D), mul(sl, sc))))
    A, B, C, D = m
    den = A + B / Z0 + C * Z0 + D
    return (A + B / Z0 - C * Z0 - D) / den, 2 / den


def coupler(f, me, mo, L, Cg, Cm, Ls=0.0):
    Ge, Te = two_port(f, me[0], me[1], L, Cg, Ls)
    Go, To = two_port(f, mo[0], mo[1], L, Cg + 2 * Cm, Ls)
    S = np.zeros((len(f), 4, 4), complex)
    s11, s21, s31, s41 = (Ge + Go) / 2, (Te + To) / 2, (Ge - Go) / 2, (Te - To) / 2
    # порты: 1 вход, 2 прямой, 3 связанный, 4 развязанный; симметрия идеального моста
    for i, j, v in ((0, 0, s11), (1, 0, s21), (2, 0, s31), (3, 0, s41)):
        S[:, i, j] = v
    perm = {0: 1, 1: 0, 2: 3, 3: 2}      # зеркало вдоль
    perm2 = {0: 2, 2: 0, 1: 3, 3: 1}     # зеркало поперёк
    for i in range(4):
        S[:, perm[i], 1] = S[:, i, 0]
        S[:, perm2[i], 2] = S[:, i, 0]
        S[:, perm[perm2[i]], 3] = S[:, i, 0]
    return S


if __name__ == "__main__":
    h, t, er = 0.51, 0.045, 4.35
    f = np.linspace(9e9, 16e9, 141)
    rows = []
    for N, w, s in ((4, 0.156, 0.10), (4, 0.13, 0.10), (4, 0.11, 0.10), (4, 0.10, 0.10), (4, 0.156, 0.085),
                    (6, 0.10, 0.10), (6, 0.12, 0.10), (4, 0.20, 0.10)):
        r = sy.fdm_rich(N, w - 0.0075, s + 0.0075, h, t, er)
        rows.append((N, w, s, r))
        print("N=%d w=%.3f s=%.3f: Ze %.1f Zo %.2f Z0 %.1f k %.3f (%.2f дБ) eps %.2f/%.2f" % (
            N, w, s, r["Ze"], r["Zo"], r["Z0"], r["k"], r["CdB"], r["epse"], r["epso"]))
    print()
    # для каждого сечения и доли длины: лучшие Cg, Cm по целевой функции
    from scipy.optimize import minimize
    for N, w, s, r in rows:
        me, mo = (r["Ze"], r["epse"]), (r["Zo"], r["epso"])
        Lq = sy.quarter_len(r["epse"], r["epso"]) * 1e3
        for frac in (1.0, 0.8, 0.67, 0.5):
            L = frac * Lq * 1e-3

            def fun(x):
                S = coupler(f, me, mo, L * x[2], abs(x[0]) * 1e-12, abs(x[1]) * 1e-12)
                return lm.metrics(f / 1e9, S)["goal"]
            best = None
            for x0 in ((0.02, 0.02, 1.0), (0.05, 0.1, 1.0), (0.08, 0.2, 1.0)):
                o = minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-3, maxiter=400))
                if best is None or o.fun < best.fun:
                    best = o
            x = best.x
            S = coupler(f, me, mo, L * x[2], abs(x[0]) * 1e-12, abs(x[1]) * 1e-12)
            m = lm.metrics(f / 1e9, S)
            print("N=%d w=%.3f s=%.3f доля %.2f: L %.2f мм, Cg %.3f пФ, Cm %.3f пФ | разбаланс %+.2f/%+.2f, K %.2f, развязка %.1f, цель %.2f"
                  % (N, w, s, frac, L * x[2] * 1e3, abs(x[0]), abs(x[1]), m["imb_min"], m["imb_max"], m["vswr_max"], m["iso_min"], m["goal"]))
        print()
