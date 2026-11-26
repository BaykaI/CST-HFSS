# -*- coding: utf-8 -*-
"""Предел по модели: наибольшая полоса K_стU <= 1,4 при сохранённой КП для разных семейств
(одинаковый по диагоналям паразитный элемент: один или два, сдвиги мод нижней платой одинаковые или разные)."""
import sys
import numpy as np
from scipy.optimize import differential_evolution
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from cmt import v
from cmt3 import fit_patch
from cmt4 import band, line, F
pb, zp0, _, _ = fit_patch()
zp = (zp0[0], zp0[1], 13.0, 45.0)
A = pb[4] * np.exp(1j * pb[5])

def Dall(f, d1, d2, pars):
    add = 0
    for C, fr, Qr in pars:
        add = add + C / (1 + 1j * Qr * v(f, fr))
    return (1 + 1j * pb[2] * v(f, pb[0] + d1) + add), (1 + 1j * pb[3] * v(f, pb[1] + d2) + add)

def perf(d1, d2, pars, f=F):
    D1, D2 = Dall(f, d1, d2, pars)
    Z = 1j * (zp[2] + zp[3] * (f - 2.45)) + zp[0] / D1 + zp[1] / D2
    g = np.abs((Z - 50) / (Z + 50)); k = (1 + g) / (1 - g)
    R = A * D1 / D2
    Ex = (1 + R) / np.sqrt(2); Ey = (1 - R) / np.sqrt(2)
    a = np.abs(Ex + 1j * Ey); b = np.abs(Ex - 1j * Ey); e = (a - b) / (a + b)
    w14, b14 = band(f, k <= 1.4); w2, b2 = band(f, k <= 2.0); wE, bE = band(f, e >= 0.7)
    sel = (f >= 2.4) & (f <= 2.5)
    return dict(w14=w14, b14=b14, w2=w2, wE=wE, bE=bE, kmax=k[sel].max(), e245=float(np.interp(2.45, f, e)), emin=float(e[(f >= 2.42) & (f <= 2.48)].min()))

def unpack(x, fam):
    npar = 2 if "2" in fam else 1
    pars = []
    for i in range(npar):
        m, a, fr, Qr = x[4 * i:4 * i + 4]
        pars.append((m * np.exp(1j * np.deg2rad(a)), fr, Qr))
    d1 = x[4 * npar]
    d2 = x[4 * npar + 1] if "a" in fam else d1
    return d1, d2, pars

def cost(x, fam, e_req, k_req):
    d1, d2, pars = unpack(x, fam)
    p = perf(d1, d2, pars, F[::3])
    return (-p["w14"] + 2000 * max(0, e_req - p["e245"]) + 20 * max(0, 70 - p["wE"]) + 3000 * max(0, p["kmax"] - k_req)
            + 1500 * max(0, 0.70 - p["emin"]))

if __name__ == "__main__":
    for fam in sys.argv[1].split(","):
        npar = 2 if "2" in fam else 1
        Cmax = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
        bnd = [(0, Cmax), (-180, 180), (2.2, 3.2), (3, 9)] * npar + [(-0.15, 0.0)] + ([(-0.15, 0.0)] if "a" in fam else [])
        for e_req, k_req in ((0.85, 1.30), (0.80, 1.35)):
            r = differential_evolution(cost, bnd, args=(fam, e_req, k_req), seed=1, maxiter=300, popsize=24, tol=1e-6, polish=False)
            d1, d2, pars = unpack(r.x, fam)
            p = perf(d1, d2, pars)
            print("семейство %s, КЭ(2,45) >= %.2f, Kmax <= %.2f: %s" % (fam, e_req, k_req, line(p)))
            print("    d1 %+4.0f d2 %+4.0f МГц; " % (d1 * 1e3, d2 * 1e3) + "; ".join("|C| %.2f арг %4.0f° fr %.3f Qr %.1f" % (abs(C), np.rad2deg(np.angle(C)), fr, Qr) for C, fr, Qr in pars))
