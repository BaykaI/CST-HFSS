# -*- coding: utf-8 -*-
"""Цепная оценка: к Z(f) расчёта добавляется изменение последовательной ёмкости ввода, D = 1/C_new - 1/C_old (1/пФ).
Показывает K_стU по полосам; отдельно наилучшее D для B8 и для B3.
  python cfscan.py тег [D1 D2 ...]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import s1ana as A  # noqa: E402

tag = sys.argv[1]
Z0 = A.zg(tag)
w = 2 * np.pi * A.FG * 1e9
Ds = [float(x) for x in sys.argv[2:]] or list(np.round(np.arange(-0.15, 0.31, 0.03), 3))
for Dv in Ds:
    Z = Z0 + Dv * 1e12 / (1j * w)
    print("D %+.3f: %s" % (Dv, A.fmt(A.bands_k(Z))))
best = {}
for nm in ("B8", "B3"):
    bb = None
    for Dv in np.arange(-0.4, 0.6, 0.002):
        Z = Z0 + Dv * 1e12 / (1j * w)
        k = A.bands_k(Z)[nm]["kmax"]
        if bb is None or k < bb[1]:
            bb = (Dv, k)
    best[nm] = bb
print("наилучшее D: B8 %+.3f (K %.3f), B3 %+.3f (K %.3f)" % (best["B8"][0], best["B8"][1], best["B3"][0], best["B3"][1]))
