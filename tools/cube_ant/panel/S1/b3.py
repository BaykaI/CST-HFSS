# -*- coding: utf-8 -*-
"""Пачка 3: конечная разность по rp3 и проверка замены кольца перемычки (r0,84, зазор 0,3) островком r1,5 с широким
зазором окна при той же электростатической ёмкости cj (estat): островок меньше чувствителен к подтраву (вдвое) и к
галтели припоя (в 7 раз)."""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

g = dict(L.load("S1_a2")["params"]["_geo"])
g.pop("desc", None)
jobs = []
kw = dict(g, rp3=13.8, desc="S1 S1_a2: КР rp3 +0,8")
jobs.append(["S1_b5", G.build(**kw)])
cj = G.cj_of(0.84, 0.30)
jw = round(G.jwin_for(cj, 1.5), 3)
kw = dict(g, r_jr=1.5, jwin=jw, desc="S1 S1_a2 с островком перемычки r1,5 и окном r%.3f (зазор %.3f, cj %.4f пФ как у кольца r0,84/0,3)"
          % (1.5 + jw, jw, cj))
jobs.append(["S1_c1", G.build(**kw)])
for t, P in jobs:
    Q, mesh, ffl, warn, geo = L.prepare(P)
    print(t, P["_H"], warn, G.rules(P["_geo"]), P["desc"])
if "go" in sys.argv:
    print(L.enqueue("q.json", jobs))
json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b3.json", "w", encoding="utf-8"), ensure_ascii=False)
