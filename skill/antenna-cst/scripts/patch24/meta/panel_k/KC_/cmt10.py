# -*- coding: utf-8 -*-
"""Подгонка модели к расчёту с паразитным элементом: вырожденный (deg) или с разными частотами по диагоналям (nd,
тогда добавляется множитель собственного излучения элемента T). Печатает параметры и добавку к знаменателю мод."""
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
sys.path.insert(0, r"C:\WORK\patch24\meta")
from mine_all import uv
from cmt import v
from cmt3 import fit_patch, load_s
pb, zp, _, _ = fit_patch()
A = pb[4] * np.exp(1j * pb[5])

def model(f, x, nd):
    Cr, Ci, fr1, Qr, d1, d2, X0, X1 = x[:8]
    C = Cr + 1j * Ci
    fr2 = fr1 * (x[8] if nd else 1.0)
    T = (x[9] + 1j * x[10]) if nd else 0.0
    p1 = 1 / (1 + 1j * Qr * v(f, fr1)); p2 = 1 / (1 + 1j * Qr * v(f, fr2))
    D1 = 1 + 1j * pb[2] * v(f, pb[0] + d1) + C * p1
    D2 = 1 + 1j * pb[3] * v(f, pb[1] + d2) + C * p2
    Z = 1j * (X0 + X1 * (f - 2.45)) + zp[0] / D1 + zp[1] / D2
    g = np.abs((Z - 50) / (Z + 50))
    return g, A * (D1 / D2) * ((1 + T * p2) / (1 + T * p1)), C * p1, C * p2

def fit(tag, nd=False, lat=(-0.045, -0.045)):
    ff, E1, E2 = uv(tag); R = E2 / E1
    fs, gs = load_s(tag)
    def res(x):
        g, _, _, _ = model(fs, x, nd)
        _, r, _, _ = model(ff, x, nd)
        d = r / R - 1
        return np.concatenate([d.real, d.imag, 3 * (g - gs)])
    lo = [-6, -6, 2.2, 1, -0.3, -0.3, -100, -300] + ([1.0, -3, -3] if nd else [])
    hi = [6, 6, 3.6, 30, 0.1, 0.1, 100, 300] + ([1.25, 3, 3] if nd else [])
    best = None
    for fr in (2.5, 2.75, 3.0, 3.3):
        for C0 in ((0, -0.8), (0.8, -0.8), (-0.5, -0.5), (1.5, 0)):
            x0 = [C0[0], C0[1], fr, 4, lat[0], lat[1], zp[2], zp[3]] + ([1.08, 0, 0] if nd else [])
            try:
                r = least_squares(res, x0, bounds=(lo, hi))
            except Exception:
                continue
            if best is None or r.cost < best.cost:
                best = r
    x = best.x
    g, r, a1, a2 = model(fs, x, nd); _, rr, _, _ = model(ff, x, nd)
    f3 = np.array([2.40, 2.45, 2.50]); _, _, a1, a2 = model(f3, x, nd)
    return x, np.sqrt(np.mean((g - gs) ** 2)), np.sqrt(np.mean(np.abs(rr / R - 1) ** 2)), a1, a2

if __name__ == "__main__":
    for spec in sys.argv[1:]:
        tag, kind = (spec.split(":") + ["deg"])[:2]
        nd = kind == "nd"
        x, eS, eR, a1, a2 = fit(tag, nd)
        C = x[0] + 1j * x[1]
        s = "%-20s |C| %.2f арг %4.0f° fr %.3f%s Qr %.1f d1 %+4.0f d2 %+4.0f X0 %.0f X1 %.0f | СКО S %.3f R %.3f" % (
            tag, abs(C), np.rad2deg(np.angle(C)), x[2], (" и %.3f" % (x[2] * x[8])) if nd else "", x[3], x[4] * 1e3, x[5] * 1e3, x[6], x[7], eS, eR)
        if nd:
            s += " | T %.2f%+.2fj" % (x[9], x[10])
        print(s)
        print("       добавка к D1 на 2,40/2,45/2,50: %s ; к D2: %s" % (" ".join("%.2f%+.2fj" % (a.real, a.imag) for a in a1), " ".join("%.2f%+.2fj" % (a.real, a.imag) for a in a2)))
