# -*- coding: utf-8 -*-
"""Ячейка Флоке элемента решётки Starlink Mini (стек по патентам US12218434B2 / US11489252B2).

Ячейка - прямоугольник P x DY вокруг элемента, периодичность треугольной сетки (Ds1 = Ds2 = P, угол 60°):
прямоугольник P x P*sqrt(3)/2 укладывает треугольную сетку со сдвигом рядов P/2, как в valknut/mcell.py.
z = 0 - верх меди L1 (земля со щелями), +z к небу.
  плата ε 3,66: L5 (граница Zmin electric) -0,80 ... L1 0; линии на L2 (-0,10), забор переходных r 5,0 x 18
  прокладка ε 2,4 t_d; плёнка 0,05; нижняя накладка D6,8; соты 1,35 (ε 1,35 или явные стенки); плёнка 0,05;
  верхняя накладка D7,5; соты 2,5; обтекатель t_r; воздух hair; порт Флоке Zmax (TE00, TM00).
Порты 1 (щель A, вдоль x) и 2 (щель B, вдоль y) - дискретные 50 Ом между началом линии и L1.
Раскладка щелей lay = "T" или "G" (см. TASK_CST_unit_cell.md).

  cell.py <tag> '{json параметров}' [img]      -> runs/<tag>/data.npz, metrics.json
"""
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\starlink_mini\cst")
P_LAT = 12.3
DY = P_LAT * math.sqrt(3) / 2

DEFAULT = dict(
    lay="T",
    t_d=0.8, eps_d=2.4, tand_d=0.002,          # диэлектрическая прокладка (чёрный лист), толщина - допущение
    Ls=4.5, Ws=0.4, LsB=-1.0,                   # щели (LsB<0 - как Ls)
    lstA=2.4, lstB=2.8, wf=0.18,                 # шлейфы за щелью, линия 50 Ом на L2 (h 0,1 до L1, ε 3,66)
    yA=-2.0, yB=0.9, b=2.6, xA=0.0,                    # центры щелей: "T" - (0;yA) и (0;yB); "G" - (0;-b) и (-b;0)
    rport=4.6,                                   # радиус точки порта (начало линии) от центра
    D1=6.8, D2=7.5,                              # накладки
    nd1=0.0, nw1=0.5, nd2=0.0, nw2=0.5,          # краевые прорези накладок (0 - сплошной диск); в 3D-модели nd2 0,9
    nn1=4, na1=45.0, nn2=4, na2=45.0,            # число прорезей и угол первой
    gr=0, gr_gp=0.3, gr_r2=5.1, gr_n=12, gr_g=0.3, gr_a0=15.0,   # сетка на слое нижней накладки (разрезанное кольцо)
    t_f=0.05, eps_f=3.2, tand_f=0.005,           # плёнки
    t_a=1.35, t_rs=2.5, eps_h=1.35, tand_h=0.001, hc=0,   # соты: 0 - однородный слой, 1 - явные стенки
    wall=1.5, eps_w=2.5, tand_w=0.003,
    t_r=1.5, eps_r=3.0, tand_r=0.01,            # обтекатель
    eps_b=3.66, tand_b=0.0037,                   # плата
    zL2=-0.10, zL5=-0.80, tcu=0.018,
    rv=5.0, dv=0.2, nv=18,                       # забор переходных
    hair=12.0, nfl=2,
    theta=0.0, phi=0.0,
    fmin=10.0, fmax=15.5,
)
MESH = dict(
    fd=dict(cpw=6, cpb=8, minp=3, maxp=10, dS=0.02, adapt=[11.7, 14.25]),
    fdw=dict(cpw=6, cpb=8, minp=3, maxp=10, dS=0.02, adapt=[11.7, 14.5, 17.3]),
    fdx=dict(cpw=8, cpb=10, minp=4, maxp=14, dS=0.01, adapt=[10.7, 12.6, 14.5]),
    # fdo - ускоренный режим для оптимизатора: меньше проходов адаптации и выборок развёртки; итог проверять на fd/fdx
    fdo=dict(cpw=6, cpb=8, minp=3, maxp=6, dS=0.03, adapt=[11.7, 14.25], smin=9),
    td12=dict(td=1, spw=12, spb=20, gpu=1), td20=dict(td=1, spw=20, spb=30, gpu=1),
)


def _brick(name, comp, mat, x0, x1, y0, y1, z0, z1):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
            '.Xrange "%.6g", "%.6g"\n.Yrange "%.6g", "%.6g"\n.Zrange "%.6g", "%.6g"\n.Create\nEnd With\n'
            % (name, comp, mat, x0, x1, y0, y1, z0, z1))


