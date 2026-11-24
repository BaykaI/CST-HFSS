# -*- coding: utf-8 -*-
"""КЭ в конусе theta = 45: по phi на частотах дальнего поля; отношение |E_theta|/|E_phi| в главных плоскостях."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from deemb import load  # noqa: E402
for tag in sys.argv[1:]:
    d = load(tag)
    th, ph, Et, Ep, ffq, ng = d["theta"], d["phi"], d["Et"], d["Ep"], d["ff_freqs"], int(d["ng"])
    sel = (np.arange(len(th)) < ng) & (th == 45)
    phs = ph[sel]
    print(tag)
    for k, fq in enumerate(ffq):
        if fq not in (2.40, 2.45, 2.50):
            continue
        et, ep = Et[k, sel], Ep[k, sel]
        er, el = (et + 1j * ep) / np.sqrt(2), (et - 1j * ep) / np.sqrt(2)
        ke = (abs(er) - abs(el)) / (abs(er) + abs(el))
        i0 = int(np.argmin(np.abs(th) + np.abs(ph) / 1000))
        e0 = np.sqrt(abs(Et[k, i0]) ** 2 + abs(Ep[k, i0]) ** 2)
        lvl = 20 * np.log10(abs(er) / e0)
        print("  %.3f КЭ45 мин %.2f сред %.2f | по phi 0..315/45: %s | E_R(45)/E(0) дБ: %s" % (
            fq, ke.min(), ke.mean(), " ".join("%.2f" % ke[np.argmin(abs(phs - p))] for p in range(0, 360, 45)),
            " ".join("%.1f" % lvl[np.argmin(abs(phs - p))] for p in range(0, 360, 45))))
