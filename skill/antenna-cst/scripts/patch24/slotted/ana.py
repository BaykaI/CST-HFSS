# -*- coding: utf-8 -*-
"""Разбор дальнего поля из npz: эллиптичность по phi на theta = 15/30/45, |Et|,|Ep| и фаза в главных сечениях.
  ana.py <файл.npz> [f=2.45]"""
import sys

import numpy as np

d = np.load(sys.argv[1])
fq = [float(a.split("=")[1]) for a in sys.argv[2:] if a.startswith("f=")] or [2.4, 2.45, 2.5]
th, ph, freqs = d["theta"], d["phi"], d["freqs"]
for q in fq:
    i = int(np.argmin(abs(freqs - q)))
    Et, Ep = d["Et"][i], d["Ep"][i]
    Er = (Et + 1j * Ep) / np.sqrt(2)
    El = (Et - 1j * Ep) / np.sqrt(2)
    r = (abs(Er) - abs(El)) / (abs(Er) + abs(El))
    k0 = np.where((th == 0) & (ph == 0))[0][0]
    n0 = abs(Er[k0])
    print("f = %.3f: эллиптичность в зените %.3f" % (freqs[i], r[k0]))
    for t in (15, 30, 45):
        sel = np.where((th == t))[0]
        sel = sel[np.argsort(ph[sel])]
        sel = [k for k in sel if ph[k] % 15 == 0]
        print("  th=%2d r : " % t + " ".join("%+.2f" % r[k] for k in sel))
        print("  th=%2d |R|: " % t + " ".join("%5.2f" % (abs(Er[k]) / n0) for k in sel))
        print("  th=%2d |L|: " % t + " ".join("%5.2f" % (abs(El[k]) / n0) for k in sel))
    print("  phi:     " + " ".join("%5d" % p for p in range(0, 360, 15)))
