# -*- coding: utf-8 -*-
"""Кольцо + петля вдоль d1 над ним (K7/K8): параметры кольца и патча из подгонки K1_a25_g24 (масштабируются свободно
немного), петля свободна."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2
R0 = json.load(open("fit_symq.json"))["K1_a25_g24"]
out = {}
for tag in sys.argv[1:]:
    d = crm.load(tag)
    best = None
    for frb in (2.5, 2.6, 2.7):
        for kb in (0.5, 1.2):
            for ph in (-100, -50):
                x0 = dict(R0, Kb=kb * np.cos(np.radians(ph)), Kbi=kb * np.sin(np.radians(ph)), frb=frb, Qrb=6.0, Bbre=-0.2, Bbim=-0.6)
                free = ["Kb", "Kbi", "frb", "Qrb", "Bbre", "Bbim", "f1", "f2", "K1", "K1i", "K2", "K2i", "fr1", "fr2", "Qr1", "Qr2", "Bre", "Bim", "B2re", "B2im"]
                bnd = {}
                for k in ("K1", "K1i", "K2", "K2i", "Bre", "Bim", "B2re", "B2im"):   # кольцо: не дальше 40 % от исходного
                    v = R0[k]; bnd[k] = (v - 0.4 * abs(v) - 0.15, v + 0.4 * abs(v) + 0.15)
                for k in ("fr1", "fr2"):
                    bnd[k] = (R0[k] - 0.1, R0[k] + 0.1)
                for k in ("Qr1", "Qr2"):
                    bnd[k] = (3.5, 8)
                try:
                    p, info = crm2.fit(d, x0, free, bounds=bnd)
                except Exception as e:
                    print(e); continue
                if best is None or info["cost"] < best[1]["cost"]:
                    best = (p, info)
    p, info = best
    print("%s: СКО s11 %.4f, ошибка фазы %s" % (tag, info["rms_s"], " ".join("%+.0f" % v for v in info["dph"])))
    print("   патч f1 %.3f f2 %.3f | кольцо d1: K %.2f%+.2fj fr %.3f Qr %.1f; d2: K %.2f%+.2fj fr %.3f Qr %.1f | петля: K %.2f%+.2fj (|K| %.2f) fr %.3f Qr %.1f B %.2f%+.2fj" % (
        p["f1"], p["f2"], p["K1"], p["K1i"], p["fr1"], p["Qr1"], p["K2"], p["K2i"], p["fr2"], p["Qr2"], p["Kb"], p["Kbi"], abs(p["Kb"] + 1j * p["Kbi"]), p["frb"], p["Qrb"], p["Bbre"], p["Bbim"]))
    crm2.summ(p, "   модель")
    out[tag] = p
try:
    old = json.load(open("fit_k7.json"))
except Exception:
    old = {}
old.update(out)
json.dump(old, open("fit_k7.json", "w"), indent=1)
