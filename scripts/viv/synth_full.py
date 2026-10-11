# -*- coding: utf-8 -*-
"""Фазовый синтез через полную сетевую модель (состояния ФВ, ЛЗ квадрантов, переотражения), мелкая сетка.
Σ: УБЛ и G; Δaz/Δel: глубина нуля в направлении луча."""
import math, os, sys
import numpy as np
sys.argv = [sys.argv[0], "ph"]
exec(open(r"C:\WORK\viv\synth_check.py", encoding="utf-8").read().split("rng = np.random")[0])
X = np.load(r"C:\WORK\viv\work\synth_ph%s.npz" % os.environ.get("SYNTH_TAG", ""))
for b in ((0, 0), (30, 0), (30, 90), (30, 45)):
    rows = []
    for use in (0, 1):
        sm.EXTRA.clear()
        if use:
            sm.EXTRA[b] = np.exp(1j * X["%d_%d" % b][:64])
        m, ma, uu, vv, t = sm.steer(*b)
        r = []
        for k in range(3):
            aS = sm.network(m, ma, sm.Q["sum"], k)[0]
            s, g = sll(aS, k)
            GS, U, Vv = pat(aS, k)
            i = np.argmax(GS)
            nl = []
            for key in ("az", "el"):
                aD = sm.network(m, ma, sm.Q[key], k)[0]
                GD = pat(aD, k)[0]
                nl.append(10 * np.log10(GD[i] / GD.max()))
            r.append((s, g, nl))
        rows.append(r)
    print("луч %-8s УБЛ %s -> %s | ΔG %s | нули Δ az/el: %s -> %s" % (
        b, " ".join("%5.1f" % x[0] for x in rows[0]), " ".join("%5.1f" % x[0] for x in rows[1]),
        " ".join("%+.2f" % (y[1] - x[1]) for x, y in zip(*rows)),
        " ".join("%.0f/%.0f" % tuple(x[2]) for x in rows[0]), " ".join("%.0f/%.0f" % tuple(x[2]) for x in rows[1])), flush=True)
