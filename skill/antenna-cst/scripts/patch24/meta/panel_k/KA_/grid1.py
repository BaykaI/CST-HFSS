# -*- coding: utf-8 -*-
"""Перебор по модели: сдвиги мод патча (x вниз для f1, y вверх для f2), масштаб связи с кольцом s, сдвиг частоты кольца dfr."""
import sys, json, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
base = sys.argv[1]
P0 = json.load(open("fit_symq.json"))[base]
f = np.linspace(2.0, 2.9, 451)
rows = []
for x, y, s, dfr in itertools.product(range(-10, 71, 10), range(-10, 71, 10), (0.4, 0.6, 0.8, 1.0, 1.2), (-80, -40, 0, 40, 80)):
    p = dict(P0, f1=P0["f1"] - x * 1e-3, f2=P0["f2"] + y * 1e-3, fr1=P0["fr1"] + dfr * 1e-3, fr2=P0["fr2"] + dfr * 1e-3)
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
    sel = (f >= 2.4) & (f <= 2.5)
    rows.append((w14, w20, k[sel].max(), float(np.interp(2.45, f, ke)), wE, x, y, s, dfr, b14, bE))
print("лучшие по полосе K<=1,4 при Kmax<=1,30, КЭ(2,45)>=0,85, полоса КЭ>=70:")
ok = [r for r in rows if r[2] <= 1.30 and r[3] >= 0.85 and r[4] >= 0.07]
for r in sorted(ok, key=lambda r: -r[0])[:15]:
    print("  w14 %3.0f w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f | f1 -%d f2 +%d K x%.1f fr %+d | %s %s" % (r[0]*1e3, r[1]*1e3, r[2], r[3], r[4]*1e3, r[5], r[6], r[7], r[8], r[9], r[10]))
print("то же при Kmax<=1,35, КЭ>=0,80:")
ok = [r for r in rows if r[2] <= 1.35 and r[3] >= 0.80 and r[4] >= 0.07]
for r in sorted(ok, key=lambda r: -r[0])[:15]:
    print("  w14 %3.0f w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f | f1 -%d f2 +%d K x%.1f fr %+d | %s %s" % (r[0]*1e3, r[1]*1e3, r[2], r[3], r[4]*1e3, r[5], r[6], r[7], r[8], r[9], r[10]))
print("граница: наибольшая w14 для каждого порога КЭ(2,45) (Kmax<=1,30):")
for e in (0.65, 0.70, 0.75, 0.80, 0.85, 0.90):
    ok = [r for r in rows if r[2] <= 1.30 and r[3] >= e]
    if ok:
        r = max(ok, key=lambda r: r[0])
        print("  КЭ>=%.2f: w14 %3.0f w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f | f1 -%d f2 +%d K x%.1f fr %+d" % (e, r[0]*1e3, r[1]*1e3, r[2], r[3], r[4]*1e3, r[5], r[6], r[7], r[8]))
