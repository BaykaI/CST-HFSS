# -*- coding: utf-8 -*-
"""Модель связанных контуров: две диагональные моды патча (f1, f2, Q1, Q2) и паразитный элемент над ними
(своя частота и добротность по каждой диагонали, связь C). Поле в зените моды i пропорционально 1/D_i,
D_i = 1 + jQ_i v(f, f_i) + C_i / (1 + jQr_i v(f, fr_i)); для одинакового по диагоналям элемента множитель
его собственного излучения общий и в отношении E_d2/E_d1 сокращается: rho = A * D1 / D2.
Подгонка по отношению E_d2/E_d1 (11 частот) расчётов CST."""
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from mine_all import uv

def v(f, f0):
    return f / f0 - f0 / f

def D(f, f0, Q, C=0, fr=3.0, Qr=5.0):
    return 1 + 1j * Q * v(f, f0) + C / (1 + 1j * Qr * v(f, fr))

def rho_bare(p, f):
    f1, f2, Q1, Q2, a, ph = p
    return a * np.exp(1j * ph) * D(f, f1, Q1) / D(f, f2, Q2)

def fit_bare(tag):
    ff, E1, E2 = uv(tag)
    R = E2 / E1
    def res(p):
        d = rho_bare(p, ff) / R - 1
        return np.concatenate([d.real, d.imag])
    best = None
    for f1 in (2.30, 2.36):
        for f2 in (2.52, 2.58):
            r = least_squares(res, [f1, f2, 9, 9, 1, 0], bounds=([2.1, 2.4, 2, 2, 0.5, -1], [2.5, 2.8, 40, 40, 2, 1]))
            if best is None or r.cost < best.cost:
                best = r
    return best.x, np.sqrt(2 * best.cost / len(ff)), ff, R

def rho_par(pb, q, f, mode="deg"):
    f1, f2, Q1, Q2, a, ph = pb
    if mode == "deg":      # одинаковый по диагоналям элемент: C (компл.), fr, Qr, сдвиги частот мод патча df1, df2
        Cr, Ci, fr, Qr, d1, d2 = q
        C = Cr + 1j * Ci
        return a * np.exp(1j * ph) * D(f, f1 + d1, Q1, C, fr, Qr) / D(f, f2 + d2, Q2, C, fr, Qr)

def fit_par(pb, tag, shifts=True):
    ff, E1, E2 = uv(tag)
    R = E2 / E1
    lo = [0, -3, 2.3, 1, -0.15, -0.15]; hi = [8, 3, 3.3, 60, 0.15, 0.15]
    if not shifts:
        lo[4:] = [-1e-4, -1e-4]; hi[4:] = [1e-4, 1e-4]
    def res(q):
        d = rho_par(pb, q, ff) / R - 1
        return np.concatenate([d.real, d.imag])
    best = None
    for fr in (2.6, 2.75, 2.9):
        for C in (0.3, 1.0, 2.5):
            for Qr in (4, 12):
                r = least_squares(res, [C, 0, fr, Qr, 0, 0], bounds=(lo, hi))
                if best is None or r.cost < best.cost:
                    best = r
    return best.x, np.sqrt(2 * best.cost / len(ff)), ff, R

def show(ff, R, M, name):
    print("  %-8s" % name, " ".join("%5.2f/%4.0f" % (abs(x), np.rad2deg(np.angle(x))) for x in M))

if __name__ == "__main__":
    pb, e, ff, R = fit_bare(sys.argv[1])
    print("патч %s: f1 %.3f f2 %.3f Q1 %.1f Q2 %.1f A %.2f/%.0f°, СКО %.3f" % (sys.argv[1], pb[0], pb[1], pb[2], pb[3], pb[4], np.rad2deg(pb[5]), e))
    print("  f       ", " ".join("%10.0f" % (q * 1e3) for q in ff))
    show(ff, R, R, "CST"); show(ff, R, rho_bare(pb, ff), "модель")
    for tag in sys.argv[2:]:
        for sh in (False, True):
            q, e, ff, R = fit_par(pb, tag, sh)
            print("%s (сдвиги мод %s): C %.2f%+.2fj fr %.3f Qr %.1f df1 %+.0f df2 %+.0f МГц, СКО %.3f" % (tag, "да" if sh else "нет", q[0], q[1], q[2], q[3], q[4] * 1e3, q[5] * 1e3, e))
            show(ff, R, R, "CST"); show(ff, R, rho_par(pb, q, ff), "модель")
