# -*- coding: utf-8 -*-
"""Окно полюса u для узкой петли вдоль u: у петли есть и мода v на той же частоте, но слабо связанная (k_v ~ k_u*L_v/(2L_u))
и слабо излучающая (Q_bv большая). Здесь Q_b задаётся по каналам отдельно. Знак связи -1 («яркая нижняя»).
Печать карты худшего КЭ в 2,40-2,50 по (f_bu, k_u) при Q_bu 6/10, z 0,5/0,8 и Q_bv 100, k_v = 0,15 k_u."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from cmt4 import channel, ke, band, FA, f, SEL  # noqa: E402
from polan import fit_rho  # noqa: E402

CV = 1.093
FBU = np.round(np.arange(2.35, 2.71, 0.025), 3)
KU = (0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16, 0.2)


def ev(fbu, ku, qbu, z, fbv=None, kv=None, qbv=100.0, dfv=0.0, sgn=-1.0, zv=None):
    fbv = fbu if fbv is None else fbv
    kv = 0.15 * ku if kv is None else kv
    zv = z if zv is None else zv
    Eu = channel(*FA["u"], fbu, qbu, ku, z, sgn)[0]
    Ev = CV * channel(FA["v"][0] + dfv, FA["v"][1], fbv, qbv, kv, zv, sgn)[0]
    rho = Ev / Eu
    return rho, ke(rho), Eu, Ev


def summary(fbu, ku, qbu, z, **kw):
    rho, kk, Eu, Ev = ev(fbu, ku, qbu, z, **kw)
    s2 = (f >= 2.25) & (f <= 2.65)
    b = fit_rho(f[s2][::20], rho[s2][::20])
    a, ph, fu, qu, fv, qv = b.x
    Q = np.sqrt(qu * qv)
    fc = np.sqrt(fu * fv)
    P = 0.5 * (np.abs(Eu) ** 2 + np.abs(Ev) ** 2)
    Eu0 = channel(*FA["u"], 3.0, 5.0, 0.0, 0.0, -1)[0]
    Ev0 = CV * channel(*FA["v"], 3.0, 5.0, 0.0, 0.0, -1)[0]
    P0 = 0.5 * (np.abs(Eu0) ** 2 + np.abs(Ev0) ** 2)
    return dict(kmin=kk[SEL].min(), band=band(f, kk), fu=fu, fv=fv, Q=Q, s=Q * (fv - fu) / fc, fc=fc, qu=qu, qv=qv,
                P=[np.interp(q, f, P) / np.interp(q, f, P0) for q in (2.40, 2.45, 2.50)],
                kk=[float(np.interp(q, f, kk)) for q in (2.35, 2.40, 2.45, 2.50, 2.55)])


if __name__ == "__main__":
    for qbu in (6.0, 10.0):
        for z in (0.5, 0.8):
            print("\nQ_bu %.0f, z %.1f (мода v петли: Q_bv 100, k_v = 0,15 k_u): худший КЭ в 2,40-2,50" % (qbu, z))
            print("  k_u\\f_bu " + " ".join("%5.3f" % x for x in FBU))
            for ku in KU:
                print("   %.2f    " % ku + " ".join("%5.2f" % ev(fb, ku, qbu, z)[1][SEL].min() for fb in FBU))
    print("\nЛучшие точки и эквивалентная пара:")
    for qbu in (6.0, 10.0):
        for z in (0.5, 0.8):
            m, fb, ku = max(((ev(fb, ku, qbu, z)[1][SEL].min(), fb, ku) for fb in FBU for ku in KU))
            r = summary(fb, ku, qbu, z)
            bb = r["band"]
            print("  Q_bu %4.1f z %.1f: КЭmin %.2f f_bu %.3f k_u %.2f | КЭ>=0,7 %s | КЭ 2,35/2,40/2,45/2,50/2,55 %s | "
                  "пара fu %.3f fv %.3f Q %.1f Qd/f %.2f центр %.3f | |E|^2/b0 %s" % (
                      qbu, z, m, fb, ku, "-" if bb is None else "%.3f-%.3f (%d)" % (bb[0], bb[1], round(1000 * (bb[1] - bb[0]))),
                      "/".join("%.2f" % x for x in r["kk"]), r["fu"], r["fv"], r["Q"], r["s"], r["fc"],
                      "/".join("%.2f" % x for x in r["P"])))
    print("\nЧувствительность лучшей точки (Q_bu 6, z 0,8) к сдвигу моды v патча (нагрузка платой) и к k_v:")
    m, fb, ku = max(((ev(fb, ku, 6.0, 0.8)[1][SEL].min(), fb, ku) for fb in FBU for ku in KU))
    for dfv in (-0.04, -0.02, -0.01, 0.0):
        for kvf in (0.0, 0.15, 0.3):
            r = summary(fb, ku, 6.0, 0.8, dfv=dfv, kv=kvf * ku)
            print("   df_v %+3.0f МГц, k_v %.3f: КЭmin %.2f, полоса %s" % (
                1000 * dfv, kvf * ku, r["kmin"], "-" if r["band"] is None else "%.3f-%.3f" % r["band"]))
