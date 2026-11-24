# -*- coding: utf-8 -*-
"""Фрагмент из 7 элементов XD (временной решатель): направление вращения по ДН CST для входа, названного R (sR = -1)."""
import json, math, sys
import numpy as np
d = r"C:\WORK\starlink_mini\cst\arr\a7_xd"
info = json.load(open(d + r"\info.json", encoding="utf-8"))
print("возбуждение:", {k: info["A"][k] for k in ("pol", "sR", "th0", "ph0", "fref")})
post_js = json.load(open(d + r"\post.json", encoding="utf-8"))
for nm, c in post_js.get("cuts", {}).items():
    print(nm, "пик:", c.get("peak"), "КПД", c.get("rad"), c.get("tot"))
for nm in ("cut_ff11700.txt", "cut_ff14250.txt"):
    L = [x.strip() for x in open(d + "\\" + nm, errors="replace")]
    arr = np.array([[float(v.replace(",", ".")) for v in x.split()] for x in L[2:] if x])
    th = np.arange(-90, 90.01, 0.5)
    n = len(th)
    Et, Ep = arr[:, 0] + 1j * arr[:, 1], arr[:, 2] + 1j * arr[:, 3]
    ER, EL = (Et + 1j * Ep) / math.sqrt(2), (Et - 1j * Ep) / math.sqrt(2)
    i0 = int(np.argmin(abs(th)))            # θ = 0 в первом сечении
    for i in (i0, i0 + n):
        print("  %s θ=0 (сечение %d): |E_R| %.4f |E_L| %.4f -> %s, КЭ %.3f; Im(Eθ* Eφ) = %+.4f" % (
            nm, 1 if i < n else 2, abs(ER[i]), abs(EL[i]), "правая" if abs(ER[i]) > abs(EL[i]) else "левая",
            abs(abs(ER[i]) - abs(EL[i])) / (abs(ER[i]) + abs(EL[i])), np.imag(np.conj(Et[i]) * Ep[i])))
