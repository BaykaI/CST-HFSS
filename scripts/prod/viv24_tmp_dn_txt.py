# -*- coding: utf-8 -*-
import numpy as np
for fn in (r"C:\WORK\prod\viv24\in\VivaldiDN.txt", r"C:\WORK\prod\viv24\in\python\data\RP.txt", r"C:\WORK\prod\viv24\in\python\data\RP45deg.txt"):
    d = np.loadtxt(fn, skiprows=2)
    a, e, g = d[:, 0], d[:, 1], d[:, 2]
    print(fn.split("\\")[-1], "rows", len(d), "col0", a.min(), a.max(), "col1", e.min(), e.max())
    i = np.argmax(g)
    print("  max Grlz %.2f at col0=%g col1=%g ; min %.2f" % (g[i], a[i], e[i], g.min()))
    # линейно усреднённое усиление по сфере (Ludwig-2 az/el: элемент телесного угла ~ cos(el))
    w = np.cos(np.radians(e))
    print("  среднее по сфере 10^(G/10)*cos(el): %.3f" % (np.sum(10 ** (g / 10) * w) / np.sum(w)))
    for (aa, ee) in ((0, 0), (90, 0), (-90, 0), (180, 0), (0, 90), (0, -90)):
        m = (abs(a - aa) < 0.01) & (abs(e - ee) < 0.01)
        if m.any():
            print("   (%g,%g): %.2f" % (aa, ee, g[m][0]))
