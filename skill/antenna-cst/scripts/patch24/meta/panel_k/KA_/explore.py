# -*- coding: utf-8 -*-
"""Что по модели даёт 90 градусов и широкую полосу: возмущения параметров подгонки K1_a25_g24."""
import sys
import json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm

base_tag = sys.argv[1] if len(sys.argv) > 1 else "K1_a25_g24"
P0 = json.load(open(r"C:\WORK\patch24\meta\panel_k\KA_\fit_symq.json"))[base_tag]
f = np.linspace(2.0, 2.9, 901)
ffq = np.array([2.35, 2.40, 2.45, 2.50, 2.55, 2.60])


def summ(p, label):
    G = crm.s11(p, f)
    k = crm.vswr(G)
    E1, E2 = crm.fields(p, f)
    ke = crm.ke_of(E1, E2)
    w14, b14 = crm.band(f, k <= 1.4)
    w20, b20 = crm.band(f, k <= 2.0)
    wE, bE = crm.band(f, ke >= 0.7)
    sel = (f >= 2.4) & (f <= 2.5)
    r = E2 / E1
    ER = (E1 * (1 + 1j) + E2 * (1 - 1j)) / 2          # правая составляющая
    gr = 20 * np.log10(np.abs(ER) * crm.CF(f))
    print("%-34s K14 %s %3.0f  K2 %3.0f  Kmax %.2f | КЭ245 %.2f полоса %s %3.0f | фаза %s | |r| %s | КЭ %s | E_R(2,45) %.1f дБ" % (
        label, ("%.3f-%.3f" % b14) if b14 else "      -      ", w14 * 1e3, w20 * 1e3, k[sel].max(), np.interp(2.45, f, ke),
        ("%.3f-%.3f" % bE) if bE else "      -      ", wE * 1e3,
        " ".join("%3.0f" % v for v in np.degrees(np.angle(np.interp(ffq, f, r)))),
        " ".join("%.2f" % v for v in np.abs(np.interp(ffq, f, r))),
        " ".join("%.2f" % v for v in np.interp(ffq, f, ke)), np.interp(2.45, f, gr)))
    return dict(w14=w14, w20=w20, kmax=k[sel].max(), ke=np.interp(2.45, f, ke), wE=wE)


if __name__ == "__main__":
    print("основа:", base_tag)
    summ(P0, "как подогнано")
    print("--- (а) разнос мод патча: f1 вниз на x, f2 вверх на y, МГц")
    for x, y in ((20, 0), (40, 0), (60, 0), (0, 20), (0, 40), (0, 60), (20, 20), (30, 30), (40, 40), (50, 50)):
        p = dict(P0, f1=P0["f1"] - x * 1e-3, f2=P0["f2"] + y * 1e-3)
        summ(p, "f1 -%d, f2 +%d" % (x, y))
    print("--- (б) связь кольца с модами: K1*a, K2*b")
    for a, b in ((1, 0.5), (1, 0), (0.5, 1), (0, 1), (1.5, 0.5), (1.5, 1), (1, 1.5), (0.5, 1.5), (2, 0), (0, 2)):
        p = dict(P0, K1=P0["K1"] * a, K1i=P0["K1i"] * a, K2=P0["K2"] * b, K2i=P0["K2i"] * b,
                 Bre=P0["Bre"] * np.sqrt(a), Bim=P0["Bim"] * np.sqrt(a), B2re=P0["B2re"] * np.sqrt(b), B2im=P0["B2im"] * np.sqrt(b))
        summ(p, "K1 x%.1f, K2 x%.1f" % (a, b))
    print("--- (в) частоты кольца по поляризациям: fr1 + x, fr2 + y, МГц")
    for x, y in ((-100, 0), (-200, 0), (100, 0), (200, 0), (0, -100), (0, -200), (0, 100), (0, 200), (-100, 100), (100, -100), (-200, 200), (200, -200)):
        p = dict(P0, fr1=P0["fr1"] + x * 1e-3, fr2=P0["fr2"] + y * 1e-3)
        summ(p, "fr1 %+d, fr2 %+d" % (x, y))
