# -*- coding: utf-8 -*-
"""Промежуточная сила угловой решётки: линейная интерполяция всех параметров модели между подгонками K8_base (t = 0)
и KA_N4c2g6_r25g22_L349g32 (t = 1) с одинаковыми кольцом и петлёй."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2
P0 = json.load(open("fit8h.json"))["K8_base"]
P1 = json.load(open("fitA_KA_N4c2g6_r25g22_L349g32.json"))
keys = [k for k in P1 if isinstance(P1[k], (int, float))]
def mk(t, s=1.0, dr=0.0, sr=1.0):
    p = {k: (1 - t) * P0.get(k, P1[k]) + t * P1[k] for k in keys}
    p["Kb"] *= s; p["Kbi"] *= s; p["Bbre"] *= np.sqrt(s); p["Bbim"] *= np.sqrt(s)
    p["fr1"] += dr; p["fr2"] += dr
    for k in ("K1", "K1i", "K2", "K2i"):
        p[k] *= sr
    for k in ("Bre", "Bim", "B2re", "B2im"):
        p[k] *= np.sqrt(sr)
    return p
if __name__ == "__main__":
    for t in (0, 0.2, 0.35, 0.5, 0.65, 0.8, 1.0):
        crm2.summ(mk(t), "t = %.2f (сила угловой решётки)" % t)
    print("t = 0,5 и варианты кольца/петли:")
    for s, dr, sr in ((0.7, 0, 1), (0.5, 0, 1), (1, -0.04, 1), (1, 0, 0.85), (0.7, -0.04, 0.9), (0.7, 0, 0.85), (0.5, -0.04, 0.9)):
        crm2.summ(mk(0.5, s, dr, sr), "   петля x%.1f, кольцо fr %+.0f, связь x%.2f" % (s, dr * 1e3, sr))
    print("t = 0,35:")
    for s, dr, sr in ((1, 0, 1), (0.7, 0, 1), (1, 0, 0.85), (0.7, -0.04, 0.9), (0.7, 0, 0.85)):
        crm2.summ(mk(0.35, s, dr, sr), "   петля x%.1f, кольцо fr %+.0f, связь x%.2f" % (s, dr * 1e3, sr))
