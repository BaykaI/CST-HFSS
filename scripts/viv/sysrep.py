"""Краткий отчёт системы: УБЛ Σ и G по лучам/частотам, нули Δ. sysrep.py <ключи sysmodel2>"""
import os, sys, math
import numpy as np
os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
sys.path.insert(0, r"C:\WORK\viv")
import sysmodel2 as sm
W = []
for b in ((0, 0), (30, 0), (30, 90), (30, 45)):
    m, ma, uu, vv, t = sm.steer(*b)
    row = []
    for k in range(3):
        aA = sm.network(m, ma, sm.Q["sum"], k)[0]
        G = sm.gain(aA) if k == 1 else sm.af_pattern(aA, k)
        g, s, _, _ = sm.sll(G)
        kk = 2 * math.pi * sm.FR[k] / sm.C0
        r = aA / (sm.TW * np.exp(-1j * kk * (sm.xi * uu + sm.yj * vv)))
        r /= np.mean(r)
        row.append("%5.1f/%4.1f/%3.1f°" % (s, g, np.degrees(np.std(np.angle(r)))))
        W.append(s)
    print("луч %-8s %s" % (b, "  ".join(row)))
print("худший УБЛ %.1f дБ   (формат: УБЛ/G дБи/σφ; частоты 13.5 14.25 15)" % max(W))
