# -*- coding: utf-8 -*-
"""Серия G: гофры дальше от антенны (не грузить шляпу в B8) и круглые кольца (меньше неравномерность по азимуту)."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar, A
from gen_e import fins

def rings(h, s=17.0, r0=75.0, t=1.0, rmax=A - 1.0):
    xb, r = [], r0
    while r <= rmax:
        xb.append({"cyl": [0, 0, r, r - t, 0.0, h], "g": "ring"})
        r += s
    return xb

J = []
for a0 in (75, 90):
    for h in (16, 21):
        J.append(["C24G_fin_a%d_h%d" % (a0, h), P(xb=fins(h, a0=a0))])
for h in (16, 21, 25):
    J.append(["C24G_ring_h%d" % h, P(xb=rings(h))])
J.append(["C24G_ring_h21_r90", P(xb=rings(21, r0=90.0))])
J.append(["C24G_ring_h21_col80", P(xb=rings(21) + collar(80))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
        print(t, len(p["xb"]))
    L.enqueue("c24/q24.json", J)
