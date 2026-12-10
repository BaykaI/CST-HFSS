# -*- coding: utf-8 -*-
"""Серия E: индуктивная (гофрированная) поверхность на верхней грани от антенны до ребра (обзор web24\ОБЗОР_B3_луч.md):
квадратные кольца-рёбра (PEC, толщина 1, стоят на грани) с полуразмерами от a0 до ребра с шагом s, высота h;
X/eta = tan(k h): h 12 -> 0,49 в B3 и 0,23 в B8. «Ложе гвоздей»: стойки r 2,75 на сетке s. Комбинация с воротником B8 80."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar, A

def fins(h, s=17.0, a0=60.0, t=1.0):
    xb, a = [], a0
    while a <= A - 2.0:
        for sg in (-1, 1):
            xb.append({"brick": [sg * (a - t), sg * a, -a, a, 0.0, h], "g": "fin"})
            xb.append({"brick": [-a, a, sg * (a - t), sg * a, 0.0, h], "g": "fin"})
        a += s
    return xb

def nails(h, s=17.0, a0=58.0, r=2.75):
    xb, n = [], int(A // s)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            x, y = i * s, j * s
            if max(abs(x), abs(y)) < a0 or max(abs(x), abs(y)) > A - r - 1:
                continue
            xb.append({"cyl": [x, y, r, 0, 0.0, h], "g": "nail"})
    return xb

J = []
for h in (8, 12, 16, 21):
    J.append(["C24E_fin_h%d" % h, P(xb=fins(h))])
J.append(["C24E_fin_h12_s25", P(xb=fins(12, s=25.0))])
J.append(["C24E_fin_h12_s12", P(xb=fins(12, s=12.0))])
J.append(["C24E_nail_h12", P(xb=nails(12))])
J.append(["C24E_fin_h12_col80", P(xb=fins(12) + collar(80))])
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
        print(t, len(p["xb"]))
    L.enqueue("c24/q24.json", J)
