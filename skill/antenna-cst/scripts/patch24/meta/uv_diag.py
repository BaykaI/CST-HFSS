# -*- coding: utf-8 -*-
"""uv_diag.py <тег>...: разложение поля в зените по диагоналям патча d1=(1,1), d2=(1,-1): |E_d2/E_d1| и разность фаз
на частотах дальнего поля. Круговая поляризация требует отношения 1 и разности фаз +-90 градусов."""
import sys
import numpy as np
for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag, allow_pickle=True)
    th, ph = d["theta"], d["phi"]
    i = np.where(th == 0)[0]
    j = i[np.argmin(np.abs(ph[i]))]
    p0 = np.deg2rad(ph[j])
    Et, Ep = d["Et"][:, j], d["Ep"][:, j]
    Ex = Et * np.cos(p0) - Ep * np.sin(p0)
    Ey = Et * np.sin(p0) + Ep * np.cos(p0)
    E1, E2 = (Ex + Ey) / np.sqrt(2), (Ex - Ey) / np.sqrt(2)
    R = E2 / E1
    ER = (Ex + 1j * Ey) / np.sqrt(2); EL = (Ex - 1j * Ey) / np.sqrt(2)
    a, b = np.abs(ER), np.abs(EL)
    ke = (np.maximum(a, b) - np.minimum(a, b)) / (a + b)
    print(tag)
    print("  f      ", " ".join("%6.0f" % (q * 1e3 if q < 100 else q) for q in d["ff_freqs"]))
    print("  |d2/d1|", " ".join("%6.2f" % v for v in np.abs(R)))
    print("  фаза   ", " ".join("%6.0f" % v for v in np.rad2deg(np.angle(R))))
    print("  КЭ     ", " ".join("%6.2f" % v for v in ke))
    print("  |d1|,дБ", " ".join("%6.1f" % v for v in 20 * np.log10(np.abs(E1) / np.abs(E1).max())))
    print("  |d2|,дБ", " ".join("%6.1f" % v for v in 20 * np.log10(np.abs(E2) / np.abs(E1).max())))
