# -*- coding: utf-8 -*-
"""Серия S (гекса): антенна FS_c3 под печатным колпаком PETG (eps 2,6, tgd 0,01): колпак 108×108 (стенка и верх 2 мм,
внутри 104×104 до z 25, антенна до z 23,26), юбка-пластина PETG вокруг колпака до 250×250 (влезает на стол P1S 256)
толщиной t; заполнение 100 % (eps 2,6) или около 50 % (eps 1,8, tgd 0,006); с воротником 80 и без."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar

PETG = {"eps": 2.6, "tand": 0.01}
PETG50 = {"eps": 1.8, "tand": 0.006}

def cap(ci=52.0, w=2.0, zin=25.0, m=PETG):
    co = ci + w
    return [{"brick": [-co, co, -co, co, 0.0, zin + w], "g": "cap", "mat": m},
            {"brick": [-ci, ci, -ci, ci, -0.01, zin], "g": "cap", "mat": m, "cut": 1}]

def skirt(t, out=125.0, inn=54.0, m=PETG):
    return [{"brick": [-out, out, -out, out, 0.0, t], "g": "skirt", "mat": m},
            {"brick": [-inn, inn, -inn, inn, -0.01, t + 0.01], "g": "skirt", "mat": m, "cut": 1}]

J = [["C24S_cap", P(xb=cap())]]
for t in (10, 20, 30):
    J.append(["C24S_cap_sk%d" % t, P(xb=cap() + skirt(float(t)))])
J.append(["C24S_cap_sk20_i50", P(xb=cap() + skirt(20.0, m=PETG50))])
J.append(["C24S_cap_sk20_col80", P(xb=cap() + skirt(20.0) + collar(80))])
J.append(["C24S_cap_col80", P(xb=cap() + collar(80))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
    L.enqueue("c24/q24.json", J)
    print(len(J))