def _cyl(name, comp, mat, r, z0, z1, xc=0.0, yc=0.0):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%.6g"\n'
            '.InnerRadius "0"\n.Axis "z"\n.Zrange "%.6g", "%.6g"\n.Xcenter "%.6g"\n.Ycenter "%.6g"\n'
            '.Segments "0"\n.Create\nEnd With\n' % (name, comp, mat, r, z0, z1, xc, yc))


def _mat(name, eps, tand, col):
    return ('With Material\n.Reset\n.Name "%s"\n.Type "Normal"\n.Epsilon "%g"\n.Mue "1"\n.TanD "%g"\n'
            '.TanDFreq "12.5"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour %s\n.Transparency "40"\n'
            '.Create\nEnd With\n' % (name, eps, tand, col))


def _hexring_pts(cx, cy, r):
    return [(cx + r * math.cos(math.radians(30 + 60 * j)), cy + r * math.sin(math.radians(30 + 60 * j))) for j in range(6)]


def _rdist(a, b):
    """Зазор между прямоугольниками (x0, x1, y0, y1); 0 при касании/перекрытии."""
    ax0, ax1, ay0, ay1 = min(a[0], a[1]), max(a[0], a[1]), min(a[2], a[3]), max(a[2], a[3])
    bx0, bx1, by0, by1 = min(b[0], b[1]), max(b[0], b[1]), min(b[2], b[3]), max(b[2], b[3])
    dx = max(0.0, bx0 - ax1, ax0 - bx1)
    dy = max(0.0, by0 - ay1, ay0 - by1)
    return math.hypot(dx, dy)


