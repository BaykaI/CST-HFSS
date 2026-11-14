# -*- coding: utf-8 -*-
"""Разложение E_R, E_L на азимутальные гармоники e^{jn phi} на theta = 15/30/45 (нормировка на |E_R| в зените).
n = 0 в E_R и E_L с одинаковым знаком - вертикальный ток (штырь, "монопольные" моды), n = -1 в E_R - основной луч ПКП,
n = +1 в E_L - паразитная ЛКП от неравенства E/H-диаграмм и неидеальной КП в зените.
  harm.py <файл.npz> f=2.45 ..."""
import sys

import numpy as np

d = np.load(sys.argv[1])
fq = [float(a.split("=")[1]) for a in sys.argv[2:] if a.startswith("f=")] or [2.45]
th, ph, freqs = d["theta"], d["phi"], d["freqs"]
for q in fq:
    i = int(np.argmin(abs(freqs - q)))
    Et, Ep = d["Et"][i], d["Ep"][i]
    Er = (Et + 1j * Ep) / np.sqrt(2)
    El = (Et - 1j * Ep) / np.sqrt(2)
    k0 = np.where((th == 0) & (ph == 0))[0][0]
    n0 = abs(Er[k0])
    print("f = %.3f" % freqs[i])
    for t in (15, 30, 45):
        sel = np.where(th == t)[0]
        sel = sel[np.argsort(ph[sel])]
        p = np.radians(ph[sel])
        out = []
        for name, E in (("R", Er[sel]), ("L", El[sel])):
            h = {n: np.mean(E * np.exp(-1j * n * p)) / n0 for n in (-2, -1, 0, 1, 2)}
            out.append(name + ": " + " ".join("n=%+d %.3f" % (n, abs(v)) for n, v in h.items()))
        # фаза n=0 в R и L (одинаковая - E_theta, противоположная - E_phi)
        h0r = np.mean(Er[sel]) / n0
        h0l = np.mean(El[sel]) / n0
        print("  th=%2d  %s | %s | фаза(L0/R0) %.0f°" % (t, out[0], out[1], np.degrees(np.angle(h0l / h0r))))
