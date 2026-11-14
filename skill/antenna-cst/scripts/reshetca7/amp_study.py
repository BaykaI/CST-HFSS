# -*- coding: utf-8 -*-
"""Амплитудные распределения, узкий луч: законы спада и сектор сканирования.
  python amp_study.py <pp> [<pp> ...]  -> итог/amp_<pp>.json
Законы (амплитуда по напряжению, фазы отклонения — линейный набег на 34 ГГц):
  равномерное; cos² по радиусу на пьедестале p = 0,2 / 0,4 / 0,6 / 0,8: a = p + (1 − p)·cos²(πr / 2R), R — до края раскрыва
  плюс полшага; у крестов — ступенчатый спад по плечам: центральный квадрат 1, далее по рядам 0,7 / 0,5 / 0,36
  (крест 20 — 1 / 0,5 / 0,36).
Для каждого закона: КНД по нормали, худший УБЛ по нормали, сектор узкого луча в E-, H- и диагональной плоскостях
(УБЛ ≤ −10 дБ и активный КСВН ≤ 1,5 на 33/34/35 ГГц на всех углах до сектора), КНД на краю сектора, наибольший КСВН."""
import json
import os
import sys

import numpy as np

from synth import Array, FR, steer, TH
from scan_sweep_lib import beam_at
from wide_lib import pattern

PLANES = {"E": 90.0, "H": 0.0, "D": 45.0}
ANG = list(range(0, 61, 2))


def laws(A, pitch):
    x, y = A.pos[:, 0], A.pos[:, 1]
    r = np.hypot(x, y)
    R = r.max() + pitch / 2
    L = {"равномерное": np.ones(A.N)}
    for p in (0.0, 0.1, 0.2, 0.4, 0.6, 0.8):
        L["cos² p=%g" % p] = p + (1 - p) * np.cos(np.pi * r / (2 * R)) ** 2
    m = np.maximum(abs(x), abs(y))
    if A.N in (20, 28):                       # крест: ступени по рядам вдоль плеча
        rows = sorted(set(np.round(m / pitch - 0.5).astype(int)))
        steps = [1.0, 0.5, 0.36] if A.N == 20 else [1.0, 0.7, 0.5, 0.36]
        k = np.round(m / pitch - 0.5).astype(int)
        L["ступенчатый по плечам"] = np.array([steps[rows.index(v)] for v in k])
    return L


def narrow(A, a0):
    res = {}
    for pl, ph0 in PLANES.items():
        rows, sec = [], 0
        for th0 in ANG:
            a = steer(A.pos, a0, float(th0), ph0)
            m = {f: beam_at(pattern(A, a, f)[TH <= 90], th0, ph0) for f in FR}
            worst = max(m[f]["sll"] for f in FR)
            vs = A.vswr(a)
            ok = worst <= -10.0 and vs <= 1.5
            rows.append({"th0": th0, "worst": worst, "vswr": vs, "D": float(np.mean([m[f]["D"] for f in FR])), "ok": ok})
        for r_ in rows:                      # сектор: подряд допустимые углы от нормали
            if not r_["ok"]:
                break
            sec = r_["th0"]
        if not rows[0]["ok"]:
            sec = -1                         # уже по нормали не выполнено
        res[pl] = {"sector": sec, "rows": rows}
    return res


for pp in sys.argv[1:]:
    A = Array(pp)
    spec = json.load(open(os.path.join("specs", pp + ".json"), encoding="utf-8"))
    pitch = spec["matrix"]["pitch"]
    out = {"pp": pp, "N": A.N, "pos": A.pos.tolist(), "laws": {}}
    for nm, a in laws(A, pitch).items():
        n = narrow(A, a)
        r0 = n["E"]["rows"][0]
        out["laws"][nm] = {"amp": a.round(4).tolist(), "D0": r0["D"], "sll0": r0["worst"],
                           "sector": {pl: n[pl]["sector"] for pl in PLANES},
                           "D_edge": {pl: n[pl]["rows"][max(n[pl]["sector"], 0) // 2]["D"] for pl in PLANES},
                           "vswr": max(max(r_["vswr"] for r_ in n[pl]["rows"][:max(n[pl]["sector"], 0) // 2 + 1]) for pl in PLANES),
                           "rows": {pl: n[pl]["rows"] for pl in PLANES}}
        o = out["laws"][nm]
        print("%s %-22s КНД %.1f УБЛ0 %.1f сектор E%2d H%2d D%2d КСВН %.2f" % (pp, nm, o["D0"], o["sll0"], o["sector"]["E"],
                                                                        o["sector"]["H"], o["sector"]["D"], o["vswr"]), flush=True)
    json.dump(out, open(os.path.join("итог", "amp_%s.json" % pp), "w", encoding="utf-8"), ensure_ascii=False)
