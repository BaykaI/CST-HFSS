# -*- coding: utf-8 -*-
"""Пачка 5 (qopt.json): устойчивый оптимум суррогата (углы C_j +-1,5 % и g2 +-0,1, запасная полоса B3 1,695-1,895)
и середина отрезка база - оптимум.
  python b5.py [go]"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402
import s1opt as O  # noqa: E402

O.GUARD = dict(B8=(0.871, 0.970), B3=(1.695, 1.895))
base, pb, Zb, Jm, rad = O.load_model()
best = None
for sd in range(8):
    p, d = O.search1(pb, Zb, Jm, rad, O.STEP, tr=1.5, starts=16, seed=sd, rob=True)
    if best is None or d["Jrob"] < best[1]["Jrob"]:
        best = (p, d)
p1, d1 = best
p3 = pb + 0.5 * (p1 - pb)
d3 = O.robust_val(pb, Zb, Jm, rad, p3, True, detail=True)
jobs = []
for tag, p, d in (("S1_e2", p1, d1), ("S1_e3", p3, d3)):
    p = [round(float(v), 3) for v in p]
    P, kw = O.make(p)
    print(tag, p, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items() if k != "pen"}, G.rules(kw))
    jobs.append([tag, P])
    O.log(dict(tag=tag, p=p, pred={k: v for k, v in d.items() if k != "pen"}, base=base))
if "go" in sys.argv:
    print(L.enqueue("qopt.json", jobs))
json.dump(jobs, open(r"C:\WORK\cube_ant\panel\S1\jobs_b5.json", "w", encoding="utf-8"), ensure_ascii=False)
