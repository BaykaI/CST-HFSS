# -*- coding: utf-8 -*-
"""Подгонка четырёхмодовой модели (cmt4: патч + мода МП в каждом канале u, v, общий канал излучения) к прогонам CST.
Данные: rho = Ev/Eu в зените на частотах дальнего поля + КЭ зонда на оси (2,05-2,90).
Параметры: f_bu, f_bv, Q_b (общая), k_u, k_v, z (перекрытие излучения 0..1), знак связи фиксирован (sgn = -1: «яркая нижняя»,
+1: «яркая верхняя») - сравниваем невязки. Моды патча из b0 (2,350/13,7, 2,538/9,8), поправка возбуждения v: 1,093 (b0).
  cmtfit.py тег1 тег2 ...   -> M1/cmtfit.json"""
import json
import os
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from polan import axis_uv  # noqa: E402

FA = {"u": (2.350, 13.7), "v": (2.538, 9.8)}
CV = 1.093
R = r"C:\WORK\patch24\meta\runs\%s\data.npz"
OUT = r"C:\WORK\patch24\meta\panel\M1\cmtfit.json"


def chan(f, fa, qa, fb, qb, k, z, sgn):
    w = 2 * np.pi * f
    wa, wb = 2 * np.pi * fa, 2 * np.pi * fb
    ga, gb = wa / (2 * qa), wb / (2 * qb)
    kap = sgn * k * np.sqrt(wa * wb) / 2
    gab = z * np.sqrt(ga * gb)
    m11 = 1j * (w - wa) + ga
    m22 = 1j * (w - wb) + gb
    m12 = -1j * kap + gab
    det = m11 * m22 - m12 * m12
    a = m22 / det
    b = -m12 / det
    return np.sqrt(ga) * a + np.sqrt(gb) * b


def rho_model(f, x, sgn):
    fbu, fbv, qb, ku, kv, z = x
    Eu = chan(f, *FA["u"], fbu, qb, ku, z, sgn)
    Ev = CV * chan(f, *FA["v"], fbv, qb, kv, z, sgn)
    return Ev / Eu


def ke(rho):
    q = np.abs(1 + 1j * rho) / np.abs(1 - 1j * rho)
    return (1 - q) / (1 + q)


def fit(tag, sgn):
    d = np.load(R % tag)
    fq = d["ff_freqs"]
    Eu, Ev = axis_uv(d)
    rho = Ev / Eu
    fp, rp = d["probe_0_0_f"], d["probe_0_0_r"]
    sel = (fp >= 2.05) & (fp <= 2.90)
    fk, kk = fp[sel][::5], rp[sel][::5]

    def res(x):
        r1 = (rho_model(fq, x, sgn) - rho) / np.abs(rho)
        r2 = (ke(rho_model(fk, x, sgn)) - kk) * 0.7
        return np.concatenate([r1.real, r1.imag, r2])
    lb = [1.6, 1.6, 1.5, 0.0, 0.0, 0.0]
    ub = [4.0, 4.0, 60.0, 0.6, 0.6, 1.0]
    best = None
    for fb0 in (2.1, 2.4, 2.7, 3.1):
        for dfb in (-0.1, 0.1, 0.3):
            for qb0 in (3.0, 8.0):
                for k0 in (0.08, 0.2):
                    for z0 in (0.3, 0.9):
                        x0 = [fb0, fb0 + dfb, qb0, k0, k0, z0]
                        try:
                            r = least_squares(res, np.clip(x0, lb, ub), bounds=(lb, ub))
                        except Exception:
                            continue
                        if best is None or r.cost < best.cost:
                            best = r
    x = best.x
    e_r = float(np.max(np.abs(rho_model(fq, x, sgn) - rho) / np.abs(rho)))
    e_k = float(np.sqrt(np.mean((ke(rho_model(fk, x, sgn)) - kk) ** 2)))
    return dict(x=[float(v) for v in x], cost=float(best.cost), e_rho=e_r, e_ke=e_k)


if __name__ == "__main__":
    out = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    for t in sys.argv[1:]:
        out[t] = {}
        for sgn in (-1.0, 1.0):
            r = fit(t, sgn)
            out[t][str(int(sgn))] = r
            x = r["x"]
            print("%-18s знак %+d (%s): f_bu %.3f f_bv %.3f Q_b %5.1f k_u %.3f k_v %.3f z %.2f | невязка rho %.3f КЭ %.3f" % (
                t, sgn, "ярк.нижн" if sgn < 0 else "ярк.верх", x[0], x[1], x[2], x[3], x[4], x[5], r["e_rho"], r["e_ke"]))
        json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
