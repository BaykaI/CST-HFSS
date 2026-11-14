# -*- coding: utf-8 -*-
"""Спецификации полноволновой проверки широкого луча «набор + таблица фаз» на скане θ0:
  python make_fwset.py <тег> <pp> <θ0> <пл>:<набор> [<пл>:<набор> ...]  -> specs/<тег>_<пл><θ0>.json, итог/<тег>_plan.json, queue_<тег>.txt"""
import json
import os
import sys
import numpy as np
from synth import Array, steer
from scan_study import PLANES

tag, pp, t = sys.argv[1], sys.argv[2], float(sys.argv[3])
A = Array(pp)
x, y = A.pos.T
r = np.hypot(x, y)
base = json.load(open(r"specs\fw6_hex37G_w7E20.json", encoding="utf-8"))
plan, q = {}, []
for arg in sys.argv[4:]:
    pl, NAME = arg.split(":")
    R = json.load(open(r"итог\%s_%s_%s_%s.json" % (os.environ.get("PREF", "perang3"), pp, NAME, os.environ.get("W0", "20")), encoding="utf-8"))["res"]["%s%g" % (pl, t)]
    b, *extra = NAME.split("+")
    on = np.array(sorted(set(np.where(r < 7.5)[0]) | {int(e) for e in extra}))
    ref = on[np.argmin(r[on])]
    oth = [i for i in on if i != ref]
    a = np.zeros(A.N, complex)
    a[ref] = 1
    a[oth] = np.exp(1j * np.radians(R["ph"]))
    aa = steer(A.pos, a, t, PLANES[pl][0])
    s = dict(base)
    s["layout"] = [[float(x[i]), float(y[i]), float(abs(aa[i]).round(6)), float(np.degrees(np.angle(aa[i])).round(2))] for i in range(A.N)]
    n = "%s_%s%g" % (tag, pl, t)
    s["name"] = n
    if pp != "pp_hex37_d7p2_G":                                                # гибрид/другой излучатель: элементы из pp-спецификации
        sp = json.load(open(r"specs\%s.json" % pp, encoding="utf-8"))
        for k in ("elem", "elems", "etype", "stagger", "rowpitch"):
            if k in sp:
                s[k] = sp[k]
    json.dump(s, open(r"specs\%s.json" % n, "w", encoding="utf-8"), ensure_ascii=False)
    plan[n] = {"pp": pp, "kind": "widescan", "plane": pl, "th0": t, "Theta": 20.0, "method": "набор %s + таблица фаз" % NAME,
               "model_W": R["W"], "model_D0": 0.0, "model_worst": R["sll"]}
    q.append(n)
json.dump(plan, open(r"итог\%s_plan.json" % tag, "w", encoding="utf-8"), ensure_ascii=False)
open("queue_%s.txt" % tag, "w", newline="\n").write("\n".join(q) + "\n")
print(q)
