# -*- coding: utf-8 -*-
"""Проверки модели cmt4: (1) ёмкостная МП выше мод при обоих знаках связи -> эквивалентная пара (центр, Q, Qd/f);
(2) полюс u при обратном знаке; (3) слабый резонанс v той же петли (k_v 0,01-0,04 на той же частоте)."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from cmt4 import channel, ke, band, FA, f, SEL  # noqa: E402
from polan import fit_rho  # noqa: E402

CV = 1.093


def pair(fbu, ku, fbv, kv, qb, z, sgn):
    Eu = channel(*FA["u"], fbu, qb, ku, z, sgn)[0]
    Ev = CV * channel(*FA["v"], fbv, qb, kv, z, sgn)[0]
    rho = Ev / Eu
    kk = ke(rho)
    s2 = (f >= 2.25) & (f <= 2.65)
    b = fit_rho(f[s2][::20], rho[s2][::20])
    a, ph, fu, qu, fv, qv = b.x
    Q = np.sqrt(qu * qv)
    fc = np.sqrt(fu * fv)
    return dict(fu=fu, fv=fv, qu=qu, qv=qv, Q=Q, s=Q * (fv - fu) / fc, fc=fc, kmin=kk[SEL].min(), band=band(f, kk),
                kmax=kk.max(), fkmax=f[int(np.argmax(kk))])


def pr(t, r):
    bb = r["band"]
    print("%-46s пара: fu %.3f (Qu %4.1f) fv %.3f (Qv %4.1f) | Q %.1f Qd/f %.2f центр %.3f | КЭmax %.2f@%.3f | "
          "КЭmin(2,40-2,50) %.2f | КЭ>=0,7 %s" % (t, r["fu"], r["qu"], r["fv"], r["qv"], r["Q"], r["s"], r["fc"], r["kmax"],
                                                   r["fkmax"], r["kmin"], "-" if bb is None else "%.3f-%.3f" % bb))


pr("без МП", pair(3.0, 0.0, 3.0, 0.0, 5.0, 0.0, -1))
for sgn in (-1, 1):
    for z in (0.3, 0.7):
        pr("ёмк. МП f_b 2,9 k 0,15 Q_b 5 z %.1f знак %+d" % (z, sgn), pair(2.9, 0.15, 2.9, 0.15, 5.0, z, sgn))
print()
for sgn in (-1, 1):
    for fb in (2.45, 2.50, 2.55):
        pr("полюс u f_bu %.2f k_u 0,12 Q_b 6 z 0,7 знак %+d" % (fb, sgn), pair(fb, 0.12, 3.0, 0.0, 6.0, 0.7, sgn))
print()
for kv in (0.0, 0.01, 0.02, 0.04):
    pr("полюс u 2,50/0,12 + v той же петли k_v %.2f" % kv, pair(2.50, 0.12, 2.50, kv, 6.0, 0.7, -1))
print()
print("Зеркальная петля (полюс в канале v), знак -1 и +1:")
for sgn in (-1, 1):
    for fb in (2.50, 2.60, 2.70):
        pr("полюс v f_bv %.2f k_v 0,12 Q_b 6 z 0,7 знак %+d" % (fb, sgn), pair(3.0, 0.0, fb, 0.12, 6.0, 0.7, sgn))
