# -*- coding: utf-8 -*-
"""Разложение поля на конусе theta = const по азимутальным гармоникам e^{jn phi}.
Для КП-источника из двух ортогональных мод: E_R ~ n = -1 (основная), в E_L:
  n = -1 - неравенство E/H плоскостей (f_E - f_H), n = +1 - ошибка КП на оси (обратное вращение),
  n = 0 - вертикальные токи (штырь, закоротка, края земли), |n| = 2 - несимметрия.
  harm.py tag [theta=45]"""
import sys
import numpy as np

tag = sys.argv[1]
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 45.0
d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
th, ph, ng = d["theta"].astype(float), d["phi"].astype(float), int(d["ng"])
sel = np.where(th[:ng] == t0)[0]
sel = sel[np.argsort(ph[sel])]
phr = np.radians(ph[sel])
sel0 = np.where(th[:ng] == 0)[0][0]
print("%s, theta = %g: гармоники |E_R|, |E_L| (доли |E_R(n=-1)|); в скобках дБ" % (tag, t0))
for k, fq in enumerate(d["ff_freqs"]):
    Et, Ep = d["Et"][k][sel], d["Ep"][k][sel]
    ER = (Et + 1j * Ep) / np.sqrt(2)
    EL = (Et - 1j * Ep) / np.sqrt(2)
    def hn(E, n):
        return np.mean(E * np.exp(-1j * n * phr))
    ref = abs(hn(ER, -1))
    rs = {n: abs(hn(ER, n)) / ref for n in (-2, -1, 0, 1, 2)}
    ls = {n: abs(hn(EL, n)) / ref for n in (-2, -1, 0, 1, 2)}
    # ось
    e0t, e0p = d["Et"][k][sel0], d["Ep"][k][sel0]
    a = abs(e0t + 1j * e0p); b = abs(e0t - 1j * e0p)
    print("  %.3f  E_R: n-2 %.2f n0 %.2f n+1 %.2f n+2 %.2f | E_L: n-1(E/H) %.2f  n+1(ось) %.2f  n0(верт.) %.2f  n-2 %.2f n+2 %.2f | ось EL/ER %.2f" % (
        fq, rs[-2], rs[0], rs[1], rs[2], ls[-1], ls[1], ls[0], ls[-2], ls[2], b / a))
