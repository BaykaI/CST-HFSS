# -*- coding: utf-8 -*-
"""Быстрая оценка раскладок: множитель × ДН одиночного элемента (из расчёта s1_plate), КНД и УБЛ на 34 ГГц."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
import layouts as LY
TH = np.arange(0, 181, 1.0); PH = np.arange(0, 360, 3.0)
def elem(f):
    a = np.loadtxt(r"C:\Users\koste\HFSS\reshetca2_review\work\s1_plate_out\ff_%s.txt" % f)
    Et = (a[:, 0]*np.exp(1j*np.radians(a[:, 1]))).reshape(len(TH), len(PH)); Ep = (a[:, 2]*np.exp(1j*np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    return Et, Ep
th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
def evaluate(lay, f="34"):
    Et, Ep = elem(f); k = 2*np.pi*float(f)/299.792458
    xy = np.array([p[:2] for p in lay]); w = np.array([p[2] for p in lay])
    u, v = np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph)
    AF = np.zeros_like(u, complex)
    for (x, y), a in zip(xy, w): AF += a*np.exp(1j*k*(u*x+v*y))
    Eco = (Et*np.sin(ph)+Ep*np.cos(ph))*AF; U = (abs(Et)**2+abs(Ep)**2)*abs(AF)**2
    D = 4*np.pi*abs(Eco)**2/((U*np.sin(th)).sum()*np.radians(1)*np.radians(3)); D = 10*np.log10(D+1e-30)
    sl = []
    for phc in (0, 45, 90):
        ip = phc//3; g = D[:91, ip]-D[0, 0]; i = 1
        while i < 90 and not (g[i] < g[i-1] and g[i] <= g[i+1]): i += 1
        sl.append(g[i:].max())
    return D[0, 0], sl
xs = lambda L: (max(p[0] for p in L)-min(p[0] for p in L)+7.7, max(p[1] for p in L)-min(p[1] for p in L)+7.7)
cands = [("плюс20 d8 (исходный)", LY.plus(8))]
for d in (7.8, 8.5, 9.0, 10.0): cands.append(("плюс20 d%g" % d, LY.plus(d)))
for d in (7.8, 8.0, 9.0):
    for nm, L in (("4×4", LY.grid(4, d)), ("5×5−4 (21)", LY.grid(5, d, cut_corners=1)), ("5×5", LY.grid(5, d)), ("6×6−4 (32)", LY.grid(6, d, cut_corners=1))):
        cands.append(("%s d%g" % (nm, d), L))
    for ped in (0.25, 0.6, 1.0):
        cands.append(("5×5−4 (21) d%g пьед.%g" % (d, ped), LY.grid(5, d, ped=ped, cut_corners=1)))
for nm, L in cands:
    for f in ("33", "35"):
        D, sl = evaluate(L, f)
        print("%-30s N=%2d габ. %4.1f×%4.1f  %s ГГц: КНД %.1f дБи, УБЛ 0/45/90: %.1f/%.1f/%.1f" % (nm, len(L), *xs(L), f, D, *sl))
