# -*- coding: utf-8 -*-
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
for name, bnds in (("t = 1, связь петли x1 (высота как в K7)", [(0.999, 1.0), (33.0, 36.5), (0.999, 1.0), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 1, связь петли x0,8", [(0.999, 1.0), (33.0, 36.5), (0.799, 0.8), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 1, петля x1, кольцо x1 (высота 22)", [(0.999, 1.0), (33.0, 36.5), (0.999, 1.0), (-0.1, 0.1), (0.999, 1.0)]),
                   ("t = 0,7, петля x1", [(0.699, 0.7), (33.0, 36.5), (0.999, 1.0), (-0.1, 0.1), (0.6, 1.25)]),
                   ("t = 1,3, петля x1", [(1.299, 1.3), (33.0, 36.5), (0.999, 1.0), (-0.1, 0.1), (0.6, 1.25)])):
    o = differential_evolution(J, bnds, seed=3, maxiter=60, popsize=24, tol=1e-7, polish=False)
    t, L, s, dr, sr = o.x
    print("%s: наиб. K в 2,335-2,70 = %.3f | моды %+.0f, %+.0f; петля %.2f, связь петли x%.2f, кольцо fr %+.0f МГц (сторона %.1f), связь кольца x%.2f" % (
        name, o.fun, -30 * t, 6 * t, L, s, dr * 1e3, 25 - dr / 0.085, sr))
    crm2.summ(mk(o.x), "   ")
print("точки вокруг (t = 1, петля x1):")
for L, dr, sr in ((33.5, 0, 1), (33.5, -0.03, 0.9), (33.5, -0.03, 0.8), (34.0, -0.03, 0.9), (34.0, 0.0, 0.8), (34.0, 0.04, 0.8), (33.0, -0.03, 0.9), (34.5, 0, 0.8), (33.5, 0.04, 0.75), (33.5, -0.07, 0.9)):
    crm2.summ(pred7.mk(L, 1.0, -30, 6, dr, sr), "  петля %.1f, кольцо %.1f, связь кольца x%.2f" % (L, 25 - dr / 0.085, sr))
