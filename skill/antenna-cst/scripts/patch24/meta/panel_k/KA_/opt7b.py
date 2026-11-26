# -*- coding: utf-8 -*-
"""Устойчивый оптимум семейства «угловая нагрузка моды 1 + кольцо + петля»: минимум наибольшего K_стU в 2,33-2,70
при КЭ(2,45) >= 0,87 и полосе КЭ >= 100 МГц."""
import sys, json
import numpy as np
from scipy.optimize import differential_evolution
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2, pred7
f = np.linspace(2.1, 2.9, 321)
wide = (f >= 2.335) & (f <= 2.70)
def mk(v):
    t, L, s, dr, sr = v
    return pred7.mk(L, s, -30 * t, 6 * t, dr, sr)
def J(v):
    p = mk(v)
    k = crm.vswr(crm2.s11(p, f)); E1, E2 = crm2.fields(p, f); ke = crm.ke_of(E1, E2)
    wE, _ = crm.band(f, ke >= 0.7)
    kc = float(np.interp(2.45, f, ke))
    return k[wide].max() + 4 * max(0, 0.87 - kc) + 3 * max(0, 0.10 - wE)
for name, bnds in (("всё свободно", [(0, 1.4), (33.5, 36.5), (0.5, 1.3), (-0.1, 0.1), (0.6, 1.25)]),
                   ("решётка как в K7 (t = 0)", [(0, 0.001), (33.5, 36.5), (0.5, 1.3), (-0.1, 0.1), (0.6, 1.25)]),
                   ("решётка 4x4 cc2 на 6 мм (t = 1)", [(0.999, 1.0), (33.5, 36.5), (0.5, 1.3), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 0,5", [(0.499, 0.5), (33.5, 36.5), (0.5, 1.3), (-0.1, 0.1), (0.6, 1.25)])):
    o = differential_evolution(J, bnds, seed=3, maxiter=80, popsize=24, tol=1e-7, polish=False)
    t, L, s, dr, sr = o.x
    print("%s: наиб. K в 2,335-2,70 = %.3f | t %.2f (моды %+.0f, %+.0f), петля %.2f, связь петли x%.2f, кольцо fr %+.0f МГц (сторона %.1f), связь кольца x%.2f" % (
        name, o.fun, t, -30 * t, 6 * t, L, s, dr * 1e3, 25 - dr / 0.085, sr))
    crm2.summ(mk(o.x), "   ")
    # устойчивость: разброс параметров
    worst = []
    rng = np.random.default_rng(1)
    for _ in range(200):
        v = o.x + rng.normal(0, 1, 5) * np.array([0.2, 0.3, 0.12, 0.02, 0.1])
        r = crm2.summ(mk(v), "", f=f, quiet=True)
        worst.append((r["w14"], r["ke"], r["wE"], r["kmax"]))
    w = np.array(worst)
    print("    при разбросе (t 0,2; петля 0,3 мм; связи 10-12 %%; fr кольца 20 МГц): w14 медиана %.0f, 10-й процентиль %.0f; КЭ медиана %.2f, 10 %% %.2f; полоса КЭ медиана %.0f" % (
        np.median(w[:, 0]) * 1e3, np.percentile(w[:, 0], 10) * 1e3, np.median(w[:, 1]), np.percentile(w[:, 1], 10), np.median(w[:, 2]) * 1e3))
