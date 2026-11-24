# -*- coding: utf-8 -*-
"""Предел двухмодовой модели по худшему КЭ на оси в 2,40-2,50 и 2,35-2,55 при свободных fu, fv и заданном снижении Q."""
import numpy as np
from scipy.optimize import minimize
from polan import ke_from_rho
f = np.linspace(2.30, 2.60, 601)
def worst(fu, fv, qu, qv, C, a, b):
    rho = C * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
    k = ke_from_rho(rho); s = (f >= a) & (f <= b)
    return k[s].min()
for nm, s in (("b0 (c3, c4)", 1.0), ("Q -15% (c1, c2)", 0.85), ("Q -20%", 0.80), ("Q -25%", 0.75), ("Q -30%", 0.70), ("Q -40%", 0.60)):
    qu, qv, C = 13.7 * s, 9.8 * s, 0.87
    out = []
    for a, b in ((2.40, 2.50), (2.35, 2.55)):
        best = (-1, None)
        for fu0 in np.arange(2.20, 2.46, 0.02):
            for fv0 in np.arange(2.45, 2.80, 0.02):
                r = minimize(lambda x: -worst(x[0], x[1], qu, qv, C, a, b), [fu0, fv0], method="Nelder-Mead",
                             options=dict(xatol=1e-4, fatol=1e-4, maxiter=200))
                if -r.fun > best[0]:
                    best = (-r.fun, r.x)
        out.append("%.2f-%.2f: худший КЭ %.2f при fu %.3f fv %.3f" % (a, b, best[0], best[1][0], best[1][1]))
    print("%-16s Qu %.1f Qv %.1f | %s" % (nm, qu, qv, " | ".join(out)))
