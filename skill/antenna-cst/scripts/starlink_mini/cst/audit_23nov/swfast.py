# -*- coding: utf-8 -*-
"""Быстрый расчёт TM0 многослойного стека над землёй (векторизованный поиск корня) и частоты ослепления."""
import math

import numpy as np
from scipy.optimize import brentq

C = 299.792458


def tm_res_vec(n, f, layers):
    k0 = 2 * math.pi * f / C
    n = np.asarray(n, dtype=float)
    Z = np.zeros_like(n, dtype=complex)
    for eps, h in layers:
        kz = np.sqrt((eps - n * n).astype(complex)) * k0
        Zi = kz / eps
        t = np.tan(kz * h)
        Z = Zi * (Z + 1j * Zi * t) / (Zi + 1j * Z * t)
    return (Z - 1j * np.sqrt(n * n - 1) * k0).imag


def n_tm0(f, layers):
    """Наибольший корень (TM0)."""
    emax = max(e for e, _ in layers)
    xs = np.linspace(1.0 + 1e-6, math.sqrt(emax) - 1e-6, 1200)
    v = tm_res_vec(xs, f, layers)
    best = 1.0
    for i in range(len(xs) - 1):
        if np.isfinite(v[i]) and np.isfinite(v[i + 1]) and v[i] * v[i + 1] < 0 and abs(v[i]) < 50 and abs(v[i + 1]) < 50:
            r = brentq(lambda x: float(tm_res_vec(np.array([x]), f, layers)[0]), xs[i], xs[i + 1])
            # отсеять полюсы tan: в корне функция мала
            if abs(float(tm_res_vec(np.array([r]), f, layers)[0])) < 1e-6:
                best = max(best, r)
    return best


def nfun_of(layers, f0=9.0, f1=20.0, npts=23):
    fs = np.linspace(f0, f1, npts)
    ns = np.array([n_tm0(x, layers) for x in fs])
    return lambda x: float(np.interp(x, fs, ns))


def f_blind_rl(P, th, nfun):
    """Плоскость вектора обратной решётки: n(f) + sin(th) = c/(d f)."""
    d = P * math.sqrt(3) / 2
    s = math.sin(math.radians(th))
    g = lambda f: nfun(f) + s - C / (d * f)
    return brentq(g, 9.0, 20.0)


def th_blind_rl(P, f, nfun):
    d = P * math.sqrt(3) / 2
    sv = C / (d * f) - nfun(f)
    return math.degrees(math.asin(sv)) if abs(sv) <= 1 else float("nan")
