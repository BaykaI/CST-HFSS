# -*- coding: utf-8 -*-
"""Азимутальные гармоники поля на конусе theta = 45 (и 30, 60).  harm.py tag ...
Правая основная: E_R ~ e^{-j phi} (m = -1). Перекрёстная E_L:
  m = +1 - ошибка КП на оси (левая составляющая главного луча),
  m = -1 - несовпадение диаграмм E и H плоскостей (осесимметричная потеря КП в конусе),
  m =  0 - монопольное (вертикальные токи: штырь, закоротка) или кольцевое излучение,
  m = +-2, +-3 - прочее (квадратная форма, асимметрия питания).
Печатается |L_m|/|R_-1| и |R_m|/|R_-1| в дБ."""
import sys
import numpy as np

M = range(-3, 4)
for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    th, ph = d["theta"], d["phi"]
    ng = int(d["ng"])
    fq = d["ff_freqs"]
    print("=" * 110)
    print(tag)
    for th0 in (45,):
        sel = (np.arange(len(th)) < ng) & (np.abs(th - th0) < 1e-6)
        p = np.radians(ph[sel])
        print("  theta %d, f: " % th0 + " ".join("%6.3f" % x for x in fq))
        Lm = {m: [] for m in M}
        Rm = {m: [] for m in M}
        ke = []
        for k in range(len(fq)):
            Et, Ep = d["Et"][k, sel], d["Ep"][k, sel]
            ER, EL = (Et + 1j * Ep) / np.sqrt(2), (Et - 1j * Ep) / np.sqrt(2)
            r = (np.abs(ER) - np.abs(EL)) / (np.abs(ER) + np.abs(EL))
            ke.append(r.min())
            for m in M:
                Rm[m].append(np.mean(ER * np.exp(-1j * m * p)))
                Lm[m].append(np.mean(EL * np.exp(-1j * m * p)))
        R1 = np.array(Rm[-1])
        for m in M:
            print("   L%+d   : " % m + " ".join("%6.1f" % (20 * np.log10(abs(x) / abs(y) + 1e-12)) for x, y in zip(Lm[m], R1)))
        for m in M:
            if m == -1:
                continue
            print("   R%+d   : " % m + " ".join("%6.1f" % (20 * np.log10(abs(x) / abs(y) + 1e-12)) for x, y in zip(Rm[m], R1)))
        print("   КЭмин : " + " ".join("%6.2f" % x for x in ke))
