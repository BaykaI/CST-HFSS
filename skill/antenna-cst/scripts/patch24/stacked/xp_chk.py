# -*- coding: utf-8 -*-
"""Кросс-поляризация ЛП патча: H-плоскость E_theta/E_phi, диагональ (Людвиг-3)"""
import sys
import numpy as np
for fn in sys.argv[1:]:
    d = np.load(fn)
    th, ph = d["theta"], d["phi"]
    i = 2
    Et, Ep = d["Et"][i], d["Ep"][i]
    print(fn, "f=", d["freqs"][i])
    for p in (0, 45, 90, 135, 180, 270):
        j = int(np.argmin(abs(ph - p)))
        pr = np.radians(p)
        # Людвиг-3: ко (x) и кросс (y)
        co = Et[:, j] * np.cos(pr) - Ep[:, j] * np.sin(pr)
        cx = Et[:, j] * np.sin(pr) + Ep[:, j] * np.cos(pr)
        print("  phi=%3d  " % p + " ".join("%d:%+.1f(%.0f)" % (th[k], 20*np.log10(abs(cx[k])/abs(co[0])+1e-9),
              np.degrees(np.angle(cx[k]/co[k]))) for k in range(0, 19, 3)))
