# -*- coding: utf-8 -*-
"""Серия R (гекса): печатная пластина PETG (eps 2,6, tgd 0,01) квадратным кольцом на грани вокруг антенны:
внутренний вырез 104 (зазор 2 до платы 100), наружу до ребра 300 (или до фланца воротника 260), толщина t;
медь антенны FS_c3 как есть (штыри ⌀1,5)."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar, A

PETG = {"eps": 2.6, "tand": 0.01}

def slab(t, out=A, inn=52.0, z0=0.0, g="petg"):
    return [{"brick": [-out, out, -out, out, z0, z0 + t], "g": g, "mat": PETG},
            {"brick": [-inn, inn, -inn, inn, z0 - 0.01, z0 + t + 0.01], "g": g, "mat": PETG, "cut": 1}]

J = []
for t in (10, 20, 30):
    J.append(["C24R_petg%d" % t, P(xb=slab(float(t)))])
for t in (20, 30):
    J.append(["C24R_petg%d_col80" % t, P(xb=slab(float(t), out=129.5) + collar(80))])
J.append(["C24R_petg30_on_flange", P(xb=slab(30.0, out=129.5) + slab(29.0, out=A + 11.0, inn=129.5, z0=1.0, g="petg2") + collar(80))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
