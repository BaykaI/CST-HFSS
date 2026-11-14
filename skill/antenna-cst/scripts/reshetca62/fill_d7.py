# -*- coding: utf-8 -*-
"""Промежуточный шаг 7 мм (перемычка 0,8 мм между каналами ⌀6,2): 6 расстановок × (Т, ТУ) × 4 луча -> specs, queue_d7.txt"""
import json

import numpy as np

from layouts import grid, plus, scan_specs


def load(n):
    return json.load(open("specs/%s.json" % n, encoding="utf-8"))


def plus_cos(d, ped=0.4):
    pts = [p[:2] for p in plus(d)]
    R = max(np.hypot(x, y) for x, y in pts) + d / 2
    return [[x, y, round(ped + (1 - ped) * np.cos(np.pi * np.hypot(x, y) / (2 * R)) ** 2, 4)] for x, y in pts]


def layout(kind, d):
    return {"p20": lambda: plus(d), "p20T": lambda: plus_cos(d), "g21": lambda: grid(5, d, cut_corners=1),
            "g25": lambda: grid(5, d), "g32": lambda: grid(6, d, cut_corners=1), "g36": lambda: grid(6, d)}[kind]()

q = []
for el in ("S", "SL16"):
    ref = load("g32_d6p5_%s" % el)
    for kind in ("p20", "g21", "g25", "g32", "g36", "p20T"):
        name = "%s_d7_%s" % (kind, el)
        s = {"name": name, "layout": layout(kind, 7.0), "elem": ref["elem"], "metal": "plate", "mesh": 12, "sym": True,
             "tand": 0.0055, "plate_margin": ref["plate_margin"], "matrix": {"layout": kind, "pitch": 7.0, "elem": el}}
        json.dump(s, open("specs/%s.json" % name, "w"), indent=1)
        q.append(name)
        q += scan_specs(name)
order = {"": 0, "_E20": 1, "_H20": 1, "_D20": 2}
q.sort(key=lambda n: order[next((s for s in ("_E20", "_H20", "_D20") if n.endswith(s)), "")])
open("queue_d7.txt", "w", encoding="utf-8", newline="\n").write("\n".join(q) + "\n")
print(len(q))
