# -*- coding: utf-8 -*-
# Амплитуды мод по диагоналям u=(x+y)/sqrt2, v=(y-x)/sqrt2 в зените: uv.py <npz>...
import sys
import numpy as np
for fn in sys.argv[1:]:
    d = np.load(fn)
    th, ph = d["theta"], d["phi"]
    k0 = np.where((th == 0) & (ph == 0))[0][0]
    Ex, Ey = d["Et"][:, k0], d["Ep"][:, k0]
    Eu, Ev = (Ex + Ey) / np.sqrt(2), (Ey - Ex) / np.sqrt(2)
    m = max(abs(Eu).max(), abs(Ev).max())
    print(fn)
    for q, a, b in zip(d["freqs"], Eu, Ev):
        print("  %.3f |Eu| %.2f |Ev| %.2f  фаза(Ev/Eu) %+.0f" % (q, abs(a) / m, abs(b) / m, np.degrees(np.angle(b / a))))
