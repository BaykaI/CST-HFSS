# -*- coding: utf-8 -*-
"""Карта эллиптичности r(theta, phi) и усиления RHCP по npz: ffview.py <метка|метка_NNN> [f=2.45]"""
import sys
from pathlib import Path
import numpy as np

O = Path(r"C:\WORK\patch24\capfeed\out")
fn = O / (sys.argv[1] + ".npz")
if not fn.exists():
    fn = O / "runs" / (sys.argv[1] + ".npz")
d = np.load(fn)
fq = sys.argv[2] if len(sys.argv) > 2 else "2.45"
th, ph, ng = d["theta"], d["phi"], int(d["n_grid"])
Et, Ep, cal = d["Et_" + fq], d["Ep_" + fq], float(d["cal_" + fq])
ER = (Et + 1j * Ep) / np.sqrt(2)
EL = (Et - 1j * Ep) / np.sqrt(2)
r = (abs(ER) - abs(EL)) / (abs(ER) + abs(EL))
g = 10 * np.log10(cal * abs(ER) ** 2 + 1e-30)
T = sorted(set(th[:ng]))
P = sorted(set(ph[:ng]))
print("эллиптичность r, f =", fq, "; строки theta, столбцы phi")
print("th\\ph " + " ".join("%5d" % p for p in P))
for t in T:
    if t > 60:
        break
    row = []
    for p in P:
        k = np.where((th[:ng] == t) & (ph[:ng] == p))[0][0]
        row.append("%5.2f" % r[k])
    print("%5.1f " % t + " ".join(row))
print("усиление RHCP, дБи")
for t in T:
    if t > 90:
        break
    row = []
    for p in P:
        k = np.where((th[:ng] == t) & (ph[:ng] == p))[0][0]
        row.append("%5.1f" % g[k])
    print("%5.1f " % t + " ".join(row))
