# -*- coding: utf-8 -*-
"""Оптимум по модели в семействе «решётка + кольцо 25 на 22 + петля вдоль d1 на 32»."""
import sys, json, itertools
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2
p0 = json.load(open("fit_k7b.json"))["K7_L_ring25g22_loop349g32"]
f = np.linspace(2.1, 2.9, 401)
rows = []
for L, s, c1, dr in itertools.product(np.arange(33.5, 37.01, 0.25), (0.6, 0.8, 1.0, 1.2), (-30, -20, -10, 0, 10), (-0.085, -0.04, 0.0, 0.04, 0.085)):
    p = dict(p0, frb=p0["frb"] - 0.050 * (L - 34.9), Kb=p0["Kb"] * s, Kbi=p0["Kbi"] * s, Bbre=p0["Bbre"] * np.sqrt(s), Bbim=p0["Bbim"] * np.sqrt(s),
             f1=p0["f1"] + c1 * 1e-3, f2=p0["f2"] + 0.3 * c1 * 1e-3, fr1=p0["fr1"] + dr, fr2=p0["fr2"] + dr)
    r = crm2.summ(p, "", f=f, quiet=True)
    rows.append((r["w14"], r["w20"], r["kmax"], r["ke"], r["wE"], L, s, c1, dr, r["b14"], r["bE"], p))
def show(r):
    print("  w14 %3.0f (%s) w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f (%s) | петля %.2f, связь петли x%.1f, сдвиг моды 1 %+d (моды 2 %+.0f), кольцо %.1f мм" % (
        r[0]*1e3, "%.3f-%.3f" % r[9] if r[9] else "-", r[1]*1e3, r[2], r[3], r[4]*1e3, "%.3f-%.3f" % r[10] if r[10] else "-", r[5], r[6], r[7], 0.3 * r[7], 25 - r[8] / 0.085))
print("лучшие по полосе КЭ при w14>=330, Kmax<=1,30, КЭ(2,45)>=0,85:")
ok = [r for r in rows if r[0] >= 0.33 and r[2] <= 1.30 and r[3] >= 0.85]
for r in sorted(ok, key=lambda r: -r[4])[:10]: show(r)
print("лучшие по w14 при КЭ(2,45)>=0,85, wE>=80, Kmax<=1,30:")
ok = [r for r in rows if r[4] >= 0.08 and r[2] <= 1.30 and r[3] >= 0.85]
for r in sorted(ok, key=lambda r: -r[0])[:10]: show(r)
print("при исходных кольце 25 и решётке (c1 = 0), связь x1:")
for r in rows:
    if r[6] == 1.0 and r[7] == 0 and r[8] == 0.0: show(r)
