# -*- coding: utf-8 -*-
"""Полноволновая проверка решений для крестов (итог/xopt_*.json, сектор 20°): python make_fw3.py <pp> [вариант]"""
import json
import os
import sys

import numpy as np

from synth import steer

pp, var = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "refine")
PLANES = {"E": 90.0, "H": 0.0, "D": 45.0}
v = json.load(open(os.path.join("итог", "xopt_%s.json" % pp), encoding="utf-8"))["20"][var]
pos = np.array(json.load(open(os.path.join("итог", "scan_%s.json" % pp), encoding="utf-8"))["pos"])
aw = np.array(v["amp"]) * np.exp(1j * np.radians(v["ph"]))
pf = os.path.join("итог", "fw3_plan.json")
plan = json.load(open(pf, encoding="utf-8")) if os.path.exists(pf) else {}
q = []
for pl, t in (("E", 0), ("E", 10), ("H", 10), ("E", 20), ("H", 20), ("D", 20)):
    a = steer(pos, aw, float(t), PLANES[pl])
    s = json.load(open(os.path.join("specs", pp + ".json"), encoding="utf-8"))
    for k in ("exc_ports", "matrix"):
        s.pop(k, None)
    nm = "fw3_%s_%s_%s%d" % (pp[3:], var, pl, t)
    s.update(name=nm, sym="none", fr=[33, 34, 35])
    s["layout"] = [[x, y, round(float(abs(a[i]) / abs(a).max()), 4), round(float(np.degrees(np.angle(a[i]))), 2)]
                   for i, (x, y, *_) in enumerate(s["layout"])]
    json.dump(s, open(os.path.join("specs", nm + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    q.append(nm)
    plan[nm] = {"pp": pp, "kind": "widescan" if t else "wide0", "Theta": 20.0, "plane": pl, "th0": float(t),
                "method": "амплитуды и фазы (крест)", "model_W": v["W"], "model_D0": 0.0}
json.dump(plan, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
open("queue_fw3.txt", "a", newline="\n").write("\n".join(q) + "\n")
print(q)
