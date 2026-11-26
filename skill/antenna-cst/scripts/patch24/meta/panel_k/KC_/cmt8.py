# -*- coding: utf-8 -*-
"""Модель: карта (d1, d2) для выбранного кольца: K14 / КЭ(2,45) / Kmax."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from cmt3 import fit_joint
import cmt5
from cmt4 import line
pb, zp = cmt5.pb, cmt5.zp
tag = sys.argv[1]
q, z, eS, eR = fit_joint(pb, zp, tag)
cmt5.zp = (zp[0], zp[1], z[2], z[3])
pars = [(q["C"], q["fr"], q["Qr"])]
print(tag, "собственные d1 %+.0f d2 %+.0f (в подгонке)" % (q["d1"] * 1e3, q["d2"] * 1e3))
d2s = np.arange(-0.10, -0.019, 0.01)
print("полные сдвиги; строка d1, столбцы d2:", " ".join("%13.0f" % (d * 1e3) for d in d2s))
for d1 in np.arange(-0.12, -0.039, 0.01):
    cells = []
    for d2 in d2s:
        p = cmt5.perf(d1, d2, pars, cmt5.F[::2])
        cells.append("%3.0f/%.2f/%.2f" % (p["w14"], p["e245"], p["kmax"]))
    print("%5.0f" % (d1 * 1e3), " ".join("%13s" % c for c in cells))
for spec in sys.argv[2:]:
    d1, d2 = [float(x) * 1e-3 for x in spec.split(",")]
    print(spec, line(cmt5.perf(d1, d2, pars)))
