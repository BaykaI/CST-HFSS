# -*- coding: utf-8 -*-
"""Таблица sur_data.json: параметры МП, моды (общая Q и раздельные Qu/Qv), полосы.  sur_table.py [теги]"""
import json
import os
import sys

import numpy as np

D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sur_data.json"), encoding="utf-8"))
sel = set(sys.argv[1:])
fmt = lambda b: "-" if not b else "%.3f-%.3f(%3d)" % (b[0], b[1], round(1000 * (b[1] - b[0])))
print("%-18s %2s %5s %5s %5s %4s %4s %3s %4s %5s %5s %3s | %5s %5s %4s %4s %5s | %5s %4s %5s %4s %4s %4s %4s | %-19s %-19s %-19s %4s %4s %4s" % (
    "тег", "N", "pm", "am", "amy", "tm", "gm", "rot", "ccut", "cscl", "cm", "Sm", "fu1", "fv1", "Q1", "qs1", "cent",
    "fu", "Qu", "fv", "Qv", "|C|", "argC", "res", "K<=1,4", "КЭ>=0,7 (2,45)", "КЭ>=0,7 (макс)", "Kmx", "Emn", "Dt"))
for r in D:
    if sel and r["tag"] not in sel:
        continue
    p = r["p"]
    if "fu1" not in r or "fu" not in r:
        print(r["tag"], "нет подгонки", r.get("err1"), r.get("err2"))
        continue
    print("%-18s %2s %5.1f %5.1f %5.1f %4.1f %4.1f %3.0f %4s %5.2f %5.1f %3.0f | %5.3f %5.3f %4.1f %4.2f %5.3f | %5.3f %4.1f %5.3f %4.1f %4.2f %+4.0f %4.2f | %-19s %-19s %-19s %4.2f %4.2f %4.2f" % (
        r["tag"][:18], p["Nm"], p["pm"], p["am"], p.get("amy") or p["am"], p["tm"], p["gm"], p.get("rot") or 0,
        p.get("ccut") or 0, p.get("cscale") or 0, p.get("cm") or 0, p["Sm"],
        r["fu1"], r["fv1"], r["Q1"], r["qs1"], np.sqrt(r["fu1"] * r["fv1"]),
        r["fu"], r["Qu"], r["fv"], r["Qv"], r["Ca"], r["Cph"], r["res2"],
        fmt(r["K14"]), fmt(r["E07"]), fmt(r["E07max"]), r["Kmax_b"], r["Emin_b"], r.get("Dtot", np.nan)))
