# -*- coding: utf-8 -*-
"""Устойчивая нагрузка: цель - 90-й процентиль max|S11| по 60 выборкам (σ ±15%, ε ±5%, fc 8.7..9.3) + номинал.
ld_robust.py N Lstep"""
import sys
import numpy as np
from scipy.optimize import minimize
N, LS = int(sys.argv[1]), float(sys.argv[2])
eps0, mu0, C = 8.854e-12, 4e-7 * np.pi, 299792458.0
FQ = np.linspace(13.5, 15.0, 5)
def s11(e, s, f, fc):
    w = 2 * np.pi * f * 1e9; k0 = w / C; kc = 2 * np.pi * fc * 1e9 / C
    Z0 = w * mu0 / np.sqrt(k0 ** 2 - kc ** 2); Zin = 0
    for ei, si in list(zip(e, s))[::-1]:
        b = np.sqrt(k0 ** 2 * (ei - 1j * si / (w * eps0)) - kc ** 2 + 0j)
        if b.imag > 0: b = -b
        Z = w * mu0 / b; t = np.tan(b * LS * 1e-3)
        Zin = Z * (Zin + 1j * Z * t) / (Z + 1j * Zin * t)
    return abs((Zin - Z0) / (Zin + Z0))
rng = np.random.default_rng(7)
SE = 1 + rng.normal(0, 0.05, (60, N)); SS = 1 + rng.normal(0, 0.15, (60, N)); SF = rng.uniform(8.7, 9.3, 60)
def worst(e, s, fc=9.0): return 20 * np.log10(max(s11(e, s, f, fc) for f in FQ))
def cost(x):
    e = 1 + x[:N] ** 2; s = x[N:] ** 2
    w = [worst(e * SE[i], s * SS[i], SF[i]) for i in range(60)]
    return np.percentile(w, 90) + 0.2 * worst(e, s)
best = None
for trial in range(6):
    x0 = np.r_[np.sqrt(np.linspace(0.05, 1.2, N)) * rng.uniform(0.6, 1.4), np.sqrt(0.02 * 1.7 ** np.arange(N)) * rng.uniform(0.6, 1.4)]
    r = minimize(cost, x0, method="Powell", options=dict(maxiter=4000, xtol=1e-3, ftol=1e-3))
    if best is None or r.fun < best.fun: best = r
e = 1 + best.x[:N] ** 2; s = best.x[N:] ** 2
w = [worst(e * SE[i], s * SS[i], SF[i]) for i in range(60)]
print("N=%d x %.1f мм: номинал %.1f, 90%% %.1f, медиана %.1f дБ" % (N, LS, worst(e, s), np.percentile(w, 90), np.median(w)))
print("eps=" + ",".join("%.3f" % v for v in e) + " sig=" + ",".join("%.4f" % v for v in s))
