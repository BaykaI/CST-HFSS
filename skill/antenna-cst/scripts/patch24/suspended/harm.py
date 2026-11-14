# -*- coding: utf-8 -*-
"""Спектр гармоник E_L/E_R по phi (n = -3..+4) на кольцах theta, для npz-файла."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\suspended")
import cpatch as C
d = np.load(r"C:\WORK\patch24\suspended\out\%s_ff.npz" % sys.argv[1])
th, ph, ng = d["theta"], d["phi"], int(d["ngrid"])
fl = [float(x) for x in sys.argv[2:]] or list(d["freqs"])
for k, fq in enumerate(d["freqs"]):
    if not any(abs(fq - q) < 1e-6 for q in fl):
        continue
    ER, EL = C.cp_parts(d["Et"][k], d["Ep"][k])
    print("f=%.3f" % fq)
    for t in (15, 30, 45):
        m = (np.arange(len(th)) < ng) & (th == t)
        q, pp = EL[m] / ER[m], np.radians(ph[m])
        hs = {n: (q * np.exp(-1j*n*pp)).mean() for n in range(-3, 5)}
        # E_R: гармоники |E_R| (асимметрия ДН основной поляризации)
        a = np.abs(ER[m]); 
        print("  th=%2d  " % t + " ".join("n%+d:%.3f<%4.0f" % (n, abs(v), np.degrees(np.angle(v))) for n, v in hs.items()),
              "  |ER| max/min %.2f dB" % (20*np.log10(a.max()/a.min())))
