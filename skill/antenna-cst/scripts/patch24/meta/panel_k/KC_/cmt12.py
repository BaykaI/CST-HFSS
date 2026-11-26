# -*- coding: utf-8 -*-
"""Кольцо с параметрами из расчёта «только кольцо» закреплено; по расчёту «нижняя плата + кольцо» подгоняются только
сдвиги и добротности мод от нижней платы. Затем прогноз при ослаблении нижней платы в s раз."""
import sys
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
sys.path.insert(0, r"C:\WORK\patch24\meta")
from mine_all import uv
from cmt3 import fit_joint, load_s
import cmt9
from cmt4 import line
import msobj
pb, zp = cmt9.pb, cmt9.zp
ring_tag, tag = sys.argv[1], sys.argv[2]
q, z, eS, eR = fit_joint(pb, zp, ring_tag)
pars = [(q["C"], q["fr"], q["Qr"])]
ff, E1, E2 = uv(tag); R = E2 / E1
fs, gs = load_s(tag)
def res(x):
    g, _ = cmt9.model(fs, q["d1"] + x[0], q["d2"] + x[1], x[2], x[3], pars, x[4], x[5])
    _, r = cmt9.model(ff, q["d1"] + x[0], q["d2"] + x[1], x[2], x[3], pars, x[4], x[5])
    d = r / R - 1
    return np.concatenate([d.real, d.imag, 3 * (g - gs)])
r = least_squares(res, [-0.05, -0.02, 1, 1, z[2], z[3]], bounds=([-0.3, -0.3, 0.5, 0.5, -100, -300], [0.1, 0.1, 1.6, 1.6, 100, 300]))
x = r.x
g, _ = cmt9.model(fs, q["d1"] + x[0], q["d2"] + x[1], x[2], x[3], pars, x[4], x[5]); _, rr = cmt9.model(ff, q["d1"] + x[0], q["d2"] + x[1], x[2], x[3], pars, x[4], x[5])
print("%s при кольце из %s: нижняя плата d1 %+.0f d2 %+.0f Qx%.2f/%.2f X0 %.0f X1 %.0f | СКО S %.3f R %.3f" % (tag, ring_tag, x[0] * 1e3, x[1] * 1e3, x[2], x[3], x[4], x[5], np.sqrt(np.mean((g - gs) ** 2)), np.sqrt(np.mean(np.abs(rr / R - 1) ** 2))))
p = cmt9.perf((q["d1"] + x[0], q["d2"] + x[1], x[2], x[3], pars, x[4], x[5]))
print("  модель как есть:", line(p))
fq = np.arange(2.25, 2.90, 0.05)
for s in [float(v) for v in sys.argv[3:]]:
    a = (q["d1"] + s * x[0], q["d2"] + s * x[1], 1 + s * (x[2] - 1), 1 + s * (x[3] - 1), pars, z[2] + s * (x[4] - z[2]), z[3] + s * (x[5] - z[3]))
    p = cmt9.perf(a)
    print("  нижняя плата x%.2f (d1 %+.0f d2 %+.0f): %s" % (s, s * x[0] * 1e3, s * x[1] * 1e3, line(p)))
    print("       K ", " ".join("%5.2f" % v for v in np.interp(fq, cmt9.F, p["k"])))
    print("       КЭ", " ".join("%5.2f" % v for v in np.interp(fq, cmt9.F, p["e"])))
