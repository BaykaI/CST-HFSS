# -*- coding: utf-8 -*-
"""Серия J: кольца, меньше роняющие R в B8: без ближнего кольца (r0 117), ближнее ниже (ступенька), с воротником 80."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar

def ring(r, h, t=1.0):
    return {"cyl": [0, 0, r, r - t, 0.0, h], "g": "ring"}

V = {
    "r117_h25": [ring(117, 25), ring(134, 25)],
    "r117_h30": [ring(117, 30), ring(134, 30)],
    "st_15_25": [ring(100, 15), ring(117, 25), ring(134, 25)],
    "st_10_20_30": [ring(100, 10), ring(117, 20), ring(134, 30)],
    "r134_h30": [ring(134, 30), ring(145, 30)],
}
J = [["C24J_%s_col80" % k, P(xb=v + collar(80))] for k, v in V.items()]
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
