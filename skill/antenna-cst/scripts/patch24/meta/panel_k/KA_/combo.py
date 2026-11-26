# -*- coding: utf-8 -*-
"""Две скрещённые петли: мода 1 нагружена петлёй вдоль d1 (набор i), мода 2 петлёй вдоль d2 (набор j, параметры как у
петли вдоль d1 той же длины и высоты). Перебор всех пар подогнанных наборов; с решёткой и без."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, explore
L = json.load(open("fit_loop.json"))
b0 = json.load(open("fit0.json"))["b0"]["p"]
U = [t for t in L if "_u" in t or t == "ms1B_001"]
f = np.linspace(2.1, 2.9, 401)
sel = (f >= 2.4) & (f <= 2.5)
rows = []
for grid, (g1, g2) in (("нет", (0, 0)), ("3x3", (-0.043, -0.031))):
    for i in U:
        for j in U + [None]:
            a = L[i]
            p = dict(b0)
            p.update(X0=a["X0"], X1=a["X1"], f1=a["f1"] + g1, K1=a["K1"], K1i=a["K1i"], fr1=a["fr1"], Qr1=a["Qr1"], Bre=a["Bre"], Bim=a["Bim"])
            if j:
                b = L[j]
                p.update(f2=b0["f2"] + (b["f1"] - b0["f1"]) + g2, K2=b["K1"], K2i=b["K1i"], fr2=b["fr1"], Qr2=b["Qr1"], B2re=b["Bre"], B2im=b["Bim"])
            else:
                p.update(f2=a["f2"] + g2, K2=0, K2i=0, fr2=2.7, Qr2=5, B2re=0, B2im=0)
            k = crm.vswr(crm.s11(p, f))
            E1, E2 = crm.fields(p, f)
            ke = crm.ke_of(E1, E2)
            w14, b14 = crm.band(f, k <= 1.4)
            w20, _ = crm.band(f, k <= 2.0)
            wE, bE = crm.band(f, ke >= 0.7)
            rows.append((w14, w20, k[sel].max(), float(np.interp(2.45, f, ke)), wE, grid, i, j, p))
def show(r):
    print("  w14 %3.0f w20 %3.0f Kmax %.2f КЭ %.2f wE %3.0f | решётка %s | d1: %s | d2: %s" % (r[0]*1e3, r[1]*1e3, r[2], r[3], r[4]*1e3, r[5], r[6], r[7]))
print("лучшие по w14 при Kmax<=1,35 и КЭ>=0,8")
for r in sorted([r for r in rows if r[2] <= 1.35 and r[3] >= 0.8], key=lambda r: -r[0])[:12]:
    show(r)
print("лучшие по w14 при Kmax<=1,45 и КЭ>=0,75")
for r in sorted([r for r in rows if r[2] <= 1.45 and r[3] >= 0.75], key=lambda r: -r[0])[:12]:
    show(r)
print("проверка: одна петля (как в расчётах)")
for r in rows:
    if r[7] is None and r[5] == "нет":
        show(r)
