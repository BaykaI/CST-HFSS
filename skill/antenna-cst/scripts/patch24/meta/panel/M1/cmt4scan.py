# -*- coding: utf-8 -*-
"""Перебор четырёхмодовой модели (cmt4.channel) по параметрам моды МП в каналах u и v.
Каналы независимы, поэтому E_u и E_v считаются отдельно и комбинируются. Знак связи: -1 «яркая нижняя» (подтверждён
подгонкой cmtfit по 8 прогонам), +1 для сравнения. z - перекрытие излучения (0..1), Q_b общая.
Печать лучших наборов по худшему КЭ в 2,40-2,50 и эквивалентной паре (двухполюсная подгонка rho в 2,30-2,60)."""
import itertools
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from cmt4 import channel, ke, band, FA, f, SEL  # noqa: E402
from polan import fit_rho, model as pmodel  # noqa: E402

CV = 1.093
FB = np.round(np.arange(2.0, 3.01, 0.05), 3)
QB = (2.5, 4.0, 6.0, 9.0, 14.0)
KK = (0.0, 0.03, 0.06, 0.09, 0.12, 0.16, 0.2, 0.25)
ZZ = (0.0, 0.5, 1.0)


def run(sgn):
    res = []
    for qb, z in itertools.product(QB, ZZ):
        Eu = {}
        Ev = {}
        for fb, k in itertools.product(FB, KK):
            Eu[(fb, k)] = channel(*FA["u"], fb, qb, k, z, sgn)[0]
            Ev[(fb, k)] = CV * channel(*FA["v"], fb, qb, k, z, sgn)[0]
        keys = list(Eu.keys())
        U = np.array([Eu[q][SEL] for q in keys])
        V = np.array([Ev[q][SEL] for q in keys])
        for i, ku_ in enumerate(keys):
            rho = V / U[i][None, :]
            kk = ke(rho).min(axis=1)
            j = int(np.argmax(kk))
            res.append((float(kk[j]), dict(fbu=ku_[0], ku=ku_[1], fbv=keys[j][0], kv=keys[j][1], qb=qb, z=z, sgn=sgn)))
    res.sort(key=lambda t: -t[0])
    return res


def show(m, p):
    Eu = channel(*FA["u"], p["fbu"], p["qb"], p["ku"], p["z"], p["sgn"])[0]
    Ev = CV * channel(*FA["v"], p["fbv"], p["qb"], p["kv"], p["z"], p["sgn"])[0]
    rho = Ev / Eu
    kk = ke(rho)
    bb = band(f, kk)
    s2 = (f >= 2.30) & (f <= 2.60)
    fq = f[s2][::25]
    b = fit_rho(fq, rho[s2][::25])
    a, ph, fu, qu, fv, qv = b.x
    Q = np.sqrt(qu * qv)
    fc = np.sqrt(fu * fv)
    P = 0.5 * (np.abs(Eu) ** 2 + np.abs(Ev) ** 2)
    P0 = 0.5 * (np.abs(channel(*FA["u"], 3.0, 5.0, 0.0, 0.0, -1)[0]) ** 2 +
                np.abs(CV * channel(*FA["v"], 3.0, 5.0, 0.0, 0.0, -1)[0]) ** 2)
    print("  КЭmin %.2f | f_bu %.2f k_u %.2f | f_bv %.2f k_v %.2f | Q_b %4.1f z %.1f | КЭ>=0,7 %s | экв. пара: fu %.3f fv %.3f "
          "Q %.1f Qd/f %.2f центр %.3f (нев %.3f) | |E|^2/b0 на 2,40/2,45/2,50: %s" % (
              m, p["fbu"], p["ku"], p["fbv"], p["kv"], p["qb"], p["z"], "-" if bb is None else "%.3f-%.3f" % bb,
              fu, fv, Q, Q * (fv - fu) / fc, fc, float(np.max(np.abs(pmodel(b.x, fq) - rho[s2][::25]) / np.abs(rho[s2][::25]))),
              "/".join("%.2f" % (np.interp(q, f, P) / np.interp(q, f, P0)) for q in (2.40, 2.45, 2.50))))


if __name__ == "__main__":
    for sgn in (-1.0, 1.0):
        r = run(sgn)
        print("=" * 60)
        print("знак связи %+d (%s): лучшие" % (sgn, "яркая нижняя" if sgn < 0 else "яркая верхняя"))
        shown = 0
        seen = set()
        for m, p in r:
            key = (p["fbu"], p["fbv"], p["qb"])
            if key in seen:
                continue
            seen.add(key)
            show(m, p)
            shown += 1
            if shown >= 12:
                break
        # лучшие при ограничениях, достижимых по данным: k <= 0.2, Q_b >= 4, z <= 0.5
        print(" при k <= 0,2, Q_b >= 4, z <= 0,5:")
        shown = 0
        for m, p in r:
            if p["ku"] <= 0.2 and p["kv"] <= 0.2 and p["qb"] >= 4 and p["z"] <= 0.5:
                show(m, p)
                shown += 1
                if shown >= 8:
                    break
