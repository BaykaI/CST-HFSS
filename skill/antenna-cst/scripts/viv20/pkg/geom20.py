# -*- coding: utf-8 -*-
"""Геометрия платы Вивальди L, вариант 20, для производственного пакета (Gerber, DXF, чертежи).
Строится по тем же формулам и тем же точкам, что модель CST (C:\\WORK\\viv20\\viv20.py: taper(), build()), из итоговых
параметров v20_final.json. Координаты модели: x поперёк платы (-B/2...B/2, 0 - ось щели), y вдоль (0 - торец входа).
Gerber и чертежи ЕСКД: X = x + B/2, Y = y (начало - левый нижний угол платы, вид со стороны верхнего слоя).

Верхний слой (z = h): сплошная медь платы минус [раскрыв (ломаная 60 точек экспоненты, как в модели) + щелевая линия
ширины s от yc до y0 + круглый резонатор Rc в (0, yc)]. Получается один контур с вырезом от верхнего торца до резонатора.
Нижний слой (z = 0): полосковая линия (L0 w, S2 w2, S1 w1, далее w с поворотом и срезом 0,9w) + радиальный шлейф
(25 точек дуги, как в модели); объединение - через shapely.
  python geom20.py   - сводка и самопроверка (сравнение с булевыми операциями shapely)"""
import json
import math
from pathlib import Path

import numpy as np

P = json.loads(Path(r"C:\WORK\viv20\v20_final.json").read_text(encoding="utf-8"))["P"]
N_TAPER = 60            # как taper(P, n=60) в viv20.py
N_CIRC = 720            # окружность резонатора (в CST - точная окружность): хорда 0,5°, отклонение 0,09 мкм


def taper(P=P, n=N_TAPER):
    y0, yt, s, Wa, R = P["y0"], P["Lb"], P["s"], P["Wa"], P["R"]
    L = yt - y0
    e = math.exp(R * L)
    c1 = (Wa / 2 - s / 2) / (e - 1)
    c2 = s / 2 - c1
    ys = np.linspace(y0, yt, n)
    xs = c1 * np.exp(R * (ys - y0)) + c2
    return ys, xs, c1, c2


YS, XS_T, C1, C2 = taper()
B, LB, H, TCU = P["B"], P["Lb"], P["h"], P["tcu"]
S, RC, YC, Y0, WA, RR = P["s"], P["Rc"], P["yc"], P["y0"], P["Wa"], P["R"]
LT = LB - Y0                                         # длина раскрыва по оси
W, XL, YX, XE, RS, AST = P["w"], P["xl"], P["yx"], P["xs"], P["rs"], P["ast"]
LP, W1, L1, W2, L2 = P["lp"], P["w1"], P["l1"], P["w2"], P["l2"]
CH = 0.9 * W                                         # срез внешнего угла поворота (как в модели)
YS0 = LP + L1 + L2                                   # начало многоугольника линии (над цепью)
Y_INT = YC + math.sqrt(RC ** 2 - (S / 2) ** 2)       # пересечение кромки щели с окружностью резонатора


def top_poly():
    """Медь верхнего слоя: один контур (против часовой стрелки), координаты модели."""
    pts = [(-B / 2, 0.0), (B / 2, 0.0), (B / 2, LB)]
    # правая кромка раскрыва сверху вниз
    pts += [(float(x), float(y)) for x, y in zip(XS_T[::-1], YS[::-1])]
    # кромка щели вниз до резонатора
    pts.append((S / 2, Y_INT))
    a1 = math.atan2(Y_INT - YC, S / 2)               # правая точка пересечения (около +90°)
    a2 = math.pi - a1                                # левая
    # обход резонатора по часовой стрелке через низ: от a1 вниз до a2 - 2pi
    n = int(round(N_CIRC * (2 * math.pi - (a2 - a1)) / (2 * math.pi)))
    for t in np.linspace(a1, a2 - 2 * math.pi, n + 1)[1:-1]:
        pts.append((RC * math.cos(t), YC + RC * math.sin(t)))
    pts.append((-S / 2, Y_INT))
    pts += [(-float(x), float(y)) for x, y in zip(XS_T, YS)]       # левая кромка снизу вверх (с (-s/2, y0))
    pts.append((-B / 2, LB))
    return pts


def _bot_parts():
    line = [(XL - W / 2, YS0), (XL + W / 2, YS0), (XL + W / 2, YX - W / 2), (XE, YX - W / 2), (XE, YX + W / 2),
            (XL - W / 2 + CH, YX + W / 2), (XL - W / 2, YX + W / 2 - CH)]
    a = math.radians(AST) / 2
    stub = [(XE - 0.01, YX)] + [(XE + RS * math.cos(t), YX + RS * math.sin(t)) for t in np.linspace(-a, a, 25)]

    def br(ww, ya, yb):
        return [(XL - ww / 2, ya), (XL + ww / 2, ya), (XL + ww / 2, yb), (XL - ww / 2, yb)]
    return dict(line=line, stub=stub, L0=br(W, 0.0, LP), S2=br(W2, LP, LP + L2), S1=br(W1, LP + L2, LP + L2 + L1))


