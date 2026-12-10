# -*- coding: utf-8 -*-
"""Квадратичная интерполяция Z(f) по одному параметру через три расчёта и K_стU по полосам.
  python rjscan.py тег1 x1 тег2 x2 тег3 x3 [шаг]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import s1ana as A  # noqa: E402

t1, x1, t2, x2, t3, x3 = sys.argv[1:7]
x1, x2, x3 = float(x1), float(x2), float(x3)
Z1, Z2, Z3 = A.zg(t1), A.zg(t2), A.zg(t3)
st = float(sys.argv[7]) if len(sys.argv) > 7 else 0.01


def zq(x):
    l1 = (x - x2) * (x - x3) / ((x1 - x2) * (x1 - x3))
    l2 = (x - x1) * (x - x3) / ((x2 - x1) * (x2 - x3))
    l3 = (x - x1) * (x - x2) / ((x3 - x1) * (x3 - x2))
    return l1 * Z1 + l2 * Z2 + l3 * Z3


for x in np.arange(min(x1, x2, x3), max(x1, x2, x3) + st / 2, st):
    print("%.3f: %s" % (x, A.fmt(A.bands_k(zq(x)))))
