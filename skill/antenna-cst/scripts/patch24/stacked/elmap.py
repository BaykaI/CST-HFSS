# -*- coding: utf-8 -*-
"""Карта кросс-составляющей: |E_L|/|E_R| и фаза E_L по phi на нескольких theta."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core
d = np.load(sys.argv[1])
th, ph = d["theta"], d["phi"]
for i in [int(a) for a in sys.argv[2:]] or range(len(d["freqs"])):
    ER, EL = core.cp_parts(d["Et"][i], d["Ep"][i])
    ref = abs(ER[0]).mean()
    print("f=%.3f  |ER(0)|=%.3g" % (d["freqs"][i], ref))
    for t in (0, 20, 30, 45):
        k = int(np.argmin(abs(th - t)))
        print("  th=%2d |EL|/|ER0| дБ:" % t, " ".join("%+.0f" % (20*np.log10(abs(EL[k, j])/ref)) for j in range(0, 72, 6)),
              "| фаза EL:", " ".join("%+.0f" % np.degrees(np.angle(EL[k, j])) for j in range(0, 72, 6)),
              "| |ER|:", " ".join("%+.1f" % (20*np.log10(abs(ER[k, j])/ref)) for j in range(0, 72, 9)))
