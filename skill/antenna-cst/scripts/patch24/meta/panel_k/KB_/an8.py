# -*- coding: utf-8 -*-
"""Закон «разность фаз против полосы K<=2»: ph(f1) = 2 atan(c / w20). Остатки показывают, кто менял расщепление мод."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import line, bstr
from an6 import sig
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))
R = [r for r in T if "ff" not in r["extra"] and r["w20"] > 150 and r.get("f1") and 2.33 <= r["f1"] <= 2.56 and not r["tag"].startswith("TOL")]
c = 336.0
for r in R: r["pred"] = float(2 * np.degrees(np.arctan(c / r["w20"]))); r["res"] = r["ph1"] - r["pred"]
res = np.array([r["res"] for r in R])
print("вариантов", len(R), "ср. остаток %.1f СКО %.1f" % (res.mean(), res.std()))
import collections
fam = collections.defaultdict(list)
for r in R: fam[sig(r)].append(r["res"])
for k, v in sorted(fam.items(), key=lambda x: -len(x[1])):
    print("%-50s N %3d остаток ср. %+5.1f мин %+5.1f макс %+5.1f" % (k, len(v), np.mean(v), np.min(v), np.max(v)))
print("== выше закона больше чем на 8°")
for r in sorted(R, key=lambda r: -r["res"]):
    if r["res"] > 8: print("ост %+4.0f f1 %.3f ph1 %3.0f | %s" % (r["res"], r["f1"], r["ph1"], line(r)[:215]))
