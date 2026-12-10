# -*- coding: utf-8 -*-
"""Дробно-линейная модель по ёмкости перемычки (три расчёта FD с разным r_jr при прочих равных) и последовательная
ёмкость ввода: Z(C_j, C_f) = M(jw C_j) + 1/(jw C_f) - 1/(jw C_f,b). Проверка на отдельном расчёте, сетка по r_jr и r_i,
наилучшая пара.
  python -B mob2.py имя_e2 имя_a1 имя_a2 [проверка=имя_a3] [r_i_база=2.925]"""
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import captab as CT  # noqa: E402
import fdlib as F  # noqa: E402

FG = F.FG
W = 2 * np.pi * FG * 1e9
S8 = (FG >= F.B8[0] - 1e-9) & (FG <= F.B8[1] + 1e-9)
S3 = (FG >= F.B3[0] - 1e-9) & (FG <= F.B3[1] + 1e-9)
RJ = {"S1_e2_fd": 0.881, "F1_a1_fd": 1.7, "F1_a2_fd": 2.6, "F1_a3_fd": 1.7}
RI = {"S1_e2_fd": 2.925, "F1_a1_fd": 2.925, "F1_a2_fd": 2.925, "F1_a3_fd": 4.0}


def y(r_jr):
    return 1j * W * CT.cj(r_jr) * 1e-12


def s(r_i):
    return 1.0 / (1j * W * (CT.cf(r_i) + CT.ch(r_i)) * 1e-12)


def model(names, ri_b=2.925):
    ys = [y(RJ[n]) for n in names]
    zs = [F.zg(n) - (s(RI[n]) - s(ri_b)) for n in names]
    coef = F.mobius_fit(ys, zs)
    return lambda r_jr, r_i: F.mobius_eval(coef, y(r_jr)) + s(r_i) - s(ri_b)


def kk(Z):
    k = F.kv(Z)
    return float(k[S8].max()), float(k[S3].max())


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if "=" not in a]
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    M = model(names)
    if "проверка" in opts:
        c = opts["проверка"]
        Zp = M(RJ[c], RI[c])
        Zc = F.zg(c)
        print("проверка %s: предсказание %s" % (c, F.fmt(F.bands(Zp))))
        print("            расчёт       %s" % F.fmt(F.bands(Zc)))
        for x in (0.88, 0.92, 0.96, 1.5, 1.71, 1.795, 1.88):
            i = int(np.argmin(np.abs(FG - x)))
            print("   %.3f: предсказание %.1f%+.1fj, расчёт %.1f%+.1fj" % (x, Zp[i].real, Zp[i].imag, Zc[i].real, Zc[i].imag))
    print("сетка r_jr x r_i: K_стU B8 / B3")
    rjs = np.round(np.arange(1.3, 2.31, 0.1), 3)
    ris = [4.0, 5.0, 5.5, 6.0, 6.5, 7.0]
    print("r_jr \\ r_i " + "".join("%14.2f" % r for r in ris))
    for rj in rjs:
        print("%9.2f  " % rj + "".join("%7.2f/%5.2f " % kk(M(rj, ri)) for ri in ris))

    def fun(x):
        k8, k3 = kk(M(x[0], x[1]))
        return max(k8, k3)
    best = None
    for x0 in ([1.6, 5.5], [1.8, 6.0], [1.5, 5.0], [2.0, 6.5]):
        r = minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-4))
        if best is None or r.fun < best.fun:
            best = r
    rj, ri = best.x
    Zb = M(rj, ri)
    print("наилучшее: r_jr %.3f (C_j %.4f пФ), r_i %.3f (C_f %.4f пФ): %s" % (rj, CT.cj(rj), ri, CT.cf(ri),
                                                                          F.fmt(F.bands(Zb))))
    res, pk = F.res_list(Zb)
    print("   X = 0:", res, "пики R:", pk)

