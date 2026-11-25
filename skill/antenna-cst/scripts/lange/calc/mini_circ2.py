# -*- coding: utf-8 -*-
"""Укороченный мост при заданной длине гребёнки: какие Cg и Cm нужны и что получается (моды сечения, без CST)."""
import sys
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, r"C:\WORK\lange")
sys.path.insert(0, r"C:\WORK\lange\calc")
import synth as sy
import langemetrics as lm
from mini_circ import coupler

h, t, er = 0.51, 0.045, 4.35
f = np.linspace(9e9, 16e9, 141)
out = []
for N, w, s in ((4, 0.156, 0.10), (4, 0.125, 0.10), (4, 0.10, 0.10), (6, 0.10, 0.10)):
    r = sy.fdm_rich(N, w - 0.0075, s + 0.0075, h, t, er)
    me, mo = (r["Ze"], r["epse"]), (r["Zo"], r["epso"])
    for L in (3.0, 2.5, 2.0, 1.75, 1.5, 1.25, 1.0):
        def fun(x):
            S = coupler(f, me, mo, L * 1e-3, abs(x[0]) * 1e-12, abs(x[1]) * 1e-12)
            return lm.metrics(f / 1e9, S)["goal"]
        best = None
        for x0 in ((0.02, 0.05), (0.05, 0.15), (0.1, 0.3), (0.05, 0.45)):
            o = minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-3, maxiter=300))
            if best is None or o.fun < best.fun:
                best = o
        x = np.abs(best.x)
        S = coupler(f, me, mo, L * 1e-3, x[0] * 1e-12, x[1] * 1e-12)
        m = lm.metrics(f / 1e9, S)
        ba = m["band_all"]
        print("N=%d w=%.3f L=%.2f: Cg %.3f Cm %.3f пФ | разбаланс %+.2f/%+.2f фаза %+.1f/%+.1f K %.2f развязка %.1f цель %.2f полоса %s"
              % (N, w, L, x[0], x[1], m["imb_min"], m["imb_max"], m["dph_min"], m["dph_max"], m["vswr_max"], m["iso_min"], m["goal"],
                 ("%.1f-%.1f" % (ba["f1"], ba["f2"])) if ba else "нет"), flush=True)
    print()
