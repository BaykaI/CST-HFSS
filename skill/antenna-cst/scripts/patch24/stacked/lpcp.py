# -*- coding: utf-8 -*-
"""Предельная эллиптичность излучателя при идеальной квадратуре.

Из диаграммы линейно поляризованного (по x) патча E_x(th, ph) строится y-поляризованная
поворотом на 90 град по phi, и правая круговая E = E_x - j E_y (в зените x - j y - правая).
Показывает, что даёт само соотношение E- и H-плоскостей (амплитуда и фаза) без ошибок питания.
  lpcp.py <файл.npz> [...]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core

for fn in sys.argv[1:]:
    d = np.load(fn)
    th, ph = d["theta"], d["phi"]
    sh = int(round(90 / (ph[1] - ph[0])))
    print(fn)
    for i, fq in enumerate(d["freqs"]):
        Et, Ep = d["Et"][i], d["Ep"][i]
        # E_y(th, ph) = E_x(th, ph - 90): сдвиг массива по phi
        Ety = np.roll(Et, sh, axis=1)
        Epy = np.roll(Ep, sh, axis=1)
        ER, EL = core.cp_parts(Et - 1j * Ety, Ep - 1j * Epy)
        r = (abs(ER) - abs(EL)) / (abs(ER) + abs(EL))
        cone = th <= 45
        # E- и H-плоскость (нормировка на зенит)
        k45 = int(np.argmin(abs(th - 45)))
        i90 = int(np.argmin(abs(ph - 90)))
        FE = Et[:, 0] / Et[0, 0]
        FH = Ep[:, i90] / Ep[0, i90]
        print("  f=%.3f  r_min(конус) %.3f  r(45) по phi min %.3f | 45 град: |FE| %.2f дБ |FH| %.2f дБ, фаза FE-FH %+.0f"
              % (fq, r[cone].min(), r[k45].min(), 20 * np.log10(abs(FE[k45])), 20 * np.log10(abs(FH[k45])),
                 np.degrees(np.angle(FE[k45] / FH[k45]))))
        print("     th:", " ".join("%d:%+.1f/%+.1f/%+.0f" % (th[k], 20 * np.log10(abs(FE[k])), 20 * np.log10(abs(FH[k])),
                                                        np.degrees(np.angle(FE[k] / FH[k]))) for k in range(0, len(th), 2)))
