# -*- coding: utf-8 -*-
"""Кросс-поляризация решётки (Людвиг-3 для поляризации x): со = Eθ cosφ - Eφ sinφ, кросс = Eθ sinφ + Eφ cosφ.
Финальная конфигурация тракта; диаграммы элементов на 13.5 / 14.25 / 15 ГГц."""
import os
import sys

import numpy as np

os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
sys.argv = [sys.argv[0]] + (sys.argv[1:] or ["cpl4", "noatt", "ttd", "tbits=4", "dline=1", "comp=ideal", "hyb=4"])
sys.path.insert(0, r"C:\WORK\viv")
import sysmodel2 as sm

PAT = {1: (sm.Et, sm.Ep, sm.cal)}
PAT.update(sm.EDGE)
cph, sph = np.cos(np.radians(sm.ph)), np.sin(np.radians(sm.ph))
print("луч     | f, ГГц | кросс макс отн. пика со, дБ (где) | кросс в направлении луча, дБ")
for th0, ph0 in ((0, 0), (30, 0), (30, 90), (30, 45)):
    m, ma, uu, vv, t = sm.steer(th0, ph0)
    for k in range(3):
        a_A = sm.network(m, ma, sm.Q["sum"], k)[0]
        e1, e2, cc = PAT[k]
        if k != 1 and k not in sm.EDGE:
            continue
        Et_, Ep_ = a_A @ e1, a_A @ e2
        co = Et_ * cph - Ep_ * sph
        xp = Et_ * sph + Ep_ * cph
        i = np.argmax(abs(co))
        j = np.argmax(abs(xp))
        print("(%2d,%2d) | %5.2f  | %6.1f  (θ %2.0f°, φ %3.0f°)          | %6.1f" % (
            th0, ph0, sm.FR[k], 20 * np.log10(abs(xp[j]) / abs(co[i])), sm.th[j], sm.ph[j],
            20 * np.log10(abs(xp[i]) / abs(co[i]) + 1e-12)))
