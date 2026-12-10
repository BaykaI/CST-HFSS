# -*- coding: utf-8 -*-
"""Серия M (гекса): технологичные формы ступеньки колец 10/20/30 мм (уровни 100/117/134) + воротник 80 (листовая юбка):
  sq   - квадратные рамки из гнутой полосы 1 мм (полуразмер 100/117/134);
  oct  - восьмиугольные рамки из гнутой полосы (описанный радиус 100/117/134);
  gap  - вальцованные кольца со стыком 3 мм;
  post - покупные латунные стойки М3 (шестигранник под ключ 5,5 ~ цилиндр r 2,75) 10/20/30 мм по окружностям,
         шаг по дуге ~20 или ~30 мм."""
import sys, math
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar

LV = ((100.0, 10.0), (117.0, 20.0), (134.0, 30.0))

def sq():
    xb = []
    for a, h in LV:
        for sg in (-1, 1):
            xb.append({"brick": [sg * (a - 1), sg * a, -a, a, 0.0, h], "g": "sq%d" % a})
            xb.append({"brick": [-a, a, sg * (a - 1), sg * a, 0.0, h], "g": "sq%d" % a})
    return xb

def poly(R, n=8, rot=22.5):
    return [[R * math.cos(math.radians(rot + 360.0 * k / n)), R * math.sin(math.radians(rot + 360.0 * k / n))] for k in range(n)]

def octs():
    xb = []
    for R, h in LV:
        Ri = R - 1.0 / math.cos(math.pi / 8)
        xb.append({"ext": poly(R), "z": [0.0, h], "g": "oc%d" % R})
        xb.append({"ext": poly(Ri), "z": [-0.01, h + 0.01], "g": "oc%d" % R, "cut": 1})
    return xb

def gaps(w=3.0):
    xb = []
    for R, h in LV:
        xb.append({"cyl": [0, 0, R, R - 1.0, 0.0, h], "g": "rg%d" % R})
        xb.append({"brick": [R - 3, R + 1, -w / 2, w / 2, -0.01, h + 0.01], "g": "rg%d" % R, "cut": 1})
    return xb

def posts(step):
    xb = []
    for R, h in LV:
        n = max(8, int(round(2 * math.pi * R / step / 4)) * 4)
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            xb.append({"cyl": [R * math.cos(a), R * math.sin(a), 2.75, 0, 0.0, h], "g": "po%d" % R})
    return xb

C = collar(80)
J = [["C24M_sq", P(xb=sq() + C)], ["C24M_oct", P(xb=octs() + C)], ["C24M_gap", P(xb=gaps() + C)],
     ["C24M_post20", P(xb=posts(20.0) + C)], ["C24M_post30", P(xb=posts(30.0) + C)]]
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
        print(t, len(p["xb"]))
    L.enqueue("c24/q24.json", J)
