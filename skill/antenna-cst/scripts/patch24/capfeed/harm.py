# -*- coding: utf-8 -*-
"""Азимутальные гармоники E_R, E_L на конусе theta: harm.py <метка|метка_NNN> f theta1,theta2,..
Главная RHCP-волна даёт m = -1 в E_R (и в E_L от разницы E/H-плоскостей: m = -1 и +1);
вертикальный ток (монополь) - m = 0 в обеих компонентах."""
import sys
from pathlib import Path
import numpy as np

O = Path(r"C:\WORK\patch24\capfeed\out")
fn = O / (sys.argv[1] + ".npz")
if not fn.exists():
    fn = O / "runs" / (sys.argv[1] + ".npz")
d = np.load(fn)
fq = sys.argv[2]
th, ph, ng = d["theta"], d["phi"], int(d["n_grid"])
Et, Ep = d["Et_" + fq], d["Ep_" + fq]
ER = (Et + 1j * Ep) / np.sqrt(2)
EL = (Et - 1j * Ep) / np.sqrt(2)
k0 = np.where((th[:ng] == 0) & (ph[:ng] == 0))[0][0]
ref = abs(ER[k0])
for t in [float(x) for x in sys.argv[3].split(",")]:
    idx = np.where(th[:ng] == t)[0]
    p = np.radians(ph[:ng][idx])
    o = np.argsort(p)
    p, idx = p[o], idx[o]
    out = []
    for name, E in (("R", ER), ("L", EL)):
        c = {m: np.mean(E[idx] * np.exp(-1j * m * p)) / ref for m in (-3, -2, -1, 0, 1, 2, 3)}
        out.append(name + ": " + " ".join("m%+d %.3f" % (m, abs(v)) for m, v in c.items()))
    print("theta %4.1f  " % t + " | ".join(out))
print("E_theta / E_phi гармоники m=0, m=+-1, +-2")
for t in [float(x) for x in sys.argv[3].split(",")]:
    idx = np.where(th[:ng] == t)[0]
    p = np.radians(ph[:ng][idx])
    out = []
    for name, E in (("Et", Et), ("Ep", Ep)):
        c = {m: np.mean(E[idx] * np.exp(-1j * m * p)) / ref for m in (-2, -1, 0, 1, 2)}
        out.append(name + ": " + " ".join("m%+d %.3f<%4.0f" % (m, abs(v), np.degrees(np.angle(v))) for m, v in c.items()))
    print("theta %4.1f  " % t + " | ".join(out))
