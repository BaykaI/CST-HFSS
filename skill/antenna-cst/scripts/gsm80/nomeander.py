# -*- coding: utf-8 -*-
"""Нужен ли печатный меандр: замена прямой полосой (меандр 2 штриха, размах ~0) + подбор цепи."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
import match as MT
from pool import Pool, s11
B = json.load(open(gl.ROOT / "best_S100x60.json", encoding="utf-8"))
P = dict(B, nl=2.0, d_t=3.0, m_a=3.0)
res = Pool(2).run([("noM", P)], timeout=7200)
print(res)
f, s = s11("noM"); f = f * 1e9; Za = 50 * (1 + s) / (1 - s); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999))
for lo, hi in ((0.6e9, 1.4e9), (1.4e9, 2.4e9)):
    m = (f >= lo) & (f <= hi); i = np.argmin(v[m]); print("мин КСВН %.2f на %.0f МГц" % (v[m][i], f[m][i] / 1e6))
FB = np.r_[np.arange(0.880, 0.9601, 0.005), np.arange(1.710, 1.8801, 0.005)] * 1e9
Zb = np.interp(FB, f, Za.real) + 1j * np.interp(FB, f, Za.imag)
vv = MT.vswr(Zb); print("без цепи: B8 %.2f  B3 %.2f" % (vv[FB < 1.3e9].max(), vv[FB > 1.3e9].max()))
for topo in (["pC", "pR", "pR"], ["pT", "pR", "sT"], ["pR", "pT"]):
    c, val = MT.fit(topo, FB, Zb); cs, vs = MT.snap(topo, val, FB, Zb)
    print(topo, "непрерывно %.2f, стандартные %.2f" % (c, cs))
print("DONE")
