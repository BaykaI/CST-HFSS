# -*- coding: utf-8 -*-
"""Подгонка модели связанных резонаторов к полю на оси rho = E_v/E_u (9 частот) и к импедансу (форма).
Патч (b0): f_pu, f_pv, Q_p, a0 из подгонки rho(b0). МП: мода f_mu, f_mv (симм.: одна), Q_m, K2 (=k^2 Q_p Q_m),
eta - излучение моды МП относительно патча (комплексное), s - статический масштаб частот патча.
  E_F ~ V_F (1 - j eta/(1 + j x_mF)),  V_F ~ 1/(1 + j x_pF + K2/(1 + j x_mF))
  cfit.py tag ...  [aniso]"""
import json
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from deemb import load, axis_uv  # noqa: E402
from modes import fit_rho  # noqa: E402


def xq(f, f0, q):
    return q * (f / f0 - f0 / f)


def rho_model(f, P, pb):
    fpu, fpv, Qp, a0 = pb
    s, fmu, fmv, Qm, K2, er, ei = P
    eta = er + 1j * ei
    xmu, xmv = xq(f, fmu, Qm), xq(f, fmv, Qm)
    Du = 1 + 1j * xq(f, s * fpu, Qp) + K2 / (1 + 1j * xmu)
    Dv = 1 + 1j * xq(f, s * fpv, Qp) + K2 / (1 + 1j * xmv)
    return a0 * (Du / Dv) * (1 - 1j * eta / (1 + 1j * xmv)) / (1 - 1j * eta / (1 + 1j * xmu))


def fit(tag, pb, aniso=False, fix_s=None):
    d = load(tag)
    ff, eu, ev = axis_uv(d)
    rho = ev / eu

    def unpack(p):
        if aniso:
            s, fmu, fmv, Qm, K2, er, ei = p
        else:
            s, fmu, Qm, K2, er, ei = p
            fmv = fmu
        if fix_s is not None:
            s = fix_s
        return [s, fmu, fmv, Qm, K2, er, ei]

    def res(p):
        m = rho_model(ff, unpack(p), pb)
        r = (m - rho) / np.maximum(np.abs(rho), 0.3)
        return np.concatenate([r.real, r.imag])
    best = None
    for fm in (2.4, 2.55, 2.7, 2.9, 3.2):
        for K2 in (0.5, 2.0, 6.0):
            for Qm in (4, 10, 25):
                for e in ((0, 0), (0.5, 0), (-0.5, 0), (0, 0.5), (0, -0.5)):
                    if aniso:
                        p0 = [1.0, fm, fm + 0.05, Qm, K2, e[0], e[1]]
                        lo = [0.9, 1.8, 1.8, 1, 0, -5, -5]
                        hi = [1.05, 4.5, 4.5, 80, 60, 5, 5]
                    else:
                        p0 = [1.0, fm, Qm, K2, e[0], e[1]]
                        lo = [0.9, 1.8, 1, 0, -5, -5]
                        hi = [1.05, 4.5, 80, 60, 5, 5]
                    try:
                        r = least_squares(res, p0, bounds=(lo, hi))
                    except Exception:
                        continue
                    if best is None or r.cost < best.cost:
                        best = r
    P = unpack(best.x)
    return P, best.cost


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "aniso"]
    aniso = "aniso" in sys.argv
    b = fit_rho(*[(lambda d: (d[0], d[2] / d[1]))(axis_uv(load("b0")))][0])
    fpu, fpv, Qp, a, ph = b.x
    pb = (fpu, fpv, Qp, a * np.exp(1j * ph))
    print("b0: f_pu %.3f f_pv %.3f Q_p %.1f a0 %.2f/%+.0f" % (fpu, fpv, Qp, a, np.degrees(ph)))
    out = {}
    for t in args:
        for fs in (1.0, None):
            P, c = fit(t, pb, aniso=aniso, fix_s=fs)
            s, fmu, fmv, Qm, K2, er, ei = P
            k = np.sqrt(K2 / (Qp * Qm))
            print("%-16s s %s %.3f | f_mu %.3f f_mv %.3f Q_m %.1f K2 %.2f -> k %.3f | eta %+.2f%+.2fj | ошибка %.4f"
                  % (t, "фикс" if fs else "своб", s, fmu, fmv, Qm, K2, k, er, ei, c))
            out["%s_%s" % (t, "fix" if fs else "free")] = dict(s=s, fmu=fmu, fmv=fmv, Qm=Qm, K2=K2, k=float(k),
                                                               eta=[er, ei], cost=c)
    json.dump(out, open(r"C:\WORK\patch24\meta\panel\L_coupled\cfit_out%s.json" % ("_aniso" if aniso else ""), "w",
                        encoding="utf-8"), indent=1, default=float)
