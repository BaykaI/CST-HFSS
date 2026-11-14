# -*- coding: utf-8 -*-
"""Дозаполнение: крест 20 со спадом cos² (расстановка 6) для групп C′ (8 мм) и B′ (6,5 мм) со стержнем 16 мм -> queue_t16.txt"""
import json
import os

import numpy as np

from layouts import plus, scan_specs

os.chdir(os.path.dirname(os.path.abspath(__file__)))
ref = json.load(open("specs/g32_d6p5_SL16.json", encoding="utf-8"))


def plus_cos(d, ped=0.4):                      # тот же закон, что в fill_specs.py
    pts = [p[:2] for p in plus(d)]
    R = max(np.hypot(x, y) for x, y in pts) + d / 2
    return [[x, y, round(ped + (1 - ped) * np.cos(np.pi * np.hypot(x, y) / (2 * R)) ** 2, 4)] for x, y in pts]


q = []
for d, tag in ((8.0, "8"), (6.5, "6p5")):
    name = "p20T_d%s_SL16" % tag
    s = {"name": name, "layout": plus_cos(d), "elem": ref["elem"], "metal": "plate", "mesh": 12, "sym": True, "tand": 0.0055,
         "plate_margin": ref["plate_margin"], "matrix": {"layout": "p20T", "pitch": d, "elem": "SL16"}}
    json.dump(s, open("specs/%s.json" % name, "w"), indent=1)
    q += [name] + scan_specs(name)
# сверка закона спада с уже посчитанным p20T_d8_S
a = sorted(set(p[2] for p in json.load(open("specs/p20T_d8_S.json", encoding="utf-8"))["layout"]))
b = sorted(set(p[2] for p in plus_cos(8.0)))
assert a == b, (a, b)
open("queue_t16.txt", "w", encoding="utf-8", newline="\n").write("\n".join(q) + "\n")
print(len(q), " ".join(q))
