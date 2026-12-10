# -*- coding: utf-8 -*-
"""Серия O (гекса): технологичные рамки ступеньки 10/20/30 мм (полуразмеры 100/117/134) + воротник 80.
  tab   - одна листовая деталь: лепестки (Al 1 мм), отогнутые вверх, рамки разрезаны на лепестки длиной ~Lt с зазором 3 мм;
          основание - сама пластина толщиной 1 мм на грани (z 0..1), рёбра от z 1;
  pcb   - рамки из полосок FR4 0,8 мм с медью 35 мкм с наружной стороны (медь как PEC-лист 0,035), стоят на базовой
          плате FR4 1,5 мм с медью снизу (медь касается грани), рёбра от z 1,5."""
import sys
sys.path.insert(0, r"C:\WORK\cube_ant"); sys.path.insert(0, r"C:\WORK\cube_ant\c24")
import cubelib as L
from gen_a import P, collar, A
from gen_m import LV

FR4 = {"eps": 4.4, "tand": 0.02}

def sides(a):
    # четыре стороны рамки полуразмера a: (ось, знак)
    return [("x", -1), ("x", 1), ("y", -1), ("y", 1)]

def wall(ax, sg, a, t, u1, u2, z1, z2, g, mat="PEC"):
    if ax == "x":
        return {"brick": [sg * (a - t), sg * a, u1, u2, z1, z2], "g": g, "mat": mat}
    return {"brick": [u1, u2, sg * (a - t), sg * a, z1, z2], "g": g, "mat": mat}

def tabs(Lt=40.0, gap=3.0):
    xb = [{"brick": [-129.5, 129.5, -129.5, 129.5, 0.0, 1.0], "g": "plate"},
          {"brick": [-52, 52, -52, 52, -0.01, 1.01], "g": "plate", "cut": 1}]   # окно под антенну
    for a, h in LV:
        n = max(2, int(round(2 * a / (Lt + gap))))
        w = (2 * a - (n - 1) * gap) / n
        for ax, sg in sides(a):
            for k in range(n):
                u1 = -a + k * (w + gap)
                xb.append(wall(ax, sg, a, 1.0, u1, u1 + w, 1.0, 1.0 + h, "tab"))
    return xb

def pcb():
    E = 129.5                                    # база до фланца воротника (фланец z 0..1 от 130)
    xb = [{"brick": [-E, E, -E, E, 0.0, 0.035], "g": "bcu"},
          {"brick": [-52, 52, -52, 52, -0.01, 0.05], "g": "bcu", "cut": 1},
          {"brick": [-E, E, -E, E, 0.035, 1.535], "g": "bfr", "mat": FR4},
          {"brick": [-52, 52, -52, 52, 0.0, 1.6], "g": "bfr", "mat": FR4, "cut": 1}]
    for a, h in LV:
        for ax, sg in sides(a):
            zb = 0.0 if a < E else 1.0                  # внешняя рамка стоит на фланце
            zf = 1.535 if a < E else 1.0
            xb.append(wall(ax, sg, a, 0.035, -a, a, zb, zf + h, "pcu"))               # медь снаружи (до грани)
            xb.append(wall(ax, sg, a - 0.035, 0.8, -a + 0.9, a - 0.9, zf, zf + h, "pfr%d%s%d" % (a, ax, sg), FR4))
    return xb

C = collar(80)
J = [["C24O_tab40", P(xb=tabs(40.0) + C)], ["C24O_tab25", P(xb=tabs(25.0) + C)], ["C24O_pcb", P(xb=pcb() + C)]]
if __name__ == "__main__":
    for t, p in J:
        L.prepare(p)
        print(t, len(p["xb"]))
    L.enqueue("c24/q24.json", J)
