# -*- coding: utf-8 -*-
"""Сравнение сквозной модели канала (full_channel.py) с каскадом блоков (channel.py)."""
import json
import os

import numpy as np

os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
from channel import Channel

FQ = np.array([13.5, 14.25, 15.0])
ch = Channel(np.linspace(13.3, 15.2, 77))
f = ch.f
band = (f >= 13.5) & (f <= 15.0)
ki = [int(np.argmin(abs(f - q))) for q in FQ]
cases = [("fc_m1", 1.0, 0.0), ("fc_m0", 0.0, 0.0), ("fc_mm1", -1.0, 0.0), ("fc_m0_a6", 0.0, 0.6)]
full, casc = {}, {}
for tag, m, ma in cases:
    d = json.load(open(r"C:\WORK\fps\out\%s.json" % tag))
    ff = np.array(d["f"])
    g = lambda k: np.interp(f, ff, np.array([complex(*z) for z in d[k]]).real) + \
        1j * np.interp(f, ff, np.array([complex(*z) for z in d[k]]).imag)
    full[tag] = (g("S1,1"), g("S2,1"), g("S2,2"))
    C = ch.S(m, ma)
    casc[tag] = (C[:, 0, 0], C[:, 1, 0], C[:, 1, 1])
print("длина канала %.1f мм" % d["length_mm"])
print("случай    | IL сквозн./каскад, дБ (13.5/14.25/15)            | |S11| макс сквозн./каскад | |S22| макс | Δфаза S21 сквозн.-каскад, °")
for tag, m, ma in cases:
    a, b = full[tag], casc[tag]
    il = lambda s: [-20 * np.log10(abs(s[i])) for i in ki]
    dph = np.degrees(np.angle(a[1][ki] / b[1][ki]))
    print("%-9s | %4.2f/%4.2f %4.2f/%4.2f %4.2f/%4.2f | %6.1f / %6.1f | %6.1f / %6.1f | %6.1f %6.1f %6.1f" % (
        tag, *[x for p in zip(il(a[1]), il(b[1])) for x in p],
        20 * np.log10(abs(a[0][band])).max(), 20 * np.log10(abs(b[0][band])).max(),
        20 * np.log10(abs(a[2][band])).max(), 20 * np.log10(abs(b[2][band])).max(), *dph))
print("\nУправление фазой (разность состояний), °: сквозная / каскад")
for t1, t2 in (("fc_m0", "fc_m1"), ("fc_mm1", "fc_m1"), ("fc_m0_a6", "fc_m0")):
    pf = np.degrees(np.unwrap(np.angle(full[t1][1] / full[t2][1])))
    pc = np.degrees(np.unwrap(np.angle(casc[t1][1] / casc[t2][1])))
    print("  %s - %s: " % (t1, t2) + "  ".join("%.2f: %7.1f / %7.1f" % (q, pf[i], pc[i]) for q, i in zip(FQ, ki)))
a6 = [20 * np.log10(abs(full["fc_m0_a6"][1][i] / full["fc_m0"][1][i])) for i in ki]
b6 = [20 * np.log10(abs(casc["fc_m0_a6"][1][i] / casc["fc_m0"][1][i])) for i in ki]
print("  ослабление m_a=0.6, дБ: " + "  ".join("%.2f: %.2f / %.2f" % (q, x, y) for q, x, y in zip(FQ, a6, b6)))
