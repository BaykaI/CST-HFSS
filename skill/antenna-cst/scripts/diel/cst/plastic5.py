# -*- coding: utf-8 -*-
"""Стенд 16x8 v5.1: печатные пластиковые детали, новый вал, сборка, проверка пересечений (CadQuery).
Координаты сборки stand5: x - поперёк (вдоль вала кулачка), y - вверх, z - вдоль канала; мм.
python plastic5.py -> C:\\WORK\\diel\\Изготовление\\... (STEP в координатах сборки, STL в положении печати)."""
import json
import math
from pathlib import Path

import cadquery as cq

OUT = Path(r"C:\WORK\diel\Изготовление")
STEP_SRC = Path(r"C:\WORK\diel\package_stand_v5\01_STEP")

# --- параметры v5 (stand5)
yb, cy, cz, ce, cR = -37.0, -32.0, 18.5, 5.5, 9.0
Z0, Z1 = -66.0, 127.0                     # основание по z
ZR0, ZR1 = 103.0, 115.0                   # задняя стойка
# --- v5.1
XS0, XS1 = -66.0, 70.0                    # вал Ø8: левый конец (флажок), правый (в муфте)
XF0, XF1 = -66.0, -62.0                   # диск флажка Ø24
XH0, XH1 = -62.0, -56.0                   # ступица флажка Ø14 (хомут М3)
RMAG = 9.0                                # магнит Ø3×2 на радиусе 9
XC0, XC1 = 58.0, 83.0                     # муфта Ольдгема D19 L25
XM = 86.0                                 # торец редуктора


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl(r, axis, a0, a1, c1, c2):
    """Цилиндр радиуса r вдоль оси axis ('x','y','z') от a0 до a1; c1, c2 - две другие координаты по порядку xyz."""
    if axis == "x":
        pnt, d = cq.Vector(a0, c1, c2), cq.Vector(1, 0, 0)
    elif axis == "y":
        pnt, d = cq.Vector(c1, a0, c2), cq.Vector(0, 1, 0)
    else:
        pnt, d = cq.Vector(c1, c2, a0), cq.Vector(0, 0, 1)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, a1 - a0, pnt, d))


# ------------------------------------------------------------------ основание (печать)
def base():
    b = box(-55, 55, yb - 12, yb, Z0, Z1)
    b = b.cut(box(-7, 7, yb - 12, yb, cz - 16, 44))                       # паз кулачка/зуба
    for x0, x1 in ((-17, -9), (9, 17)):                                   # опоры вала
        b = b.union(box(x0, x1, yb, cy + 9, cz - 10, cz + 4))
        b = b.cut(cyl(4.0, "x", x0, x1, cy, cz))                          # Ø8H8 (вал прямо в опоре, смазка)
    for x in (-42, -22, 22, 42):                                          # винты М5 порта 1 снизу
        b = b.cut(cyl(2.75, "y", yb - 12, yb, x, -14)).cut(cyl(5.0, "y", yb - 12, yb - 6.5, x, -14))
    for x in (-32, 32):                                                   # штифты Ø5 (развернуть 5H7)
        b = b.cut(cyl(2.5, "y", yb - 12, yb, x, -14))
    for x in (-40, 40):                                                   # винты М5 задней стойки
        b = b.cut(cyl(2.75, "y", yb - 12, yb, x, 109)).cut(cyl(5.0, "y", yb - 12, yb - 6.5, x, 109))
    for z in (36, 44):                                                    # слева: М3 гл. 8 (держатель датчиков)
        b = b.cut(cyl(1.25, "x", -55, -47, yb - 6, z))
    for z in (-2, 39):                                                    # справа: М4 гл. 10 (кронштейн мотора)
        b = b.cut(cyl(1.65, "x", 45, 55, yb - 6, z))
    return b


# ------------------------------------------------------------------ задняя стойка (печать)
def rear():
    r = box(-50, 50, yb, 20, ZR0, ZR1)
    for x in (-36, 36):
        r = r.cut(cyl(6.25, "z", ZR0, ZR1, x, 0))
    for x in (-40, 40):                                                   # М5 гл. 10 снизу
        r = r.cut(cyl(2.1, "y", yb, yb + 10, x, 109))
    return r


# ------------------------------------------------------------------ вал с кулачком v5.1 (токарка)
def shaft():
    """Вал D-образный Ø8 (покупной): лыска глубиной 0,5 со стороны -z (в «закрыто»)."""
    return cyl(4.0, "x", XS0, XS1, cy, cz).cut(box(XS0, XS1, cy - 5, cy + 5, cz - 5, cz - 3.5))


