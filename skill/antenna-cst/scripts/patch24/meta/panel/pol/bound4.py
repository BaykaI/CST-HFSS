# -*- coding: utf-8 -*-
"""Как bound3, но ёмкостная МП не может поднять моды: fu <= 2,350, fv <= 2,538 (b0)."""
import numpy as np
from polan import ke_from_rho
f = np.linspace(2.30, 2.60, 601)
def worst(fu, fv, qu, qv, C, a, b):
    rho = C * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
    k = ke_from_rho(rho); s = (f >= a) & (f <= b)
    return k[s].min()
for nm, s in (("b0 Q", 1.0), ("Q -15%", 0.85), ("Q -25%", 0.75), ("Q -30%", 0.70), ("Q -40%", 0.60)):
    qu, qv, C = 13.7 * s, 9.8 * s, 0.87
    best = (-1, 0, 0)
    for fu in np.arange(2.15, 2.3501, 0.004):
        for fv in np.arange(2.30, 2.5381, 0.004):
            w = worst(fu, fv, qu, qv, C, 2.40, 2.50)
            if w > best[0]:
                best = (w, fu, fv)
    print("%-8s: худший КЭ в 2,40-2,50 не выше %.2f (fu %.3f, fv %.3f)" % (nm, *best))
