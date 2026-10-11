# -*- coding: utf-8 -*-
"""Нагрузка гребневого волновода: 1D-модель TE-волны (fc эквивалентная), N ступеней с (eps_i, sigma_i), конец - PEC.
Подбор профиля: минимум max|S11| в 13.5-15 ГГц. ld_design.py N Lstep fc"""
import sys
import numpy as np
from scipy.optimize import minimize
N, LS, FC = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
eps0, mu0, C = 8.854e-12, 4e-7 * np.pi, 299792458.0
FQ = np.linspace(13.5, 15.0, 7)
def s11(e, s, f):
    w = 2 * np.pi * f * 1e9; k0 = w / C; kc = 2 * np.pi * FC * 1e9 / C
    Z0 = w * mu0 / np.sqrt(k0 ** 2 - kc ** 2); Zin = 0
    for ei, si in list(zip(e, s))[::-1]:
        er = ei - 1j * si / (w * eps0)
        b = np.sqrt(k0 ** 2 * er - kc ** 2 + 0j)
        if b.imag > 0: b = -b
        Z = w * mu0 / b; t = np.tan(b * LS * 1e-3)
        Zin = Z * (Zin + 1j * Z * t) / (Z + 1j * Zin * t)
    return abs((Zin - Z0) / (Zin + Z0))
def cost(x):
    e = 1 + x[:N] ** 2; s = x[N:] ** 2
    return 20 * np.log10(max(s11(e, s, f) for f in FQ))
best = None
rng = np.random.default_rng(0)
for trial in range(12):
    x0 = np.r_[np.sqrt(np.linspace(0.05, 1.5, N)) * rng.uniform(0.5, 1.5), np.sqrt(0.03 * 1.8 ** np.arange(N)) * rng.uniform(0.5, 1.5)]
    r = minimize(cost, x0, method="Nelder-Mead", options=dict(maxiter=20000, maxfev=20000, xatol=1e-4, fatol=1e-4))
    r = minimize(cost, r.x, method="Powell")
    if best is None or r.fun < best.fun: best = r
e = 1 + best.x[:N] ** 2; s = best.x[N:] ** 2
print("N=%d x %.1f мм (%.0f мм): max S11 %.1f дБ" % (N, LS, N * LS, best.fun))
print("eps:", ",".join("%.3f" % v for v in e)); print("sig:", ",".join("%.4f" % v for v in s))
