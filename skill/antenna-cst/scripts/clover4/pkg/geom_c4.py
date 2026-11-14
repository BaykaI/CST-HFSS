# -*- coding: utf-8 -*-
"""Топология платы 200x200 с четырьмя клеверами и MMCX в центре каждой антенны (вариант cab=6).
Те же формулы, что в clover.py (через draw.shapes). Координаты платы: начало в левом нижнем углу, вид со стороны 1 (сверху),
мм. Расчёт ведётся в осях, повёрнутых на 45° к плате (brot=45): точка расчёта p -> плата rot(p, -45) + (100, 100)."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

W = Path(r"C:\WORK\clover4")
sys.path.insert(0, str(W))
from draw import shapes  # noqa: E402

S = 200.0                        # сторона платы
T, TCU = 1.5, 0.035
POS45 = {1: (-70.7107, 0.0), 2: (70.7107, 0.0), 3: (0.0, 70.7107), 4: (0.0, -70.7107)}
ROTK = {1: 0.0, 2: 180.0, 3: -90.0, 4: 90.0}
BAND = {1: (1150, 1300), 2: (1550, 1610), 3: (2300, 2500), 4: (5000, 5200)}
NAMES = {1: "А1", 2: "А2", 3: "А3", 4: "А4"}
import os
FILES = {k: W / ((os.environ.get("C4_PFX") or "m12") + "_A%d.json" % k) for k in (1, 2, 3, 4)}
VIA_D = 0.5                      # переходное отверстие под центральный контакт MMCX (в модели вместо него стержень ⌀0,71)
CPAD_D = 0.9                     # площадка центрального контакта MMCX на стороне 2
LEG_PAD = 0.94                   # площадки 4 выводов корпуса Molex 73415-2061 (рекомендация производителя)
MOUNT_D = 3.2                    # крепёжные отверстия под винт М3 (неметаллизированные)
MOUNT = [(100.0, 100.0), (100.0, 5.0), (100.0, 195.0), (5.0, 100.0), (195.0, 100.0)]


def pad_clip_r(P):
    """Радиус подрезки внешних углов площадок выводов: кольцо (внутренний край) минус 0,2 мм."""
    return P["rr"] - P["wr"] / 2 - 0.20


def pad_clipped(P):
    q = P["msq"] - 0.405
    return (q + 0.47) * 2 ** 0.5 > pad_clip_r(P)


def params(k):
    P = json.load(open(FILES[k]))
    P["rot"] = ROTK[k]
    return P


def to_board(g):
    """Повёрнутые оси расчёта -> оси платы (от угла)."""
    g = affinity.rotate(g, -45.0, origin=(0, 0))
    return affinity.translate(g, S / 2, S / 2)


def center(k):
    c = to_board(Point(*POS45[k]))
    return c.x, c.y


def antenna_layers(k):
    """-> (top, bot, cpad) shapely в осях платы для антенны k."""
    P = params(k)
    top, bot = shapes(P)
    c = POS45[k]
    tp = [Polygon(np.asarray(s) + c) for s in top] + [Point(*c).buffer(P["rtop"], 96)]
    bp = [Polygon(np.asarray(s) + c) for s in bot] + [Point(*c).buffer(P["rpad"], 96)]
    if float(P.get("mleg", 0)) > 0:      # площадки под 4 ножки соединителя (квадраты 0,94 в осях расчёта, как в модели)
        q = P["msq"] - 0.405
        clip = Point(*c).buffer(pad_clip_r(P), 192)   # внешний угол площадки не ближе 0,15 мм к кольцу
        bp += [box(c[0] + sx * q - 0.47, c[1] + sy * q - 0.47, c[0] + sx * q + 0.47, c[1] + sy * q + 0.47).intersection(clip)
               for sx in (-1, 1) for sy in (-1, 1)]
    elif float(P.get("frnd", 0)) > 0:
        bp.append(Point(*c).buffer(P["frnd"], 96))
    T_ = unary_union([p.buffer(0) for p in tp])
    B_ = unary_union([p.buffer(0) for p in bp]).difference(Point(*c).buffer(P["ra"], 96))
    cp = Point(*c).buffer(CPAD_D / 2, 64)
    return to_board(T_), to_board(B_), to_board(cp), P


def board():
    out = {"top": [], "bot": [], "cpad": [], "P": {}, "c": {}, "gpad_d": {}, "mount_gap": 0.0}
    for k in (1, 2, 3, 4):
        t, b, cp, P = antenna_layers(k)
        out["top"].append(t)
        out["bot"].append(b)
        out["cpad"].append(cp)
        out["P"][k] = P
        out["c"][k] = center(k)
        out["gpad_d"][k] = 2 * max(P["frnd"], P["rpad"])   # площадка земли под соединитель (диск frnd и площадка rpad)
    allcu = unary_union(out["top"] + out["bot"])
    out["mount_gap"] = math.floor(min(Point(x, y).buffer(MOUNT_D / 2).distance(allcu) for x, y in MOUNT))
    return out


def drc(bd):
    """Проверки: в ячейке 100x100 медь с отступом >= 3 мм; зазоры; поясок; крепёж."""
    rep = []
    ok = True
    for i, k in enumerate((1, 2, 3, 4)):
        cx, cy = bd["c"][k]
        cell = box(cx - 50, cy - 50, cx + 50, cy + 50)
        inner = box(cx - 47, cy - 47, cx + 47, cy + 47)
        for lay in ("top", "bot"):
            g = bd[lay][i]
            out_ = g.difference(inner).area
            mx = max(abs(x - cx) for x, y in np.array(g.convex_hull.exterior.coords))
            my = max(abs(y - cy) for x, y in np.array(g.convex_hull.exterior.coords))
            rep.append("%s %s: габарит меди от центра %.1f / %.1f мм (предел 47), вне ячейки с отступом 3 мм %.3f мм²" % (
                NAMES[k], "сторона 1" if lay == "top" else "сторона 2", mx, my, out_))
            ok &= out_ < 1e-6
        # зазор площадки центрального контакта до земли на стороне 2
        gap = bd["cpad"][i].distance(bd["bot"][i])
        rep.append("%s: зазор площадки центрального контакта ⌀%g до земли %.3f мм" % (NAMES[k], CPAD_D, gap))
        ok &= gap >= 0.15
        # поясок верхней площадки вокруг переходного
        P = bd["P"][k]
        rep.append("%s: верхняя площадка ⌀%.2f, поясок вокруг переходного ⌀%g %.2f мм" % (
            NAMES[k], 2 * P["rtop"], VIA_D, P["rtop"] - VIA_D / 2))
        ok &= P["rtop"] - VIA_D / 2 >= 0.15
        # связность и минимальный зазор внутри слоя (кольцо - лепесток, кольцо - полоска питания)
        for lay in ("top", "bot"):
            g = bd[lay][i]
            parts = list(getattr(g, "geoms", [g]))
            gp = min_gap_layer(g)
            rep.append("%s %s: связных частей %d, минимальный зазор %.3f мм, ширина кольца %.3f мм" % (
                NAMES[k], "сторона 1" if lay == "top" else "сторона 2", len(parts), gp, P["wr"]))
            ok &= len(parts) == 1 and gp >= 0.15 and P["wr"] >= 0.15
    # крепёжные отверстия: до меди не менее 3 мм
    allcu = unary_union(bd["top"] + bd["bot"])
    for x, y in MOUNT:
        d = Point(x, y).buffer(MOUNT_D / 2).distance(allcu)
        rep.append("Крепёжное отверстие (%g; %g): до меди %.1f мм" % (x, y, d))
        ok &= d >= 3.0
    return ok, rep


def min_gap_layer(g):
    """Минимальный зазор между двумя участками контура меди одного слоя (кольцо - лепесток, кольцо - полоска)."""
    # зазор = минимальное расстояние между точками контура, не соседними по контуру и разделёнными пустотой
    best = 9e9
    rings = []
    for p in getattr(g, "geoms", [g]):
        rings.append(np.array(p.exterior.coords))
        rings += [np.array(h.coords) for h in p.interiors]
    pts = np.vstack([r[:-1] for r in rings])
    seg_idx = np.concatenate([np.full(len(r) - 1, i) for i, r in enumerate(rings)])
    pos = np.concatenate([np.arange(len(r) - 1) for r in rings])
    from scipy.spatial import cKDTree
    tr = cKDTree(pts)
    for i, q in enumerate(pts):
        for j in tr.query_ball_point(q, 1.0):
            if j <= i:
                continue
            d = np.hypot(*(pts[j] - q))
            if d >= best:
                continue
            same = seg_idx[i] == seg_idx[j]
            if same and min(abs(pos[i] - pos[j]), len(rings[seg_idx[i]]) - 1 - abs(pos[i] - pos[j])) < 12:
                continue
            mid = Point((q + pts[j]) / 2)
            if g.buffer(-1e-4).contains(mid):
                continue                     # отрезок проходит по меди - это ширина, а не зазор
            best = d
    return best


def gnd_txt(bd, k, short=False):
    """Текст площадки земли соединителя k: круг rpad + 4 квадрата под выводы корпуса."""
    P = bd["P"][k]
    d = ("%.2f" % bd["gpad_d"][k]).rstrip("0").rstrip(".").replace(".", ",")
    if short:
        return "⌀%s + 4 кв. 0,94" % d
    q = ("%.2f" % (P["msq"] - 0.405)).rstrip("0").rstrip(".").replace(".", ",")
    t = "круг ⌀%s и 4 квадрата 0,94 x 0,94 под выводы корпуса, центры квадратов (±%s; ±%s) в осях лепестков" % (d, q, q)
    if pad_clipped(P):
        t += ", внешние углы квадратов срезаны по R%s от центра" % ("%.2f" % pad_clip_r(P)).replace(".", ",")
    return t