def cam():
    """Кулачок МГТУ.741314.180: диск Ø18×8, отверстие Ø8 со смещением 5,5, М4 к лыске вала (по -z, через толстую часть)."""
    c = cyl(cR, "x", -4, 4, cy, cz - ce).cut(cyl(4.0, "x", -4, 4, cy, cz)).cut(box(-4, 4, cy - 10, cy + 10, cz + 2.0, cz + 10))
    return c.cut(cyl(1.65, "z", cz - ce - cR, cz - 3.5, 0, cy))


def rod(sx):
    return cyl(6.0, "z", -32, 128, sx, 0)


def collars():
    out = []
    for sx in (-36, 36):
        for z0 in (-32, 115):
            out.append(cyl(12.5, "z", z0, z0 + 12, sx, 0).cut(cyl(6.0, "z", z0, z0 + 12, sx, 0)))
    return out


def port1_v52(solid):
    w = cq.Workplane().add(solid)
    for sx in (-36, 36):
        w = w.cut(cyl(6.0, "z", -20, -8, sx, 0))
    return w


# ------------------------------------------------------------------ флажок с магнитом (печать)
def flag():
    f = cyl(12.0, "x", XF0, XF1, cy, cz).union(cyl(7.0, "x", XH0, XH1, cy, cz))
    f = f.cut(cyl(4.0, "x", XF0, XH1, cy, cz))                            # Ø8H9 на вал
    f = f.cut(cyl(1.6, "x", XF0, XF0 + 2.2, cy, cz + RMAG))               # гнездо магнита Ø3,2×2,2 (закрыто: магнит к +z)
    f = f.cut(cyl(1.25, "z", cz - 7, cz, (XH0 + XH1) / 2, cy))            # М3 к лыске вала (по -z), магнит - по +z
    return f


# ------------------------------------------------------------------ держатель датчиков Холла (печать)
SX0, SX1 = -74.0, -68.0        # планка датчиков (лицо x = -68, зазор 2 мм до магнита)


def sensor_holder():
    pad = box(-59, -55, yb - 12, yb, 33, 47)                              # прилегает к левой грани основания
    arm = box(SX0, -59, yb - 12, cy + 8, 33, 47)
    bar = box(SX0, SX1, cy - 8, cy + 8, 3, 47)
    h = pad.union(arm).union(bar)
    for z in (36, 44):
        h = h.cut(cyl(1.7, "x", -59, -55, yb - 6, z)).cut(cyl(3.1, "x", SX0, -59, yb - 6, z))   # М3, под головку
    for z in (cz + RMAG, cz - RMAG):                                      # закрыто (+z) и открыто (-z)
        h = h.cut(box(-69.8, SX1, cy - 1.65, cy + 1.65, z - 2.15, z + 2.15))      # A3144 4,3×3,3×1,8
        h = h.cut(box(-69.4, SX1, cy - 8, cy - 1.65, z - 2.15, z + 2.15))         # канал выводов вниз
    return h


# ------------------------------------------------------------------ кронштейн мотора (печать)
def motor_bracket():
    zb0, zb1, yt = cz - 29, cz + 29, cy + 23
    plate = box(55, 61, yb - 12, yt, zb0, zb1)                            # к правой грани основания
    wall = box(XM - 6, XM, yb - 12, yt, zb0, zb1)                         # к торцу редуктора
    sides = box(61, XM - 6, yb - 12, yt, zb0, zb0 + 6).union(box(61, XM - 6, yb - 12, yt, zb1 - 6, zb1))
    br = plate.union(wall).union(sides)
    br = br.cut(cyl(12.0, "x", 55, XM, cy, cz))                           # проход муфты/ступицы редуктора
    for z in (-2, 39):
        br = br.cut(cyl(2.25, "x", 55, 61, yb - 6, z)).cut(cyl(4.0, "x", 61, 66, yb - 6, z))
    return br


def motor_dummy():
    return box(XM, XM + 36, yb - 12, cy + 23, cz - 29, cz + 29).union(cyl(18, "y", cy + 23, cy + 83, XM + 18, cz))


def coupling_dummy():
    return cyl(9.5, "x", XC0, XC1, cy, cz).cut(cyl(4.0, "x", XC0, XC1, cy, cz))


