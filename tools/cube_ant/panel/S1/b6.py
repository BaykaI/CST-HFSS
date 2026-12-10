# -*- coding: utf-8 -*-
"""Пачка 6: систематика на S1_e2 - галтели припоя на всех пайках (fil 0,25 над медью, на 0,2 шире штыря; на кольце
перемычки не шире r_jr - 0,1 под маской) и сетка fine с кабелем в отверстие.
  python b6.py [go]"""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

base = "S1_e2"
m = L.load(base)
g = dict(m["params"]["_geo"])
g.pop("desc", None)
jobs = []
kw = dict(g, fil=0.25, fil_w=0.2, desc="S1 %s с галтелями припоя на всех пайках (0,25 x 0,2)" % base)
jobs.append(["S1_f1", G.build(**kw)])
kw = dict(g, mesh="fine", feed="coax", npw=25, desc="S1 %s: сетка fine, кабель в отверстие (финальная проверка)" % base)
jobs.append(["S1_f2", G.build(**kw)])
for t, P in jobs:
    for k in ("x_p", "x_names"):
        if k in m["params"]:
            P[k] = m["params"][k]
    Q, mesh, ffl, warn, geo = L.prepare(P)
    print(t, P["_H"], geo["h_ant"], warn, P["desc"])
if "go" in sys.argv:
    print(L.enqueue("qopt.json", jobs))
json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b6.json", "w", encoding="utf-8"), ensure_ascii=False)
