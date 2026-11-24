# -*- coding: utf-8 -*-
"""Резонанс МП ниже полосы (1,9..2,3 ГГц) в канале v (отталкивает моду v вверх) + дальний u (3,0..3,3, статическая нагрузка u),
оба знака beta. Основа b0 и c2."""
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho
from scen3 import base, rho, worst

for tag in ("b0", "c2_p14_g6_cc2"):
    P = base(tag)
    for be in (-1.0, -0.5, 0.0, 0.5, 1.0):
        bounds = [(2.9, 3.3), (1.9, 2.3), (5, 25), (0, 0.15), (0, 0.15)]
        fn = lambda x: rho(P, x[0], x[1], x[2], x[3], x[4], be)
        r = differential_evolution(lambda x: -worst(ke_from_rho(fn(x)), 2.40, 2.50), bounds, seed=23, maxiter=200, popsize=30, tol=1e-9, polish=False)
        ke = ke_from_rho(fn(r.x))
        print("%-14s beta %+.1f: fm_u %.3f fm_v %.3f Qm %.1f k_u %.3f k_v %.3f | худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (
            tag, be, *r.x, worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
