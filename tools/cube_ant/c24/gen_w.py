# -*- coding: utf-8 -*-
"""Серия W: колпак PETG с юбкой 20 мм БЕЗ воротника (для ящика, на который воротник не надеть) и допуски PETG
для варианта 3 (колпак+юбка+воротник): eps PETG 2,4/2,8, колпак сдвинут на 1,5 мм по x (неточная установка)."""
import sys, copy
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
from gen_a import collar
from gen_s import cap, PETG
from gen_v import skirt3


def shift(items, dx):
    out = copy.deepcopy(items)
    for it in out:
        b = it["brick"]; b[0] += dx; b[1] += dx
    return out


def XB_SKN(rin=80.0, m=PETG):
    return cap(ci=60.0, zin=35.0, m=m) + skirt3(20.0, rin, m=m)


def XB_SK(m=PETG, dx=0.0):
    return shift(cap(ci=60.0, zin=35.0, m=m) + skirt3(20.0, 80.0, m=m), dx) + collar(80)
