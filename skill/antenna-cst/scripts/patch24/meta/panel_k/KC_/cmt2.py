# -*- coding: utf-8 -*-
"""Модель связанных контуров, шаг 2: решётка как сдвиги частот мод (df1, df2), кольцо как комплексная связь C;
проверка сложения (решётка + кольцо = K1) и подгонка |S11|: Z = j(X0 + X1 (f - 2,45)) + R1/D1 + R2/D2."""
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
sys.path.insert(0, r"C:\WORK\patch24\meta")
from mine_all import uv
from cmt import v, D, fit_bare
import msobj

def Dm(f, pb, q, i):
    """q = dict(d1, d2, dQ1, dQ2 (множители добротности), C (компл.), fr, Qr)."""
    f0 = pb[i] + q.get("d%d" % (i + 1), 0.0)
    Q = pb[2 + i] * q.get("k%d" % (i + 1), 1.0)
    C = q.get("C", 0.0)
    if isinstance(C, (list, tuple)):
        C = C[i]
    fr = q.get("fr", 2.7)
    if isinstance(fr, (list, tuple)):
        fr = fr[i]
    return 1 + 1j * Q * v(f, f0) + C / (1 + 1j * q.get("Qr", 5.0) * v(f, fr))

def rho(f, pb, q):
    return pb[4] * np.exp(1j * pb[5]) * Dm(f, pb, q, 0) / Dm(f, pb, q, 1)

def ke(R):
    """КЭ со знаком (плюс правая) по отношению E_d2/E_d1 (как в uv_diag: правая при фазе +90)."""
    # Ex = (E1+E2)/sqrt2, Ey = (E1-E2)/sqrt2; ER = (Ex + jEy)/sqrt2
    E1 = 1.0; E2 = R
    Ex = (E1 + E2) / np.sqrt(2); Ey = (E1 - E2) / np.sqrt(2)
    a = np.abs(Ex + 1j * Ey); b = np.abs(Ex - 1j * Ey)
    return (a - b) / (a + b)

def fit_q(pb, tag, keys, x0, lo, hi, fixed=None):
    ff, E1, E2 = uv(tag)
    R = E2 / E1
    def mk(x):
        q = dict(fixed or {})
        d = dict(zip(keys, x))
        if "Cr" in d:
            q["C"] = d.pop("Cr") + 1j * d.pop("Ci")
        q.update(d)
        return q
    def res(x):
        d = rho(ff, pb, mk(x)) / R - 1
        return np.concatenate([d.real, d.imag])
    r = least_squares(res, x0, bounds=(lo, hi))
    return mk(r.x), np.sqrt(2 * r.cost / len(ff)), ff, R

def s11_fit(pb, tag, q):
    d = msobj.load(tag)
    z = np.load(msobj.ROOT / "runs" / tag / "data.npz")
    f, s = z["f"], z["s11"]
    sel = (f >= 2.2) & (f <= 2.8)
    f, g = f[sel][::8], np.abs(s[sel][::8])
    def zin(x, f):
        R1, R2, X0, X1 = x
        return 1j * (X0 + X1 * (f - 2.45)) + R1 / Dm(f, pb, q, 0) + R2 / Dm(f, pb, q, 1)
    def res(x):
        Z = zin(x, f)
        return np.abs((Z - 50) / (Z + 50)) - g
    best = None
    for X0 in (-30, 0, 30):
        r = least_squares(res, [40, 40, X0, 50], bounds=([1, 1, -300, -2000], [400, 400, 300, 2000]))
        if best is None or r.cost < best.cost:
            best = r
    return best.x, np.sqrt(2 * best.cost / len(f)), zin

def pr(q):
    return ", ".join("%s %s" % (k, ("%.2f%+.2fj" % (x.real, x.imag)) if isinstance(x, complex) else "%.3f" % x) for k, x in q.items())

if __name__ == "__main__":
    pb, e, ff, R = fit_bare("b0")
    xs, es, zin = s11_fit(pb, "b0", {})
    print("патч: |S11| R1 %.0f R2 %.0f X0 %.0f X1 %.0f Ом/ГГц, СКО %.3f" % (*xs, es))
    for tag in sys.argv[1:]:
        if tag.startswith("L:"):       # только сдвиги и добротности мод
            tag = tag[2:]
            q, e, ff, R = fit_q(pb, tag, ["d1", "d2", "k1", "k2"], [0, 0, 1, 1], [-0.3, -0.3, 0.3, 0.3], [0.3, 0.3, 3, 3])
        else:
            best = None
            for fr in (2.55, 2.7, 2.85):
                r = fit_q(pb, tag, ["Cr", "Ci", "fr", "Qr", "d1", "d2"], [0, -0.7, fr, 5, 0, 0], [-4, -4, 2.3, 1, -0.2, -0.2], [4, 4, 3.3, 40, 0.2, 0.2])
                if best is None or r[1] < best[1]:
                    best = r
            q, e, ff, R = best
        M = rho(ff, pb, q)
        print("%s: %s | СКО %.3f" % (tag, pr(q), e))
        print("   CST   ", " ".join("%5.2f/%4.0f" % (abs(x), np.rad2deg(np.angle(x))) for x in R))
        print("   модель", " ".join("%5.2f/%4.0f" % (abs(x), np.rad2deg(np.angle(x))) for x in M))
        xs2, es2, _ = s11_fit(pb, tag, q)
        print("   |S11| своя подгонка: R1 %.0f R2 %.0f X0 %.0f X1 %.0f, СКО %.3f" % (*xs2, es2))