def geometry(P):
    """Слоты, линии и порты в зависимости от раскладки. Возвращает словарь с прямоугольниками и точками портов."""
    Ls, Ws, wf = P["Ls"], P["Ws"], P["wf"]
    LsB = P["LsB"] if P["LsB"] > 0 else Ls
    rp = P["rport"]
    if P["lay"] == "T":
        yA, yB, xA = P["yA"], P["yB"], P.get("xA", 0.0)
        if P.get("yBauto", 0):
            # щель B сразу над щелью A с зазором 0,25 мм
            yB = yA + Ws + 0.25 + LsB / 2
        slots = [(-Ls / 2, Ls / 2, yA - Ws / 2, yA + Ws / 2), (-Ws / 2, Ws / 2, yB - LsB / 2, yB + LsB / 2)]
        # «гантели»: перекладины на концах щели A (обе) длиной hA и на верхнем конце щели B длиной hB
        if P.get("hA", 0) > 0:
            for sx in (-1, 1):
                x1 = sx * Ls / 2
                slots.append((min(x1, x1 - sx * Ws), max(x1, x1 - sx * Ws), yA - P["hA"] / 2, yA + P["hA"] / 2))
        if P.get("hB", 0) > 0:
            yt = yB + LsB / 2
            slots.append((-P["hB"] / 2, P["hB"] / 2, yt - Ws, yt))
        # линия A вдоль y снизу, пересекает щель A в x = xA, шлейф lstA; линия B вдоль x справа через щель B, шлейф lstB
        pA = (xA, -math.sqrt(max(rp ** 2 - xA ** 2, 0.0)))
        pB = (math.sqrt(max(rp ** 2 - yB ** 2, 0.0)), yB)
        lines = [(xA - wf / 2, xA + wf / 2, pA[1], yA + P["lstA"]), (-P["lstB"], pB[0], yB - wf / 2, yB + wf / 2)]
        endA = yA + P["lstA"]
        # линия A не должна дойти до линии B (если та над ней по x) и не должна идти под щелью B
        clash = (endA > yB - wf / 2 - 0.15) and (-P["lstB"] - 0.15 < xA < pB[0] + 0.15)
        # xA = 0 - раскладка «Т» из задания (линия A проходит под щелью B), иначе такой проход запрещён
        clash = clash or (xA != 0 and abs(xA) < Ws / 2 + wf / 2 + 0.2 and endA > yB - LsB / 2 - 0.2)
        clash = clash or (yA + Ws / 2 + 0.15 > yB - LsB / 2 and Ls / 2 > 0)
    elif P["lay"] == "G2":
        # симметричная «Г»: щель A вдоль x с центром (s, -b), щель B вдоль y с центром (-b, s) - зеркало относительно y = x.
        # Линия A снизу вдоль y через x = s, линия B слева вдоль x через y = s; одинаковые шлейфы lst, перекладины h на концах.
        b, s_, lst, h = P["b"], P["s"], P["lstA"], P.get("hA", 0.0)
        if P.get("gapc", 0) > 0:
            # сдвиг по зазору между ближним концом щели A и щелью B (вместо s)
            s_ = Ls / 2 - b + Ws / 2 + P["gapc"]
        slots = [(s_ - Ls / 2, s_ + Ls / 2, -b - Ws / 2, -b + Ws / 2), (-b - Ws / 2, -b + Ws / 2, s_ - Ls / 2, s_ + Ls / 2)]
        if h > 0:
            for e in (-1, 1):
                x1 = s_ + e * Ls / 2
                slots.append((min(x1, x1 - e * Ws), max(x1, x1 - e * Ws), -b - h / 2, -b + h / 2))
                slots.append((-b - h / 2, -b + h / 2, min(x1, x1 - e * Ws), max(x1, x1 - e * Ws)))
        pA = (s_, -math.sqrt(max(rp ** 2 - s_ ** 2, 0.0)))
        pB = (pA[1], s_)
        lines = [(s_ - wf / 2, s_ + wf / 2, pA[1], -b + lst), (pB[0], -b + lst, s_ - wf / 2, s_ + wf / 2)]
        gA = [slots[0]] + slots[2::2]
        gB = [slots[1]] + slots[3::2]
        # щели A и B не ближе 0,3 мм друг к другу; линия не ближе 0,15 к чужой щели; линии не встречаются
        clash = min(_rdist(a, q) for a in gA for q in gB) < 0.3
        clash = clash or min(_rdist(lines[0], q) for q in gB) < 0.15 or min(_rdist(lines[1], q) for q in gA) < 0.15
        clash = clash or _rdist(lines[0], lines[1]) < 0.15
    elif P["lay"] == "X":
        # «крест»: щели A (вдоль x) и B (вдоль y) пересекаются в центре элемента, перекладины h на концах.
        # Линии на одном слое со смещением xo от центра, зеркально относительно y = x:
        # линия A вдоль y при x = xo (снизу, шлейф до y = lst), линия B вдоль x при y = xo (слева, шлейф до x = lst).
        xo, lst, h = P.get("xo", 2.0), P["lstA"], P.get("hA", 0.0)
        slots = [(-Ls / 2, Ls / 2, -Ws / 2, Ws / 2), (-Ws / 2, Ws / 2, -Ls / 2, Ls / 2)]
        if h > 0:
            for e in (-1, 1):
                x1 = e * Ls / 2
                slots.append((min(x1, x1 - e * Ws), max(x1, x1 - e * Ws), -h / 2, h / 2))
                slots.append((-h / 2, h / 2, min(x1, x1 - e * Ws), max(x1, x1 - e * Ws)))
        yp = math.sqrt(max(rp ** 2 - xo ** 2, 0.0))
        pA, pB = (xo, -yp), (-yp, xo)
        lines = [(xo - wf / 2, xo + wf / 2, -yp, lst), (-yp, lst, xo - wf / 2, xo + wf / 2)]
        gA = [slots[0]] + slots[2::2]
        gB = [slots[1]] + slots[3::2]
        # линия не ближе 0,15 к чужой щели (и её перекладинам); линии не встречаются; шлейф выходит за свою щель
        clash = min(_rdist(lines[0], q) for q in gB) < 0.15 or min(_rdist(lines[1], q) for q in gA) < 0.15
        clash = clash or _rdist(lines[0], lines[1]) < 0.15 or lst < Ws / 2 + 0.2 or xo > Ls / 2 - 0.5
    elif P["lay"] == "XD":
        # «крест» с противофазным питанием: каждая щель питается двумя линиями с противоположных сторон («вертушка»),
        # порты 1, 2 - щель A (линии x = +xo снизу и x = -xo сверху), порты 3, 4 - щель B (y = +xo справа и y = -xo слева).
        # Возбуждение пары (1, -1)/√2: квадрупольная мода креста не возбуждается. Все 4 линии на одном слое без пересечений.
        xo, lst, h = P.get("xo", 2.0), P["lstA"], P.get("hA", 0.0)
        slots = [(-Ls / 2, Ls / 2, -Ws / 2, Ws / 2), (-Ws / 2, Ws / 2, -Ls / 2, Ls / 2)]
        if h > 0:
            for e in (-1, 1):
                x1 = e * Ls / 2
                slots.append((min(x1, x1 - e * Ws), max(x1, x1 - e * Ws), -h / 2, h / 2))
                slots.append((-h / 2, h / 2, min(x1, x1 - e * Ws), max(x1, x1 - e * Ws)))
        yp = math.sqrt(max(rp ** 2 - xo ** 2, 0.0))
        lines = [(xo - wf / 2, xo + wf / 2, -yp, lst), (-xo - wf / 2, -xo + wf / 2, -lst, yp),
                 (-lst, yp, xo - wf / 2, xo + wf / 2), (-yp, lst, -xo - wf / 2, -xo + wf / 2)]
        pA, pB = (xo, -yp), (yp, xo)
        ports4 = [(xo, -yp), (-xo, yp), (yp, xo), (-yp, -xo)]
        gA = [slots[0]] + slots[2::2]
        gB = [slots[1]] + slots[3::2]
        clash = min(_rdist(l, q) for l in lines[:2] for q in gB) < 0.15 or min(_rdist(l, q) for l in lines[2:] for q in gA) < 0.15
        clash = clash or min(_rdist(lines[i], lines[j]) for i in range(4) for j in range(i + 1, 4)) < 0.15
        clash = clash or lst < Ws / 2 + 0.2 or xo > Ls / 2 - 0.5
    else:
        b = P["b"]
        slots = [(-Ls / 2, Ls / 2, -b - Ws / 2, -b + Ws / 2), (-b - Ws / 2, -b + Ws / 2, -LsB / 2, LsB / 2)]
        pA = (0.0, -rp)
        pB = (-rp, 0.0)
        lines = [(-wf / 2, wf / 2, pA[1], -b + P["lstA"]), (pB[0], -b + P["lstB"], -wf / 2, wf / 2)]
        clash = (-b + P["lstA"] > -wf / 2 - 0.15) and (-b + P["lstB"] > -wf / 2 - 0.15)
        clash = clash or (Ls / 2 > b - Ws / 2 - 0.1)
    # щели и порты внутри забора с зазором 0,25 мм от внутренней кромки переходных
    rin = P["rv"] - P["dv"] / 2 - 0.25
    rmax = max(math.hypot(max(abs(a), abs(b)), max(abs(c), abs(d))) for a, b, c, d in slots)
    clash = clash or rmax > rin or max(math.hypot(*p) for p in (pA, pB)) > rin + 0.1
    return dict(slots=slots, lines=lines, ports=ports4 if P["lay"] == "XD" else [pA, pB], clash=bool(clash))


