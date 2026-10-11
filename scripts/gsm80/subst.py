# -*- coding: utf-8 -*-
"""Влияние подложки FR4 без экрана: eps=1, tand=0, пазы в меандре. Сдвиг резонансов и добротность."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11
S = json.load(open(gl.ROOT / "runs" / "lmN_042" / "metrics.json", encoding="utf-8"))["params"]
Q = json.load(open(gl.ROOT / "runs" / "lmQ_044" / "metrics.json", encoding="utf-8"))["params"]
des = [("sub_S_e1", dict(S, eps=1.0, tand=0.0)), ("sub_S_t0", dict(S, tand=0.0)), ("sub_S_slot", dict(S, mslot=0.3)),
       ("sub_Q_e1", dict(Q, eps=1.0, tand=0.0)), ("sub_Q_t0", dict(Q, tand=0.0))]
res = Pool(2).run(des, timeout=10800)
def q_est(t, lo, hi):
    f, s = s11(t); z = 50 * (1 + s) / (1 - s); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999))
    m = (f >= lo) & (f <= hi); i = np.argmin(v[m]); idx = np.where(m)[0][i]
    dz = (z[idx + 2] - z[idx - 2]) / (f[idx + 2] - f[idx - 2])
    return f[idx], f[idx] * abs(dz) / (2 * z[idx].real), z[idx], v[idx]
for base, var in (("lmN_042", ["sub_S_e1", "sub_S_t0", "sub_S_slot"]), ("lmQ_044", ["sub_Q_e1", "sub_Q_t0"])):
    for t in [base] + var:
        if t != base and not res[t].get("ok"):
            print(t, "ОТКАЗ", res[t]); continue
        a = q_est(t, 0.8, 1.15); b = q_est(t, 1.6, 2.1)
        print("%-11s B8-резонанс %.0f МГц Q=%.1f Z=%.0f%+.0fj | B3-резонанс %.0f МГц Q=%.1f Z=%.0f%+.0fj" % (
            t, a[0] * 1e3, a[1], a[2].real, a[2].imag, b[0] * 1e3, b[1], b[2].real, b[2].imag), flush=True)
print("DONE")
