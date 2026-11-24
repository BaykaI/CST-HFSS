# -*- coding: utf-8 -*-
"""Четырёхмодовая модель связанных мод (временная теория связанных мод), по каналу на каждую диагональ u, v:
мода патча a (f_a, Q_a, возбуждается штырём, s_u = s_v) + мода МП b (f_b, Q_b), ближняя связь kappa (k = 2|kappa|/sqrt(w_a w_b)),
общий канал излучения в зенит: матрица потерь G = [[ga, z*sqrt(ga gb)], [z*sqrt(ga gb), gb]], поле в зените
E = sqrt(ga) a + sqrt(gb) b. Правило «яркая нижняя» (все данные CST): знак kappa < 0 при z > 0.
Перебор параметров МП: где худший КЭ в 2,40-2,50 >= 0,7 и какие при этом f_b, Q_b, k.
Режимы: 'scan' (перебор), 'one' (печать одного набора)."""
import itertools
import sys

import numpy as np

FA = {"u": (2.350, 13.7), "v": (2.538, 9.8)}   # b0: подгонка rho с раздельными Q
f = np.linspace(2.0, 2.9, 1801)
w = 2 * np.pi * f
SEL = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)


def channel(fa, qa, fb, qb, k, z, sgn=-1.0):
    wa, wb = 2 * np.pi * fa, 2 * np.pi * fb
    ga, gb = wa / (2 * qa), wb / (2 * qb)
    kap = sgn * k * np.sqrt(wa * wb) / 2
    gab = z * np.sqrt(ga * gb)
    # (j(w - W) + G) x = [1, 0]
    m11 = 1j * (w - wa) + ga
    m22 = 1j * (w - wb) + gb
    m12 = -1j * kap + gab
    det = m11 * m22 - m12 * m12
    a = m22 / det
    b = -m12 / det
    E = np.sqrt(ga) * a + np.sqrt(gb) * b
    return E, a


def ke(rho):
    q = np.abs(1 + 1j * rho) / np.abs(1 - 1j * rho)
    return (1 - q) / (1 + q)


def band(x, kk):
    ok = kk >= 0.7
    i0 = int(np.argmin(np.abs(x - 2.45)))
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(x) - 1 and ok[hi + 1]:
        hi += 1
    return x[lo], x[hi]


def model(p):
    Eu, au = channel(*FA["u"], p["fbu"], p["qb"], p["ku"], p["z"], p.get("sgn", -1.0))
    Ev, av = channel(*FA["v"], p["fbv"], p["qb"], p["kv"], p["z"], p.get("sgn", -1.0))
    Ev = 1.093 * Ev                      # поправка возбуждения v по b0 (C = 0,89)
    rho = Ev / Eu
    return rho, ke(rho), Eu, Ev


def scan(sgn=-1.0, z=0.8):
    best = []
    for fbu, fbv, qb, ku, kv in itertools.product(np.arange(2.0, 2.95, 0.05), np.arange(2.0, 2.95, 0.05),
                                                  (3.0, 5.0, 8.0, 12.0), (0.03, 0.06, 0.09, 0.13, 0.18),
                                                  (0.03, 0.06, 0.09, 0.13, 0.18)):
        p = dict(fbu=fbu, fbv=fbv, qb=qb, ku=ku, kv=kv, z=z, sgn=sgn)
        rho, kk, Eu, Ev = model(p)
        m = kk[SEL].min()
        best.append((m, p))
    best.sort(key=lambda t: -t[0])
    return best


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "scan"
    if mode == "scan":
        for sgn in (-1.0, +1.0):
            for z in (0.5, 1.0):
                b = scan(sgn, z)
                print("знак связи %+d (%s), перекрытие излучения z %.1f: лучшие по худшему КЭ в 2,40-2,50" % (
                    sgn, "яркая нижняя" if sgn < 0 else "яркая верхняя", z))
                for m, p in b[:6]:
                    rho, kk, Eu, Ev = model(p)
                    bb = band(f, kk)
                    print("   КЭmin %.2f | f_bu %.2f f_bv %.2f Q_b %4.1f k_u %.2f k_v %.2f | полоса КЭ>=0,7 %s | |E|^2 2,40/2,45/2,50 %s" % (
                        m, p["fbu"], p["fbv"], p["qb"], p["ku"], p["kv"],
                        "-" if bb is None else "%.3f-%.3f" % bb,
                        "/".join("%.2f" % (0.5 * (abs(np.interp(q, f, Eu.real) + 1j * np.interp(q, f, Eu.imag)) ** 2 +
                                                  abs(np.interp(q, f, Ev.real) + 1j * np.interp(q, f, Ev.imag)) ** 2))
                                 for q in (2.40, 2.45, 2.50))))
    else:
        p = dict(fbu=float(sys.argv[2]), fbv=float(sys.argv[3]), qb=float(sys.argv[4]), ku=float(sys.argv[5]),
                 kv=float(sys.argv[6]), z=float(sys.argv[7]), sgn=float(sys.argv[8]))
        rho, kk, Eu, Ev = model(p)
        for q in np.arange(2.2, 2.71, 0.025):
            i = int(np.argmin(np.abs(f - q)))
            print("%.3f КЭ %.2f |Ev/Eu| %.2f arg %+4.0f |Eu| %.2f |Ev| %.2f" % (
                q, kk[i], abs(rho[i]), np.degrees(np.angle(rho[i])), abs(Eu[i]), abs(Ev[i])))

