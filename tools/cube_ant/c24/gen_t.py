# -*- coding: utf-8 -*-
"""Серия T (гекса): колпак PETG + юбка, отодвинутая от колпака (не грузить краевое поле шляпы в B8):
дно 2 мм от стенки колпака (54) до r_in, толстая юбка t от r_in до out (125 = одна деталь на столе P1S, 150 = 4 части)."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar
from gen_s import cap, PETG, PETG50

def skirt2(t, rin, out=125.0, m=PETG, floor=2.0):
    return [{"brick": [-out, out, -out, out, 0.0, floor], "g": "floor", "mat": m},
            {"brick": [-54, 54, -54, 54, -0.01, floor + 0.01], "g": "floor", "mat": m, "cut": 1},
            {"brick": [-out, out, -out, out, floor, t], "g": "skirt", "mat": m},
            {"brick": [-rin, rin, -rin, rin, floor - 0.01, t + 0.01], "g": "skirt", "mat": m, "cut": 1}]

J = []
for t, rin in ((20, 80), (20, 95), (30, 95), (30, 80)):
    J.append(["C24T_sk%d_r%d" % (t, rin), P(xb=cap() + skirt2(float(t), float(rin)))])
J.append(["C24T_sk30_r95_i50", P(xb=cap() + skirt2(30.0, 95.0, m=PETG50))])
J.append(["C24T_sk30_r95_full", P(xb=cap() + skirt2(30.0, 95.0, out=150.0))])
J.append(["C24T_sk30_r95_col80", P(xb=cap() + skirt2(30.0, 95.0) + collar(80))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
