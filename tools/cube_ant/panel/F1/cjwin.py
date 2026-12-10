# -*- coding: utf-8 -*-
"""Окно допустимой ёмкости перемычки по модели FD (дробно-линейная по C_j, опора на расчёт FD точки):
Z(C_j) = Z_FD(опора) + M(jw C_j) - M(jw C_j0). Также окно последовательной ёмкости ввода (C_f + C_ш).
  python -B cjwin.py имя_опоры [порог=1.5]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import captab as CT  # noqa: E402
import f1opt as O  # noqa: E402
import fdlib as F  # noqa: E402

if __name__ == "__main__":
    base = sys.argv[1]
    thr = [float(a.split("=")[1]) for a in sys.argv[2:] if a.startswith("порог=")] or [1.4, 1.5]
    M = O.Model()
    M.fit_q()
    pb = np.array(M.pts[base], float)
    cj0 = CT.cj(pb[3])
    W = O.W
    Zb = M.Z[base]
    rows = []
    for x in np.round(np.arange(0.90, 1.1001, 0.005), 3):
        cj = cj0 * x
        y, y0 = 1j * W * cj * 1e-12, 1j * W * cj0 * 1e-12
        Z = Zb + F.mobius_eval(M.coef, y) - F.mobius_eval(M.coef, y0)
        k8, k3 = O.kparts(Z)
        rows.append((x, cj, CT.rjr_of(cj), k8, k3))
    print("опора %s: r_jr %.3f, C_j %.4f пФ" % (base, pb[3], cj0))
    for x, cj, rj, k8, k3 in rows:
        if abs(round(x * 200) - x * 200) < 1e-6 and (round(x * 200) % 2 == 0):
            print("  C_j x%.3f (%.4f пФ, r_jr %.3f): B8 %.3f, B3 %.3f" % (x, cj, rj, k8, k3))
    for t in thr:
        ok = [r for r in rows if max(r[3], r[4]) <= t]
        if ok:
            print("окно K_стU <= %.2f: C_j x%.3f...x%.3f (%.4f...%.4f пФ, r_jr %.3f...%.3f), то есть %+.1f...%+.1f %%" % (
                t, ok[0][0], ok[-1][0], ok[0][1], ok[-1][1], ok[0][2], ok[-1][2], 100 * (ok[0][0] - 1), 100 * (ok[-1][0] - 1)))
        else:
            print("окно K_стU <= %.2f: нет" % t)
    # последовательная ёмкость ввода
    c0 = CT.cf(pb[2]) + CT.ch(pb[2])
    rows2 = []
    for x in np.round(np.arange(0.90, 1.1001, 0.005), 3):
        D = 1.0 / (c0 * x) - 1.0 / c0
        Z = Zb + D * 1e12 / (1j * W)
        k8, k3 = O.kparts(Z)
        rows2.append((x, k8, k3))
    for t in thr:
        ok = [r for r in rows2 if max(r[1], r[2]) <= t]
        if ok:
            print("окно ёмкости ввода K_стU <= %.2f: x%.3f...x%.3f (%+.1f...%+.1f %%, C_f + C_ш = %.3f пФ)" % (
                t, ok[0][0], ok[-1][0], 100 * (ok[0][0] - 1), 100 * (ok[-1][0] - 1), c0))
