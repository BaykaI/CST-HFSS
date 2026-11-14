# -*- coding: utf-8 -*-
"""Гильзовый излучатель Г (подстроен под волновод ⌀6,2, opt_g62.py): шаг 8 мм, 5 расстановок × 4 луча + одиночный -> queue_g.txt"""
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

import sys
EL = json.load(open("work/opt_%s.json" % sys.argv[1]))["best"][0]
dst, hst, prot, h1 = EL
elem = {"guide": [[3.1, -34.1, -h1], [3.6, -h1, 0]],
        "diel": [["cyl", dst / 2, 0, -h1, -h1 + hst], ["cyl", 3.6, 0, -h1 + hst, prot], ["cone", 3.6, 0.5, prot, prot + 28.0]], "wall": 0.25}
base = {"elem": elem, "metal": "plate", "mesh": 12, "sym": True, "tand": 0.0055}
json.dump(dict(base, name="s1_G", layout=[[0, 0, 1]], plate_margin=4.4), open("specs/s1_G.json", "w"), indent=1)
q = ["s1_G"]
for kind in ("p20T", "g21", "g25", "g32", "g36"):
    name = "%s_d8_G" % kind
    s = dict(base, name=name, layout=layout(kind, 8.0), plate_margin=1.0, matrix={"layout": kind, "pitch": 8.0, "elem": "G"})
    json.dump(s, open("specs/%s.json" % name, "w"), indent=1)
    q.append(name)
    q += scan_specs(name)
order = {"": 0, "_E20": 1, "_H20": 1, "_D20": 2}
q.sort(key=lambda n: order[next((s for s in ("_E20", "_H20", "_D20") if n.endswith(s)), "")])
open("queue_g.txt", "w", encoding="utf-8", newline="\n").write("\n".join(q) + "\n")
print(len(q))
