# -*- coding: utf-8 -*-
"""Серия H: круглые кольца-гофры, отодвинутые от углов платы (r0 90-110), с воротником B8 80 мм."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar
from gen_g import rings

J = []
for r0, h in ((100, 21), (100, 25), (110, 25), (90, 25)):
    J.append(["C24H_r%d_h%d" % (r0, h), P(xb=rings(h, r0=float(r0)))])
for r0, h in ((90, 21), (100, 21), (100, 25)):
    J.append(["C24H_r%d_h%d_col80" % (r0, h), P(xb=rings(h, r0=float(r0)) + collar(80))])
J.append(["C24H_r90_h21_s12", P(xb=rings(21, s=12.0, r0=90.0))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
        print(t, len(p["xb"]))
    L.enqueue("c24/q24.json", J)
