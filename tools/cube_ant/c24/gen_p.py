# -*- coding: utf-8 -*-
"""Серия P: технологичное окружение - квадратные рамки 10/20/30 мм (полуразмеры 100/117/134, гнутая полоса или
полоски FR4) + воротник 80 (листовая юбка), штыри шляпы проволока ⌀2. Опора для FD и перенастройки меди."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar
from gen_m import sq
from gen_l import hatpins

def XB_SQ():
    return sq() + collar(80)

J = [["C24P_sq_r10", hatpins(P(xb=XB_SQ(), dry=1, keep=1), r=1.0)]]
if __name__ == "__main__" and "pcb" not in sys.argv:
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)


from gen_o import pcb


def XB_PCB():
    return pcb() + collar(80)


JP = [["C24P_pcb_r10", hatpins(P(xb=XB_PCB(), dry=1, keep=1), r=1.0)]]
if __name__ == "__main__" and "pcb" in sys.argv:
    for t, p in JP:
        L.prepare(p)
    L.enqueue("c24/q24.json", JP)
    print("pcb поставлен")
