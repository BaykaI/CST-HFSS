# -*- coding: utf-8 -*-
"""Анализ дальней зоны из out/<метка>_<i>_ff.npz: эллиптичность r(theta, phi), гармоники по phi на theta=45,
соотношение |Et|/|Ep| в E/H-сечениях."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\suspended")
import cpatch as C
d = np.load(r"C:\WORK\patch24\suspended\out\%s_ff.npz" % sys.argv[1])
th, ph, ng = d["theta"], d["phi"], int(d["ngrid"])
for k, fq in enumerate(d["freqs"]):
    Et, Ep = d["Et"][k], d["Ep"][k]
    r = C.ellipticity(Et, Ep)
    ER, EL = C.cp_parts(Et, Ep)
    print("f=%.3f  bs r=%.3f" % (fq, r[0]))
    for t in (15, 30, 45, 60):
        m = (np.arange(len(th)) < ng) & (th == t)
        rr = r[m]; pp = ph[m]
        # гармоники отношения E_L/E_R по phi (комплексное)
        q = (EL[m] / ER[m])
        c0 = abs(q.mean()); c1 = abs((q * np.exp(-1j*np.radians(pp))).mean()); cm1 = abs((q * np.exp(1j*np.radians(pp))).mean())
        c2 = abs((q * np.exp(-2j*np.radians(pp))).mean()); cm2 = abs((q * np.exp(2j*np.radians(pp))).mean())
        print("  th=%2d  r min %.3f @phi %3d  max %.3f   |EL/ER| harm: n0 %.3f n+1 %.3f n-1 %.3f n+2 %.3f n-2 %.3f" %
              (t, rr.min(), pp[np.argmin(rr)], rr.max(), c0, c1, cm1, c2, cm2))
    print("  r(th=45, phi=0..330 step 30): " + " ".join("%.2f" % r[(np.arange(len(th)) < ng) & (th == 45) & (ph == p)][0] for p in range(0, 360, 30)))
