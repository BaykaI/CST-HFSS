# -*- coding: utf-8 -*-
"""Поиск по модели с раздельной связью кольца по диагоналям."""
import sys, json
import numpy as np
from scipy.optimize import differential_evolution
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
base = sys.argv[1]
P0 = json.load(open("fit_symq.json"))[base]
f = np.linspace(2.1, 2.9, 321)
sel = (f >= 2.4) & (f <= 2.5)

def mk(v, mode):
    x, y, a, b, d1, d2 = v
    if mode == "sym":
        b, d2 = a, d1
    p = dict(P0, f1=P0["f1"] - x * 1e-3, f2=P0["f2"] + y * 1e-3, fr1=P0["fr1"] + d1 * 1e-3, fr2=P0["fr2"] + d2 * 1e-3)
    p.update(K1=P0["K1"] * a, K1i=P0["K1i"] * a, K2=P0["K2"] * b, K2i=P0["K2i"] * b,
             Bre=P0["Bre"] * np.sqrt(a), Bim=P0["Bim"] * np.sqrt(a), B2re=P0["B2re"] * np.sqrt(b), B2im=P0["B2im"] * np.sqrt(b))
    return p

def ev(p):
    k = crm.vswr(crm.s11(p, f))
    E1, E2 = crm.fields(p, f)
    ke = crm.ke_of(E1, E2)
    w14, b14 = crm.band(f, k <= 1.4)
    w20, _ = crm.band(f, k <= 2.0)
    wE, bE = crm.band(f, ke >= 0.7)
    return w14, w20, k[sel].max(), float(np.interp(2.45, f, ke)), wE, b14, bE

for mode, bounds in (("sym", [(-20, 70), (-20, 70), (0, 2), (0, 2), (-200, 200), (-200, 200)]),
                     ("asym", [(-20, 70), (-20, 70), (0, 2), (0, 2), (-200, 200), (-200, 200)]),
                     ("asym, моды патча не сдвигать", [(0, 0.001), (0, 0.001), (0, 2), (0, 2), (-200, 200), (-200, 200)]),
                     ("sym, только f1 вниз", [(0, 70), (0, 0.001), (0, 2), (0, 2), (-200, 200), (-200, 200)])):
    for ke0 in (0.80, 0.85, 0.90):
        def J(v):
            w14, w20, km, ke, wE, _, _ = ev(mk(v, "sym" if mode.startswith("sym") else "asym"))
            return -w14 - 0.2 * w20 + 5 * max(0, km - 1.30) + 5 * max(0, ke0 - ke) + 3 * max(0, 0.075 - wE)
        o = differential_evolution(J, bounds, seed=1, maxiter=60, popsize=20, tol=1e-6, polish=False)
        w14, w20, km, ke, wE, b14, bE = ev(mk(o.x, "sym" if mode.startswith("sym") else "asym"))
        print("%-30s КЭ>=%.2f: w14 %3.0f (%.3f-%.3f) w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f | f1 -%.0f f2 +%.0f K1 x%.2f K2 x%.2f fr1 %+.0f fr2 %+.0f" % (
            mode, ke0, w14 * 1e3, b14[0], b14[1], w20 * 1e3, km, ke, wE * 1e3, *o.x))
