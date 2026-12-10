# -*- coding: utf-8 -*-
"""Пачка 7: проверка, сетка или физика. S1_e2 с теми же цилиндрами галтелей, но из вакуума (только линии сетки, без
металла): если результат как у S1_f1 - виновата сетка (ёмкости зазоров плохо разрешены), если как у S1_e2 - галтели.
  python b7.py [go]"""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

m = L.load("S1_e2")
g = dict(m["params"]["_geo"])
g.pop("desc", None)
kw = dict(g, fil=0.25, fil_w=0.2, fil_mat="Vacuum", desc="S1 S1_e2 + цилиндры галтелей из вакуума (только сетка)")
jobs = [["S1_f3", G.build(**kw)]]
for t, P in jobs:
    Q, mesh, ffl, warn, geo = L.prepare(P)
    print(t, P["_H"], warn, P["desc"], P["pins"][-1])
if "go" in sys.argv:
    print(L.enqueue("qopt.json", jobs))
json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b7.json", "w", encoding="utf-8"), ensure_ascii=False)
