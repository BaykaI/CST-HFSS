# -*- coding: utf-8 -*-
"""Серия C: подъём антенны реалистично. Мачта (металл, r 10) или экран кабеля (r 2,5) от грани до земли антенны
с зазором 1 мм (без гальваники с кубом), подъём 80/150; подъём 80 + воротник 80."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar

def mast(ga, r):
    return [{"cyl": [0, 0, r, 0, 0, ga - 1.0], "g": "mast"}]

J = []
for ga in (80, 150):
    J.append(["C24C_mast_%d" % ga, P(g_air=float(ga), xb=mast(ga, 10.0))])
    J.append(["C24C_cab_%d" % ga, P(g_air=float(ga), xb=mast(ga, 2.5))])
J.append(["C24C_cab80_col80", P(g_air=80.0, xb=mast(80, 2.5) + collar(80))])
J.append(["C24C_mast40", P(g_air=40.0, xb=mast(40, 10.0))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
