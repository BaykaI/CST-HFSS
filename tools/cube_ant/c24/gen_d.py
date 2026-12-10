# -*- coding: utf-8 -*-
"""Серия D: двухполосный дроссель с B3 СНАРУЖИ: юбка B8 (g 10, глубина 80) и вокруг неё юбка B3 (g 16, глубина D3),
общий фланец сверху: щель B3 между юбками открыта вниз на -D3. (Серия B ставила B3 внутрь щели B8 - без влияния.)"""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar

J = []
for D3 in (35, 40, 45):
    J.append(["C24D_ext_%d" % D3, P(xb=collar(80, g=10.0) + collar(D3, g=16.0))])
J.append(["C24D_ext_40_w", P(xb=collar(80, g=10.0) + collar(40, g=25.0))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
