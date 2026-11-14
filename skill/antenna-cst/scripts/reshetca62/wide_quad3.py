# -*- coding: utf-8 -*-
"""Квадратичная фаза φn = β(rn/R)² (равномерная амплитуда и пьедестал (1)) при УБЛ «по области» (допуск развала до 3 дБ).
-> итог\\wide_quad3.json: {решётка: {"uni": [[β, W, КНД, УБЛ, КСВН, пульсация, wE, wH, wD], ...], "ped": [...], "elem": [...]}}"""
import json
import os
import sys

import numpy as np

from synth import Array
from wide_lib import evaluate

HERE = os.path.dirname(os.path.abspath(__file__))
ARR = {"C3": "pp_g25_d8_S", "B4": "pp_g32_d6p8_S", "C1": "pp_p20_d8_S"}


def row(A, a, b=None):
    r = evaluate(A, a)
    w = r["f"]["34"]["w"]
    out = [float(b)] if b is not None else []
    return out + [r["W"], r["D0"], r["sll"], r["vswr"], r["ripple"], w["E"], w["H"], w["D"]]


out = {}
for lab, pp in ARR.items():
    A = Array(pp)
    r = np.hypot(A.pos[:, 0], A.pos[:, 1])
    R = r.max()
    ped = 0.4 + 0.6 * np.cos(np.pi / 2 * r / (R * 1.0001)) ** 2
    e = np.zeros(A.N, complex)
    e[np.argmin(r)] = 1.0
    o = {"elem": row(A, e), "uni": [], "ped": []}
    for b in np.arange(0, 541, 15):
        ph = np.exp(1j * np.radians(b) * (r / R) ** 2)
        o["uni"].append(row(A, ph, b))
        o["ped"].append(row(A, ped * ph, b))
    out[lab] = o
    ok = [x for x in o["uni"] + o["ped"] if x[3] <= -9.95 and x[4] <= 1.5]
    best = max(ok, key=lambda x: x[1]) if ok else None
    print("%s: лучший β %g: W %.1f КНД %.2f УБЛ %.1f пульс. %.1f (E/H/D %.0f/%.0f/%.0f)" % (
        lab, best[0], best[1], best[2], best[3], best[5], best[6], best[7], best[8]) if best else lab + ": нет допустимых")
    sys.stdout.flush()
json.dump(out, open(os.path.join(HERE, "итог", "wide_quad3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
