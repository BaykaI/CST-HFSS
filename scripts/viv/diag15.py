import os, sys, math
import numpy as np
os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
sys.argv = [sys.argv[0], "cpl4", "noatt", "ttd", "tbits=4", "dline=1", "comp=ideal", "hyb=4"]
sys.path.insert(0, r"C:\WORK\viv")
import sysmodel2 as sm
for b in ((30, 0), (30, 90), (0, 0), (30, 45)):
    m, ma, uu, vv, t = sm.steer(*b)
    for k in (0, 1, 2):
        aA = sm.network(m, ma, sm.Q["sum"], k)[0]
        kk = 2 * math.pi * sm.FR[k] / sm.C0
        tgt = sm.TW * np.exp(-1j * kk * (sm.xi * uu + sm.yj * vv))
        P = (lambda a: sm.gain(a) if k == 1 else sm.af_pattern(a, k))
        s_sys = sm.sll(P(aA)); s_id = sm.sll(P(tgt))
        r = aA / tgt; r /= np.exp(1j * np.angle(np.mean(r))) * np.mean(abs(r))
        # только амплитуда / только фаза системы
        s_a = sm.sll(P(tgt * abs(r))); s_p = sm.sll(P(tgt * np.exp(1j * np.angle(r))))
        print("%s %.2f: система %6.1f (θ%3.0f φ%4.0f) | идеал %6.1f | только ампл. %6.1f | только фаза %6.1f | σA %.2f дБ σφ %.1f°" % (
            b, sm.FR[k], s_sys[1], s_sys[2], s_sys[3], s_id[1], s_a[1], s_p[1],
            np.std(20 * np.log10(abs(r))), np.degrees(np.std(np.angle(r)))))
