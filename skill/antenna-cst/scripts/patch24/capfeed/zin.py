# -*- coding: utf-8 -*-
"""Печать входного импеданса / КСВН по npz прогона:
  zin.py <метка | метка_NNN> [шаг МГц] [f1] [f2]"""
import sys
from pathlib import Path
import numpy as np

O = Path(r"C:\WORK\patch24\capfeed\out")
fn = O / (sys.argv[1] + ".npz")
if not fn.exists():
    fn = O / "runs" / (sys.argv[1] + ".npz")
d = np.load(fn)
step = float(sys.argv[2]) if len(sys.argv) > 2 else 25
f1 = float(sys.argv[3]) if len(sys.argv) > 3 else 2.2
f2 = float(sys.argv[4]) if len(sys.argv) > 4 else 2.71
f, s, s50 = d["f"], d["s11"], d["s11_50"]
z = 50 * (1 + s50) / (1 - s50)
# де-эмбеддинг отрезка коаксиала L_cx (PTFE 2.1, Z0 из порта ~48.7): импеданс на уровне земли z = 0
Lcx = float(sys.argv[5]) if len(sys.argv) > 5 else 20.0
Z0 = 48.76
beta = 2 * np.pi * f * 1e9 * np.sqrt(2.1) / 299792458.0 * 1e-3
g0 = s * np.exp(2j * beta * Lcx)
za = Z0 * (1 + g0) / (1 - g0)
for fq in np.arange(f1, f2, step / 1000):
    k = int(np.argmin(abs(f - fq)))
    g = abs(s50[k])
    print("%.3f  Zпорт = %6.1f %+6.1fj  Zземля = %6.1f %+6.1fj  |S11| %6.1f дБ  КСВН %.3f" % (f[k], z[k].real, z[k].imag, za[k].real, za[k].imag, 20 * np.log10(g), (1 + g) / (1 - g)))
