# -*- coding: utf-8 -*-
"""Симметричное кольцо: частота кольца (в том числе внутри полосы), масштаб связи, общий сдвиг мод патча вниз c
(решётка), без изменения разноса. Модель по K1_a25_g24."""
import sys, json, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
P0 = json.load(open("fit_symq.json"))[sys.argv[1] if len(sys.argv) > 1 else "K1_a25_g24"]
f = np.linspace(2.0, 2.9, 451)
sel = (f >= 2.4) & (f <= 2.5)
rows = []
for c, s, dfr, e in itertools.product(range(-60, 121, 10), (0.2, 0.3, 0.45, 0.6, 0.8, 1.0, 1.25, 1.5), range(-400, 201, 25), (0, 20)):
    p = dict(P0, f1=P0["f1"] - (c + e / 2) * 1e-3, f2=P0["f2"] - (c - e / 2) * 1e-3, fr1=P0["fr1"] + dfr * 1e-3, fr2=P0["fr2"] + dfr * 1e-3)
    for k in ("K1", "K2", "K1i", "K2i"):
        p[k] = P0[k] * s
    for k in ("Bre", "Bim", "B2re", "B2im"):
        p[k] = P0[k] * np.sqrt(s)
    k = crm.vswr(crm.s11(p, f))
    E1, E2 = crm.fields(p, f)
    ke = crm.ke_of(E1, E2)
    w14, b14 = crm.band(f, k <= 1.4)
    w20, _ = crm.band(f, k <= 2.0)
    wE, bE = crm.band(f, ke >= 0.7)
    ER = (E1 * (1 + 1j) + E2 * (1 - 1j)) / 2
    rows.append((w14, w20, k[sel].max(), float(np.interp(2.45, f, ke)), wE, c, s, P0["fr1"] + dfr * 1e-3, e, b14, bE, 20 * np.log10(abs(np.interp(2.45, f, np.abs(ER))) * crm.CF(2.45))))
for e in (0, 20):
    print("разнос мод патча +%d МГц; граница при Kmax<=1,30:" % e)
    for ke0 in (0.70, 0.75, 0.80, 0.85, 0.90):
        ok = [r for r in rows if r[8] == e and r[2] <= 1.30 and r[3] >= ke0 and r[4] >= 0.06]
        for r in sorted(ok, key=lambda r: -r[0])[:3]:
            print("  КЭ>=%.2f: w14 %3.0f (%.3f-%.3f) w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f | моды патча вниз на %d, связь x%.2f, fr кольца %.3f, E_R %.1f" % (
                ke0, r[0]*1e3, r[9][0], r[9][1], r[1]*1e3, r[2], r[3], r[4]*1e3, r[5], r[6], r[7], r[11]))
