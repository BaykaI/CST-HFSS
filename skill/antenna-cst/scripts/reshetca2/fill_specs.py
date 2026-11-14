# -*- coding: utf-8 -*-
"""Дозаполнение матрицы «расстановка × (шаг, излучатель)» (20.10.2026, основной ПК).
  python fill_specs.py  -> specs\\*.json новых вариантов + queue.txt (порядок расчёта)
Матрица: крест 20 (p20) / 5×5 без углов (g21) / 5×5 (g25) / 6×6 без углов (g32) / 6×6 (g36)
  A: шаг 8, E1;  B: шаг 6,5, S;  B': шаг 6,5, S со стержнем 16 мм (SL16);  C: шаг 8, S (новая группа);
  крест с единым спадом cos² на пьедестале 0,4 по радиусу (как у квадратов) - p20T для A, B, C.
Элементы и запас плиты берутся из уже посчитанных спецификаций, чтобы новые варианты отличались только расстановкой."""
import json
import os

import numpy as np

from layouts import grid, plus, scan_specs

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)


def load(n):
    return json.load(open("specs/%s.json" % n, encoding="utf-8"))


E1, S, SL16 = load("p20_d8_E1")["elem"], load("g32_d6p5_S")["elem"], load("g32_d6p5_SL16")["elem"]
PM = {"E1": load("p20_d8_E1")["plate_margin"], "S": load("g32_d6p5_S")["plate_margin"], "SL16": load("g32_d6p5_SL16")["plate_margin"]}
ELEM = {"E1": E1, "S": S, "SL16": SL16}


def plus_cos(d, ped=0.4):
    """Крест 20 с тем же законом спада, что у квадратов: ped + (1-ped)·cos²(πr/2R), R = max r + d/2."""
    pts = [p[:2] for p in plus(d)]
    R = max(np.hypot(x, y) for x, y in pts) + d / 2
    return [[x, y, round(ped + (1 - ped) * np.cos(np.pi * np.hypot(x, y) / (2 * R)) ** 2, 4)] for x, y in pts]


def layout(kind, d):
    return {"p20": lambda: plus(d), "p20T": lambda: plus_cos(d), "g21": lambda: grid(5, d, cut_corners=1),
            "g25": lambda: grid(5, d), "g32": lambda: grid(6, d, cut_corners=1), "g36": lambda: grid(6, d)}[kind]()


def tag(d):
    return ("%g" % d).replace(".", "p")


def make(kind, d, el):
    name = "%s_d%s_%s" % (kind, tag(d), el)
    s = {"name": name, "layout": layout(kind, d), "elem": ELEM[el], "metal": "plate", "mesh": 12, "sym": True, "tand": 0.0055,
         "plate_margin": PM[el], "matrix": {"layout": kind, "pitch": d, "elem": el}}
    json.dump(s, open("specs/%s.json" % name, "w"), indent=1)
    return name


NEW = [("g36", 8, "E1"),                                                     # A5
       ("g21", 6.5, "S"),                                                    # B: 5×5 без углов
       ("p20", 6.5, "SL16"), ("g21", 6.5, "SL16"), ("g25", 6.5, "SL16"), ("g36", 6.5, "SL16"),   # B': стержень 16 мм
       ("p20", 8, "S"), ("g21", 8, "S"), ("g25", 8, "S"), ("g32", 8, "S"), ("g36", 8, "S"),       # C
       ("p20T", 8, "E1"), ("p20T", 6.5, "S"), ("p20T", 8, "S")]              # единый спад для креста
queue = []
for kind, d, el in NEW:
    b = make(kind, d, el)
    queue.append(b)
    queue += scan_specs(b)
queue.append(scan_specs("g32_d6p5_SL16", cases=("D20",))[0])                # B3¹: недостающее 20°+20°
# сначала нормаль всех вариантов (дешёвая, сразу даёт КНД/УБЛ/КСВН), затем E20/H20, затем D20 (без симметрии, самые долгие)
order = {"": 0, "_E20": 1, "_H20": 1, "_D20": 2}
queue.sort(key=lambda n: order[next((s for s in ("_E20", "_H20", "_D20") if n.endswith(s)), "")])
open("queue.txt", "w", encoding="utf-8").write("\n".join(queue) + "\n")
print(len(queue), "вариантов:", " ".join(queue))
