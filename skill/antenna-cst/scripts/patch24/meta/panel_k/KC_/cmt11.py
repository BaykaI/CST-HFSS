# -*- coding: utf-8 -*-
"""Модель: от подогнанного расчёта (вырожденный элемент) варьировать fr, |C|, сдвиги мод и смотреть прогноз."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
import cmt10
from cmt4 import band, line
F = np.arange(2.15, 2.9001, 0.001)
def ke(R):
    Ex = (1 + R) / np.sqrt(2); Ey = (1 - R) / np.sqrt(2)
    a = np.abs(Ex + 1j * Ey); b = np.abs(Ex - 1j * Ey)
    return (a - b) / (a + b)
def perf(x):
    g, R, _, _ = cmt10.model(F, x, False)
    k = (1 + g) / (1 - g); e = ke(R)
    w14, b14 = band(F, k <= 1.4); w2, b2 = band(F, k <= 2.0); wE, bE = band(F, e >= 0.7)
    sel = (F >= 2.4) & (F <= 2.5)
    return dict(w14=w14, b14=b14, w2=w2, wE=wE, bE=bE, kmax=k[sel].max(), e245=float(np.interp(2.45, F, e)), emin=float(e[(F >= 2.42) & (F <= 2.48)].min()))
if __name__ == "__main__":
    tag = sys.argv[1]
    x, eS, eR, a1, a2 = cmt10.fit(tag)
    print(tag, "модель как есть:", line(perf(x)))
    for dfr in (-0.05, 0.05, 0.10, 0.15, 0.20):
        y = x.copy(); y[2] += dfr
        print("  fr %+4.0f МГц:" % (dfr * 1e3), line(perf(y)))
    for sc in (0.7, 1.3, 1.6):
        y = x.copy(); y[0] *= sc; y[1] *= sc
        print("  |C| x%.1f:" % sc, line(perf(y)))
    for dd in ((-0.02, -0.02), (0.02, 0.02), (-0.03, 0.0), (-0.02, 0.02), (-0.04, 0.02)):
        y = x.copy(); y[4] += dd[0]; y[5] += dd[1]
        print("  сдвиги мод %+3.0f %+3.0f:" % (dd[0] * 1e3, dd[1] * 1e3), line(perf(y)))
    best = None
    for dfr in np.arange(-0.05, 0.26, 0.025):
        for sc in (1.0,):
            for d1 in np.arange(-0.06, 0.021, 0.01):
                for d2 in np.arange(-0.04, 0.041, 0.01):
                    y = x.copy(); y[2] += dfr; y[4] += d1; y[5] += d2
                    p = perf(y)
                    if p["e245"] >= 0.82 and p["wE"] >= 70 and p["kmax"] <= 1.32 and p["emin"] >= 0.7:
                        if best is None or p["w14"] > best[0]["w14"]:
                            best = (p, dfr, d1, d2)
    if best:
        print("  лучшее по сетке (fr %+.0f, d1 %+.0f, d2 %+.0f МГц):" % (best[1] * 1e3, best[2] * 1e3, best[3] * 1e3), line(best[0]))