def lattice_xy(P):
    """Шаг треугольной сетки и расстояние между рядами, мм. По умолчанию P_LAT = 12,3; параметр pitch задаёт другой шаг
    (патент допускает 11-13 мм). Ячейка расчёта: прямоугольник шаг x шаг·√3/2, Ds1 = Ds2 = шаг, угол 60°."""
    pl = float(P.get("pitch", P_LAT) or P_LAT)
    return pl, pl * math.sqrt(3) / 2


def puck_diameter(P):
    """Диаметр шайбы под нижней накладкой, мм; 0 - сплошная прокладка. Задаётся либо запасом pkm (диаметр = D1 + 2·pkm,
    шайба следует за патчем при оптимизации), либо числом puck. Ограничен вписыванием в ячейку (зазор до соседей 0,3)."""
    if P.get("pkm") is not None:
        d = float(P["D1"]) + 2 * float(P["pkm"])
    else:
        d = float(P.get("puck", 0) or 0)
    return min(d, lattice_xy(P)[1] - 0.3) if d > 0 else 0.0


def build(prj, P, mesh):
    G = geometry(P)
    PL, PDY = lattice_xy(P)
    X, Y = PL / 2, PDY / 2
    H = prj.model3d.add_to_history
    prj.schematic.execute_vba_code(
        "Sub Main()\n" + "\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(P[k]))) for k in ("theta", "phi"))
        + "\nEnd Sub\n", timeout=600)
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials",
      _mat("Board", P["eps_b"], P["tand_b"], '"0.2","0.5","0.3"') +
      _mat("Spacer", P["eps_d"], P["tand_d"], '"0.15","0.15","0.15"') +
      _mat("SpBg", P.get("eps_bg", 1.0), P.get("tand_bg", 0.0), '"0.85","0.9","1.0"') +
      _mat("Film", P["eps_f"], P["tand_f"], '"0.8","0.85","0.95"') +
      _mat("Honey", P["eps_h"], P["tand_h"], '"0.95","0.95","0.85"') +
      _mat("Wall", P["eps_w"], P["tand_w"], '"0.9","0.9","0.8"') +
      _mat("Radome", P["eps_r"], P["tand_r"], '"0.9","0.9","0.9"'))
    t = P["tcu"]
    zL5, zL2 = P["zL5"], P["zL2"]
    s = _brick("Board", "pcb", "Board", -X, X, -Y, Y, zL5, 0)
    s += _brick("L1", "metal", "PEC", -X, X, -Y, Y, -t, 0)
    for i, (x0, x1, y0, y1) in enumerate(G["slots"]):
        s += _brick("slot%d" % i, "metal", "PEC", x0, x1, y0, y1, -t - 0.01, 0.01)
        s += 'Solid.Subtract "metal:L1", "metal:slot%d"\n' % i
    s += 'Solid.Insert "pcb:Board", "metal:L1"\n'
    for i, (x0, x1, y0, y1) in enumerate(G["lines"]):
        s += _brick("line%d" % i, "metal", "PEC", min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), zL2 - t, zL2)
        s += 'Solid.Insert "pcb:Board", "metal:line%d"\n' % i
    for k in range(int(P["nv"])):
        a = math.radians(P.get("va", 180.0 / P["nv"])) + 2 * math.pi * k / P["nv"]
        s += _cyl("via%d" % k, "metal", "PEC", P["dv"] / 2, zL5, -t, P["rv"] * math.cos(a), P["rv"] * math.sin(a))
        s += 'Solid.Insert "pcb:Board", "metal:via%d"\n' % k
    if P.get("cvia", 0) > 0:
        # центральное переходное L1-L5: давит осесимметричную моду TM010 резонатора (связь щелей через неё)
        s += _cyl("cvia", "metal", "PEC", P["cvia"] / 2, zL5, -t, P.get("cvx", 0.0), P.get("cvy", 0.0))
        s += 'Solid.Insert "pcb:Board", "metal:cvia"\n'
    H("pcb", s)
    # стек над L1
    z = 0.0
    pk = puck_diameter(P)
    if pk > 0:
        # шайба (puck) под нижней накладкой вместо сплошной прокладки: диэлектрик eps_d только под патчем,
        # вокруг заполнение eps_bg (воздух). Нет сплошного слоя - слабее поверхностная волна, патч остаётся малым.
        s = _brick("SpacerBg", "stack", "SpBg", -X, X, -Y, Y, z, z + P["t_d"])
        s += _cyl("Spacer", "stack", "Spacer", pk / 2, z, z + P["t_d"])
        s += 'Solid.Insert "stack:SpacerBg", "stack:Spacer"\n'
    else:
        s = _brick("Spacer", "stack", "Spacer", -X, X, -Y, Y, z, z + P["t_d"])
    z += P["t_d"]
    s += _brick("Film1", "stack", "Film", -X, X, -Y, Y, z, z + P["t_f"])
    z += P["t_f"]
    z1 = z
    hlayers = [("HC1", z1, z1 + P["t_a"])]
    z += P["t_a"]
    s += _brick("Film2", "stack", "Film", -X, X, -Y, Y, z, z + P["t_f"])
    z += P["t_f"]
    z2 = z
    hlayers.append(("HC2", z2, z2 + P["t_rs"]))
    z += P["t_rs"]
    for nm, za, zb in hlayers:
        s += _brick(nm, "stack", "Honey", -X, X, -Y, Y, za, zb)
    s += _brick("Radome", "stack", "Radome", -X, X, -Y, Y, z, z + P["t_r"])
    z += P["t_r"]
    ztop = z
    s += patch_vba(P, z1, z2)
    H("stack", s)
    if P["gr"] > 0:
        H("grid", grid_vba(P, z1))
    if int(P["hc"]):
        # явные стенки сот: шестиугольные кольца элемента и 6 соседей, пересечённые с прямоугольником ячейки
        r_mid = PL / math.sqrt(3)
        ro, ri = r_mid + P["wall"] / math.sqrt(3), r_mid - P["wall"] / math.sqrt(3)
        cents = [(0, 0), (PL, 0), (-PL, 0), (PL / 2, PDY), (-PL / 2, PDY), (PL / 2, -PDY), (-PL / 2, -PDY)]
        for nm, za, zb in hlayers:
            s = ""
            parts = []
            for j, (cx, cy) in enumerate(cents):
                for tag_r, rr in (("o", ro), ("i", ri)):
                    pts = _hexring_pts(cx, cy, rr)
                    s += ('With Extrude\n.Reset\n.Name "%s_%s%d"\n.Component "hcw"\n.Material "Wall"\n.Mode "Pointlist"\n'
                          '.Height "%.6g"\n.Twist "0"\n.Taper "0"\n.Origin "0", "0", "%.6g"\n.Uvector "1", "0", "0"\n'
                          '.Vvector "0", "1", "0"\n' % (nm, tag_r, j, zb - za, za))
                    s += '.Point "%.6g", "%.6g"\n' % pts[0]
                    for q in pts[1:]:
                        s += '.LineTo "%.6g", "%.6g"\n' % q
                    s += '.LineTo "%.6g", "%.6g"\n.Create\nEnd With\n' % pts[0]
                s += 'Solid.Subtract "hcw:%s_o%d", "hcw:%s_i%d"\n' % (nm, j, nm, j)
                parts.append("hcw:%s_o%d" % (nm, j))
            for q in parts[1:]:
                s += 'Solid.Add "%s", "%s"\n' % (parts[0], q)
            s += _brick("%s_box" % nm, "hcw", "Wall", -X, X, -Y, Y, za, zb)
            s += 'Solid.Intersect "hcw:%s_box", "%s"\n' % (nm, parts[0])
            s += 'Solid.Insert "stack:%s", "hcw:%s_box"\n' % (nm, nm)
            H("honeycomb walls " + nm, s)
    H("air", _brick("Air", "air", "Vacuum", -X, X, -Y, Y, ztop, ztop + P["hair"]))
    # порты: от начала линии на L2 до низа L1
    s = ""
    for i, (px, py) in enumerate(G["ports"]):
        s += ('With DiscretePort\n.Reset\n.PortNumber "%d"\n.Type "SParameter"\n.Label "%s"\n.Impedance "50"\n'
              '.VoltagePortImpedance "0"\n.Voltage "1"\n.Current "1"\n'
              '.SetP1 "False", "%.6g", "%.6g", "%.6g"\n.SetP2 "False", "%.6g", "%.6g", "%.6g"\n'
              '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "0.0"\n'
              '.Wire ""\n.Position "end1"\n.Create\nEnd With\n'
              % (i + 1, "p%d" % (i + 1), px, py, zL2, px, py, -t))
    H("ports", s)
    H("boundaries",
      'With Boundary\n.Xmin "unit cell"\n.Xmax "unit cell"\n.Ymin "unit cell"\n.Ymax "unit cell"\n'
      '.Zmin "electric"\n.Zmax "expanded open"\n.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\n'
      '.XPeriodicShift "0.0"\n.YPeriodicShift "0.0"\n.ZPeriodicShift "0.0"\n'
      '.PeriodicUseConstantAngles "False"\n.SetPeriodicBoundaryAngles "theta", "phi"\n'
      '.SetPeriodicBoundaryAnglesDirection "outward"\n'
      # lat="rect": прямоугольная сетка 12,3 x 10,65 по габариту (нужна TD-решателю, он не берёт косоугольную ячейку)
      + ('.UnitCellFitToBoundingBox "True"\n.UnitCellDs1 "0.0"\n.UnitCellDs2 "0.0"\n.UnitCellAngle "90.0"\n'
         if P.get("lat") == "rect" else
         '.UnitCellFitToBoundingBox "False"\n.UnitCellDs1 "%.6g"\n.UnitCellDs2 "%.6g"\n.UnitCellAngle "60.0"\n' % (PL, PL)) +
      'End With\n'
      'With FloquetPort\n.Reset\n.SetDialogTheta "0"\n.SetDialogPhi "0"\n'
      '.SetPolarizationIndependentOfScanAnglePhi "0.0", "False"\n.SetSortCode "+beta/pw"\n'
      '.SetCustomizedListFlag "False"\n.Port "Zmax"\n.SetNumberOfModesConsidered "%d"\n'
      '.SetDistanceToReferencePlane "0.0"\n.SetUseCircularPolarization "False"\nEnd With' % int(P["nfl"]))
    H("frequency", 'Solver.FrequencyRange "%g", "%g"' % (P["fmin"], P["fmax"]))
    M = MESH[mesh]
    if M.get("td"):
        # гекса-сетка и временной решатель (для сверки с решёткой в TD); ячейка Флоке только по нормали
        H("mesh and solver",
          'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
          'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
          '.Set "StepsPerWaveNear", "%g"\n.Set "StepsPerWaveFar", "%g"\n.Set "WavelengthRefinementSameAsNear", "1"\n'
          '.Set "StepsPerBoxNear", "%g"\n.Set "StepsPerBoxFar", "1"\n'
          '.Set "RatioLimitGeometry", "20"\n.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With\n'
          'ChangeSolverType "HF Time Domain"\n'
          'With Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.StimulationPort "All"\n.StimulationMode "All"\n'
          '.SteadyStateLimit "-35"\n.MeshAdaption "False"\n.AutoNormImpedance "False"\n.NormingImpedance "50"\n'
          '.CalculateModesOnly "False"\n.SParaSymmetry "False"\n.StoreTDResultsInCache "False"\n'
          '.HardwareAcceleration "%s"\n.MaximumNumberOfGPUs "1"\nEnd With'
          % (M["spw"], M["spw"], M.get("spb", 20), "True" if M.get("gpu", 1) else "False"))
        return dict(z1=z1, z2=z2, ztop=ztop)
    ad ='.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (M["adapt"][0], M["adapt"][-1], len(M["adapt"]))
    H("mesh and solver",
      'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
      'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
      '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
      '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
      '.Set "VolMeshGradation", "1.5"\n.Set "SrfMeshGradation", "1.5"\nEnd With\n'
      'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
      '.MinPasses "%d"\n.MaxPasses "%d"\n.MaxDeltaS "%g"\n.NumberOfDeltaSChecks "1"\n'
      '.MultiFrequencyRefinement "True"\nEnd With\n'
      'ChangeSolverType "HF Frequency Domain"\n'
      'With FDSolver\n.Reset\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "All"\n'
      '.MeshAdaptionTet "True"\n.AutoNormImpedance "False"\n'
      '.ResetSampleIntervals "all"\n%s'
      '.AddSampleInterval "", "", "", "Automatic", "False"\n'
      '.SetNumberOfResultDataSamples "1101"\nEnd With\n'
      'On Error Resume Next\nFDSolver.SweepMinimumSamples "%d"\nOn Error GoTo 0'
      % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"], ad, int(M.get("smin", 15))))
    return dict(z1=z1, z2=z2, ztop=ztop)




def notch_poly(D, nd, nw, ang):
    a = math.radians(ang)
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    r0, r1 = D / 2 - nd, D / 2 + 0.3
    return [(u[0] * r + v[0] * w, u[1] * r + v[1] * w) for r, w in
            ((r0, -nw / 2), (r1, -nw / 2), (r1, nw / 2), (r0, nw / 2))]


def _extrude(name, comp, mat, pts, z0, h):
    s = ('With Extrude\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Mode "Pointlist"\n'
         '.Height "%.6g"\n.Twist "0"\n.Taper "0"\n.Origin "0", "0", "%.6g"\n.Uvector "1", "0", "0"\n'
         '.Vvector "0", "1", "0"\n.Point "%.6g", "%.6g"\n' % ((name, comp, mat, h, z0) + tuple(pts[0])))
    for q in list(pts[1:]) + [pts[0]]:
        s += '.LineTo "%.6g", "%.6g"\n' % tuple(q)
    return s + '.Create\nEnd With\n'


def grid_vba(P, z1):
    """Сетка на слое нижней накладки (патент: «conductive grid 333 ... anisotropic dielectric loading»):
    разрезанное кольцо из gr_n сегментов r1..r2 вокруг накладки, зазоры gr_g. Изолировано от накладки и соседей."""
    t = P["tcu"]
    r1, r2 = P["D1"] / 2 + P["gr_gp"], P["gr_r2"]
    s = ('With Cylinder\n.Reset\n.Name "Grid"\n.Component "metal"\n.Material "PEC"\n.OuterRadius "%.6g"\n'
         '.InnerRadius "%.6g"\n.Axis "z"\n.Zrange "%.6g", "%.6g"\n.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n'
         '.Create\nEnd With\n' % (r2, r1, z1, z1 + t))
    n = int(P["gr_n"])
    for j in range(n):
        ang = P["gr_a0"] + 360.0 * j / n
        s += _extrude("gcut%d" % j, "metal", "PEC", notch_poly(2 * r2 + 0.2, r2 - r1 + 0.4, P["gr_g"], ang), z1 - 0.01, t + 0.02)
        s += 'Solid.Subtract "metal:Grid", "metal:gcut%d"\n' % j
    s += 'Solid.Insert "stack:HC1", "metal:Grid"\n'
    return s


def patch_vba(P, z1, z2):
    s = ""
    t = P["tcu"]
    for nm, D, zp, hc, nd, nw, nn, na in (("Patch1", P["D1"], z1, "HC1", P["nd1"], P["nw1"], P["nn1"], P["na1"]),
                                          ("Patch2", P["D2"], z2, "HC2", P["nd2"], P["nw2"], P["nn2"], P["na2"])):
        s += _cyl(nm, "metal", "PEC", D / 2, zp, zp + t)
        if nd > 0:
            # nn краевых прорезей (патент: «miniaturizing edge-slots»), первая под углом na, глубина nd, ширина nw
            for j, ang in enumerate([na + 360.0 * q / int(nn) for q in range(int(nn))]):
                s += _extrude("%s_n%d" % (nm, j), "metal", "PEC", notch_poly(D, nd, nw, ang), zp - 0.01, t + 0.02)
                s += 'Solid.Subtract "metal:%s", "metal:%s_n%d"\n' % (nm, nm, j)
        s += 'Solid.Insert "stack:%s", "metal:%s"\n' % (hc, nm)
    return s


def solve(prj, d, timeout=7200, remote=False, td=False):
    t0 = time.time()
    f = d / "_solver.txt"
    if remote:
        # один удалённый расчёт целиком на узле кластера DC (как valknut/dcvk.py)
        prj.schematic.execute_vba_code('Sub Main()\n  With FDSolver\n    .UseDistributedComputing "True"\n'
                                       '    .NetworkComputingStrategy "RunRemote"\n  End With\nEnd Sub\n', timeout=600)
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = %s.Start\n' % ("Solver" if td else "FDSolver") +
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok\n  Close #h\nEnd Sub\n' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_s(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    out = {}
    for tp in m3.get_tree_items():
        if tp.startswith("1D Results\\S-Parameters\\"):
            it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
            out[tp.split("\\")[-1]] = (np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()]))
    return out


