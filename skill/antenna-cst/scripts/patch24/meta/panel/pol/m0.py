# -*- coding: utf-8 -*-
"""Гармоника m = 0 на конусе: E_theta (вертикальные токи) и E_phi (кольцевые токи) относительно основной R(-1); theta 30/45/60."""
import sys
import numpy as np
for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    th, ph = d["theta"], d["phi"]; ng = int(d["ng"]); fq = d["ff_freqs"]
    print(tag)
    for th0 in (30, 45, 60, 80):
        sel = (np.arange(len(th)) < ng) & (np.abs(th - th0) < 1e-6)
        p = np.radians(ph[sel])
        a, b = [], []
        for k in range(len(fq)):
            Et, Ep = d["Et"][k, sel], d["Ep"][k, sel]
            ER = (Et + 1j * Ep) / np.sqrt(2)
            R1 = abs(np.mean(ER * np.exp(1j * p)))
            a.append(20 * np.log10(abs(np.mean(Et)) / R1)); b.append(20 * np.log10(abs(np.mean(Ep)) / R1))
        print("  th%2d Et0: " % th0 + " ".join("%6.1f" % x for x in a) + "   | Ep0: " + " ".join("%6.1f" % x for x in b))
