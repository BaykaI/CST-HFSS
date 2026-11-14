# -*- coding: utf-8 -*-
"""Двусторонняя ДН: семёрка на передачу и все 37 элементов на приём, оба — линейный набег фазы (дополнение к
итог/twoway.json, где вариант «семёрка / 37» посчитан только с таблицей фаз первой версии, без условия наведения).
Строгий УБЛ и ширина по −3 дБ двусторонней ДН, худшее по 33/34/35 ГГц -> paper/twoway_lin37.json"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
os.chdir(os.path.join(HERE, ".."))
from synth import Array, steer, FR  # noqa: E402
from wide_lib import pattern  # noqa: E402
from strict_lib import sll_strict  # noqa: E402
from scan_study import wide_metrics, PLANES  # noqa: E402

A = Array("pp_hex37_d7p2_G")
r = np.hypot(*A.pos.T)


def aset(m):
    a = np.zeros(A.N, complex)
    a[m] = 1
    return a


res = {}
for t in (0, 5, 10, 15, 20):
    for pl, (ph0, ip) in ([("E", PLANES["E"])] if t == 0 else PLANES.items()):
        s1, s2, w1, w2 = -99, -99, 99, 99
        for f in FR:
            Dt = pattern(A, steer(A.pos, aset(r < 7.5), float(t), ph0), f)
            Dr = pattern(A, steer(A.pos, aset(r < 99), float(t), ph0), f)
            D2 = Dt + Dr - Dr.max()
            s1 = max(s1, sll_strict(Dt, float(t), ph0))
            s2 = max(s2, sll_strict(D2, float(t), ph0))
            w1 = min(w1, wide_metrics(Dt, float(t), ph0, ip)[0])
            w2 = min(w2, wide_metrics(D2, float(t), ph0, ip)[0])
        res["%s%d" % (pl, t)] = [round(s1, 1), round(w1), round(s2, 1), round(w2)]
print(res)
json.dump({"7 лин. / 37 лин.": res}, open(os.path.join("paper", "twoway_lin37.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
