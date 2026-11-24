# -*- coding: utf-8 -*-
"""Как design4, но излучение моды МП синфазно/противофазно с модой патча (beta вещественный, -1,5..1,5),
одинаковая связь kappa для u и v (симметричная по связи МП, анизотропия только в частотах fm_u, fm_v)."""
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho
from cmt import H, patch_b0

P = patch_b0()
f = np.linspace(2.2, 2.75, 1101)


def rho(x):
    fmu, fmv, qm, ka, be, dfu, dfv = x
    Hu = H(f, P["fu"] + dfu, P["gu"], fmu, fmu / (2 * qm), ka, be)
    Hv = H(f, P["fv"] + dfv, P["gv"], fmv, fmv / (2 * qm), ka, be)
    return P["C"] * (P["gv"] / P["gu"]) * Hv / Hu


def band(ke, thr=0.7):
    ok = ke >= thr
    i0 = int(np.argmin(abs(f - 2.45)))
    if not ok[i0]:
        return 0.0, (2.45, 2.45)
    lo = hi = i0
    while lo > 0 and ok[lo - 1]: lo -= 1
    while hi < len(f) - 1 and ok[hi + 1]: hi += 1
    return f[hi] - f[lo], (f[lo], f[hi])


def worst(ke, a, b):
    s = (f >= a) & (f <= b)
    return ke[s].min()


def cost(x, target):
    ke = ke_from_rho(rho(x))
    if target == "band":
        return -band(ke)[0]
    return -worst(ke, *target)


for qmax in (40, 15):
    bounds = [(2.2, 3.2), (2.2, 3.2), (3, qmax), (0.0, 0.2), (-1.5, 1.5), (-0.15, 0.02), (-0.25, 0.02)]
    for tgt in ((2.40, 2.50), (2.35, 2.55), "band"):
        r = differential_evolution(cost, bounds, args=(tgt,), seed=5, maxiter=400, popsize=40, tol=1e-9, polish=False)
        x = r.x
        ke = ke_from_rho(rho(x))
        bw, (lo, hi) = band(ke)
        print("Qm<=%d цель %-12s: fm_u %.3f fm_v %.3f Qm %.1f kappa %.3f beta %+.2f dfu %+.3f dfv %+.3f | полоса %.0f МГц (%.3f-%.3f), "
              "худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (qmax, str(tgt), x[0], x[1], x[2], x[3], x[4], x[5], x[6],
                                                           1000 * bw, lo, hi, worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
