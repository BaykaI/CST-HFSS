# -*- coding: utf-8 -*-
"""Диагностика вариантов: резонансы, K_стU, КЭ на оси, наклон эллипса.  diag.py tag1 tag2 ..."""
import sys
import numpy as np
for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag); f = d["f"]; s = d["s11"]
    z = 50 * (1 + s) / (1 - s); g = np.abs(s); k = (1 + g) / (1 - np.minimum(g, 0.999))
    mins = [(f[i], k[i]) for i in range(1, len(f) - 1) if k[i] < k[i - 1] and k[i] <= k[i + 1]]
    rz = [(f[i], z.real[i]) for i in range(1, len(f) - 1) if z.real[i] > z.real[i - 1] and z.real[i] >= z.real[i + 1] and z.real[i] > 20]
    fa = d["probe_0_0_f"]; ra = d["probe_0_0_r"]; ib = int(np.argmax(ra))
    cone = None
    for kk in d.files:
        if kk.startswith("probe_") and kk.endswith("_r"):
            fk = d[kk[:-2] + "_f"]; rr = np.interp(fa, fk, d[kk]); cone = rr if cone is None else np.minimum(cone, rr)
    th, ph, Et, Ep, ffq = d["theta"], d["phi"], d["Et"], d["Ep"], d["ff_freqs"]
    i0 = int(np.argmin(np.abs(th) + np.abs(ph) / 1000))
    tl = []
    for kk, fq in enumerate(ffq):
        ex, ey = Et[kk, i0], Ep[kk, i0]
        tl.append("%+.0f" % (0.5 * np.degrees(np.arctan2(2 * np.real(ex * np.conj(ey)), abs(ex) ** 2 - abs(ey) ** 2))))
    print("%-15s мин K: %s | макс Re Z: %s | КЭ ось макс %.2f на %.3f" % (tag, ", ".join("%.3f:%.2f" % m for m in mins), ", ".join("%.3f:%.0f" % m for m in rz), ra[ib], fa[ib]))
    qq = np.arange(2.2, 2.71, 0.05)
    print("   f        : %s" % " ".join("%.2f" % q for q in qq))
    print("   K        : %s" % " ".join("%4.2f" % np.interp(q, f, k) for q in qq))
    print("   КЭ ось   : %s" % " ".join("%4.2f" % np.interp(q, fa, ra) for q in qq))
    print("   КЭ конус : %s" % " ".join("%4.2f" % np.interp(q, fa, cone) for q in qq))
    print("   наклон на %s: %s" % (" ".join("%.3f" % q for q in ffq), " ".join(tl)))