A_ST = math.radians(AST) / 2
_T_NECK = (W / 2) / (RS * math.sin(A_ST))          # кромка шлейфа в модели: от вершины (xs - 0,01, yx) к первой точке дуги
D_NECK = -0.01 + _T_NECK * (RS * math.cos(A_ST) + 0.01)   # от конца линии xs до пересечения кромок шлейфа и линии
NECK_W = 2 * 0.01 * math.tan(A_ST)                   # ширина перемычки линия - вершина шлейфа в модели (x = xs)


def neck_fill():
    """Заполнение стыка линии и вершины шлейфа (только для изготовления): прямоугольник x = xs...xs + D_NECK
    шириной w; его углы лежат на кромках шлейфа. В модели CST линия кончается при x = xs, а вершина шлейфа стоит
    при xs - 0,01, и медь линии и шлейфа соединена перемычкой шириной NECK_W (0,024 мм) - её не вытравить."""
    return [(XE, YX - W / 2), (XE + D_NECK, YX - W / 2), (XE + D_NECK, YX + W / 2), (XE, YX + W / 2)]


def bot_poly(fab=False):
    """Медь нижнего слоя: объединение линии, шлейфа и секций цепи (shapely), один контур против часовой стрелки.
    fab=True - с заполнением стыка линии и шлейфа (neck_fill), как в файлах фотошаблонов."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    parts = [Polygon(p) for p in _bot_parts().values()]
    if fab:
        parts.append(Polygon(neck_fill()))
    U = unary_union(parts)
    assert U.geom_type == "Polygon" and len(U.interiors) == 0, U.geom_type
    U = U.simplify(1e-7, preserve_topology=True)      # убрать коллинеарные точки стыков
    from shapely.geometry.polygon import orient
    U = orient(U, 1.0)
    return [(float(x), float(y)) for x, y in list(U.exterior.coords)[:-1]]


def area(pts):
    a = np.array(pts)
    x, y = a[:, 0], a[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def to_board(pts):
    """Координаты модели -> координаты платы (Gerber, ЕСКД): X = x + B/2."""
    return [(x + B / 2, y) for x, y in pts]


def spans(poly, y):
    """Участки меди по x на линии y (чёт-нечёт)."""
    xs = []
    a = np.array(poly)
    for i in range(len(a)):
        p, q = a[i], a[(i + 1) % len(a)]
        if (p[1] > y) != (q[1] > y):
            xs.append(p[0] + (y - p[1]) * (q[0] - p[0]) / (q[1] - p[1]))
    xs.sort()
    return [(xs[k], xs[k + 1]) for k in range(0, len(xs) - 1, 2)]


def taper_dev():
    """Максимальное отклонение ломаной раскрыва (60 точек, модель) от экспоненты: по x и по нормали, мм."""
    best = (0.0, 0.0, 0.0)
    for i in range(len(YS) - 1):
        yy = np.linspace(YS[i], YS[i + 1], 200)
        xe = C1 * np.exp(RR * (yy - Y0)) + C2
        xl = XS_T[i] + (XS_T[i + 1] - XS_T[i]) * (yy - YS[i]) / (YS[i + 1] - YS[i])
        dx = np.abs(xe - xl)
        k = int(np.argmax(dx))
        slope = C1 * RR * math.exp(RR * (yy[k] - Y0))
        dn = dx[k] / math.sqrt(1 + slope ** 2)
        if dx[k] > best[0]:
            best = (float(dx[k]), float(dn), float(yy[k]))
    return best


def selfcheck():
    from shapely.geometry import Polygon, box, Point
    from shapely.ops import unary_union
    right = list(zip(XS_T, YS))
    left = [(-x, y) for x, y in zip(XS_T[::-1], YS[::-1])]
    slot = Polygon(right + [(XS_T[-1] + 2, LB + 1), (-XS_T[-1] - 2, LB + 1)] + left)
    cut = unary_union([slot, box(-S / 2, YC, S / 2, Y0 + 0.01), Point(0, YC).buffer(RC, quad_segs=720)])
    top_sh = box(-B / 2, 0, B / 2, LB).difference(cut)
    tp = top_poly()
    d_top = abs(top_sh.area - Polygon(tp).area)
    bp = bot_poly()
    return dict(top_area=area(tp), top_area_shapely=top_sh.area, d_top=d_top, top_valid=Polygon(tp).is_valid,
                bot_area=area(bp), bot_valid=Polygon(bp).is_valid, n_top=len(tp), n_bot=len(bp))


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("плата %.3f x %.3f, h %.3f, медь %.3f" % (B, LB, H, TCU))
    print("c1 = %.6f мм, c2 = %.6f мм, R = %.4f 1/мм, Lт = %.3f мм" % (C1, C2, RR, LT))
    print("пересечение щели с резонатором y = %.4f" % Y_INT)
    print("отклонение ломаной раскрыва от экспоненты: по x %.4f мм, по нормали %.4f мм (y = %.1f)" % taper_dev())
    print(selfcheck())
    bp = bot_poly()
    for p in bp:
        print("  bot %.4f %.4f" % p)
