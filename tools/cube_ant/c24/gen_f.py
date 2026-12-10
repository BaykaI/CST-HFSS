# -*- coding: utf-8 -*-
"""Серия F: проекты без решателя (dry, keep) для проверки FD на тетраэдрах: FS_c3 + воротник B8 80 мм (g 10)."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar

J = [["C24F_col80", P(xb=collar(80), dry=1, keep=1)]]
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
