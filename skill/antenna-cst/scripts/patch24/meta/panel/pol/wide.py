# -*- coding: utf-8 -*-
"""Широкая полоса 2,0-2,9: K_стU, Re Z, Im Z, КЭ на оси и по 8 направлениям конуса (по зондам).  wide.py tag ..."""
import sys
import numpy as np

for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    f, s = d["f"], d["s11"]
    z = 50 * (1 + s) / (1 - s)
    g = np.abs(s)
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    fa = d["probe_0_0_f"]
    qq = np.arange(2.00, 2.901, 0.05)
    print("=" * 110)
    print(tag)
    print("  f      : " + " ".join("%5.2f" % q for q in qq))
    print("  K      : " + " ".join("%5.2f" % np.interp(q, f, k) for q in qq))
    print("  Re Z   : " + " ".join("%5.0f" % np.interp(q, f, z.real) for q in qq))
    print("  Im Z   : " + " ".join("%+5.0f" % np.interp(q, f, z.imag) for q in qq))
    print("  КЭ 0   : " + " ".join("%5.2f" % np.interp(q, fa, d["probe_0_0_r"]) for q in qq))
    for ph in (0, 45, 90, 135, 180, 225, 270, 315):
        key = "probe_45_%d" % ph
        print("  КЭ45/%3d: " % ph + " ".join("%5.2f" % np.interp(q, d[key + "_f"], d[key + "_r"]) for q in qq))
