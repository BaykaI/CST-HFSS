# -*- coding: utf-8 -*-
"""Разложение кросс-поляризации q = E_L/E_R на кольце theta по гармоникам phi:
q(phi) = sum c_m exp(j m phi).  m=0 - неравенство ДН E/H-плоскостей (кольцо),
m=1 - вертикальный ток (штырь, поверхностная волна), m=2 - остаток КП в зените.
   harm.py <tag> [theta=45]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

tag = sys.argv[1]
t0 = float(sys.argv[2]) if len(sys.argv) > 2 else 45
z = np.load(pl.ROOT / "runs" / tag / "data.npz")
ng = int(z["ng"])
th, ph = z["theta"][:ng], z["phi"][:ng]
sel = th == t0
print("%s theta=%g: |c_m| гармоник E_L/E_R, min r кольца" % (tag, t0))
print("   f     m=-2  m=-1   m=0   m=1   m=2   m=3  | r_min  r_bs")
for k, f in enumerate(z["ff_freqs"]):
    ER, EL = pl.circ(z["Et"][k][:ng], z["Ep"][k][:ng])
    q = (EL / ER)[sel]
    p = np.radians(ph[sel])
    c = {m: np.mean(q * np.exp(-1j * m * p)) for m in range(-2, 4)}
    r = pl.ellip(z["Et"][k][:ng], z["Ep"][k][:ng])
    print("  %.3f " % f + " ".join("%5.3f" % abs(c[m]) for m in range(-2, 4)) +
          "  | %.3f  %.3f" % (r[sel].min(), r[0]))
