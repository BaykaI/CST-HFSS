# -*- coding: utf-8 -*-
"""Серия B: уточнение воротника B8 (глубина 70/90) и двухполосный дроссель (B3 ~λ/4 = 40 мм внутри B8)."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar

J = []
for D in (70, 90):
    J.append(["C24B_col_D%d" % D, P(xb=collar(D))])
for D3 in (30, 40, 50):
    J.append(["C24B_b3_D%d" % D3, P(xb=collar(D3, g=5.0))])
for D3 in (35, 45):
    J.append(["C24B_dual_D80_%d" % D3, P(xb=collar(80, g=20.0) + collar(D3, g=5.0))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J), "поставлено")
