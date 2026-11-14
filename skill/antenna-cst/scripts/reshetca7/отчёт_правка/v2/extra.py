# -*- coding: utf-8 -*-
"""Доп. расчёты по формуле (2) для отчёта без ступенчато-конусного элемента. Запуск из C:/WORK/reshetca7."""
import json
import sys

import numpy as np

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, ".")
from synth import Array, steer, FR  # noqa: E402
from wide_lib import pattern  # noqa: E402
from strict_lib import sll_strict  # noqa: E402
from scan_study import wide_metrics, PLANES  # noqa: E402

out = {}
for pp in ("pp_hex37_d7p2_U", "pp_hex37_d7p2_K"):
    A = Array(pp)
    r = np.hypot(*A.pos.T)
    for name, mask in (("c1", r < 1), ("c7", r < 7.5), ("c19", r < 15)):
        a = mask.astype(complex)
        res = {}
        for pl, (ph0, ip) in PLANES.items():
            rows = []
            for t in range(0, 31, 2 if name == "c7" else 5):
                s, w, d = -99.0, 99.0, []
                for f in FR:
                    D = pattern(A, steer(A.pos, a, float(t), ph0), f)
                    s = max(s, sll_strict(D, float(t), ph0))
                    w = min(w, wide_metrics(D, float(t), ph0, ip)[0])
                    d.append(float(D.max()))
                rows.append((t, round(s, 2), round(w, 1), round(float(np.mean(d)), 2)))
            res[pl] = rows
            sec = 0
            for t, s, w, d in rows:
                if s > -10:
                    break
                sec = t
            print(pp, name, pl, "сектор по -10:", sec, "| 20°:", [x for x in rows if x[0] == 20], "| 0°:", rows[0], flush=True)
        out["%s|%s" % (pp, name)] = res
json.dump(out, open(r"отчёт_правка\v2\extra.json", "w", encoding="utf-8"), ensure_ascii=False)
