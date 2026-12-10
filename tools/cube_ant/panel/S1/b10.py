# -*- coding: utf-8 -*-
"""Пачка 10: галтели, перекрывающие медь (цилиндр PEC от низа листа, как сами штыри), сетка std. S1_f1/f3/f5
(цилиндры, стоящие на верхней грани тонкого листа меди) ломали расчёт одинаково при PEC и вакууме и на std и на fine:
вероятно, тело на грани листа портит модель тонкого листа (TST) в этих ячейках.
  python b10.py [go]"""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

m = L.load("S1_e2")
g = dict(m["params"]["_geo"])
g.pop("desc", None)
kw = dict(g, fil=0.25, fil_w=0.2, fil_in=1, desc="S1 S1_e2 + галтели PEC, перекрывающие медь листа")
jobs = [["S1_f6", G.build(**kw)]]
for t, P in jobs:
    Q, mesh, ffl, warn, geo = L.prepare(P)
    print(t, P["_H"], warn, P["desc"], P["pins"][-1])
if "go" in sys.argv:
    print(L.enqueue("q.json", jobs))
json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b10.json", "w", encoding="utf-8"), ensure_ascii=False)
