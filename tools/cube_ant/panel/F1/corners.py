# -*- coding: utf-8 -*-
"""Оценка точек по суррогату (опора на расчёт FD): номинал, окно ёмкости перемычки, углы допуска.
  python -B corners.py опора p8,r_d,r_i,r_jr,rp3,g2 [...]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import captab as CT  # noqa: E402
import f1opt as O  # noqa: E402
import fdlib as F  # noqa: E402

if __name__ == "__main__":
    base = sys.argv[1]
    M = O.Model()
    M.fit_q()
    W = O.W
    for spec in sys.argv[2:]:
        p = np.array([float(x) for x in spec.split(",")])
        Z0 = M.predict(p, base)
        k8, k3 = O.kparts(Z0)
        cj0 = CT.cj(p[3])
        win = []
        for x in np.round(np.arange(0.90, 1.1001, 0.0025), 4):
            y, y0 = 1j * W * cj0 * x * 1e-12, 1j * W * cj0 * 1e-12
            Z = Z0 + F.mobius_eval(M.coef, y) - F.mobius_eval(M.coef, y0)
            if max(O.kparts(Z)) <= 1.5:
                win.append(x)
        cr = []
        for dp in ([0, 0, 0, 0, 0, -0.1], [0, 0, 0, 0, 0, 0.1]):
            cr.append(max(O.kparts(M.predict(p + np.array(dp), base))))
        print("%s: номинал %.3f/%.3f, окно C_j (K<=1,5) %s, g2 -+0,1: %.3f/%.3f" % (
            spec, k8, k3, ("%+.1f...%+.1f %%" % (100 * (win[0] - 1), 100 * (win[-1] - 1))) if win else "нет", *cr))
