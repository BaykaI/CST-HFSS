# -*- coding: utf-8 -*-
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import bstr
T = {r["tag"]: r for r in json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))}
tags = sys.argv[1:]
for t in tags:
    r = T.get(t)
    if not r: print(t, "нет"); continue
    law = 2 * np.degrees(np.arctan(336 / r["w20"])) if r["w20"] > 0 else float("nan")
    fb = lambda b: ("%.3f-%.3f" % tuple(b)) if b else "-"
    print("%-26s K1,4 %s (%3.0f) K2 %3.0f Kmax %.2f | КЭ245 %.2f КЭ>=0,7 %s (%3.0f) | G %.2f | f1 %s ph1 %3.0f закон %3.0f (%+3.0f) | отн %.2f/%.2f/%.2f фаза %.0f/%.0f/%.0f | %s" % (
        t, fb(r["b14"]), r["w14"], r["w20"], r["kmax"], r["e245"], fb(r["be"]), r["we"], r["G245"], ("%.3f" % r["f1"]) if r.get("f1") else "-", r.get("ph1", float("nan")), law, r.get("ph1", float("nan")) - law,
        r["rat240"], r["rat245"], r["rat250"], r["ph240"], r["ph245"], r["ph250"], bstr(r)))
