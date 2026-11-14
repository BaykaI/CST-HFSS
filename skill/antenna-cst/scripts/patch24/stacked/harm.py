# -*- coding: utf-8 -*-
"""Гармоники по phi круговых составляющих на кольце theta: E_L = sum c_m e^{j m phi}.
m=+1 - ошибка квадратуры питания (однородна в зените), m=-1 - дисбаланс E/H-плоскостей,
m=0 - вертикальные токи (зонд, кабель). Уровни - дБ относительно |E_R| в зените."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core
d = np.load(sys.argv[1])
th, ph = d["theta"], d["phi"]
idx = [int(a) for a in sys.argv[2:]] or range(len(d["freqs"]))
for i in idx:
    ER, EL = core.cp_parts(d["Et"][i], d["Ep"][i])
    ref = abs(ER[0]).mean()
    out = []
    for t in (20, 30, 45):
        k = int(np.argmin(abs(th - t)))
        cL = np.fft.fft(EL[k]) / len(ph)
        cR = np.fft.fft(ER[k]) / len(ph)
        db = lambda c: 20 * np.log10(abs(c) / ref + 1e-9)
        out.append("th%d: R(-1) %+.1f | L: m0 %+.0f, m+1 %+.0f, m-1 %+.0f, m+-2 %+.0f/%+.0f, m+-3 %+.0f/%+.0f" % (
            t, db(cR[-1]), db(cL[0]), db(cL[1]), db(cL[-1]), db(cL[2]), db(cL[-2]), db(cL[3]), db(cL[-3])))
    print("f=%.3f r0=%.2f  " % (d["freqs"][i], (abs(ER[0,0])-abs(EL[0,0]))/(abs(ER[0,0])+abs(EL[0,0]))) + " || ".join(out))
