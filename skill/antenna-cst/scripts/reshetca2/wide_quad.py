# -*- coding: utf-8 -*-
"""Параметрический закон расширения луча: квадратичная фаза (расфокусировка) φn = β·(rn/R)² при равномерной амплитуде
и при пьедестале (2), плюс один возбуждённый центральный излучатель (предел - ДН излучателя в решётке).
-> итог\\wide_quad.json: {решётка: {"elem": {...}, "uni": [[β, W, КНД, УБЛ, КСВН], ...], "ped": [...]}}"""
import json
import os
import sys

import numpy as np

from synth import Array, FR, TH, PHr, SIN, DA, beam

HERE = os.path.dirname(os.path.abspath(__file__))
X = np.r_[-TH[::-1][:-1], TH]
CUTS = {"E": 30, "H": 0, "D": 15}
ARR = {"C3": "pp_g25_d8_S", "B4": "pp_g32_d6p5_S", "C1": "pp_p20_d8_S"}


def pattern(A, a, f):
    Et, Ep = A.field(a, f)
    Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * SIN).sum() * DA) + 1e-30)


def width(y, lev):
    c = 180
    if y[c] < lev:
        return 0.0
    j, k = c, c
    while j > 0 and y[j - 1] >= lev:
        j -= 1
    while k < len(y) - 1 and y[k + 1] >= lev:
        k += 1
    xl = X[j] - (y[j] - lev) / max(y[j] - y[j - 1], 1e-9) if j > 0 else X[j]
    xr = X[k] + (y[k] - lev) / max(y[k] - y[k + 1], 1e-9) if k < len(y) - 1 else X[k]
    return float(xr - xl)


def summary(A, a):
    W, sll, D0, wE, wH = 1e9, -99.0, [], [], []
    for f in FR:
        D = pattern(A, a, f)
        pk = D[TH <= 90].max()
        w = {}
        for nm, ip in CUTS.items():
            io = (ip + 60) % 120
            w[nm] = width(np.r_[D[::-1, io][:-1], D[:, ip]], pk - 3)
        W = min(W, min(w.values()))
        sll = max(sll, beam(D)["sll"])
        D0.append(D[0, 0])
        wE.append(w["E"])
        wH.append(w["H"])
    return [float(W), float(np.mean(D0)), float(sll), float(A.vswr(a)), float(np.mean(wE)), float(np.mean(wH))]


out = {}
for lab, pp in ARR.items():
    A = Array(pp)
    r = np.hypot(A.pos[:, 0], A.pos[:, 1])
    R = r.max()
    ped = 0.4 + 0.6 * np.cos(np.pi / 2 * r / (R * 1.0001)) ** 2        # пьедестал как (2), край 0,4
    e = np.zeros(A.N, complex)
    e[np.argmin(r)] = 1.0
    o = {"elem": summary(A, e), "uni": [], "ped": []}
    for b in np.arange(0, 361, 15):
        ph = np.exp(1j * np.radians(b) * (r / R) ** 2)
        o["uni"].append([float(b)] + summary(A, ph))
        o["ped"].append([float(b)] + summary(A, ped * ph))
    out[lab] = o
    best = max((x for x in o["uni"] + o["ped"] if x[3] <= -9.95 and x[4] <= 1.5), key=lambda x: x[1])
    print("%s: один излучатель W %.1f КНД %.2f | лучший β %g: W %.1f КНД %.2f УБЛ %.1f КСВН %.2f" % (
        lab, o["elem"][0], o["elem"][1], best[0], best[1], best[2], best[3], best[4]))
    sys.stdout.flush()
json.dump(out, open(os.path.join(HERE, "итог", "wide_quad.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
