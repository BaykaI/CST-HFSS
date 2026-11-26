# -*- coding: utf-8 -*-
"""Таблица прогноза: абсолютные сдвиги мод патча нижней платой (d1, d2 МГц относительно голого патча), связь кольца x s."""
import sys, json, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
R0 = json.load(open("fit_symq.json"))["K1_a25_g24"]
f = np.linspace(2.0, 2.9, 451)
sel = (f >= 2.4) & (f <= 2.5)
def ev(d1, d2, s, dfr=0.0):
    p = dict(R0, f1=R0["f1"] + (d1 + 42) * 1e-3, f2=R0["f2"] + (d2 + 38) * 1e-3, fr1=R0["fr1"] + dfr, fr2=R0["fr2"] + dfr)
    for k in ("K1", "K2", "K1i", "K2i"):
        p[k] = R0[k] * s
    for k in ("Bre", "Bim", "B2re", "B2im"):
        p[k] = R0[k] * np.sqrt(s)
    k = crm.vswr(crm.s11(p, f)); E1, E2 = crm.fields(p, f); ke = crm.ke_of(E1, E2)
    w14, b14 = crm.band(f, k <= 1.4); w20, _ = crm.band(f, k <= 2.0); wE, bE = crm.band(f, ke >= 0.7)
    return w14 * 1e3, w20 * 1e3, k[sel].max(), float(np.interp(2.45, f, ke)), wE * 1e3
if __name__ == "__main__":
    for s in (0.5, 0.65, 0.8, 1.0):
        print("связь x%.2f: в клетке w14/Kmax/КЭ(2,45)/полоса КЭ; строки d1 (мода 1), столбцы d2 (мода 2)" % s)
        print("       " + "".join("%22d" % d2 for d2 in (-40, -25, -10, 0, 10)))
        for d1 in (-30, -40, -50, -60, -70, -85, -100):
            print("  %4d " % d1 + "".join("   %3.0f/%.2f/%.2f/%3.0f   " % (lambda r: (r[0], r[2], r[3], r[4]))(ev(d1, d2, s)) for d2 in (-40, -25, -10, 0, 10)))
