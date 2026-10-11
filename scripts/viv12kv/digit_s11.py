# -*- coding: utf-8 -*-
"""Оцифровка кривых S11 статьи: рис. 11 (измерение — чёрная, расчёт — синяя пунктирная), рис. 5 (с PLA — красная, без — зелёная)."""
import numpy as np
from PIL import Image


def trace(png, mask_fn, x0px, x1px, f0, f1, y0px, y1px, d0, d1, excl=()):
    im = np.asarray(Image.open(png).convert("RGB")).astype(int)
    m = mask_fn(im[..., 0], im[..., 1], im[..., 2])
    H, W = m.shape
    for (a, b, c, d) in excl:            # прямоугольники-исключения (легенда, подписи)
        m[b:d, a:c] = False
    out = []
    for x in range(x0px + 4, x1px - 3):
        ys = np.nonzero(m[y0px + 3:y1px - 2, x])[0]
        if len(ys) == 0:
            continue
        y = np.median(ys) + y0px + 3
        f = f0 + (x - x0px) * (f1 - f0) / (x1px - x0px)
        s = d0 + (y - y0px) * (d1 - d0) / (y1px - y0px)
        out.append((f, s))
    return np.array(out)


P = r"C:\WORK\viv12kv\pages"
black = lambda r, g, b: (r < 70) & (g < 70) & (b < 70)
blue = lambda r, g, b: (b > 150) & (r < 110) & (g < 110)
red = lambda r, g, b: (r > 180) & (g < 90) & (b < 90)
green = lambda r, g, b: (g > 150) & (r < 140) & (b < 140)
# рис. 11: f 0 ГГц -> x 178, 4 ГГц -> x 1581; 0 дБ -> y 63, -50 дБ -> y 851; легенда x 1250..1620, y 712..835
meas = trace(P + r"\fig11.png", black, 178, 1581, 0.0, 4.0, 63, 851, 0.0, -50.0, excl=((1245, 705, 1625, 840),))
sim11 = trace(P + r"\fig11.png", blue, 178, 1581, 0.0, 4.0, 63, 851, 0.0, -50.0, excl=((1245, 705, 1625, 840),))
# рис. 5: 0 ГГц -> x 172, 3,5 ГГц -> x 1917; 0 дБ -> y 57, -30 дБ -> y 835; плашки-подписи исключить
pla = trace(P + r"\fig5.png", red, 172, 1917, 0.0, 3.5, 57, 835, 0.0, -30.0)
nopla = trace(P + r"\fig5.png", green, 172, 1917, 0.0, 3.5, 57, 835, 0.0, -30.0)
for nm, a in (("art_meas", meas), ("art_sim11", sim11), ("art_sim5_pla", pla), ("art_sim5_nopla", nopla)):
    np.savetxt(r"C:\WORK\viv12kv\%s.csv" % nm, a, fmt="%.4f", delimiter=",", header="f_GHz,S11_dB")
    sel = (a[:, 0] >= 0.34) & (a[:, 0] <= 4.2)
    s = a[sel, 1]
    g = 10 ** (s / 20)
    v = (1 + g) / (1 - g)
    print("%-15s точек %4d  f %.2f..%.2f  в 0,34-4,2: S11 max %.1f дБ (КСВН %.2f), средний КСВН %.2f, доля КСВН<=2 %.0f%%"
          % (nm, len(a), a[0, 0], a[-1, 0], s.max(), v.max(), v.mean(), 100 * (v <= 2).mean()))
