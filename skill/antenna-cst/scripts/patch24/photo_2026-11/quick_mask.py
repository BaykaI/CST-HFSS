# -*- coding: utf-8 -*-
"""Быстрая маска предмета по цвету для фото на столе (плата: насыщенные жёлто-зелёные тона; стол: серо-бежевый).
quick_mask.py <фото> <имя> -> <имя>_sat.png (карта признака), <имя>_m0.png (маска), <имя>_ov.jpg (наложение 1600 px)"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

src, name = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
a = np.asarray(im).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
mx, mn = a.max(-1), a.min(-1)
sat = (mx - mn) / np.maximum(mx, 1)
yb = ((r + g) / 2 - b) / 255.0                       # жёлто-синяя ось: у платы и золота большая, у стола малая
feat = ndi.gaussian_filter(yb, 2.0)
thr = float(sys.argv[3]) if len(sys.argv) > 3 else 0.16
m = feat > thr
m = ndi.binary_closing(m, iterations=6)
m = ndi.binary_opening(m, iterations=3)
lab, n = ndi.label(m)
if n:
    sizes = ndi.sum(m, lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
m = ndi.binary_fill_holes(m)
Image.fromarray((np.clip(feat * 2.5, 0, 1) * 255).astype(np.uint8)).resize((1600, 1200)).save("%s_feat.jpg" % name, quality=85)
Image.fromarray((m * 255).astype(np.uint8)).save("%s_m0.png" % name)
ov = a.copy()
ov[~m] = ov[~m] * 0.35 + np.array([200, 0, 200], np.float32) * 0.65
Image.fromarray(ov.astype(np.uint8)).resize((1600, 1200), Image.LANCZOS).save("%s_ov.jpg" % name, quality=88)
ys, xs = np.nonzero(m)
print(name, "порог", thr, "площадь %.1f %%" % (100 * m.mean()), "габарит x %d-%d, y %d-%d" % (xs.min(), xs.max(), ys.min(), ys.max()))
