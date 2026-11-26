# -*- coding: utf-8 -*-
"""Совместная подгонка отношения мод в зените и |S11| моделью связанных контуров (одинаковый по диагоналям элемент)."""
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
sys.path.insert(0, r"C:\WORK\patch24\meta")
from mine_all import uv
from cmt import v, fit_bare
from cmt2 import Dm, rho, ke
import msobj

def load_s(tag, lo=2.2, hi=2.8, step=8):
    z = np.load(msobj.ROOT / "runs" / tag / "data.npz")
    f, s = z["f"], z["s11"]
    sel = (f >= lo) & (f <= hi)
    return f[sel][::step], np.abs(s[sel][::step])

def zin(f, pb, q, zp):
    R1, R2, X0, X1 = zp
    return 1j * (X0 + X1 * (f - 2.45)) + R1 / Dm(f, pb, q, 0) + R2 / Dm(f, pb, q, 1)

def gam(f, pb, q, zp):
    Z = zin(f, pb, q, zp)
    return np.abs((Z - 50) / (Z + 50))

def fit_patch(tag="b0"):
    """f1, f2, Q1, Q2, A, ph + R1, R2, X0, X1 совместно."""
    ff, E1, E2 = uv(tag); R = E2 / E1
    fs, gs = load_s(tag)
    p0 = list(fit_bare(tag)[0]) + [50, 50, 10, 70]
    def res(p):
        pb, zp = p[:6], p[6:]
        d = rho(ff, pb, {}) / R - 1
        return np.concatenate([d.real, d.imag, 3 * (gam(fs, pb, {}, zp) - gs)])
    r = least_squares(res, p0)
    pb, zp = r.x[:6], r.x[6:]
    return pb, zp, np.sqrt(np.mean((gam(fs, pb, {}, zp) - gs) ** 2)), np.sqrt(np.mean(np.abs(rho(ff, pb, {}) / R - 1) ** 2))

def fit_joint(pb, zp, tag, free_x=True, wS=3.0):
    ff, E1, E2 = uv(tag); R = E2 / E1
    fs, gs = load_s(tag)
    def mk(x):
        q = dict(C=x[0] + 1j * x[1], fr=x[2], Qr=x[3], d1=x[4], d2=x[5])
        z = (zp[0], zp[1], x[6], x[7]) if free_x else zp
        return q, z
    def res(x):
        q, z = mk(x)
        d = rho(ff, pb, q) / R - 1
        return np.concatenate([d.real, d.imag, wS * (gam(fs, pb, q, z) - gs)])
    best = None
    for fr in (2.6, 2.75, 2.9):
        for Ci in (-0.5, -1.5):
            r = least_squares(res, [0, Ci, fr, 5, -0.03, -0.03, zp[2], zp[3]],
                              bounds=([-5, -5, 2.3, 1, -0.25, -0.25, -200, -500], [5, 5, 3.4, 60, 0.25, 0.25, 200, 500]))
            if best is None or r.cost < best.cost:
                best = r
    q, z = mk(best.x)
    return q, z, np.sqrt(np.mean((gam(fs, pb, q, z) - gs) ** 2)), np.sqrt(np.mean(np.abs(rho(ff, pb, q) / R - 1) ** 2))

if __name__ == "__main__":
    pb, zp, eS, eR = fit_patch()
    print("патч: f1 %.3f f2 %.3f Q1 %.1f Q2 %.1f A %.2f/%.0f | R1 %.0f R2 %.0f X0 %.0f X1 %.0f | СКО |S11| %.3f, отношения %.3f" % (
        pb[0], pb[1], pb[2], pb[3], pb[4], np.rad2deg(pb[5]), *zp, eS, eR))
    for tag in sys.argv[1:]:
        q, z, eS, eR = fit_joint(pb, zp, tag)
        f = np.array([2.40, 2.45, 2.50])
        D1 = Dm(f, pb, q, 0); 
        add = q["C"] / (1 + 1j * q["Qr"] * v(f, q["fr"]))
        print("%-18s C %.2f%+.2fj (|C| %.2f, арг %4.0f°) fr %.3f Qr %.1f d1 %+4.0f d2 %+4.0f X0 %.0f X1 %.0f | СКО S %.3f R %.3f | добавка к D на 2,40/2,45/2,50: %s" % (
            tag, q["C"].real, q["C"].imag, abs(q["C"]), np.rad2deg(np.angle(q["C"])), q["fr"], q["Qr"], q["d1"] * 1e3, q["d2"] * 1e3, z[2], z[3], eS, eR,
            " ".join("%.2f%+.2fj" % (a.real, a.imag) for a in add)))
