# -*- coding: utf-8 -*-
import sys, json
import numpy as np
from scipy.optimize import differential_evolution
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2, pred8
f = np.linspace(2.1, 2.9, 321)
wide = (f >= 2.335) & (f <= 2.70)
def mk(v):
    t, L, s, dr, sr = v
    return pred8.mk(L, s, -30 * t, 6 * t, dr, sr)
def J(v, ke0=0.87, we0=0.10):
    p = mk(v)
    k = crm.vswr(crm2.s11(p, f)); E1, E2 = crm2.fields(p, f); ke = crm.ke_of(E1, E2)
    wE, _ = crm.band(f, ke >= 0.7)
    kc = float(np.interp(2.45, f, ke))
    return k[wide].max() + 4 * max(0, ke0 - kc) + 3 * max(0, we0 - wE)
rng = np.random.default_rng(1)
for name, bnds in (("всё свободно", [(0, 1.4), (30, 38), (0.4, 1.3), (-0.1, 0.1), (0.6, 1.25)]),
                   ("решётка K7 (t = 0)", [(0, 0.001), (30, 38), (0.4, 1.3), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 0,5", [(0.499, 0.5), (30, 38), (0.4, 1.3), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 1 (4x4 cc2 на 6)", [(0.999, 1.0), (30, 38), (0.4, 1.3), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 1, петля x1", [(0.999, 1.0), (30, 38), (0.999, 1.0), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 0, петля x1, кольцо x1 (только длина и сторона)", [(0, 0.001), (30, 38), (0.999, 1.0), (-0.1, 0.1), (0.999, 1.0)])):
    o = differential_evolution(J, bnds, seed=3, maxiter=80, popsize=24, tol=1e-7, polish=False)
    t, L, s, dr, sr = o.x
    print("%s: наиб. K в 2,335-2,70 = %.3f | моды %+.0f, %+.0f; петля %.1f (fr %.3f), связь петли x%.2f, кольцо %.1f, связь кольца x%.2f" % (
        name, o.fun, -30 * t, 6 * t, L, mk(o.x)["frb"], s, 25 - dr / 0.085, sr))
    crm2.summ(mk(o.x), "   ")
    w = []
    for _ in range(200):
        v = o.x + rng.normal(0, 1, 5) * np.array([0.2, 1.0, 0.12, 0.02, 0.1])
        r = crm2.summ(mk(v), "", f=f, quiet=True)
        w.append((r["w14"], r["ke"], r["wE"], r["kmax"]))
    w = np.array(w)
    print("    разброс: w14 медиана %.0f, 10 %% %.0f; КЭ медиана %.2f, 10 %% %.2f; полоса КЭ медиана %.0f, 10 %% %.0f" % (
        np.median(w[:, 0]) * 1e3, np.percentile(w[:, 0], 10) * 1e3, np.median(w[:, 1]), np.percentile(w[:, 1], 10), np.median(w[:, 2]) * 1e3, np.percentile(w[:, 2], 10) * 1e3))
