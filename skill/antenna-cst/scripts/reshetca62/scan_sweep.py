# -*- coding: utf-8 -*-
"""Отклонение луча 0…40° в E-, H- и диагональной плоскостях по ДН излучателей в составе решётки (synth.Array).
Фазирование на 34 ГГц (как в полноволновом расчёте), метрики на 33/34/35 ГГц: КНД в максимуме, угол максимума, худший УБЛ,
активный КСВН по всем портам.
  python scan_sweep.py <ключ> ...   -> итог/scan_sweep.json (дополняется)"""
import json
import os
import sys

import numpy as np

from collections import deque

from synth import Array, FR, steer, TH, PH, PHr, SIN, DA


def dpat(A, a, f):
    Et, Ep = A.field(a, f)
    Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * SIN).sum() * DA) + 1e-30)[TH <= 90]


from scan_sweep_lib import beam_at  # noqa: E402


HERE = os.path.dirname(os.path.abspath(__file__))
PP = {"C3": "pp_g25_d8_S", "C5": "pp_g36_d8_S", "B3": "pp_g25_d6p8_S", "B4": "pp_g32_d6p8_S", "C1": "pp_p20_d8_S",
      "D3": "pp_g25_d7_S", "C′3": "pp_g25_d8_SL16", "D′3": "pp_g25_d7_SL16", "B′3": "pp_g25_d6p8_SL16", "G3": "pp_g25_d8_E1"}
BASE = {"C3": "g25_d8_S", "C5": "g36_d8_S", "B3": "g25_d6p8_S", "B4": "g32_d6p8_S", "C1": "p20T_d8_S",
        "D3": "g25_d7_S", "C′3": "g25_d8_SL16", "D′3": "g25_d7_SL16", "B′3": "g25_d6p8_SL16", "G3": "g25_d8_E1"}
PLANES = {"E": 90.0, "H": 0.0, "D": 45.0}
ANG = list(range(0, 41, 2))


def amps(A, spec):
    L = json.load(open(os.path.join(HERE, "specs", spec + ".json"), encoding="utf-8"))["layout"]
    d = {(round(l[0], 2), round(l[1], 2)): l[2] for l in L}
    return np.array([d[(round(x, 2), round(y, 2))] for x, y in A.pos], float)


fn = os.path.join(HERE, "итог", "scan_sweep.json")
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {}
for k in sys.argv[1:]:
    A = Array(PP[k])
    a0 = amps(A, BASE[k])
    res = {"pos": A.pos.tolist(), "amp": a0.tolist()}
    for pl, ph0 in PLANES.items():
        rows = []
        for th0 in ANG:
            a = steer(A.pos, a0, float(th0), ph0)
            m = {f: beam_at(dpat(A, a, f), th0, ph0) for f in FR}
            rows.append({"th0": th0, "D": {f: m[f]["D"] for f in FR}, "th": {f: m[f]["th"] for f in FR},
                         "sll": {f: m[f]["sll"] for f in FR}, "sll_at": {f: m[f]["sll_at"] for f in FR},
                         "worst": max(m[f]["sll"] for f in FR), "vswr": A.vswr(a)})
        res[pl] = rows
        print(k, pl, " ".join("%d:%.1f/%.2f" % (r["th0"], r["worst"], r["vswr"]) for r in rows[::2]), flush=True)
    out[k] = res
    json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
