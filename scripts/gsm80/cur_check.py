# -*- coding: utf-8 -*-
"""Проверка восстановленного тока I(x): амплитуда/фаза по оси, вклад сторон контура, обе конвенции знака."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl

tag = sys.argv[1]
d = gl.ROOT / "runs" / tag
cj = json.load(open(d / "current.json"))
for f, c in cj.items():
    x = np.array(c["x"]); I = np.array(c["Ire"]) + 1j * np.array(c["Iim"])
    i0 = np.argmax(np.abs(I))
    print("f=%s  макс |I| %.4g при x=%.1f" % (f, abs(I[i0]), x[i0]))
    for xv in (-8, -3, 0, 5, 15, 30, 45, 55, 60, 63, 66, 70, 80, 90, 100, 110, 118, 121, 125, 130):
        j = np.argmin(np.abs(x - xv))
        print("   x=%6.1f |I|=%.4f  фаза %+7.1f°" % (x[j], abs(I[j]) / abs(I[i0]), np.degrees(np.angle(I[j] / I[i0]))))
    k = 2 * np.pi * float(f) / 299.792458
    for lo, hi in ((0, 121.06), (-10, 131)):
        ok = (x >= lo) & (x <= hi)
        for sg in (+1, -1):
            g = lambda el: abs(np.trapezoid(I[ok] * np.exp(sg * 1j * k * x[ok] * np.sin(np.radians(el))), x[ok])) ** 2 * np.cos(np.radians(el)) ** 2
            print("   x %g..%g знак %+d: наклон %+.2f дБ" % (lo, hi, sg, 10 * np.log10(g(20) / g(-20))))
