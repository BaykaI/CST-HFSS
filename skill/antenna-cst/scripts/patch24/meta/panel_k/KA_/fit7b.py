# -*- coding: utf-8 -*-
"""Кольцо 25 на 22 (параметры закреплены: среднее подгонок K1_a25_g20 и K1_a25_g24) + петля вдоль d1 (свободна)."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2
S = json.load(open("fit_symq.json"))
R0 = {k: 0.5 * (S["K1_a25_g20"][k] + S["K1_a25_g24"][k]) for k in S["K1_a25_g24"]}
json.dump(R0, open("ring25g22.json", "w"), indent=1)
out = {}
for tag in sys.argv[1:]:
    d = crm.load(tag)
    best = None
    for frb in (2.45, 2.55, 2.65, 2.8):
        for kb in (0.4, 1.0):
            for ph in (-120, -60, 0):
                x0 = dict(R0, Kb=kb * np.cos(np.radians(ph)), Kbi=kb * np.sin(np.radians(ph)), frb=frb, Qrb=6.0, Bbre=-0.2, Bbim=-0.5)
                free = ["Kb", "Kbi", "frb", "Qrb", "Bbre", "Bbim", "f1", "f2"]
                p, info = crm2.fit(d, x0, free, bounds=dict(Qrb=(3, 15)))
                if best is None or info["cost"] < best[1]["cost"]:
                    best = (p, info)
    p, info = best
    print("%s: СКО s11 %.4f, ошибка фазы %s" % (tag, info["rms_s"], " ".join("%+.0f" % v for v in info["dph"])))
    print("   патч f1 %.3f f2 %.3f (кольцо без петли: %.3f %.3f) | петля: K %.2f%+.2fj (|K| %.2f, %.0f гр) fr %.3f Qr %.1f B %.2f%+.2fj" % (
        p["f1"], p["f2"], R0["f1"], R0["f2"], p["Kb"], p["Kbi"], abs(p["Kb"] + 1j * p["Kbi"]), np.degrees(np.angle(p["Kb"] + 1j * p["Kbi"])), p["frb"], p["Qrb"], p["Bbre"], p["Bbim"]))
    crm2.summ(p, "   модель")
    out[tag] = p
try:
    old = json.load(open("fit_k7b.json"))
except Exception:
    old = {}
old.update(out)
json.dump(old, open("fit_k7b.json", "w"), indent=1)
