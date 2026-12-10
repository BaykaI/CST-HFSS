# -*- coding: utf-8 -*-
"""Серия Q (гекса): допуски технологичных деталей кандидата C24P_c1 (медь и штыри как у c1, gpu, без dry)."""
import sys, copy, os
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
os.environ["RT_ENV"] = "pcb_r10"
import cubelib as L
import gen_m
import gen_o
from gen_a import collar
from retune import build

PC1 = [24.452, 29.219, 4.661, 1.767, 15.838]

def env(dh=0.0, D=80.0, g=10.0, sx=0.0):
    lv0 = gen_m.LV
    gen_o.LV = tuple((a, h + dh) for a, h in lv0)
    xb = gen_o.pcb()
    gen_o.LV = lv0
    for it in xb:
        if "brick" in it:
            b = it["brick"]; it["brick"] = [b[0] + sx, b[1] + sx] + b[2:]
    return xb + collar(D, g=g)

V = {"nom": {}, "dhm1": dict(dh=-1.0), "dhp1": dict(dh=1.0), "D75": dict(D=75.0), "D85": dict(D=85.0),
     "g5": dict(g=5.0), "g15": dict(g=15.0), "sx2": dict(sx=2.0)}
J = []
for k, kw in V.items():
    P = build("C24Q_" + k, PC1)
    P.update(dry=0, keep=0)
    P["xb"] = env(**kw)
    J.append(["C24Q_" + k, P])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
