# -*- coding: utf-8 -*-
"""Серия K: проекты dry/keep для FD: ступенька колец 10/20/30 (r 100/117/134) + воротник 80; кольца r134/145 h30 + воротник 80."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar
from gen_j import V

def XB_ST():
    return V["st_10_20_30"] + collar(80)

def XB_EDGE():
    return V["r134_h30"] + collar(80)

J = [["C24K_st0", P(xb=XB_ST(), dry=1, keep=1)], ["C24K_ed0", P(xb=XB_EDGE(), dry=1, keep=1)]]
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
