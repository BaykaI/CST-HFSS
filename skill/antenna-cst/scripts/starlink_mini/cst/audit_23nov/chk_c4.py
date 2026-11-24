# -*- coding: utf-8 -*-
"""Симметрия C4 элемента XD и направление вращения: E(v_B) = R·E(v_A), R - поворот на +90° вокруг +z.
При согласованных знаках мод (TM вдоль +x, TE вдоль +y при φ=0, θ=0): T_TM(v_B) = -T_TE(v_A), T_TE(v_B) = +T_TM(v_A)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
r2 = np.sqrt(2)
for tag in sys.argv[1:]:
    z, m = post.load(tag)
    f = z["f"]
    TE = np.array([post.fl(z, 1, k + 1) for k in range(4)])
    TM = np.array([post.fl(z, 2, k + 1) for k in range(4)])
    vA = np.array([1, -1, 0, 0]) / r2; vB = np.array([0, 0, 1, -1]) / r2
    aTE, aTM, bTE, bTM = vA @ TE, vA @ TM, vB @ TE, vB @ TM
    band = (f >= 10.7) & (f <= 14.5)
    print(tag, "θ=%g φ=%g" % (m["params"]["theta"], m["params"]["phi"]))
    print("  |T_TE(vA)|^2 среднее %.3f, |T_TM(vA)|^2 %.4f, |T_TE(vB)|^2 %.4f, |T_TM(vB)|^2 %.3f" % (
        np.mean(abs(aTE[band]) ** 2), np.mean(abs(aTM[band]) ** 2), np.mean(abs(bTE[band]) ** 2), np.mean(abs(bTM[band]) ** 2)))
    r = bTM[band] / aTE[band]
    print("  T_TM(vB)/T_TE(vA): среднее %.4f%+.4fj, разброс |r+1| макс %.4f" % (r.mean().real, r.mean().imag, abs(r + 1).max()))
    # порты по отдельности: поворот 1->3->2->4: E(3)=R E(1): TM3 = -TE1, TE3 = TM1; E(2) = -E(1); E(4) = -E(3)
    print("  порты: max|TE2+TE1| %.4f, max|TM3+TE1| %.4f, max|TE3-TM1| %.4f, max|TM4-TE1| %.4f (при max|TE1| %.3f)" % (
        abs(TE[1] + TE[0])[band].max(), abs(TM[2] + TE[0])[band].max(), abs(TE[2] - TM[0])[band].max(),
        abs(TM[3] - TE[0])[band].max(), abs(TE[0])[band].max()))
    for s in (1, -1):
        Et = (aTM + s * 1j * bTM) / r2; Ep = (aTE + s * 1j * bTE) / r2
        # прямое построение: E(0) x E(T/4) . k
        E0 = np.array([Et.real, Ep.real]); E4 = np.array([(1j * Et).real, (1j * Ep).real])
        cross = E0[0] * E4[1] - E0[1] * E4[0]          # (θ x φ) = +r
        ER = (Et + 1j * Ep) / r2; EL = (Et - 1j * Ep) / r2
        print("  s=%+d: доля частот 10,7-14,5 с правым вращением (E(0)xE(T/4)·k > 0): %.3f; <|E_R|^2> %.3f <|E_L|^2> %.4f" % (
            s, np.mean(cross[band] > 0), np.mean(abs(ER[band]) ** 2), np.mean(abs(EL[band]) ** 2)))
