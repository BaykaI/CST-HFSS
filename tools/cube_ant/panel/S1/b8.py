# -*- coding: utf-8 -*-
"""Пачка 8: сходимость по сетке. S1_f3 (цилиндры галтелей из вакуума, только линии сетки) сломал расчёт так же, как
S1_f1 (галтели PEC), а сетка fine с кабелем (S1_f2) совпала с std (S1_e2). Проверки на S1_e2:
  S1_f4 - сетка nwl 45 / nbox 45 / ratio 50 (контроль сходимости по README), ввод pin;
  S1_f5 - галтели PEC на сетке fine (32/32/40), ввод pin.
  python b8.py [go]"""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

m = L.load("S1_e2")
g = dict(m["params"]["_geo"])
g.pop("desc", None)
jobs = []
kw = dict(g, mesh={"nwl": 45, "nbox": 45, "ratio": 50}, desc="S1 S1_e2: сетка 45/45/50 (сходимость)")
jobs.append(["S1_f4", G.build(**kw)])
kw = dict(g, mesh="fine", fil=0.25, fil_w=0.2, desc="S1 S1_e2: галтели PEC на сетке fine")
jobs.append(["S1_f5", G.build(**kw)])
for t, P in jobs:
    Q, mesh, ffl, warn, geo = L.prepare(P)
    print(t, P["_H"], warn, mesh, P["desc"])
if "go" in sys.argv:
    print(L.enqueue("qopt.json", jobs))
json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b8.json", "w", encoding="utf-8"), ensure_ascii=False)