def images(prj, d):
    img = d / "img"
    img.mkdir(exist_ok=True)
    jobs = [("Front", "top", None), ("Perspective", "persp", None), ("Front", "cutx", "x")]
    for view, nm, cut in jobs:
        cp = ('Plot.CutPlaneNormal "%s"\nPlot.CutPlaneRatio 0.5\nPlot.AbovePlaneMode "hide"\nPlot.ShowCutPlane True\n'
              'Plot.RestoreView "Right"\n' % cut) if cut else 'Plot.ShowCutPlane False\nPlot.RestoreView "%s"\n' % view
        try:
            prj.schematic.execute_vba_code(
                'Sub Main()\n SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.WireFrame False\n %s'
                ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1100\n Plot.ShowCutPlane False\n'
                'End Sub\n' % (cp, img / ("cell_%s.png" % nm)), timeout=600)
        except Exception as e:
            print("картинка", nm, repr(e)[:150], flush=True)


def check(prj, d):
    f = d / "_check.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim h As Integer, i As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  For i = 0 To Solid.GetNumberOfShapes - 1\n'
        '    Print #h, Solid.GetNameOfShapeFromIndex(i) & " " & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n'
        '  Next i\n  Close #h\nEnd Sub\n' % f, timeout=600)
    return f.read_text(errors="replace")


