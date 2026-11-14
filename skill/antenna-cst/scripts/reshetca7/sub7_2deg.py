# -*- coding: utf-8 -*-
"""Широкий луч центральной группой из 7 излучателей (центр + 6 соседей) треугольной сетки, остальные выключены;
равные амплитуды и линейный набег фазы. Ширина в плоскости сканирования и строгий УБЛ (полусфера) при θ0 = 0…30°."""
import json
import sys
import numpy as np
from synth import Array, steer, FR
from wide_lib import pattern
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES

out = {}
for pp in sys.argv[1:]:
    A = Array(pp)
    r = np.hypot(*A.pos.T)
    m = (r < 7.5).astype(float)
    res = {}
    for pl, (ph0, ip) in PLANES.items():
        rows = []
        for t in range(0, 31, 2):
            a = steer(A.pos, m, float(t), ph0)
            W, S, D0 = 99, -99, []
            for f in FR:
                D = pattern(A, a, f)
                w, *_ , Dt = wide_metrics(D, float(t), ph0, ip)
                W, S = min(W, w), max(S, sll_strict(D, float(t), ph0))
                D0.append(Dt)
            rows.append((t, W, S, float(np.mean(D0))))
        res[pl] = rows
        sec = 0
        for t, W, S, _ in rows:
            if S > -10 or W == 0:
                break
            sec = t
        print("%s %s: сектор (строгий УБЛ ≤ −10) %d°; %s" % (pp, pl, sec, " ".join("%d°: W %.0f° УБЛ %.1f КНД %.1f" % x for x in rows[::5])), flush=True)
    out[pp] = res
json.dump(out, open(r"итог\sub7_2deg.json", "w", encoding="utf-8"), ensure_ascii=False)
