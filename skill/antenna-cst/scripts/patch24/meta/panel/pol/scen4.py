# -*- coding: utf-8 -*-
"""План Б: знак излучения моды МП обратный (beta*kappa > 0). Основа c2 и c3, резонансы МП в u и/или v."""
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho
from scen3 import base, rho, worst, f

for tag in ("c2_p14_g6_cc2", "c3_N3_g3_cc1"):
    P = base(tag)
    for be in (+1.0, +0.5, 0.0):
        for tgt in ((2.40, 2.50), (2.35, 2.55)):
            bounds = [(2.0, 3.2), (2.0, 3.2), (5, 25), (0, 0.15), (0, 0.15)]
            fn = lambda x: rho(P, x[0], x[1], x[2], x[3], x[4], be)
            r = differential_evolution(lambda x: -worst(ke_from_rho(fn(x)), *tgt), bounds, seed=17, maxiter=250, popsize=40,
                                       tol=1e-9, polish=False)
            ke = ke_from_rho(fn(r.x))
            print("%-14s beta %+.1f цель %-12s: fm_u %.3f fm_v %.3f Qm %.1f k_u %.3f k_v %.3f | худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (
                tag, be, str(tgt), r.x[0], r.x[1], r.x[2], r.x[3], r.x[4], worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