# ------------------------------------------------------------------ корпус блока управления (печать)
def housing():
    L, W, H, t = 100.0, 70.0, 34.0, 2.4
    b = cq.Workplane("XY").box(L, W, H, centered=(True, True, False)).edges("|Z").fillet(4)
    b = b.cut(cq.Workplane("XY").box(L - 2 * t, W - 2 * t, H, centered=(True, True, False)).edges("|Z").fillet(2)
              .translate((0, 0, t)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = b.union(cq.Workplane("XY").circle(3.5).extrude(H - 3).translate((sx * (L / 2 - 6), sy * (W / 2 - 6), 0)))
            b = b.cut(cq.Workplane("XY").circle(1.25).extrude(H).translate((sx * (L / 2 - 6), sy * (W / 2 - 6), t)))
    b = b.cut(cq.Workplane("XY").box(12, 10, 7).translate((-L / 2, 12, t + 5)))          # USB-C платы
    b = b.cut(cq.Workplane("YZ").circle(4.0).extrude(10).translate((L / 2 - 5, -14, t + 11)))   # гнездо 12 В
    b = b.cut(cq.Workplane("XY").box(10, 12, 8).translate((L / 2, 14, t + 9)))          # кабели мотора/датчиков
    lid = cq.Workplane("XY").box(L, W, 2.4, centered=(True, True, False)).edges("|Z").fillet(4)
    lid = lid.union(cq.Workplane("XY").box(L - 2 * t - 0.6, W - 2 * t - 0.6, 2.0, centered=(True, True, False))
                    .edges("|Z").fillet(2).translate((0, 0, -2.0)))
    for sx in (-1, 1):
        for sy in (-1, 1):
            lid = lid.cut(cq.Workplane("XY").circle(1.7).extrude(10).translate((sx * (L / 2 - 6), sy * (W / 2 - 6), -5)))
            lid = lid.cut(cq.Workplane("XY").circle(4.0).extrude(10).translate((sx * (L / 2 - 6), sy * (W / 2 - 6), -6)))
    for x in (-22, 0):                                                     # кнопки Ø12
        lid = lid.cut(cq.Workplane("XY").circle(6.1).extrude(10).translate((x, -12, -5)))
    lid = lid.cut(cq.Workplane("XY").circle(1.6).extrude(10).translate((25, 12, -5)))      # окно светодиода
    return b, lid


# ------------------------------------------------------------------ оснастка: упорная плита, толкатель, кассета
def stop_plate():
    p = cq.Workplane("XY").box(120, 70, 6, centered=(True, True, False))
    p = p.cut(cq.Workplane("XY").box(96.6, 41.6, 1.2, centered=(True, True, False)).translate((0, -5, 4.8)))
    p = p.cut(cq.Workplane("XY").box(96.6, 41.6, 1.2, centered=(True, True, False)).translate((0, -5, 4.8)))
    return p


def pusher():
    tip = cq.Workplane("XY").box(15.6, 7.6, 26, centered=(True, True, False)).edges("|Z").fillet(0.4)
    hnd = cq.Workplane("XY").box(30, 16, 40, centered=(True, True, False)).edges("|Z").fillet(4).translate((0, 0, 26))
    return tip.union(hnd)


def cassette():
    widths = [16.4, 16.4, 16.4, 16.4, 22.9]                               # 3 держателя + отражающая мера + линия
    wall, H, depth = 3.0, 34.0, 28.0
    L = sum(widths) + wall * (len(widths) + 1)
    c = cq.Workplane("XY").box(L, 104, H, centered=(False, True, False))
    x = wall
    for w in widths:
        c = c.cut(cq.Workplane("XY").box(w, 98.5, depth, centered=(False, True, False)).translate((x, 0, H - depth)))
        c = c.cut(cq.Workplane("XY").box(w + 3.0, 44, depth - 2, centered=(False, True, False))
                  .translate((x - 1.5, 0, H - depth + 2)))                # торцы 26×18 не касаются стенок
        x += w + wall
    return c


# ------------------------------------------------------------------ экспорт
PRINT_ROT = {   # поворот для печати: (ось, угол)
    "Основание": None, "Задняя_стойка": ("x", -90), "Флажок": ("y", 90), "Держатель_датчиков": ("y", -90),
    "Кронштейн_мотора": ("y", -90),
}


def to_print(w, rot):
    s = w.val() if isinstance(w, cq.Workplane) else w
    if rot:
        ax = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[rot[0]]
        s = s.rotate((0, 0, 0), ax, rot[1])
    bb = s.BoundingBox()
    return s.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))


def export(folder, name, w, rot=None, step=True, stl=False):
    d = OUT / folder
    d.mkdir(parents=True, exist_ok=True)
    s = w.val() if isinstance(w, cq.Workplane) else w
    if step:
        cq.exporters.export(cq.Workplane().add(s), str(d / (name + ".step")))
    if stl:
        cq.exporters.export(cq.Workplane().add(to_print(s, rot)), str(d / (name + ".stl")), tolerance=0.02,
                            angularTolerance=0.1)
    bb = s.BoundingBox()
    return dict(name=name, V_cm3=round(s.Volume() / 1000, 1), bbox=[round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1)])


