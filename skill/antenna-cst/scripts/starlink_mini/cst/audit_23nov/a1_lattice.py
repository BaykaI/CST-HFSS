# -*- coding: utf-8 -*-
"""Проверка 1: тип и шаг сетки по lattice.csv; соответствие ячейки cell.py."""
import csv
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
rows = list(csv.DictReader(open(r"C:\WORK\starlink_mini\lattice.csv", encoding="utf-8")))
xy = np.array([[float(r["x_mm"]), float(r["y_mm"])] for r in rows])
rw = np.array([int(r["row"]) for r in rows])
print("элементов:", len(xy), "рядов:", len(set(rw)), "ряды", rw.min(), "..", rw.max())
print("габарит по центрам: %.3f x %.3f мм" % (np.ptp(xy[:, 0]), np.ptp(xy[:, 1])))
# число элементов в рядах
cnt = {r: int((rw == r).sum()) for r in sorted(set(rw))}
print("элементов в рядах:", sorted(set(cnt.values())), " чётные:", cnt[0], " нечётные:", cnt[1])
# шаг в ряду, расстояние между рядами, сдвиг
ys = np.array([xy[rw == r, 1].mean() for r in sorted(set(rw))])
dys = np.diff(ys)
print("расстояние между рядами: мин %.4f макс %.4f (P*sqrt3/2 = %.4f)" % (dys.min(), dys.max(), 12.3 * math.sqrt(3) / 2))
dxs = np.concatenate([np.diff(np.sort(xy[rw == r, 0])) for r in sorted(set(rw))])
print("шаг в ряду: мин %.4f макс %.4f" % (dxs.min(), dxs.max()))
x0 = np.array([np.sort(xy[rw == r, 0])[0] for r in sorted(set(rw))])
print("сдвиг соседних рядов по x (mod 12,3):", sorted(set(np.round(np.abs(np.diff(x0)) % 12.3, 4))))
# ближайшие соседи
from scipy.spatial import cKDTree
t = cKDTree(xy)
d, idx = t.query(xy, k=7)
inner = (np.abs(xy[:, 0]) < np.ptp(xy[:, 0]) / 2 - 13) & (np.abs(xy[:, 1]) < np.ptp(xy[:, 1]) / 2 - 11)
print("внутренних элементов:", int(inner.sum()))
dd = d[inner, 1:]
print("расстояния до 6 ближайших соседей (внутренние): мин %.4f макс %.4f" % (dd.min(), dd.max()))
ang = []
for i in np.where(inner)[0][:1]:
    for j in idx[i, 1:]:
        v = xy[j] - xy[i]
        ang.append(round(math.degrees(math.atan2(v[1], v[0])), 2))
print("направления на 6 соседей, град:", sorted(ang))
# площадь на элемент
a1 = np.array([12.3, 0.0]); a2 = np.array([6.15, 12.3 * math.sqrt(3) / 2])
A = abs(a1[0] * a2[1] - a1[1] * a2[0])
print("площадь примитивной ячейки a1 x a2 = %.3f мм2; прямоугольник P x DY = %.3f мм2" % (A, 12.3 * 12.3 * math.sqrt(3) / 2))
# проверка: все точки решётки = n*a1 + m*a2 ?
M = np.array([a1, a2]).T
nm = np.linalg.solve(M, xy.T).T
print("макс. отклонение координат от узлов n*a1 + m*a2: %.2e (в долях шага)" % np.abs(nm - np.round(nm)).max())
# обратная решётка
B = 2 * np.pi * np.linalg.inv(M).T
b1, b2 = B[:, 0], B[:, 1]
print("b1 = (%.5f, %.5f) рад/мм, |b1| = %.5f, угол %.1f°" % (b1[0], b1[1], np.hypot(*b1), math.degrees(math.atan2(b1[1], b1[0]))))
print("b2 = (%.5f, %.5f) рад/мм, |b2| = %.5f, угол %.1f°" % (b2[0], b2[1], np.hypot(*b2), math.degrees(math.atan2(b2[1], b2[0]))))
c = 299.792458
print("|G| = 2pi/(P*sqrt3/2) -> f = c/(P*sqrt3/2) = %.3f ГГц (первые 6 высших мод по нормали)" % (c / (12.3 * math.sqrt(3) / 2)))
print("для прямоугольной сетки 12,3 x 10,652: c/12,3 = %.3f ГГц, c/10,652 = %.3f ГГц" % (c / 12.3, c / (12.3 * math.sqrt(3) / 2)))
# вписанный радиус: ячейка Вигнера-Зейтца - шестиугольник, апофема P/2
print("ячейка Вигнера-Зейтца: апофема P/2 = %.3f, радиус описанной P/sqrt3 = %.3f" % (12.3 / 2, 12.3 / math.sqrt(3)))
print("прямоугольник cell.py: полуразмеры X = %.3f, Y = %.4f; забор rv + dv/2 = 5,1 -> зазор до границы Y: %.3f мм" % (12.3 / 2, 12.3 * math.sqrt(3) / 4, 12.3 * math.sqrt(3) / 4 - 5.1))
