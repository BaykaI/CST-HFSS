# -*- coding: utf-8 -*-
"""Js из scan_eval (копия формулы) для имеющихся прогонов под углом: вклад неограниченного штрафа за AR в дБ."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
R = r"C:\WORK\starlink_mini\cst\results"
for best, tags in (("best3.json", ["s3_t55_p090", "s3_t55_p030", "s3_t55_p000"]), ("best4.json", ["s4_t55_p090", "s4_t55_p000", "s4_t45_p090"])):
    net = [tuple(x) for x in json.load(open(os.path.join(R, best), encoding="utf-8"))["net"]]
    for tag in tags:
        o, m = post.analyze(tag, net=net)
        f = o["f"]; rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
        sR, sL = post.vs(o["eR"])[rx].max(), post.vs(o["eL"])[tx].max()
        aR, aL = o["AR_R"][rx].max(), o["AR_L"][tx].max()
        kpart = 1.5 * max(sR, sL) / 2.0
        apart = 0.1 * (max(0, aR - 3.74) + max(0, aL - 3.74))
        # тот же штраф при ограничении AR 20 дБ и по соседнему отсчёту (чувствительность к сетке частот)
        i = np.where(tx)[0][o["AR_L"][tx].argmax()]
        nb = max(o["AR_L"][i - 1], o["AR_L"][i + 1])
        # прореживание сетки частот вдвое со сдвигом 0 и 1
        alt = [o["AR_L"][np.where(tx)[0][k::2]].max() for k in (0, 1)]
        print("%-12s K скан %.3f/%.3f, AR макс %.2f/%.2f дБ -> Jс = %.3f (K-часть %.3f + AR-часть %.3f); AR_L макс на %.3f ГГц, соседние отсчёты до %.1f дБ; при сетке 10 МГц: %.1f или %.1f дБ -> AR-часть %.2f или %.2f" % (
            tag, sR, sL, aR, aL, kpart + apart, kpart, apart, f[i], nb, alt[0], alt[1],
            0.1 * (max(0, aR - 3.74) + max(0, alt[0] - 3.74)), 0.1 * (max(0, aR - 3.74) + max(0, alt[1] - 3.74))))
