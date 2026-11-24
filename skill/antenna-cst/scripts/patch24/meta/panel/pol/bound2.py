# -*- coding: utf-8 -*-
"""Предел двухмодовой модели: лучшая полоса КЭ>=0,7 (сплошная, с 2,45) при подборе fu, fv для заданных Qu, Qv, C."""
import numpy as np
from polan import ke_from_rho


def band(fu, qu, fv, qv, C, f=np.linspace(2.0, 2.9, 1801)):
    rho = C * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
    ok = ke_from_rho(rho) >= 0.7
    i0 = int(np.argmin(abs(f - 2.45)))
    if not ok[i0]:
        return 0.0, None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]: lo -= 1
    while hi < len(f) - 1 and ok[hi + 1]: hi += 1
    return f[hi] - f[lo], (f[lo], f[hi])

for qu, qv, C, nm in ((13.7, 9.8, 0.89, "b0 Q, C"), (13.7, 9.8, 1.0, "b0 Q, C=1"), (11.6, 8.3, 0.89, "Q -15%"),
                      (9.6, 6.9, 0.89, "Q -30%"), (6.9, 4.9, 0.89, "Q -50%")):
    best = (0, None, None)
    for fu in np.arange(2.20, 2.50, 0.004):
        for fv in np.arange(fu + 0.02, 2.80, 0.004):
            b, rng = band(fu, qu, fv, qv, C)
            if b > best[0]:
                best = (b, (fu, fv), rng)
    b, (fu, fv), rng = best
    print("%-12s Qu %.1f Qv %.1f C %.2f: лучшая полоса КЭ>=0,7 %.0f МГц (%.3f-%.3f) при fu %.3f fv %.3f разнос %.0f" % (
        nm, qu, qv, C, 1000 * b, rng[0], rng[1], fu, fv, 1000 * (fv - fu)))
print("b0 как есть:", band(2.350, 13.7, 2.538, 9.8, 0.89))
