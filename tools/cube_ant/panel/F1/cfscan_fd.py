# -*- coding: utf-8 -*-
"""Цепная оценка по последовательной ёмкости ввода для расчёта FD или TD: Z + D/(jw), D = 1/C_new - 1/C_old (1/пФ).
  python -B cfscan_fd.py имя [D1 D2 ...]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import fdlib as F  # noqa: E402

nm = sys.argv[1]
Z0 = F.zg(nm)
Ds = [float(x) for x in sys.argv[2:]] or list(np.round(np.arange(-0.40, 0.21, 0.05), 3))
for D in Ds:
    print("D %+.3f: %s" % (D, F.fmt(F.bands(Z0 + F.zser(D)))))
best = {}
for b in ("B8", "B3"):
    bb = None
    for D in np.arange(-0.8, 0.6, 0.002):
        k = F.bands(Z0 + F.zser(D))[b]["kmax"]
        if bb is None or k < bb[1]:
            bb = (D, k)
    best[b] = bb
print("наилучшее D: B8 %+.3f (K %.3f), B3 %+.3f (K %.3f)" % (best["B8"][0], best["B8"][1], best["B3"][0], best["B3"][1]))
