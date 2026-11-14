# -*- coding: utf-8 -*-
"""Импеданс, пересчитанный к центру щели (снята задержка коаксиала и линии, приближённо): zdeemb.py <npz> [tau_ns]"""
import sys

import numpy as np

d = np.load(sys.argv[1])
tau = float(sys.argv[2]) if len(sys.argv) > 2 else 0.85
f, s = d["f"], d["s11"]
g = s * np.exp(1j * 2 * np.pi * f * tau)
for q in np.arange(2.1, 2.81, 0.05):
    i = np.argmin(abs(f - q))
    z = 50 * (1 + g[i]) / (1 - g[i])
    print("  %.2f  |S11| %5.2f  КСВН %5.2f  Z(щель) %7.1f %+7.1fj" % (f[i], abs(s[i]), (1 + abs(s[i])) / (1 - abs(s[i])),
                                                                   z.real, z.imag))
