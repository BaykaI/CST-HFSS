# -*- coding: utf-8 -*-
"""Патч под решёткой 4x4 cc2 (параметры мод из подгонки расчёта только с решёткой) + симметричное кольцо
(параметры связи из K1_a25_g24, масштаб s, частота fr). Прогноз модели."""
import sys, json, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, explore
G = json.load(open("fit_grid.json"))
R0 = json.load(open("fit_symq.json"))["K1_a25_g24"]
G0 = G["c4_c3_t08"]
f = np.linspace(2.0, 2.9, 451)
sel = (f >= 2.4) & (f <= 2.5)
def mk(gtag, s, fr, scale=1.0, qr=None):
    g = G[gtag]
    p = dict(R0)
    # моды патча: сдвиги решётки относительно решётки 3x3 cc1 прибавляются к подгонке с кольцом (в ней f1, f2 условные)
    p["f1"] = R0["f1"] + scale * (g["f1"] - G0["f1"]); p["f2"] = R0["f2"] + scale * (g["f2"] - G0["f2"])
    if qr:
        for k in ("Q1", "Q2", "R1", "R2"):
            p[k] = R0[k] * g[k] / G0[k]
    for k in ("K1", "K2", "K1i", "K2i"):
        p[k] = R0[k] * s
    for k in ("Bre", "Bim", "B2re", "B2im"):
        p[k] = R0[k] * np.sqrt(s)
    p["fr1"] = p["fr2"] = fr
    return p
if __name__ == "__main__":
    for gtag, scale in (("c4_c3_t08", 1.0), ("L_1h_c2t08_p143", 1.0), ("L_1h_c2t08_p143", 0.75), ("L_1h_c2t08_p143", 1.25)):
        for qr in (0, 1):
            print("решётка %s, доля сдвигов %.2f, Q и R %s" % (gtag, scale, "по решётке" if qr else "как у патча"))
            explore.summ(mk(gtag, 1.0, R0["fr1"], scale, qr), "  кольцо как K1_a25_g24")
            rows = []
            for s, fr in itertools.product((0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.15, 1.3), np.arange(2.50, 2.96, 0.02)):
                p = mk(gtag, s, fr, scale, qr)
                k = crm.vswr(crm.s11(p, f)); E1, E2 = crm.fields(p, f); ke = crm.ke_of(E1, E2)
                w14, b14 = crm.band(f, k <= 1.4); w20, _ = crm.band(f, k <= 2.0); wE, bE = crm.band(f, ke >= 0.7)
                rows.append((w14, w20, k[sel].max(), float(np.interp(2.45, f, ke)), wE, s, fr, b14, bE))
            for ke0, km in ((0.75, 1.3), (0.8, 1.3), (0.85, 1.3), (0.85, 1.35), (0.9, 1.35)):
                ok = [r for r in rows if r[2] <= km and r[3] >= ke0 and r[4] >= 0.06]
                for r in sorted(ok, key=lambda r: -r[0])[:2]:
                    print("   КЭ>=%.2f Kmax<=%.2f: w14 %3.0f (%.3f-%.3f) w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f (%.3f-%.3f) | связь x%.2f fr %.2f" % (
                        ke0, km, r[0]*1e3, r[7][0], r[7][1], r[1]*1e3, r[2], r[3], r[4]*1e3, r[8][0], r[8][1], r[5], r[6]))
