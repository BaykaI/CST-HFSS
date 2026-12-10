# -*- coding: utf-8 -*-
"""Серия N: опора для перенастройки: ступенька колец + воротник 80, штыри шляпы проволока ⌀2 (r 1,0), dry/keep для FD."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P
from gen_k import XB_ST
from gen_l import hatpins

J = [["C24N_st_r10", hatpins(P(xb=XB_ST(), dry=1, keep=1), r=1.0)]]
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
