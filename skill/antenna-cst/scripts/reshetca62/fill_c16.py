# -*- coding: utf-8 -*-
"""Группа C': шаг 8 мм, тонкий излучатель S со стержнем 16 мм (как B'), все 5 расстановок × 4 луча -> specs + queue_c16.txt"""
import json
import os

from layouts import grid, plus, scan_specs

os.chdir(os.path.dirname(os.path.abspath(__file__)))
ref = json.load(open("specs/g32_d6p5_SL16.json", encoding="utf-8"))
LAY = {"p20": lambda d: plus(d), "g21": lambda d: grid(5, d, cut_corners=1), "g25": lambda d: grid(5, d),
       "g32": lambda d: grid(6, d, cut_corners=1), "g36": lambda d: grid(6, d)}
q = []
for k, f in LAY.items():
    name = "%s_d8_SL16" % k
    s = {"name": name, "layout": f(8.0), "elem": ref["elem"], "metal": "plate", "mesh": 12, "sym": True, "tand": 0.0055,
         "plate_margin": ref["plate_margin"], "matrix": {"layout": k, "pitch": 8.0, "elem": "SL16"}}
    json.dump(s, open("specs/%s.json" % name, "w"), indent=1)
    q.append(name)
    q += scan_specs(name)
order = {"": 0, "_E20": 1, "_H20": 1, "_D20": 2}
q.sort(key=lambda n: order[next((x for x in ("_E20", "_H20", "_D20") if n.endswith(x)), "")])
open("queue_c16.txt", "w", encoding="utf-8", newline="\n").write("\n".join(q) + "\n")
print(len(q), " ".join(q))
