# -*- coding: utf-8 -*-
"""Переоценка готовых широких лучей строгим УБЛ (без нового подбора) -> итог/strict_eval.json"""
import glob
import json
import os

import numpy as np

from synth import Array, steer
from wide_lib import pattern
from strict_lib import sll_strict

PL = {"E": 90.0, "H": 0.0, "D": 45.0}


def worst_strict(A, aw, Th):
    s = -99.0
    for th0 in np.arange(0, Th + 0.1, 2 if Th else 1):
        for pl, ph0 in ([("E", 90.0)] if th0 == 0 else PL.items()):
            a = steer(A.pos, aw, float(th0), ph0)
            for f in ("33", "34", "35"):
                s = max(s, sll_strict(pattern(A, a, f), float(th0), ph0))
    return s


out, cache = {}, {}
jobs = []
for f in glob.glob("итог/wfix_pp_*.json"):
    d = json.load(open(f, encoding="utf-8"))
    for k, v in d.items():
        if isinstance(v, dict) and "ph" in v:
            jobs.append((os.path.basename(f), d["pp"], 20.0, v["ph"], None, v.get("sll")))
for f in glob.glob("итог/xphase_pp_*.json"):
    d = json.load(open(f, encoding="utf-8"))
    v = d.get("20", {}).get("phase")
    if v:
        jobs.append((os.path.basename(f), d["pp"], 20.0, v["ph"], None, None))
for pp in ("pp_g21_d7p2_K", "pp_g32_d7p2_K", "pp_g36_d7p2_K", "pp_g25_d7p2_K"):   # широкие по нормали (лучшие)
    best = None
    for f in glob.glob("итог/wphase_%s_*.json" % pp):
        d = json.load(open(f, encoding="utf-8"))
        for v in (d["fam"].values() if "fam" in d else [d["best"]]):
            if v["ok"] and (best is None or v["W"] > best["W"]):
                best = v
    if best:
        jobs.append(("wphase_best", pp, 0.0, best["ph"], best["W"], best["sll"]))
for name, pp, Th, ph, W, sl in jobs:
    if pp not in cache:
        cache[pp] = Array(pp)
    s = worst_strict(cache[pp], np.exp(1j * np.radians(ph)), Th)
    out[name + "|" + pp + "|%g" % Th] = {"strict": s, "old": sl, "W": W}
    print("%-40s %-16s Θ=%2g: прежний УБЛ %s, строгий %.1f дБ" % (name, pp, Th, "%.1f" % sl if sl is not None else "—", s), flush=True)
json.dump(out, open("итог/strict_eval.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
