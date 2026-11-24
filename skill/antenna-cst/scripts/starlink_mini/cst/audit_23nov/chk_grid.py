# -*- coding: utf-8 -*-
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
for tag in sys.argv[1:]:
    z, m = post.load(tag); f = z["f"]
    d = np.diff(f)
    reg = np.median(d)
    irr = np.where(np.abs(d - reg) > 1e-6)[0]
    print(tag, "точек", len(f), "обычный шаг %.6f; нерегулярные интервалы у частот:" % reg, [round(float(f[i + 1]), 5) for i in irr[::2]] if len(irr) else "нет", "(всего %d)" % len(irr))
    o, _ = post.analyze(tag)
    S = np.array([[post.g(z, i + 1, j + 1) for j in range(4)] for i in range(4)]).transpose(2, 0, 1)
    for f0 in (11.7, 14.25):
        i = int(np.argmin(abs(f - f0)))
        if abs(f[i] - f0) > 1e-6:
            print("   %.3f нет в сетке" % f0); continue
        # линейная интерполяция соседей на частоту f0 (сетка неравномерная)
        w = (f[i] - f[i - 1]) / (f[i + 1] - f[i - 1])
        Si = S[i - 1] * (1 - w) + S[i + 1] * w
        e = o["eR"]; ei = e[i - 1] * (1 - w) + e[i + 1] * w
        print("   отсчёт %.4f (соседи %.4f и %.4f): скачок e %.4f (e=%.4f), макс. по элементам S %.4f; КЭ_R %.4f при соседних %.4f и %.4f" % (
            f[i], f[i - 1], f[i + 1], e[i] - ei, e[i], np.abs(S[i] - Si).max(), o["KE_R"][i], o["KE_R"][i - 1], o["KE_R"][i + 1]))
