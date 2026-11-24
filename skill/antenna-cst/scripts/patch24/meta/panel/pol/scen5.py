# -*- coding: utf-8 -*-
"""Основа b0 (без решётки): только резонанс u (beta>0, план Б) или v + дальний u (beta<0, S4)."""
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho
from scen3 import base, rho, worst

P = base("b0")
for nm, be, mode in (("план Б, u", +1.0, "u"), ("план Б, u", +0.6, "u"), ("S4, v + дальний u", -1.0, "uv"), ("S4, v + дальний u", -0.6, "uv")):
    for tgt in ((2.40, 2.50), (2.35, 2.55)):
        if mode == "u":
            bounds = [(2.3, 3.0), (5, 25), (0, 0.15)]
            fn = lambda x: rho(P, x[0], 9.0, x[1], x[2], 0.0, be)
        else:
            bounds = [(2.9, 3.4), (2.4, 3.0), (5, 25), (0, 0.15), (0, 0.15)]
            fn = lambda x: rho(P, x[0], x[1], x[2], x[3], x[4], be)
        r = differential_evolution(lambda x: -worst(ke_from_rho(fn(x)), *tgt), bounds, seed=19, maxiter=250, popsize=40, tol=1e-9, polish=False)
        ke = ke_from_rho(fn(r.x))
        print("%-18s beta %+.1f цель %-12s: %s | худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (nm, be, str(tgt), " ".join("%.3f" % v for v in r.x),
                                                                                    worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
