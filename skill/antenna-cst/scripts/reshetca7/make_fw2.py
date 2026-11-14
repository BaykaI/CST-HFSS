# -*- coding: utf-8 -*-
"""Полноволновая проверка решений «амплитуды и фазы» (итог/wboth_*.json) -> specs/fw2_*.json, queue_fw2.txt, итог/fw2_plan.json"""
import json
import os

import numpy as np

from synth import steer

PLANES = {"E": 90.0, "H": 0.0}
JOBS = [("pp_p20_d7p2_U", "20", [("E", 0), ("E", 20), ("H", 20)]), ("pp_g21_d7p2_K", "10", [("E", 10), ("H", 10)]),
        ("pp_g21_d8_K", "0", [("E", 0)]), ("pp_g32_d7p2_K", "0", [("E", 0)])]
q, plan = [], {}
for pp, T, angs in JOBS:
    v = json.load(open(os.path.join("итог", "wboth_%s.json" % pp), encoding="utf-8"))[T]
    S = json.load(open(os.path.join("итог", "scan_%s.json" % pp), encoding="utf-8"))
    pos = np.array(S["pos"])
    aw = np.array(v["amp"]) * np.exp(1j * np.radians(v["ph"]))
    for pl, t in angs:
        a = steer(pos, aw, float(t), PLANES[pl])
        s = json.load(open(os.path.join("specs", pp + ".json"), encoding="utf-8"))
        for k in ("exc_ports", "matrix"):
            s.pop(k, None)
        nm = "fw2_%s_s%s_%s%d" % (pp[3:], T, pl, t)
        s.update(name=nm, sym="none", fr=[33, 34, 35])
        s["layout"] = [[x, y, round(float(abs(a[i]) / abs(a).max()), 4), round(float(np.degrees(np.angle(a[i]))), 2)]
                       for i, (x, y, *_) in enumerate(s["layout"])]
        json.dump(s, open(os.path.join("specs", nm + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        q.append(nm)
        plan[nm] = {"pp": pp, "kind": "widescan" if t or T != "0" else "wide0", "Theta": float(T), "plane": pl, "th0": float(t),
                    "method": "амплитуды и фазы", "model_W": v["W"], "model_D0": 0.0}
open("queue_fw2.txt", "w", newline="\n").write("\n".join(q) + "\n")
json.dump(plan, open(os.path.join("итог", "fw2_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(q))
