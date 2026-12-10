# -*- coding: utf-8 -*-
"""Серия L (гекса, разведка B8): рычаг активного сопротивления B8 в окружении «ступенька колец + воротник» (gen_k.XB_ST).
Штыри шляпы FS_c3 (4 шт. на диагоналях ±23,994) переносятся на оси (r) или меняется их радиус (проволока 1/1,5/2)."""
import sys, copy
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P
from gen_k import XB_ST

def hatpins(p, r=None, axes=None):
    q = copy.deepcopy(p)
    hp = [x for x in q["pins"] if abs(x["h1"]) < 1e-9 and abs(abs(x["x"]) - abs(x["y"])) < 1e-6 and abs(x["x"]) > 10]
    assert len(hp) == 4, hp
    for k, x in enumerate(hp):
        if r is not None:
            x["r"] = r
        if axes is not None:
            x["x"], x["y"] = [(axes, 0.0), (0.0, axes), (-axes, 0.0), (0.0, -axes)][k]
    return q

B = P(xb=XB_ST())
J = [["C24L_ref", B]]
for rr in (0.5, 1.0):
    J.append(["C24L_r%02d" % int(rr * 10), hatpins(B, r=rr)])
for a in (30.0, 34.0, 38.0, 42.0):
    J.append(["C24L_ax%d" % a, hatpins(B, axes=a)])
J.append(["C24L_ax38_r10", hatpins(B, r=1.0, axes=38.0)])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
