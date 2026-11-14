# -*- coding: utf-8 -*-
"""Сравнение решёток с излучателем Т в канале ⌀5,8 (статья) и ⌀6,2 (w62_*): КСВН, КНД, УБЛ -> итог\\cmp62.json"""
import json
import os

import numpy as np

from metrics import metrics, beam2d, vs_stats

HERE = os.path.dirname(os.path.abspath(__file__))
FR = ("33", "34", "35")
NM = {"g25_d8_S": "5×5, шаг 8 мм", "p20_d8_S": "крест, шаг 8 мм", "g25_d6p5_S": "5×5, шаг 6,5 мм"}
out = {}
for b, title in NM.items():
    row = {}
    for tag, pre in (("5.8", ""), ("6.2", "w62_")):
        r = {}
        for c in ("", "_D20", "_E20", "_H20"):
            n = pre + b + c
            if not os.path.exists(os.path.join(HERE, "work", n + "_out", "summary.json")):
                continue
            bb = [beam2d(n, f) for f in FR]
            r[c or "_0"] = {"vswr": round(vs_stats(metrics(n), 33, 35)[0], 3), "D": [round(x["Dmax"], 2) for x in bb],
                            "sll": round(max(x["sll"] for x in bb), 2)}
        row[tag] = r
    out[title] = row
    for tag in ("5.8", "6.2"):
        r = row[tag]
        if r:
            print("%-16s ⌀%s  КСВН %.3f  КНД(норм.) %s  УБЛ худш. %.2f" % (title, tag, max(v["vswr"] for v in r.values()),
                  r.get("_0", {}).get("D"), max(v["sll"] for v in r.values())))
json.dump(out, open(os.path.join(HERE, "итог", "cmp62.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
