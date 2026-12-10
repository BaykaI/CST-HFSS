# -*- coding: utf-8 -*-
"""Пачка 2: проба подтрава на лучшем из пачки 1 и конечные разности для суррогата.
  python b2.py база [go]"""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

base = sys.argv[1]
g = dict(L.load(base)["params"]["_geo"])
g.pop("desc", None)


def mk(tag, ch, d):
    kw = dict(g)
    kw.update(ch)
    kw["desc"] = "S1 %s: %s" % (base, d)
    P = G.build(**kw)
    return [tag, P], G.rules(kw)


cand = {
    "S1_b1": (dict(etch=0.05), "подтрав 0,05 по всему контуру меди (зазоры ёмкостей шире на 0,1)"),
    "S1_b2": (dict(p8=round(g["p8"] + 0.8, 3), pins8=None), "КР p8 +0,8"),
    "S1_b3": (dict(r_d=round(g["r_d"] - 0.6, 3)), "КР r_d -0,6"),
    "S1_b4": (dict(r_i=round(g["r_i"] + 0.4, 3)), "КР r_i +0,4"),
    "S1_b5": (dict(rp3=round(g["rp3"] + 0.8, 3)), "КР rp3 +0,8"),
    "S1_b6": (dict(g2=g["g2"] + 0.6, g1=round(g["g1"] - 0.6, 4)), "КР g2 +0,6 при той же высоте"),
}
sel = [a for a in sys.argv[2:] if a in cand]
jobs = []
for t in sel:
    ch, d = cand[t]
    j, bad = mk(t, ch, d)
    jobs.append(j)
    Q, mesh, ffl, warn, geo = L.prepare(j[1])
    print(t, j[1]["_H"], warn, bad, j[1]["desc"])
if "go" in sys.argv:
    print(L.enqueue("q.json", jobs))
    old = json.load(open(r"C:\WORK\cube_ant\panel\S1\jobs_b2.json", encoding="utf-8")) if \
        __import__("os").path.exists(r"C:\WORK\cube_ant\panel\S1\jobs_b2.json") else []
    json.dump(old + jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b2.json", "w", encoding="utf-8"), ensure_ascii=False)

