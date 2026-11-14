# -*- coding: utf-8 -*-
"""«Подобранное» распределение табл. IV по синтезу на излучателях ⌀6,2 -> specs/v_<k>_best2<case>.json, queue_best62.txt"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SP, IT = os.path.join(HERE, "specs"), os.path.join(HERE, "итог")
BASE = {"C3": "g25_d8_S", "C5": "g36_d8_S", "C1": "p20_d8_S", "B3": "g25_d6p8_S", "B4": "g32_d6p8_S"}
CASES = ("", "_E20", "_H20", "_D20")
SL = json.load(open(os.path.join(IT, "simple_laws.json"), encoding="utf-8"))
q = []
for k, base in BASE.items():
    L = json.load(open(os.path.join(IT, "laws_%s.json" % k), encoding="utf-8"))
    P = json.load(open(os.path.join(IT, "pareto_%s.json" % k), encoding="utf-8"))
    pts = [(f["Dbs"], f["worst"], f["amp"]) for f in P["front"]] + [(r["Dbs"], r["worst"], r["amp"]) for r in L["laws"] if r["vswr"] < 1.5]
    d04, w04 = SL[k]["cos² 0,4 (статья)"][:2]
    if k == "C1":
        b = min([p for p in pts if p[0] >= d04 - 1.0], key=lambda p: p[1])
    else:
        b = max([p for p in pts if p[1] <= w04 + 0.05], key=lambda p: p[0])
    print(k, "p0,4 синтез: КНД %.2f УБЛ %.2f | подбор: КНД %.2f УБЛ %.2f" % (d04, w04, b[0], b[1]))
    idx = {(round(x, 3), round(y, 3)): i for i, (x, y) in enumerate(L["pos"])}
    for c in CASES:
        d = json.load(open(os.path.join(SP, base + c + ".json"), encoding="utf-8"))
        d["name"] = "v_%s_best2%s" % (k, c)
        d["layout"] = [[p[0], p[1], round(float(b[2][idx[(round(p[0], 3), round(p[1], 3))]]), 4)] + list(p[3:]) for p in d["layout"]]
        d["verify"] = True
        json.dump(d, open(os.path.join(SP, d["name"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        q.append(d["name"])
open(os.path.join(HERE, "queue_best62.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(q) + "\n")
