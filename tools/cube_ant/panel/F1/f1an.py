# -*- coding: utf-8 -*-
"""Разбор расчётов FD ветки F1: K_стU в полосах, резонансы, Z в точках; разность двух расчётов как последовательная
ёмкость.
  python -B f1an.py rep имя [имя ...]
  python -B f1an.py ser имяA имяB         D = jw (Z_A - Z_B) в 1/пФ по частотам (последовательная ёмкость)"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import fdlib as F  # noqa: E402

PTS = [0.80, 0.84, 0.88, 0.92, 0.96, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60, 1.65, 1.71, 1.75, 1.795, 1.84, 1.88,
       1.92, 2.00]


def rep(nm):
    Z = F.zg(nm)
    res, pk = F.res_list(Z)
    print("==== %s" % nm)
    print("  ", F.fmt(F.bands(Z)))
    print("   X = 0:", "; ".join("%.4f R %.1f %s" % r for r in res))
    print("   пики R:", "; ".join("%.4f %.0f" % r for r in pk))
    print("   Z:", "  ".join("%.3f %.0f%+.0fj" % (x, np.interp(x, F.FG, Z.real), np.interp(x, F.FG, Z.imag)) for x in PTS))


def ser(a, b):
    za, zb = F.zg(a), F.zg(b)
    w = 2 * np.pi * F.FG * 1e9
    D = 1j * w * (za - zb) * 1e-12
    for x in PTS:
        i = int(np.argmin(np.abs(F.FG - x)))
        print("  %.3f: D %+.4f %+.4fj 1/пФ   dZ %+.1f %+.1fj" % (x, D[i].real, D[i].imag, (za - zb)[i].real,
                                                               (za - zb)[i].imag))


if __name__ == "__main__":
    if sys.argv[1] == "rep":
        for nm in sys.argv[2:]:
            rep(nm)
    elif sys.argv[1] == "ser":
        ser(sys.argv[2], sys.argv[3])
