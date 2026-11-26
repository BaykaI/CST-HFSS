# -*- coding: utf-8 -*-
import sys, json, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2
p0 = json.load(open("fit_k7b.json"))["K7_L_ring25g22_loop349g32"]
def mk(L=34.9, s=1.0, c1=0, c2=0, dr=0.0, sr=1.0):
    p = dict(p0, frb=p0["frb"] - 0.050 * (L - 34.9), Kb=p0["Kb"] * s, Kbi=p0["Kbi"] * s, Bbre=p0["Bbre"] * np.sqrt(s), Bbim=p0["Bbim"] * np.sqrt(s),
             f1=p0["f1"] + c1 * 1e-3, f2=p0["f2"] + c2 * 1e-3, fr1=p0["fr1"] + dr, fr2=p0["fr2"] + dr)
    for k in ("K1", "K1i", "K2", "K2i"):
        p[k] = p0[k] * sr
    for k in ("Bre", "Bim", "B2re", "B2im"):
        p[k] = p0[k] * np.sqrt(sr)
    return p
if __name__ == "__main__":
    for c1, c2 in ((-30, 6), (-20, 4), (-40, 8), (-30, -5), (-45, 0)):
        print("сдвиги мод относительно K7: %+d, %+d" % (c1, c2))
        for L, s in itertools.product((34.0, 34.5, 34.9, 35.5), (0.6, 0.8, 1.0)):
            crm2.summ(mk(L, s, c1, c2), "  петля %.1f связь x%.1f" % (L, s))