def start_de(clean=True):
    import atexit
    import cst.interface as ci
    for lok in (ROOT / "runs").rglob("*.lok") if (ROOT / "runs").exists() and clean else []:
        try:
            lok.unlink()
        except Exception:
            pass
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    (ROOT / ("_my_cst_pid_%d.txt" % os.getpid())).write_text(str(de.pid()))
    atexit.register(lambda: de.close() if de.is_connected() else None)
    return de


def run(de, P, tag, mesh="fd", img=False, log=print, remote=False):
    full = dict(DEFAULT)
    full.update(P)
    G = geometry(full)
    if G["clash"]:
        raise ValueError("линии или щели пересекаются: %s" % G)
    d = ROOT / "runs" / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    prj_path = d / (tag + ".cst")
    prj = de.new_mws()
    try:
        prj.save(str(prj_path), allow_overwrite=True)
        zz = build(prj, full, mesh)
        prj.save()
        if img:
            (d / "volumes.txt").write_text(check(prj, d), encoding="utf-8")
            images(prj, d)
        st, dt = solve(prj, d, timeout=2700 if remote else 7200, remote=remote, td=bool(MESH[mesh].get("td")))
        prj.save()
    finally:
        try:
            prj.close()
        except Exception:
            pass
    S = read_s(prj_path)
    f = S["S1,1"][0] if "S1,1" in S else next(iter(S.values()))[0]
    np.savez(d / "data.npz", f=f, **{k.replace(",", "_").replace("(", "").replace(")", ""): v[1] for k, v in S.items()})
    m = metrics(f, {k: v[1] for k, v in S.items()}, full)
    m.update(tag=tag, mesh=mesh, solver=st, t_min=dt / 60, params=full, z=zz)
    (d / "metrics.json").write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    log("  %s: %.1f мин; K_стU A/B ≤ %.2f/%.2f (10,7-14,5); Г_R: Rx ≤ %.2f, Г_L: Tx ≤ %.2f; ключи %s" % (
        tag, dt / 60, m["vA"], m["vB"], m["vR_rx"], m["vL_tx"], ",".join(sorted(S))))
    return m


