# -*- coding: utf-8 -*-
"""Закон (2) cos² на пьедестале p = 0…1 для всех решёток с покомпонентным расчётом: КНД по нормали (среднее 33–35) и худший УБЛ
по четырём лучам и трём частотам (фазы частотно-независимые, как в laws_*.json). -> итог\\pedestal_sweep.json"""
import json
import os
import sys

import numpy as np

from synth import Array, evaluate
from laws import cosn_ped

HERE = os.path.dirname(os.path.abspath(__file__))
ARR = {"C3": "pp_g25_d8_S", "C5": "pp_g36_d8_S", "B3": "pp_g25_d6p5_S", "B4": "pp_g32_d6p5_S", "A3": "pp_g25_d8_E1",
       "C1": "pp_p20_d8_S", "A1": "pp_p20_d8_E1"}
out = {}
for lab, pp in ARR.items():
    A = Array(pp)
    d = 6.5 if "6p5" in pp else 8.0
    rows = []
    for p in np.round(np.arange(0, 1.001, 0.1), 2):
        amp = cosn_ped(A.pos, d, p=float(p), n=2)
        r = evaluate(A, amp)
        rows.append([float(p), r["Dbs"], r["worst"], r["vswr"], {c: max(r[c][f]["sll"] for f in ("33", "34", "35")) for c in ("bs", "E20", "H20", "D20")}])
    out[lab] = rows
    print(lab, " ".join("%.1f:%.2f/%.1f" % (x[0], x[1], x[2]) for x in rows))
    sys.stdout.flush()
json.dump(out, open(os.path.join(HERE, "итог", "pedestal_sweep.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
