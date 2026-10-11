# -*- coding: utf-8 -*-
"""Оцифровка жёлтой кривой со снимков экрана Планар (1.png-3.png: 1,8-5,8 ГГц; КСВ*.png: 1,4-3,4 ГГц)."""
import numpy as np
from PIL import Image
from pathlib import Path
M = Path(r"C:\WORK\prod\viv24\in\meas")
def dig(p, f0, f1):
    a = np.array(Image.open(p).convert("RGB")).astype(int)
    sub = a[83:975, 71:1755]
    yel = (sub[..., 0] > 180) & (sub[..., 1] > 180) & (sub[..., 2] < 90)
    f, v = [], []
    for j in range(sub.shape[1]):
        r = np.nonzero(yel[:, j])[0]
        if len(r):
            y = r.mean() + 83
            f.append(f0 + (j + 71 - 70) * (f1 - f0) / (1755 - 70)); v.append(1.9 - (y - 82) * 1.0 / (975 - 82))
    return np.array(f), np.array(v)
for n, f0, f1 in (("1.png", 1.8, 5.8), ("2.png", 1.8, 5.8), ("3.png", 1.8, 5.8), ("КСВ.png", 1.4, 3.4), ("КСВ2.png", 1.4, 3.4)):
    f, v = dig(M / n, f0, f1)
    m = (f >= 2.3) & (f <= 2.5)
    out = "%-9s 2,3-2,5: %.2f..%.2f; 2,3/2,4/2,5: %s" % (n, v[m].min(), v[m].max(), " / ".join("%.2f" % np.interp(x, f, v) for x in (2.3, 2.4, 2.5)))
    if f1 > 4:
        for lo, hi in ((3.4, 3.6), (3.6, 3.7), (3.7, 5.8)):
            mm = (f >= lo) & (f <= hi); out += "; %g-%g: %.2f..%.2f" % (lo, hi, v[mm].min(), v[mm].max())
        clip = f[v > 1.89]; out += "; >1,89 в %.2f-%.2f" % (clip[clip > 2.5].min(), clip[clip > 2.5].max())
    print(out)
