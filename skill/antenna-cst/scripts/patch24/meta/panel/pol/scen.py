# -*- coding: utf-8 -*-
"""Сценарии пары мод МП (kappa <= 0,15, 5 <= Qm <= 25, |beta| <= 1, статические сдвиги dfu, dfv от -0,15 до 0):
 S1 резонанс МП только для v; S2 только для u; S3 пара в том же смысле (fm_u < fm_v); S4 в обратном (fm_u > fm_v);
 S0 без резонанса (только сдвиги). Критерий: худший КЭ на оси в 2,35-2,55 и в 2,40-2,50."""
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho
from cmt import H, patch_b0

P = patch_b0()
f = np.linspace(2.25, 2.65, 801)


def rho(fmu, fmv, qm, kau, kav, be, dfu, dfv):
    Hu = H(f, P["fu"] + dfu, P["gu"], fmu, fmu / (2 * qm), kau, be)
    Hv = H(f, P["fv"] + dfv, P["gv"], fmv, fmv / (2 * qm), kav, be)
    return P["C"] * (P["gv"] / P["gu"]) * Hv / Hu


def worst(ke, a, b):
    s = (f >= a) & (f <= b)
    return ke[s].min()


def make(sc):
    def unpack(x):
        if sc == "S0":
            dfu, dfv = x; return (9, 9, 10, 0, 0, 0, dfu, dfv)
        if sc == "S1":
            fmv, qm, ka, be, dfu, dfv = x; return (9, fmv, qm, 0.0, ka, be, dfu, dfv)
        if sc == "S2":
            fmu, qm, ka, be, dfu, dfv = x; return (fmu, 9, qm, ka, 0.0, be, dfu, dfv)
        if sc == "S3":
            fmu, dd, qm, ka, be, dfu, dfv = x; return (fmu, fmu + dd, qm, ka, ka, be, dfu, dfv)
        if sc == "S4":
            fmv, dd, qm, ka, be, dfu, dfv = x; return (fmv + dd, fmv, qm, ka, ka, be, dfu, dfv)
    sh = [(-0.15, 0.0), (-0.15, 0.0)]
    b = {"S0": sh,
         "S1": [(2.2, 3.0), (5, 25), (0, 0.15), (-1, 1)] + sh,
         "S2": [(2.2, 3.0), (5, 25), (0, 0.15), (-1, 1)] + sh,
         "S3": [(2.2, 3.0), (0.0, 0.4), (5, 25), (0, 0.15), (-1, 1)] + sh,
         "S4": [(2.2, 3.0), (0.0, 0.4), (5, 25), (0, 0.15), (-1, 1)] + sh}[sc]
    return unpack, b


for sc in ("S0", "S1", "S2", "S3", "S4"):
    unpack, bounds = make(sc)
    for tgt in ((2.35, 2.55), (2.40, 2.50)):
        r = differential_evolution(lambda x: -worst(ke_from_rho(rho(*unpack(x))), *tgt), bounds, seed=7, maxiter=300,
                                   popsize=40, tol=1e-9, polish=False)
        q = unpack(r.x)
        ke = ke_from_rho(rho(*q))
        print("%s цель %-12s: fm_u %.3f fm_v %.3f Qm %.1f k_u %.3f k_v %.3f beta %+.2f dfu %+.3f dfv %+.3f | худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (
            sc, str(tgt), q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
