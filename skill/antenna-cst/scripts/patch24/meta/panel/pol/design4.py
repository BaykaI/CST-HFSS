# -*- coding: utf-8 -*-
"""Игрушечная модель 4 мод: моды патча u, v (из b0, плюс статический сдвиг нагрузкой dfu, dfv) + пара мод МП u', v'
(fm_u, fm_v, Qm, связь kappa, излучение beta). Ищем параметры пары МП, дающие наибольшую сплошную полосу КЭ>=0,7
вокруг 2,45 и худший КЭ в 2,40-2,50 / 2,35-2,55. Только для ориентира: какие частоты, добротность и связь нужны."""
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho
from cmt import H, patch_b0

P = patch_b0()
f = np.linspace(2.2, 2.75, 1101)


def rho(x):
    fmu, fmv, qm, ka, bm, ba, dfu, dfv = x
    be = bm * np.exp(1j * ba)
    gm_u, gm_v = fmu / (2 * qm), fmv / (2 * qm)
    Hu = H(f, P["fu"] + dfu, P["gu"], fmu, gm_u, ka, be)
    Hv = H(f, P["fv"] + dfv, P["gv"], fmv, gm_v, ka, be)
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
    a, b = target
    return -worst(ke, a, b)


bounds = [(2.2, 3.0), (2.2, 3.0), (3, 40), (0.0, 0.25), (0.0, 1.5), (-np.pi, np.pi), (-0.15, 0.02), (-0.25, 0.02)]
np.random.seed(1)
for tgt in ("band", (2.40, 2.50), (2.35, 2.55)):
    r = differential_evolution(cost, bounds, args=(tgt,), seed=3, maxiter=300, popsize=30, tol=1e-8, polish=False)
    x = r.x
    ke = ke_from_rho(rho(x))
    bw, (lo, hi) = band(ke)
    print("цель %-14s: fm_u %.3f fm_v %.3f Qm %.1f kappa %.3f beta %.2f/%+.0f dfu %+.3f dfv %+.3f | полоса КЭ>=0,7 %.0f МГц (%.3f-%.3f), "
          "худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (str(tgt), x[0], x[1], x[2], x[3], x[4], np.degrees(x[5]), x[6], x[7],
                                                       1000 * bw, lo, hi, worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
# без МП-мод, только статические сдвиги (предел "вернуть разнос")
best = None
for dfu in np.arange(-0.15, 0.021, 0.005):
    for dfv in np.arange(-0.25, 0.021, 0.005):
        x = [9, 9, 10, 0.0, 0, 0, dfu, dfv]
        ke = ke_from_rho(rho(x))
        w = worst(ke, 2.40, 2.50)
        if best is None or w > best[0]:
            best = (w, dfu, dfv, band(ke))
print("только сдвиги мод патча: лучший худший КЭ в 2,40-2,50 %.2f при dfu %+.3f dfv %+.3f, полоса %s" % best)
