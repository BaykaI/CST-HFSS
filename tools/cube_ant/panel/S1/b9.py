# -*- coding: utf-8 -*-
"""Пачка 9: снижение высоты. S1_e2 с полной высотой H (зазор шляпы g1 меньше, остальное как есть) - конечная разность
по H для суррогата.
  python b9.py тег H [go]"""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

tag, H = sys.argv[1], float(sys.argv[2])
m = L.load("S1_e2")
g = dict(m["params"]["_geo"])
g.pop("desc", None)
g1 = round(G.g1_for(H, g["g2"]), 4)
kw = dict(g, g1=g1, desc="S1 S1_e2 на высоте %.1f (g1 %.3f)" % (H, g1))
jobs = [[tag, G.build(**kw)]]
for t, P in jobs:
    Q, mesh, ffl, warn, geo = L.prepare(P)
    print(t, P["_H"], warn, P["desc"])
if "go" in sys.argv:
    print(L.enqueue("qopt.json", jobs))
    json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b9_%s.json" % tag, "w", encoding="utf-8"), ensure_ascii=False)
