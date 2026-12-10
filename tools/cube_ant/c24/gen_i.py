# -*- coding: utf-8 -*-
"""Серия I: проекты dry/keep для FD: кандидат кольца r100 h25 + воротник 80 (C24H_r100_h25_col80)."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar
from gen_g import rings

def XB():
    return rings(25, r0=100.0) + collar(80)

J = [["C24I_c0", P(xb=XB(), dry=1, keep=1)]]
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
