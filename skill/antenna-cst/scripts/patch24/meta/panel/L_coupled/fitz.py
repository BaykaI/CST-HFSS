# -*- coding: utf-8 -*-
"""Подгонка импеданса у земли (после снятия кабеля) моделью связанных резонаторов.
  b0:  Z = jwL + 1/(jwC) + jX1*(f-2.45) + R_u*lor(f_u,Q_u) + R_v*lor(f_v,Q_v)
  МП:  каждая мода патча (u, v) связана с модой МП f_m (одна для u и v, если МП симметрична; f_mu, f_mv иначе):
       Z_fam = R_fam / (1 + j x_p + K2/(1 + j x_m)),  x = Q (f/f0 - f0/f)
  fitz.py tag ...   (только чтение)"""
import json
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from deemb import load, deembed  # noqa: E402

FMIN, FMAX = 2.0, 2.9


def xq(f, f0, q):
    return q * (f / f0 - f0 / f)


def z_b0(p, f):
    L, C, X1, Ru, fu, Qu, Rv, fv, Qv = p
    w = 2 * np.pi * f
    return (1j * w * L - 1j / (w * C) + 1j * X1 * (f - 2.45)
            + Ru / (1 + 1j * xq(f, fu, Qu)) + Rv / (1 + 1j * xq(f, fv, Qv)))


def fit_b0(f, z):
    sel = (f >= FMIN) & (f <= FMAX)
    ff, zz = f[sel], z[sel]

    def res(p):
        r = (z_b0(p, ff) - zz) / 50
        return np.concatenate([r.real, r.imag])
    best = None
    for fu in (2.30, 2.36):
        for fv in (2.50, 2.56):
            for q in (8, 12):
                p0 = [3.0, 1.0, 20, 60, fu, q, 50, fv, q]
                lo = [0, 0.05, -500, 0, 1.8, 1, 0, 1.8, 1]
                hi = [30, 100, 500, 1000, 3.2, 80, 1000, 3.2, 80]
                r = least_squares(res, p0, bounds=(lo, hi))
                if best is None or r.cost < best.cost:
                    best = r
    return best


def z_ms(q, f, base, sym=True):
    """q: s (масштаб частот патча), dQ (множитель Q патча), fm(_u), [fm_v], Qm, K2, dL, dC"""
    L, C, X1, Ru, fu, Qu, Rv, fv, Qv = base
    if sym:
        s, kq, fmu, Qm, K2, dL, dX = q
        fmv = fmu
    else:
        s, kq, fmu, fmv, Qm, K2, dL, dX = q
    w = 2 * np.pi * f
    zu = Ru / (1 + 1j * xq(f, s * fu, kq * Qu) + K2 / (1 + 1j * xq(f, fmu, Qm)))
    zv = Rv / (1 + 1j * xq(f, s * fv, kq * Qv) + K2 / (1 + 1j * xq(f, fmv, Qm)))
    return 1j * w * (L + dL) - 1j / (w * C) + 1j * (X1 + dX) * (f - 2.45) + zu + zv


def fit_ms(f, z, base, sym=True):
    sel = (f >= FMIN) & (f <= FMAX)
    ff, zz = f[sel], z[sel]

    def res(q):
        r = (z_ms(q, ff, base, sym) - zz) / 50
        return np.concatenate([r.real, r.imag])
    best = None
    for fm in (2.6, 2.8, 3.0, 3.3, 3.8):
        for K2 in (0.3, 1.0, 3.0):
            for Qm in (5, 15):
                for s0 in (0.97, 1.0):
                    if sym:
                        q0 = [s0, 1.0, fm, Qm, K2, 0.0, 0.0]
                        lo = [0.8, 0.3, 2.0, 1, 0, -5, -500]
                        hi = [1.1, 3.0, 6.0, 200, 100, 5, 500]
                    else:
                        q0 = [s0, 1.0, fm, fm + 0.1, Qm, K2, 0.0, 0.0]
                        lo = [0.8, 0.3, 2.0, 2.0, 1, 0, -5, -500]
                        hi = [1.1, 3.0, 6.0, 6.0, 200, 100, 5, 500]
                    try:
                        r = least_squares(res, q0, bounds=(lo, hi))
                    except Exception:
                        continue
                    if best is None or r.cost < best.cost:
                        best = r
    return best


def eig2(fp, fm, k):
    """Собственные частоты двух связанных резонаторов (форма для w^2): f-, f+."""
    a, b = fp ** 2, fm ** 2
    m = (a + b) / 2
    d = np.sqrt(((b - a) / 2) ** 2 + k ** 2 * a * b)
    return np.sqrt(m - d), np.sqrt(m + d)


if __name__ == "__main__":
    d = load("b0")
    f = d["f"]
    zb = deembed(f, d["s11"])
    rb = fit_b0(f, zb)
    base = rb.x
    L, C, X1, Ru, fu, Qu, Rv, fv, Qv = base
    print("b0: L %.2f нГн  C %.2f пФ  X1 %.0f Ом/ГГц | u: R %.0f f %.3f Q %.1f | v: R %.0f f %.3f Q %.1f | ошибка %.4f"
          % (L, C, X1, Ru, fu, Qu, Rv, fv, Qv, rb.cost))
    out = {"b0": dict(zip(["L", "C", "X1", "Ru", "fu", "Qu", "Rv", "fv", "Qv"], map(float, base)), cost=float(rb.cost))}
    for tag in sys.argv[1:]:
        d = load(tag)
        z = deembed(d["f"], d["s11"])
        # свободная подгонка двумя модами (как b0) - эффективные моды патча
        r2 = fit_b0(d["f"], z)
        p = r2.x
        print("%-16s 2 моды: u R %.0f f %.3f Q %.1f | v R %.0f f %.3f Q %.1f | L %.2f C %.2f | ошибка %.4f"
              % (tag, p[3], p[4], p[5], p[6], p[7], p[8], p[0], p[1], r2.cost))
        r = fit_ms(d["f"], z, base, sym=True)
        s, kq, fm, Qm, K2, dL, dX = r.x
        k = np.sqrt(K2 / (kq * Qu * Qm))
        fu_, fu2 = eig2(s * fu, fm, k)
        fv_, fv2 = eig2(s * fv, fm, k)
        print("    связанная: масштаб патча %.3f  Q*%.2f | f_m %.3f  Q_m %.1f  K2 %.2f -> k %.3f | dL %.2f dX %.0f | ошибка %.4f"
              % (s, kq, fm, Qm, K2, k, dL, dX, r.cost))
        print("    собственные: u %.3f / %.3f   v %.3f / %.3f" % (fu_, fu2, fv_, fv2))
        out[tag] = dict(two=dict(zip(["L", "C", "X1", "Ru", "fu", "Qu", "Rv", "fv", "Qv"], map(float, p)), cost=float(r2.cost)),
                        coupled=dict(s=s, kq=kq, fm=fm, Qm=Qm, K2=K2, k=float(k), dL=dL, dX=dX, cost=float(r.cost),
                                     eig_u=[float(fu_), float(fu2)], eig_v=[float(fv_), float(fv2)]))
    json.dump(out, open(r"C:\WORK\patch24\meta\panel\L_coupled\fitz_out.json", "w", encoding="utf-8"), indent=1,
              ensure_ascii=False, default=float)