def key(S, a, b):
    for k in ("S%d,%d" % (a, b), "S%d(1),%d(1)" % (a, b)):
        if k in S:
            return S[k]
    raise KeyError((a, b, list(S)))


def cp(S):
    s11, s22, s12, s21 = key(S, 1, 1), key(S, 2, 2), key(S, 1, 2), key(S, 2, 1)
    gR = (s11 - s22) / 2 - 1j * (s12 + s21) / 2
    gL = (s11 - s22) / 2 + 1j * (s12 + s21) / 2
    iso = (s11 + s22) / 2
    return gR, gL, iso


def vsw(g):
    g = np.abs(g)
    return (1 + g) / (1 - np.minimum(g, 0.999))


def metrics(f, S, P):
    gR, gL, iso = cp(S)
    rx = (f >= 10.7) & (f <= 12.7)
    tx = (f >= 14.0) & (f <= 14.5)
    al = (f >= 10.7) & (f <= 14.5)
    return dict(vA=float(vsw(key(S, 1, 1))[al].max()), vB=float(vsw(key(S, 2, 2))[al].max()),
                vR_rx=float(vsw(gR)[rx].max()), vL_tx=float(vsw(gL)[tx].max()),
                vR_all=float(vsw(gR)[al].max()), vL_all=float(vsw(gL)[al].max()),
                iso_rx=float(20 * np.log10(np.abs(iso[rx]).max() + 1e-12)),
                iso_tx=float(20 * np.log10(np.abs(iso[tx]).max() + 1e-12)),
                s12_max=float(20 * np.log10(np.abs(key(S, 1, 2)[al]).max() + 1e-12)))


if __name__ == "__main__":
    tag = sys.argv[1]
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
    mesh = P.pop("mesh", "fd")
    de = start_de(clean=False)
    run(de, P, tag, mesh=mesh, img=len(sys.argv) > 3 and sys.argv[3] == "img")
