# -*- coding: utf-8 -*-
"""Пара резонансов МП (fm_u, k_u), (fm_v, k_v), общие Qm и beta, при статических сдвигах, взятых из расчётов:
c3 (-0,066/-0,069), c1 (-0,103/-0,145), m3_g6 (-0,096/-0,189). Ограничения: k <= 0,15, 5 <= Qm <= 25, |beta| <= 1."""
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho
from cmt import H, patch_b0

P = patch_b0()
f = np.linspace(2.25, 2.65, 801)


def rho(fmu, fmv, qm, ku, kv, be, dfu, dfv):
    Hu = H(f, P["fu"] + dfu, P["gu"], fmu, fmu / (2 * qm), ku, be)
    Hv = H(f, P["fv"] + dfv, P["gv"], fmv, fmv / (2 * qm), kv, be)
    return P["C"] * (P["gv"] / P["gu"]) * Hv / Hu


def worst(ke, a, b):
    s = (f >= a) & (f <= b)
    return ke[s].min()


for nm, dfu, dfv in (("c3", -0.066, -0.069), ("c1", -0.103, -0.145), ("m3_g6", -0.096, -0.189), ("b0", 0.0, 0.0)):
    for tgt in ((2.40, 2.50), (2.35, 2.55)):
        bounds = [(2.2, 3.2), (2.2, 3.2), (5, 25), (0, 0.15), (0, 0.15), (-1, 1)]
        r = differential_evolution(lambda x: -worst(ke_from_rho(rho(*x, dfu, dfv)), *tgt), bounds, seed=11, maxiter=300,
                                   popsize=40, tol=1e-9, polish=False)
        x = r.x
        ke = ke_from_rho(rho(*x, dfu, dfv))
        print("%-6s цель %-12s: fm_u %.3f (k %.3f)  fm_v %.3f (k %.3f)  Qm %.1f beta %+.2f | худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (
            nm, str(tgt), x[0], x[3], x[1], x[4], x[2], x[5], worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
