# -*- coding: utf-8 -*-
"""Прогноз по модели для прямоугольного кольца a x b (a вдоль d1, rot 45, a + b = 50) линейной экстраполяцией параметров."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, explore
A = json.load(open("fit_asym.json"))
tags = {22: "K4_r45_22x27_g24", 23: "K4_r45_23x26_g24", 25: "K1_a25_g24", 26: "K4_r45_26x23_g24", 27: "K4_r45_27x22_g24"}
keys = ["K1", "K1i", "K2", "K2i", "fr1", "fr2", "Qr1", "Qr2", "Bre", "Bim", "B2re", "B2im"]
aa = np.array(sorted(tags))
co = {k: np.polyfit(aa - 25, [A[tags[a]][k] for a in aa], 1) for k in keys}
for k in keys:
    print("%5s: %s  лин.: %.3f %+.4f*(a-25)" % (k, " ".join("%7.3f" % A[tags[a]][k] for a in aa), co[k][1], co[k][0]))
base = A["K1_a25_g24"]
for a in (22, 25, 27, 28, 29, 30, 31, 32):
    p = dict(base)
    for k in keys:
        p[k] = float(np.polyval(co[k], a - 25))
    explore.summ(p, "кольцо %dx%d (экстраполяция)" % (a, 50 - a))
