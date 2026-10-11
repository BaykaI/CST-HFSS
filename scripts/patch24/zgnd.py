# -*- coding: utf-8 -*-
"""Входной импеданс, пересчитанный из плоскости порта в плоскость земли
(снятие отрезка коаксиала Lcx с PTFE).   zgnd.py <tag> [...]"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

for tag in sys.argv[1:]:
    d = pl.ROOT / "runs" / tag
    m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    z = np.load(d / "data.npz")
    f, s = z["f"], z["s11"]
    Z0 = list((m.get("zline") or {"x": 48.76}).values())[0]
    Lcx = m["params"]["Lcx"]
    zp = 50 * (1 + s) / (1 - s)          # S нормирован к 50 Ом
    bl = 2 * np.pi * f * 1e9 * np.sqrt(2.1) * Lcx * 1e-3 / 299792458.0
    t = np.tan(bl)
    zg = Z0 * (zp - 1j * Z0 * t) / (Z0 - 1j * zp * t)
    print("== %s (Z0 линии %.2f, Lcx %.1f)" % (tag, Z0, Lcx))
    for fc in np.arange(2.30, 2.61, 0.025):
        i = np.argmin(abs(f - fc))
        g = abs(s[i])
        print("  %.3f  Zport %6.1f%+6.1fj   Zgnd %6.1f%+6.1fj   VSWR %.2f" % (
            f[i], zp[i].real, zp[i].imag, zg[i].real, zg[i].imag, (1 + g) / (1 - g)))
