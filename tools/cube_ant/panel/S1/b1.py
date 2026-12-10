# -*- coding: utf-8 -*-
"""Пачка 1 (q.json): односторонние платы, островок ввода r 3,5 с зазором 0,3 в слое диска (как SS_ring35),
штыри диска сквозь плату шляпы; ёмкость перемычек восстанавливается кольцом r_jr (зазор 0,3) вместо нижних колец.
SS_hat1 и SS_ring35 показали: без нижних колец перемычек B3 разваливается (2,7), ёмкости перемычки не хватает."""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

jobs = []
for tag, rj in (("S1_a1", 0.76), ("S1_a2", 0.84), ("S1_a3", 0.92)):
    kw = dict(r_i=3.5, s_f=0.3, r_jr=rj, jwin=0.3,
              desc="S1 H21 односторонние: островок r3,5/0,3, кольцо перемычки r%.2f/0,3" % rj)
    P = G.build(**kw)
    bad = G.rules(kw)
    jobs.append([tag, P])
    Q, mesh, ffl, warn, geo = L.prepare(P)
    print(tag, P["_H"], warn, bad, P["desc"])
if "go" in sys.argv:
    print(L.enqueue("q.json", jobs))
json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b1.json", "w", encoding="utf-8"), ensure_ascii=False)
