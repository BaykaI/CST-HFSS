# -*- coding: utf-8 -*-
"""Карта эллиптичности r(theta, phi) на одной частоте: conemap.py <tag> <f>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

tag, fq = sys.argv[1], float(sys.argv[2])
z = np.load(pl.ROOT / "runs" / tag / "data.npz")
k = int(np.argmin(abs(z["ff_freqs"] - fq)))
ng = int(z["ng"])
th, ph = z["theta"][:ng], z["phi"][:ng]
r = pl.ellip(z["Et"][k][:ng], z["Ep"][k][:ng])
ER, EL = pl.circ(z["Et"][k][:ng], z["Ep"][k][:ng])
print("%s f=%.3f  r(theta) по phi" % (tag, z["ff_freqs"][k]))
phs = list(range(0, 360, 15))
print("th\\ph " + " ".join("%5d" % p for p in phs))
for t in range(0, 91, 5):
    row = []
    for p in phs:
        i = np.where((th == t) & (ph == p))[0][0]
        row.append("%5.2f" % r[i])
    print("%4d  " % t + " ".join(row))
# фаза E_L относительно E_R в зените не важна; покажем |E_L|/|E_R| и arg(E_L/E_R) при theta=45
print("theta=45: |EL/ER| и arg(EL/ER) по phi")
for p in range(0, 360, 30):
    i = np.where((th == 45) & (ph == p))[0][0]
    q = EL[i] / ER[i]
    print("  phi %3d  %.3f  %6.1f" % (p, abs(q), np.degrees(np.angle(q))))
