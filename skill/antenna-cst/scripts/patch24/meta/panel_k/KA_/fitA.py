# -*- coding: utf-8 -*-
"""Подгонка своих расчётов с тремя платами: кольцо из ring25g22 (связь и частота свободны в узких пределах), петля свободна,
моды патча свободны. Показывает фактические сдвиги мод относительно K8_base."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2, pred8
V = pred8.V
for tag in sys.argv[1:]:
    d = crm.load(tag)
    L = d["m"]["params"]["top2"]["am"]
    best = None
    for kb, ph in ((0.6, 180), (0.6, 120), (0.4, -150), (0.3, 170)):
        for df in (0.0, -0.02):
            x0 = pred8.mk(L, c1=-30 + df * 1e3, c2=6)
            x0.update(Kb=kb * np.cos(np.radians(ph)), Kbi=kb * np.sin(np.radians(ph)))
            free = ["Kb", "Kbi", "Bbre", "Bbim", "frb", "Qrb", "f1", "f2"]
            bnd = dict(Qrb=(4, 16), frb=(2.45, 2.65))
            if "--ring" in sys.argv:
                free += ["fr1", "fr2", "Qr1", "Qr2"]
                bnd.update(fr1=(2.55, 2.85), fr2=(2.55, 2.85), Qr1=(3.5, 8), Qr2=(3.5, 8))
            p, info = crm2.fit(d, x0, free, bounds=bnd)
            if best is None or info["cost"] < best[1]["cost"]:
                best = (p, info)
    p, info = best
    K = p["Kb"] + 1j * p["Kbi"]
    print("%s: СКО %.4f ош. фазы %s" % (tag, info["rms_s"], " ".join("%+.0f" % v for v in info["dph"])))
    print("   моды: f1 %.3f (%+.0f к K8_base), f2 %.3f (%+.0f) | петля K %.2f%+.2fj |K| %.2f fr %.3f Qr %.1f | кольцо fr %.3f/%.3f Qr %.1f/%.1f" % (
        p["f1"], (p["f1"] - V["f1"]) * 1e3, p["f2"], (p["f2"] - V["f2"]) * 1e3, K.real, K.imag, abs(K), p["frb"], p["Qrb"], p["fr1"], p["fr2"], p["Qr1"], p["Qr2"]))
    crm2.summ(p, "   модель")
    json.dump(p, open("fitA_%s.json" % tag, "w"), indent=1)
