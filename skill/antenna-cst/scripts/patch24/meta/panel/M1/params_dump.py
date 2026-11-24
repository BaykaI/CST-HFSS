# -*- coding: utf-8 -*-
"""Параметры МП всех прогонов (только чтение runs/*/metrics.json)."""
import glob
import json
import os

RUNS = r"C:\WORK\patch24\meta\runs"
KEYS = ["ms", "Nm", "pm", "pmy", "am", "amy", "wm", "cm", "rot", "ccut", "cscale", "hcut", "tm", "gm", "Sm",
        "ms_shape", "ms_side", "eps_m"]
tags = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(RUNS, "*", "metrics.json")))
print("%-18s " % "tag" + " ".join("%6s" % k[:6] for k in KEYS))
for t in tags:
    m = json.load(open(os.path.join(RUNS, t, "metrics.json"), encoding="utf-8"))
    P = m.get("params", {})
    vals = []
    for k in KEYS:
        v = P.get(k, "")
        if isinstance(v, float):
            vals.append("%6.3g" % v)
        else:
            vals.append("%6s" % str(v)[:6])
    print("%-18s " % t + " ".join(vals))
# прочие ключи, отличные от умолчаний, у прогонов
extra = set()
for t in tags:
    m = json.load(open(os.path.join(RUNS, t, "metrics.json"), encoding="utf-8"))
    extra |= set(m.get("params", {}).keys())
print(sorted(extra))
