# -*- coding: utf-8 -*-
"""Модель: для колец, уже посчитанных в CST (подогнанные C, fr, Qr), лучшая пара сдвигов мод нижней платой."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from cmt3 import fit_patch, fit_joint
import cmt5
from cmt4 import line
pb, zp = cmt5.pb, cmt5.zp
for tag in sys.argv[1:]:
    q, z, eS, eR = fit_joint(pb, zp, tag)
    cmt5.zp = (zp[0], zp[1], z[2], z[3])
    pars = [(q["C"], q["fr"], q["Qr"])]
    print("%s: |C| %.2f арг %.0f° fr %.3f Qr %.1f, подгонка d1 %+.0f d2 %+.0f, СКО S %.3f R %.3f" % (tag, abs(q["C"]), np.rad2deg(np.angle(q["C"])), q["fr"], q["Qr"], q["d1"] * 1e3, q["d2"] * 1e3, eS, eR))
    print("    как есть:           ", line(cmt5.perf(q["d1"], q["d2"], pars)))
    res = []
    for d1 in np.arange(-0.16, 0.001, 0.005):
        for d2 in np.arange(-0.12, 0.021, 0.005):
            res.append((d1, d2, cmt5.perf(d1, d2, pars, cmt5.F[::2])))
    for e_req, k_req in ((0.85, 1.30), (0.80, 1.35)):
        ok = [r for r in res if r[2]["e245"] >= e_req and r[2]["wE"] >= 70 and r[2]["kmax"] <= k_req and r[2]["emin"] >= 0.7]
        if not ok:
            print("    КЭ>=%.2f, Kmax<=%.2f: нет решений" % (e_req, k_req)); continue
        d1, d2, p = max(ok, key=lambda r: r[2]["w14"])
        print("    КЭ>=%.2f, Kmax<=%.2f: d1 %+4.0f d2 %+4.0f: %s" % (e_req, k_req, d1 * 1e3, d2 * 1e3, line(p)))
        oks = [r for r in ok if abs(r[0] - r[1]) < 1e-6]
        if oks:
            d1, d2, p = max(oks, key=lambda r: r[2]["w14"])
            print("       при d1 = d2 = %+4.0f: %s" % (d1 * 1e3, line(p)))
