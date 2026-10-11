# -*- coding: utf-8 -*-
"""Диагностика худшего луча (30°, 0°) на 15 ГГц: где лежат боковые лепестки, ошибки возбуждения по элементам,
активные коэффициенты отражения.  diag_sll.py <ключи sysmodel2>"""
import os
import sys

import numpy as np

os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
sys.path.insert(0, r"C:\WORK\viv")
import sysmodel2 as sm

th0, ph0, k = 30, 0, 2
m, ma, uu, vv, t = sm.steer(th0, ph0)
a_A, b, a_ch, S_L = sm.network(m, ma, sm.Q["sum"], k)
G = sm.af_pattern(a_A, k)
g, s, tpk, ppk = sm.sll(G)
i = np.argmax(G)
main = (abs(sm.u - sm.u[i]) < 0.312) & (abs(sm.v - sm.v[i]) < 0.312)
idx = np.argsort(np.where(main, 0, G))[::-1][:6]
print("G %.2f дБи, УБЛ %.1f дБ; главный (%.0f, %.0f)" % (g, s, tpk, ppk))
print("худшие боковые:", ", ".join("(%.0f°, %.0f°) %.1f дБ" % (sm.th[j], sm.ph[j], 10 * np.log10(G[j] / G[i])) for j in idx))
# ошибки возбуждения на 15 ГГц относительно идеальной линии задержки с Тейлором
kk = 2 * np.pi * sm.FR[k] / sm.C0
tgt = sm.TW * np.exp(-1j * kk * (sm.xi * uu + sm.yj * vv))
r = a_A / tgt
r /= np.exp(1j * np.angle(np.mean(r))) * np.abs(r).mean()
amp = 20 * np.log10(np.abs(r))
pha = np.degrees(np.angle(r))
print("ошибка амплитуды σ %.2f дБ (размах %.2f), фазы σ %.1f° (размах %.1f°)" % (amp.std(), np.ptp(amp), pha.std(), np.ptp(pha)))
print("фаза по квадрантам, °:", " ".join("%.1f" % np.degrees(np.angle(np.mean(r[sm.quad == q]))) for q in range(4)),
      "| амплитуда, дБ:", " ".join("%.2f" % (20 * np.log10(np.abs(r[sm.quad == q]).mean())) for q in range(4)))
print("фаза по столбцам ix:", " ".join("%.1f" % np.degrees(np.angle(np.mean(r[sm.ix == c]))) for c in range(8)))
print("амплитуда по столбцам:", " ".join("%.2f" % (20 * np.log10(np.abs(r[sm.ix == c]).mean())) for c in range(8)))
