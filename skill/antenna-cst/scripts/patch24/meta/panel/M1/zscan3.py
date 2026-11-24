# -*- coding: utf-8 -*-
"""Карта КЭmin и Kmax (2,40-2,50) для петли вдоль u при Q_b 12 (8, 16), z 0,7, k_v = 0,11 k_u, Q_bv 100, сдвиг -3 МГц."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
from zmodel import run  # noqa: E402

FB = np.round(np.arange(2.50, 2.86, 0.025), 3)
KU = (0.04, 0.05, 0.06, 0.07, 0.08, 0.10, 0.12)
for qb in (8.0, 12.0, 16.0):
    print("\nQ_b %.0f, z 0,7: КЭmin / Kmax в 2,40-2,50 (строки k_u, столбцы f_b)" % qb)
    print("  k_u\\f_b " + " ".join("%9.3f" % x for x in FB))
    for ku in KU:
        cells = []
        for fb in FB:
            r = run(fb, ku, qb, 0.7, kv=0.11 * ku, qbv=100.0, dfu=-0.003, dfv=-0.003, verbose=False)
            mark = "*" if (r["KEmin"] >= 0.7 and r["Kmax"] <= 1.4) else " "
            cells.append("%4.2f/%4.2f%s" % (r["KEmin"], r["Kmax"], mark))
        print("   %.2f   " % ku + " ".join(cells))
