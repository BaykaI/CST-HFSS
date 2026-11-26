# -*- coding: utf-8 -*-
"""Слепой прогноз модели для сочетания «нижняя плата (посчитана отдельно) + кольцо (посчитано отдельно)».
   cmt9.py <тег нижней платы> <тег кольца без решётки> [тег готового расчёта сочетания для сравнения]"""
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
sys.path.insert(0, r"C:\WORK\patch24\meta")
from mine_all import uv
from cmt import v
from cmt3 import fit_patch, fit_joint, load_s
from cmt4 import band, line
import msobj
pb, zp, _, _ = fit_patch()
A = pb[4] * np.exp(1j * pb[5])
F = np.arange(2.15, 2.9001, 0.001)

def model(f, d1, d2, k1, k2, pars, X0, X1):
    add = sum(C / (1 + 1j * Qr * v(f, fr)) for C, fr, Qr in pars) if pars else 0
    D1 = 1 + 1j * pb[2] * k1 * v(f, pb[0] + d1) + add
    D2 = 1 + 1j * pb[3] * k2 * v(f, pb[1] + d2) + add
    Z = 1j * (X0 + X1 * (f - 2.45)) + zp[0] / D1 + zp[1] / D2
    g = np.abs((Z - 50) / (Z + 50))
    return g, A * D1 / D2

def ke(R):
    Ex = (1 + R) / np.sqrt(2); Ey = (1 - R) / np.sqrt(2)
    a = np.abs(Ex + 1j * Ey); b = np.abs(Ex - 1j * Ey)
    return (a - b) / (a + b)

def fit_low(tag):
    ff, E1, E2 = uv(tag); R = E2 / E1
    fs, gs = load_s(tag)
    def res(x):
        g, r = model(fs, x[0], x[1], x[2], x[3], None, x[4], x[5])
        _, r = model(ff, x[0], x[1], x[2], x[3], None, x[4], x[5])
        d = r / R - 1
        return np.concatenate([d.real, d.imag, 3 * (g - gs)])
    r = least_squares(res, [-0.04, -0.04, 1, 1, zp[2], zp[3]], bounds=([-0.3, -0.3, 0.4, 0.4, -100, -300], [0.1, 0.1, 2, 2, 100, 300]))
    g, _ = model(fs, *r.x[:4], None, r.x[4], r.x[5]); _, rr = model(ff, *r.x[:4], None, r.x[4], r.x[5])
    return r.x, np.sqrt(np.mean((g - gs) ** 2)), np.sqrt(np.mean(np.abs(rr / R - 1) ** 2))

def perf(args):
    g, R = model(F, *args)
    k = (1 + g) / (1 - g); e = ke(R)
    w14, b14 = band(F, k <= 1.4); w2, b2 = band(F, k <= 2.0); wE, bE = band(F, e >= 0.7)
    sel = (F >= 2.4) & (F <= 2.5)
    return dict(w14=w14, b14=b14, w2=w2, wE=wE, bE=bE, kmax=k[sel].max(), e245=float(np.interp(2.45, F, e)), emin=float(e[(F >= 2.42) & (F <= 2.48)].min()), k=k, e=e)

if __name__ == "__main__":
    lt, rt = sys.argv[1], sys.argv[2]
    xl, eS, eR = fit_low(lt)
    print("нижняя %s: d1 %+.0f d2 %+.0f Qx%.2f/%.2f X0 %.0f X1 %.0f | СКО S %.3f R %.3f" % (lt, xl[0] * 1e3, xl[1] * 1e3, xl[2], xl[3], xl[4], xl[5], eS, eR))
    q, z, eS, eR = fit_joint(pb, zp, rt)
    print("кольцо %s: |C| %.2f арг %.0f° fr %.3f Qr %.1f свои d1 %+.0f d2 %+.0f X0 %.0f X1 %.0f | СКО S %.3f R %.3f" % (rt, abs(q["C"]), np.rad2deg(np.angle(q["C"])), q["fr"], q["Qr"], q["d1"] * 1e3, q["d2"] * 1e3, z[2], z[3], eS, eR))
    args = (xl[0] + q["d1"], xl[1] + q["d2"], xl[2], xl[3], [(q["C"], q["fr"], q["Qr"])], xl[4] + z[2] - zp[2], xl[5] + z[3] - zp[3])
    p = perf(args)
    print("ПРОГНОЗ:", line(p))
    fq = np.arange(2.25, 2.90, 0.05)
    print("   K ", " ".join("%5.2f" % x for x in np.interp(fq, F, p["k"])))
    print("   КЭ", " ".join("%5.2f" % x for x in np.interp(fq, F, p["e"])))
    if len(sys.argv) > 3:
        d = msobj.load(sys.argv[3])
        print("CST %s:" % sys.argv[3])
        print("   K ", " ".join("%5.2f" % x for x in np.interp(fq, d["f"], d["k"])))
        print("   КЭ", " ".join("%5.2f" % x for x in np.interp(fq, d["fa"], d["axis"])))