def load(f):
    return cq.importers.importStep(str(STEP_SRC / f)).solids().vals()


def main():
    P = "Фрезер"
    parts = {
        "Основание": base(), "Задняя_стойка": rear(), "Флажок": flag(), "Держатель_датчиков": sensor_holder(),
        "Кронштейн_мотора": motor_bracket(),
    }
    info = []
    for n, w in parts.items():
        info.append(export(P + "\\" + n, n, w, PRINT_ROT.get(n)))
    hb, hl = housing()                                    # вариант на случай печати; основной - покупной корпус
    info.append(export("Печать\\Корпус_блока_управления", "Корпус", hb, stl=True))
    info.append(export("Печать\\Корпус_блока_управления", "Крышка", hl, ("x", 180), stl=True))
    info.append(export(P + "\\Оснастка", "Упорная_плита", stop_plate()))
    info.append(export(P + "\\Оснастка", "Толкатель", pusher()))
    info.append(export(P + "\\Оснастка", "Кассета_пластин", cassette()))
    sh = shaft()
    info.append(export("Покупка\\доработка_Вал_D8_L136", "Вал_D8_L136", sh))
    cm = cam()
    info.append(export("Фрезер\\Кулачок", "Кулачок", cm))
    p1n = port1_v52(load("02_Порт1_неподвижный.stp")[0])
    info.append(export("Фрезер\\Порт_1", "Порт1_неподвижный_v5.2", p1n))

    # сборка v5.1: металлические детали из пакета v5 + новые
    asm = cq.Assembly(name="Стенд_16x8_v5.1")
    metal = [("03_Вставка_пластина_15мм.stp", "Пластина_15", (0.75, 0.78, 0.82)),
             ("05_Порт2_подвижный.stp", "Порт_2", (0.75, 0.78, 0.82)), ("06_Втулки_бронзовые.stp", "Втулки", (0.8, 0.6, 0.25)),
]
    solids = {}
    for f, n, col in metal:
        for i, s in enumerate(load(f)):
            solids["%s_%d" % (n, i + 1)] = (s, col)
    solids["Порт_1"] = (p1n.val(), (0.75, 0.78, 0.82))
    for i, sx in enumerate((-36, 36), 1):
        solids["Направляющая_%d_(вал_линейный)" % i] = (rod(sx).val(), (0.55, 0.58, 0.62))
    for i, c in enumerate(collars(), 1):
        solids["Кольцо_установочное_%d" % i] = (c.val(), (0.3, 0.3, 0.35))
    solids["Кулачок"] = (cm.val(), (0.5, 0.5, 0.55))
    plc = (0.35, 0.55, 0.85)
    for n, w in parts.items():
        solids[n] = (w.val(), plc)
    solids["Вал_D8"] = (sh.val(), (0.45, 0.45, 0.5))
    solids["Муфта_(покупная)"] = (coupling_dummy().val(), (0.3, 0.3, 0.3))
    solids["Мотор-редуктор_(покупной)"] = (motor_dummy().val(), (0.25, 0.28, 0.32))
    for n, (s, col) in solids.items():
        asm.add(s, name=n, color=cq.Color(*col))
    (OUT / "Сборка").mkdir(parents=True, exist_ok=True)
    asm.save(str(OUT / "Сборка" / "Стенд_16x8_v5.1_сборка.step"))

    # пересечения (объём > 0,5 мм³)
    names = list(solids)
    bad = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = solids[names[i]][0], solids[names[j]][0]
            ba, bbx = a.BoundingBox(), b.BoundingBox()
            if (ba.xmax < bbx.xmin or bbx.xmax < ba.xmin or ba.ymax < bbx.ymin or bbx.ymax < ba.ymin or
                    ba.zmax < bbx.zmin or bbx.zmax < ba.zmin):
                continue
            v = a.intersect(b).Volume()
            if v > 0.5:
                bad.append((names[i], names[j], round(v, 1)))
    print("пересечения:", bad if bad else "нет")
    # проход кулачка: заметаемый объём при повороте на 180° через низ не должен задевать основание и порт 2 (закрыто)
    cam_ = cam().val()
    hits = []
    for k in range(0, 181, 15):
        c = cam_.rotate(cq.Vector(0, cy, cz), cq.Vector(1, cy, cz), -k)  # поворот через низ
        v = c.intersect(parts["Основание"].val()).Volume()
        if v > 0.5:
            hits.append((k, round(v, 1)))
    print("кулачок / основание:", hits if hits else "проходит")
    (OUT / "Сборка" / "детали.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    for d in info:
        print(d)


if __name__ == "__main__":
    main()
