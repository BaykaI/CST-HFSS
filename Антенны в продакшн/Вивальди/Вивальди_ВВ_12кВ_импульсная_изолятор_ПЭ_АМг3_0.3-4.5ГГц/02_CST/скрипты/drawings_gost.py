# -*- coding: utf-8 -*-
"""Комплект КД по ЕСКД на ВВ-антенну Вивальди 12 кВ, вариант G8 (0,3-4,5 ГГц) - обозначения МГТУ (блок 101-119).

Геометрия - только из vivlib.py / vivfeed.py / g8.json (без CST), оформление - C:\\WORK\\gostlib\\eskd.py
(не изменяется) + свои помощники vv12lib.py.  Выход: C:\\WORK\\viv12kv\\Чертежи_ГОСТ\\
  Чертежи_Вивальди_12кВ_МГТУ.464656.101.pdf, NN_<обозначение>_<лист>.png/.dxf, DXF_1-1\\*.dxf, README.txt
Запуск: python drawings_gost.py [имя_листа ...]  (без аргументов - все листы).

Система координат модели (как в vivlib): антенна в плоскости xy, ось излучения +y, плоскость питания y = 0
(нижний торец лап), ось антенны x = 0, z - по толщине (z > 0 - сторона крышки изолятора).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv12kv")
sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E          # noqa: E402
import vivlib as VL       # noqa: E402
import vivfeed as VF      # noqa: E402
import vv12lib as X       # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402

ROOT = Path(r"C:\WORK\viv12kv")
OUT = ROOT / "Чертежи_ГОСТ"
DXF11 = OUT / "DXF_1-1"
P = dict(VF.FBASE)
P.update(json.loads((ROOT / "g8.json").read_text(encoding="utf-8")))

# ============================================================================================ параметры G8
T = P["t"]                      # 3 мм - толщина полотна лапы
XE = P["xe"]                    # 1,5 - полузазор щели у питания (зазор между шинами 3,0)
RB, LR1, LR2 = P["rb"], P["Lr1"], P["Lr2"]     # шина R3 до y = 100, сход к R1,5 до y = 200
R0 = T / 2                      # полное скругление кромки листа (в модели 1,52 - без касания граней)
YRE = P["yre"]                  # 380 - в расчёте скругление до y = 380
WB, TB, LB, LBK = P["Wb"], P["Tb"], P["Lb"], P["Lbk"]   # блок ПЭ |x|<=20, |z|<=8, y = -110...380
ZJ = 5.0                        # плоскость стыка корпус/крышка (отчёт: z >= 5 мм)
RI, RD, RO = P["ri"], P["rd"], P["ro"]         # жила 1,03 / ПЭ 3,62 / наружный 3,92 (RG-213, трубка 7,3/7,8)
YJ, LBAL, CUT_END = P["yj"], P["Lbal"], P["cut_end"]
XF0 = max(CUT_END * RO + 0.5, XE + 1.0)          # 2,852 - выступ (ножка) правой лапы x = XF0...RO+2
XF1 = RO + 2.0                                   # 5,92
XT0, XT1 = 0.5, XE + 6.0                         # перемычка жилы |x| = 0,5...7,5 (в модели x = -7,5...-0,5)
RSL, YSL = P["rsl"], P["ysl"]                    # кант R3,5 до y = 380
NFER, LFER, TFER, FER_Y0, FER_GAP = int(P["nfer"]), P["Lfer"], P["tfer"], P["fer_y0"], P["fer_gap"]
RT, RG = 2.0, 40.0              # обтекатель R2 (ПК 2 мм, зазор 40) - посчитан на геометрии G8 (r2.json)
CL = 0.1                        # зазор под гель в гнёздах ПЭ, на сторону
YK0 = 245.0                     # начало канта (внутри блока, до выхода кромки из блока y ~ 274)
RHO_AL, RHO_PE, RHO_BR, RHO_ST, RHO_PC = 2.67e-3, 0.95e-3, 8.5e-3, 1.85e-3, 1.2e-3   # г/мм³

# крепёж изолятора: винты ПА66 М4 (через лапы - x = ±15; зона кабеля - x = ±13; язык блока - x = ±12)
HOLES_ARM = [(15.0, 20.0, 0.0), (15.0, 80.0, 8.0), (15.0, 140.0, 8.0), (15.0, 200.0, 8.0)]  # (x, y, длина паза)
HOLES_CAB = [(13.0, -15.0), (13.0, -55.0), (13.0, -95.0)]
HOLES_TNG = [(12.0, 330.0)]
D_HOLE = 4.5
# кронштейн (СТЭФ 10) под блоком: z = -18...-8, x = ±35, y = -300...-35
BR_X, BR_Y0, BR_Y1, BR_T = 35.0, -300.0, -35.0, 10.0
BR_WIN = (13.0, -205.0, -114.0)                  # окно под ферриты |x| <= 13, y = -205...-114
BR_MNT = [(20.0, -270.0), (20.0, -290.0)]        # 4 отв. Ø6,6 крепления к мачте (уточнить)
# трубка балуна (латунь): Ø7,8/7,3, y = -95...-3 (вырез на верхних 80 мм, поясок под оплётку 8 мм снизу)
TB_Y0, TB_Y1 = -95.0, -YJ
TB_OD, TB_ID = 2 * RO - 0.04, 7.3                # 7,8 / 7,3
# обозначения по ГОСТ 2.201 (КККК.ХХХХХХ.ХХХ, код организации МГТУ, классификатор ЕСКД, блок 101-119)
C_ASM = "МГТУ.464656.101"
C_ARM = "МГТУ.741314.102"
C_BODY = "МГТУ.731146.103"
C_LID = "МГТУ.741124.104"
C_KANT = "МГТУ.715111.105"
C_TUBE = "МГТУ.715141.106"
C_BR = "МГТУ.741124.107"
C_RAD = "МГТУ.468584.108"


def xs(y):
    return VL.xs_curve(np.asarray(y, float), P)


def xb(y):
    return VL.xb_curve(np.asarray(y, float), P)


def r_bead(y):
    """Радиус шины кромки щели: 3 до y = 100, линейно до 1,5 к y = 200, далее 1,5 (полное скругление листа)."""
    return np.interp(np.asarray(y, float), [LR1, LR2], [RB, R0])


def xcut(y):
    """Плоскость выреза трубки: удаляется x < xcut(y) (прямой вырез, cut_p = 1)."""
    y0c, y1c = -YJ - LBAL, -YJ + 0.01
    u = (np.asarray(y, float) - y0c) / (y1c - y0c)
    return -RO - 1.0 + (CUT_END * RO + RO + 1.0) * u ** P.get("cut_p", 1.5)


def y_of_xs(x):
    """Обратная к кромке щели: y, где xs(y) = x."""
    yy = np.linspace(0, P["yh"], 20001)
    return float(np.interp(x, xs(yy), yy))


def y_of_xb(x):
    yy = np.linspace(0, P["yd"], 20001)
    return float(np.interp(x, xb(yy), yy))


# ============================================================================================ контур лапы
def _dense(f, y0, y1, n=6000):
    yy = np.linspace(y0, y1, n)
    return np.column_stack([f(yy), yy])


def _at_len(pts, s_target):
    s = X.arclen(pts)
    return np.array([np.interp(s_target, s, pts[:, 0]), np.interp(s_target, s, pts[:, 1])])


def _cut_at_len(pts, s0, s1):
    """Часть ломаной между длинами дуги s0 и s1."""
    s = X.arclen(pts)
    keep = (s > s0) & (s < s1)
    return np.vstack([_at_len(pts, s0), pts[keep], _at_len(pts, s1)])


def arm_parts():
    """Участки контура лапы (правая лапа, против часовой, без корня): back, fillet C, line, fillet G, slot."""
    C = np.array([P["xc"], P["yd"]])
    G = np.array([P["xg"], P["yh"]])
    back = _dense(xb, 0, P["yd"])                         # (xa,0) -> C
    sC = X.arclen(back)[-1]
    A = _at_len(back, sC - P["fc"])
    u = (G - C) / np.linalg.norm(G - C)
    B = C + u * P["fc"]
    A2 = G - u * P["ft"]
    slot = _dense(xs, P["yh"], 0)                         # G -> (xe,0)
    B2 = _at_len(slot, P["ft"])
    t = np.linspace(0, 1, 400)[:, None]
    fC = (1 - t) ** 2 * A + 2 * (1 - t) * t * C + t ** 2 * B
    fG = (1 - t) ** 2 * A2 + 2 * (1 - t) * t * G + t ** 2 * B2
    back_ = _cut_at_len(back, 0, sC - P["fc"])
    slot_ = _cut_at_len(slot, P["ft"], X.arclen(slot)[-1])
    return dict(back=back_, fC=fC, line=np.array([B, A2]), fG=fG, slot=slot_, A=A, B=B, A2=A2, B2=B2)


def root_pts(var):
    """Корень лапы от (xe, 0) до (xa, 0): исп. 00 - полусфера шины R3 + выступ под трубку балуна
    x = 2,85...5,92, y = -3...0; исп. -01 - перемычка жилы x = 0,5...7,5, y = -3...0 (R1)."""
    c = np.array([XE + RB, 0.0])
    if var == "00":
        a1 = math.degrees(math.atan2(-math.sqrt(RB ** 2 - (XF0 - c[0]) ** 2), XF0 - c[0])) % 360
        a2 = math.degrees(math.atan2(-math.sqrt(RB ** 2 - (XF1 - c[0]) ** 2), XF1 - c[0])) % 360
        pts = list(X.arc_pts(c, RB, 180, a1, 20)) + [(XF0, -YJ), (XF1, -YJ)] + list(X.arc_pts(c, RB, a2, 360, 12))
    else:
        poly = [(XE, 0.0), (XT0, 0.0), (XT0, -YJ), (XT1, -YJ), (XT1, 0.0)]
        pts = [poly[0]] + X.fillet_corner(poly[0], poly[1], poly[2], 1.0, 8)[1:] + \
            X.fillet_corner(poly[1], poly[2], poly[3], 1.0, 8) + X.fillet_corner(poly[2], poly[3], poly[4], 1.0, 8) + \
            [poly[4]]
    return np.array(pts + [(P["xa"], 0.0)])


def resample_mm(c, step=1.0):
    """Равномерная по дуге ломаная с шагом <= step (концы сохраняются)."""
    s = X.arclen(c)
    n = max(1, int(math.ceil(s[-1] / step)))
    u = np.linspace(0, s[-1], n + 1)
    return np.column_stack([np.interp(u, s, c[:, 0]), np.interp(u, s, c[:, 1])])


def arm_outline(var="00", step=1.0):
    a = arm_parts()
    seq = [root_pts(var)] + [resample_mm(a[k], step) for k in ("back", "fC")] + [a["line"]] + \
        [resample_mm(a[k], step) for k in ("fG", "slot")]
    out = [seq[0]]
    for s in seq[1:]:
        out.append(s[1:] if np.hypot(*(s[0] - out[-1][-1])) < 1e-6 else s)
    pts = np.vstack(out)
    keep = [0] + [i for i in range(1, len(pts)) if np.hypot(*(pts[i] - pts[i - 1])) > 1e-4]
    return pts[keep]


def table_points():
    """Точки таблицы координат (шаг по дуге <= 10 мм): от (xa,0) по тыльной кромке, скругления, кромка щели."""
    a = arm_parts()
    pts, tags = [], []

    def add(curve, tag):
        s = X.arclen(curve)
        n = max(1, int(math.ceil(s[-1] / 10.0 - 1e-9)))
        for k in range(0 if not pts else 1, n + 1):
            pts.append(_at_len(curve, s[-1] * k / n))
            tags.append(tag)
    add(a["back"], "тыльная кромка")
    add(a["fC"], "скругление")
    pts.append(a["A2"])
    tags.append("прямая")
    s = X.arclen(a["fG"])
    n = int(math.ceil(s[-1] / 10.0))
    for k in range(1, n + 1):
        pts.append(_at_len(a["fG"], s[-1] * k / n))
        tags.append("скругление")
    add(a["slot"], "кромка щели")
    return np.array(pts), tags


def arm_mass(var="00"):
    A = X.poly_area(arm_outline(var))
    vol = A * T
    yy = np.linspace(0, LR2, 201)                   # добавка шины к полотну (на единицу длины)
    extra = []
    for r in r_bead(yy):
        u0 = math.sqrt(max(r * r - R0 * R0, 0))
        ov = 2 * (R0 * u0 + (0.5 * (math.pi / 2 * r * r) - 0.5 * (u0 * math.sqrt(r * r - u0 * u0) + r * r * math.asin(u0 / r))))
        extra.append(math.pi * r * r - ov - T * r)
    vol += float(np.trapezoid(extra, yy)) if hasattr(np, "trapezoid") else float(np.trapz(extra, yy))
    return vol * RHO_AL / 1000.0                    # кг


# ============================================================================================ изолятор: геометрия
# Корпус (z = -8...ZJ) с гнёздами под лапы/шины/кант, пазом под кабель и камерой узла ввода; крышка (z = ZJ...8)
# с выступами, заполняющими гнёзда над металлом. Зазор под гель CL = 0,1 на сторону.
YCH0, YCH1, XCH, ZCH = -8.0, 5.0, 10.0, -5.0       # камера узла ввода |x|<=10, y = -8...5, дно z = -5
YJK = -85.0                                       # паз Ø8 (трубка) y = -85...-8, паз Ø10,5 (оболочка/пайка) y = -110...-85
RG8, RG10 = 4.0, 5.25
FILL_HOLES = [(-7.0, -1.5), (7.0, -1.5)]          # отверстия Ø3 в крышке для заливки камеры компаундом
D_FILL = 3.0


def dxs(y):
    h = 1e-3
    return (xs(np.asarray(y) + h) - xs(np.asarray(y) - h)) / (2 * h)


def edge_off(yy, d):
    """Точки на расстоянии d от кромки щели по нормали (d > 0 - в щель, к оси; d < 0 - в лапу)."""
    yy = np.asarray(yy, float)
    s = dxs(yy)
    L = np.sqrt(1 + s * s)
    return np.column_stack([xs(yy) - d / L, yy + d * s / L])


Y_BX = y_of_xb(WB - CL)                           # тыльная кромка выходит на боковую грань блока (~13,1)
Y_KX = None                                       # кант выходит из блока - вычисляется ниже


def _y_kexit():
    yy = np.linspace(YK0, 330, 20001)
    w = edge_off(yy, RSL - R0 + CL)
    return float(np.interp(WB, w[:, 0], w[:, 1]))


Y_KX = _y_kexit()                                 # ~281,4


def cavity_outline():
    """Контур полости корпуса в плане (гнёзда + камера + паз), замкнутый, против часовой."""
    yb = np.linspace(-CL, Y_BX, 60)
    back = np.column_stack([xb(np.maximum(yb, 0)) + CL, yb])
    back[-1] = (WB, Y_BX)
    kw = edge_off(np.linspace(Y_KX, YK0, 80), RSL - R0 + CL)
    kw[0] = (WB, Y_KX)
    kw = kw[np.r_[True, kw[1:, 0] < WB]]          # без точек за боковой гранью блока (x > 20)
    sw = edge_off(np.linspace(YK0, YCH1, 200), CL)
    right = [(RG10, -LBK), (RG10, YJK), (RG8, YJK), (RG8, YCH0), (XCH, YCH0), (XCH, -CL)] + \
        [tuple(p) for p in back] + [(WB, Y_KX)] + [tuple(p) for p in kw[1:]] + [tuple(p) for p in sw]
    left = [(-x, y) for x, y in right[::-1]]
    return np.array(right + left)


def groove_line(y0, y1, n=150):
    """Линия перехода паза шины/канта в дно гнезда (z = -1,6) в плане, правая сторона."""
    yy = np.linspace(y0, y1, n)
    r = r_bead(yy)
    d = -(r + np.sqrt(np.maximum((r + CL) ** 2 - (R0 + CL) ** 2, 0)))
    d = np.where(yy >= YK0, -(R0 + math.sqrt((RSL + CL) ** 2 - (R0 + CL) ** 2)), d)
    s = dxs(yy)
    L = np.sqrt(1 + s * s)
    return np.column_stack([xs(yy) - d / L, yy + d * s / L])


def _zone(y):
    if y < YJK:
        return "J"
    if y < YCH0:
        return "G"
    if y < -CL:
        return "C"
    if y < YCH1:
        return "C2"
    if y < YK0:
        return "B"
    if y <= Y_KX:
        return "K"
    return "T"


def _mirror(right):
    """right - путь правой половины от (0, z_a) до (0, z_b); возвращает замкнутый контур."""
    right = [tuple(p) for p in right]
    left = [(-x, z) for x, z in right[::-1]]
    if abs(left[0][0]) < 1e-9 and abs(left[0][1] - right[-1][1]) < 1e-9:
        left = left[1:]
    if abs(left[-1][0]) < 1e-9 and abs(left[-1][1] - right[0][1]) < 1e-9:
        left = left[:-1]
    return np.array(right + left)


def _metal_feature(y):
    """Для зон B/K: центр xc, радиус R (с зазором) элемента у кромки (шина или кант) и полуширина паза стенки."""
    if _zone(y) == "K":
        xk = float(xs(y)) + R0
        return xk, RSL + CL
    r = float(r_bead(y))
    return float(xs(y)) + r, r + CL


def body_section(y):
    """Сечение корпуса плоскостью y = const: замкнутый контур (x, z)."""
    zn = _zone(y)
    zb, zt = -TB, ZJ
    if zn in ("J", "G"):
        R = RG10 if zn == "J" else RG8
        right = [(0, zb), (WB, zb), (WB, zt), (R, zt), (R, 0)] + [tuple(p) for p in X.arc_pts((0, 0), R, 0, -90, 24)[1:]]
        return _mirror(right)
    if zn == "C":
        return _mirror([(0, zb), (WB, zb), (WB, zt), (XCH, zt), (XCH, ZCH), (0, ZCH)])
    if zn == "C2":
        xp = min(float(xb(max(y, 0))) + CL, WB)
        return _mirror([(0, zb), (WB, zb), (WB, zt), (xp, zt), (xp, -(R0 + CL)), (XCH, -(R0 + CL)), (XCH, ZCH), (0, ZCH)])
    if zn == "T":
        return _mirror([(0, zb), (WB, zb), (WB, zt), (0, zt)])
    xc, R = _metal_feature(y)
    xp = min(float(xb(y)) + CL, WB) if y < P["yd"] else WB
    zf = R0 + CL
    right = [(0, zb), (WB, zb)]
    xj = xc + math.sqrt(max(R * R - zf * zf, 0))
    if xp < WB:
        right += [(WB, zt), (xp, zt), (xp, -zf)]
    if xj < WB:
        if xp >= WB:
            right += [(WB, -zf)]
        right += [(xj, -zf)]
        a0 = -math.degrees(math.asin(min(zf / R, 1.0)))
    else:
        zs = -math.sqrt(max(R * R - (WB - xc) ** 2, 0))
        right += [(WB, zs)]
        a0 = math.degrees(math.atan2(zs, WB - xc))
    right += [tuple(p) for p in X.arc_pts((xc, 0), R, a0, -180, 40)[1:]]
    right += [(xc - R, zt), (0, zt)]
    return _mirror(right)


def lid_section(y):
    """Сечение крышки плоскостью y = const."""
    zn = _zone(y)
    zt, zj = TB, ZJ
    if zn == "G":                                 # ребро над кабелем: ширина 8 - 2·0,05 (зазор в пазу корпуса)
        xr = RG8 - G_LID
        zr = math.sqrt(RG8 ** 2 - xr ** 2)
        right = [(0, zt), (WB, zt), (WB, zj), (xr, zj), (xr, zr)] + \
            [tuple(p) for p in X.arc_pts((0, 0), RG8, math.degrees(math.atan2(zr, xr)), 90, 24)[1:]]
        return _mirror(right)
    if zn == "J":
        xg = math.sqrt(RG10 ** 2 - zj ** 2)
        a = math.degrees(math.asin(zj / RG10))
        right = [(0, zt), (WB, zt), (WB, zj), (xg, zj)] + [tuple(p) for p in X.arc_pts((0, 0), RG10, a, 90, 10)[1:]]
        return _mirror(right)
    if zn in ("C", "T"):
        return _mirror([(0, zt), (WB, zt), (WB, zj), (0, zj)])
    g = G_LID                                     # сопрягаемые стенки выступов - с зазором g в гнезде корпуса
    if zn == "C2":
        xp = min(float(xb(max(y, 0))) + CL - g, WB)
        return _mirror([(0, zt), (WB, zt), (WB, zj), (xp, zj), (xp, R0 + CL), (XCH, R0 + CL), (XCH, zj), (0, zj)])
    xc, R = _metal_feature(y)
    xp = min(float(xb(y)) + CL - g, WB) if y < P["yd"] else WB
    zf = R0 + CL
    right = [(0, zt), (WB, zt)]
    xj = xc + math.sqrt(max(R * R - zf * zf, 0))
    if xp < WB:
        right += [(WB, zj), (xp, zj), (xp, zf)]
    if xj < WB:
        if xp >= WB:
            right += [(WB, zf)]
        right += [(xj, zf)]
        a0 = math.degrees(math.asin(min(zf / R, 1.0)))
    else:
        zs = math.sqrt(max(R * R - (WB - xc) ** 2, 0))
        right += [(WB, zs)]
        a0 = math.degrees(math.atan2(zs, WB - xc))
    a1 = math.degrees(math.acos(-(R - g) / R))   # стенка у «языка» корпуса: x = xc - R + g
    right += [tuple(p) for p in X.arc_pts((xc, 0), R, a0, a1, 40)[1:]]
    right += [(xc - R + g, zj), (0, zj)]
    return _mirror(right)


def arm_section(y, xend):
    """Сечение правой лапы плоскостью y = const (y >= 0), x до xend (обрыв): контур (x, z)."""
    r = float(r_bead(y)) if y <= YRE else R0
    xc = float(xs(y)) + r
    xe_ = min(xend, float(xb(y)) if y < P["yd"] else xend)
    h = R0
    if r > h + 1e-6:
        a = math.degrees(math.asin(h / r))
        arc = X.arc_pts((xc, 0), r, a, 360 - a, 60)
    else:
        arc = X.arc_pts((xc, 0), r, 90, 270, 30)
    return np.array([(xe_, h)] + [tuple(p) for p in arc] + [(xe_, -h)]), xe_ < xend - 1e-6


def kant_section(y):
    """Сечение канта (правый) - С-профиль R3,5 с каналом R1,5 и прорезью 3 (без зазора)."""
    xk = float(xs(y)) + R0
    a = math.degrees(math.asin(R0 / RSL))
    outer = X.arc_pts((xk, 0), RSL, a, 360 - a, 60)
    inner = X.arc_pts((xk, 0), R0, -90, -270, 30)
    return np.array([tuple(p) for p in outer] + [tuple(p) for p in inner])


def tube_section(y):
    """Сечение трубки балуна (кольцо Ø7,3/7,8, вырез x < xcut): контур или None."""
    ro, ri_ = TB_OD / 2, TB_ID / 2
    xc_ = float(xcut(y))
    if xc_ >= ro:
        return None
    if xc_ <= -ro:
        return "full"
    a_o = math.degrees(math.acos(xc_ / ro))
    a_i = math.degrees(math.acos(max(min(xc_ / ri_, 1), -1)))
    outer = X.arc_pts((0, 0), ro, -a_o, a_o, 60)
    inner = X.arc_pts((0, 0), ri_, a_i, -a_i, 60)
    return np.array([tuple(p) for p in outer] + [tuple(p) for p in inner])


def block_masses():
    """Массы корпуса и крышки (кг), оценка по сечениям с шагом 1 мм."""
    yy = np.arange(-LBK + 0.5, LB, 1.0)
    vb = sum(X.poly_area(body_section(y)) for y in yy)
    vl = sum(X.poly_area(lid_section(y)) for y in yy)
    hole = math.pi * (D_HOLE / 2) ** 2
    nh = 2 * (len(HOLES_ARM) + len(HOLES_CAB) + len(HOLES_TNG))
    vb -= nh * hole * (TB + ZJ) * 0.8
    vl -= nh * hole * (TB - ZJ) * 1.3
    return vb * RHO_PE / 1000, vl * RHO_PE / 1000


def side_opening():
    """Проём гнезда на боковой грани x = 20 корпуса: нижняя граница z(y) для y = Y_BX...Y_KX."""
    yy = np.linspace(Y_BX, Y_KX, 400)
    zz = []
    for y in yy:
        if _zone(y) == "K":
            xk = float(xs(y)) + R0
            R = RSL + CL
            dx = WB - xk
            zz.append(-math.sqrt(R * R - dx * dx) if abs(dx) < R and (xk + math.sqrt(R * R - (R0 + CL) ** 2)) > WB
                      else -(R0 + CL))
        else:
            zz.append(-(R0 + CL))
    return np.column_stack([yy, zz])


# ============================================================================================ общие элементы листа
def sheet_out(name, sh, pdf, results):
    bad = sh.check()
    for b in bad:
        print("  [%s] %s" % (name, b))
    sh.to_dxf(OUT / (name + ".dxf"))
    sh.save(pdf, OUT / (name + ".png"), dpi=110)
    results.append((name, len(bad)))


def cutmark_far(sh, p, d, letter, arrow_dir, dist=14.5):
    """Как eskd.cutmark (штрих 8 мм, стрелка в 2 мм от внешнего конца), буква на 2 мм дальше от хвоста стрелки:
    у вертикальной стрелки рамка буквы иначе касается её хвоста (check)."""
    p, d = np.array(p, float), np.array(d, float)
    sh.line(tuple(p), tuple(p + d * 8), 1.0)
    a = np.array(arrow_dir, float)
    q = p + d * 2.0
    sh.line(tuple(q - a * 9), tuple(q), E.LW_THIN)
    sh.arrow(tuple(q), a, L=3.5, Wd=1.3)
    sh.text(*(q - a * dist), letter, size=E.S50)


def holes_pos(sh, tip, pos, label, cells):
    """Замечание рецензента 13.11.2026 (п. 3): группа отверстий - выноска с полкой «N отв. ...», под полкой
    рамка позиционного допуска ГОСТ 2.308 (eskd.fcf)."""
    sh.leader(tip, pos, label, ha="left")
    E.fcf(sh, pos[0], pos[1] - 6.0, cells)


def slot_hole(v, x, y, L, d=D_HOLE, w=E.LW_MAIN):
    """Паз (овальное отверстие) длиной L вдоль y (L = 0 - круглое отверстие) в виде v."""
    r = d / 2
    if L <= 0:
        v.circle(x, y, r, w)
        return
    h = (L - d) / 2
    pts = list(X.arc_pts((x, y + h), r, 0, 180, 16)) + list(X.arc_pts((x, y - h), r, 180, 360, 16))
    v.poly(pts, w)


def slot_pts(x, y, L, d=D_HOLE):
    r = d / 2
    h = max((L - d) / 2, 0)
    return np.array(list(X.arc_pts((x, y + h), r, 0, 180, 16)) + list(X.arc_pts((x, y - h), r, 180, 360, 16)) +
                    [(x + r, y + h)])


# ============================================================================================ ЛАПА (МГТУ.741314.102)
def edge_loop(r, Ls):
    """Сечение кромки щели поперёк кромки: u - от кромки внутрь лапы, z. Шина R (центр (r, 0)) + полотно T до u = Ls."""
    h = T / 2
    if r > h + 1e-6:
        a = math.degrees(math.asin(h / r))
        arc = X.arc_pts((r, 0), r, a, 360 - a, 72)
    else:
        arc = X.arc_pts((r, 0), r, 90, 270, 40)
    return np.array([(Ls, h)] + [tuple(p) for p in arc] + [(Ls, -h)])


def union_star(c, shapes, n=2000):
    """Контур объединения выпуклых фигур, содержащих точку c: точки границ вне других фигур, по углу вокруг c."""
    from matplotlib.path import Path as MP
    pts = []
    for i, s in enumerate(shapes):
        s = np.asarray(s, float)
        dense = resample_mm(np.vstack([s, s[:1]]), 0.02)[:-1]
        others = [MP(np.asarray(o, float)) for j, o in enumerate(shapes) if j != i]
        for p in dense:
            if not any(o.contains_point(p, radius=1e-6) and o.contains_point(p, radius=-1e-6) for o in others):
                pts.append(p)
    pts = np.array(pts)
    ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    pts = pts[np.argsort(ang)]
    return resample_mm(np.vstack([pts, pts[:1]]), 0.1)[:-1]


def fill_front(sh, w, pts):
    """Тело на переднем плане вида: белая заливка (закрывает линии сзади) + контур."""
    L = w.pts(pts)
    X.fill_white(sh, [L], z=2.6)
    X.polyline(sh, np.vstack([L, L[:1]]), E.LW_MAIN, z=2.7)


def draw_section_loop(sh, v, loop, spec, brk_edges=()):
    """Контур сечения (модельные координаты вида v), обрыв - рёбра с индексами brk_edges (волнистая линия)."""
    L = v.pts(loop)
    n = len(L)
    for i in range(n):
        p, q = L[i], L[(i + 1) % n]
        if i in brk_edges or (i - n) in brk_edges:
            X.wavy(sh, p, q)
        else:
            sh.line(tuple(p), tuple(q), E.LW_MAIN)
    X.hatch(sh, [L], spec)
    return L


def sheet_arm(nsheet="", nsheets="1"):
    from matplotlib.patches import Circle
    code = C_ARM
    m00, m01 = arm_mass("00"), arm_mass("01")
    sh = E.Sheet("A1", "Лапа", code, "Лист АМг3М 6 ГОСТ 21631-76", E.scale_str(1), "см. табл. 3", nsheet, nsheets)
    E.gen_rough(sh, "Ra 3,2")
    ox, oy = 50.0, 76.0
    v = X.RV(sh, ox, oy, 1.0)
    out = arm_outline("00")
    v.poly(out)
    # ось антенны (база координат О), линия перехода шины в полотно
    sh.center(v.p(0, -14), v.p(0, 468))
    sh.text(v.p(0, 468)[0] + 1.5, v.p(0, 468)[1] - 1, "Ось антенны", ha="left", size=E.S25)
    yy = np.linspace(0, LR2, 120)
    rr = r_bead(yy)
    xt = xs(yy) + rr + np.sqrt(np.maximum(rr ** 2 - R0 ** 2, 0))
    X.polyline(sh, v.pts(np.column_stack([xt, yy])), E.LW_THIN)
    for (hx, hy, L) in HOLES_ARM:
        slot_hole(v, hx, hy, L)
        sh.cross(v.p(hx, hy), D_HOLE / 2 + (L / 2 - D_HOLE / 2 if L else 0), 2.0)
    # точки табл. 1 и их номера (каждая 5-я и концы участков)
    pts, tags = table_points()
    i_b2 = tags.index("кромка щели")                 # номер (с 1) точки B2 - конец скругления вершины
    i_line = tags.index("прямая")                    # прямая - точки i_line .. i_line+1 (с 1)
    nrm_out = []
    for i in range(len(pts)):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        tng = (b - a) / np.linalg.norm(b - a)
        nrm_out.append(np.array([tng[1], -tng[0]]))
    lab = {0, len(pts) - 1}
    for i in range(1, len(pts) - 1):
        if (i + 1) % 5 == 0 or tags[i] != tags[i + 1]:
            lab.add(i)
    for i in range(len(pts)):
        sh.ax.add_patch(Circle(v.p(*pts[i]), 0.45, fc="k", ec="k", zorder=3))
    for i in sorted(lab):
        q = np.array(v.p(*pts[i]))
        d = nrm_out[i]
        if tags[i] == "кромка щели" and pts[i][0] < 20:
            # у оси: номер левее оси антенны (не пересекает осевую), выноска от точки
            xl_ = v.p(-5.0, 0)[0]
            sh.line((q[0] - 1.0, q[1]), (xl_, q[1]), E.LW_THIN)
            sh.text(xl_ - 0.6, q[1], str(i + 1), ha="right", size=E.S25)
            continue
        if i == 0:
            d = np.array([0.75, -0.66])
        sh.line(tuple(q + d * 1.0), tuple(q + d * 3.4), E.LW_THIN)
        t = q + d * 6.2
        sh.text(t[0], t[1], str(i + 1), size=E.S25)
    # размеры
    tip = out[np.argmax(out[:, 0])]
    top = out[np.argmax(out[:, 1])]
    v.dim((0, top[1]), (tip[0], top[1]), 16, fm1(tip[0]) + "*", tpos=0.55)
    v.dim((tip[0], 0), (tip[0], top[1]), 18, fm1(top[1]) + "±0,2", "v")      # габарит от плоскости Б
    v.dim((0, -YJ), (P["xa"], -YJ), -17, X.fm(P["xa"], 2))
    for k, (hx, hy, L) in enumerate(HOLES_ARM):
        sh.text(v.p(hx + 3.6, hy + 5.6)[0], v.p(hx + 3.6, hy + 5.6)[1], str(k + 1), size=E.S35)
    hx1, hy1, _ = HOLES_ARM[0]
    holes_pos(sh, v.p(hx1 + 1.6, hy1 - 1.6), v.p(70.0, 38.0), "4 отв. (табл. 4)", ["pos", "Ø0,3", "Б"])
    # плоскость Б - нижний торец лапы (база на продолжении торца)
    sh.line(v.p(P["xa"], 0), v.p(P["xa"] + 13, 0), E.LW_THIN)
    E.datum(sh, v.p(P["xa"] + 10, 0), (0, -1), "Б", 9)
    # сечения кромки (разомкнутые линии на виде)
    secs = [("А", 70.0), ("В", 170.0), ("Г", 320.0)]
    for let, ys in secs:                          # секущая плоскость - по нормали к кромке щели (у Г кромка под 26°)
        sl_ = float(dxs(ys))
        nn = np.array([1.0, -sl_]) / math.hypot(1.0, sl_)     # нормаль в лапу
        tt_ = np.array([sl_, 1.0]) / math.hypot(1.0, sl_)     # касательная (направление взгляда)
        e0 = np.array([float(xs(ys)), ys])
        cutmark_far(sh, v.p(*(e0 - nn * 12)), tuple(nn), let, tuple(tt_))
        cutmark_far(sh, v.p(*(e0 + nn * 24)), tuple(-nn), let, tuple(tt_))
    # выносной элемент корня: Д (исп. 00), Е (исп. -01)
    c0 = v.p(5.0, -0.5)
    sh.circle(c0, 9.0, E.LW_THIN, track=False)
    shelf = v.p(-14, -22)
    sh.line((c0[0] - 9 * 0.71, c0[1] - 9 * 0.71), shelf, E.LW_THIN)
    sh.line(shelf, (shelf[0] - 13, shelf[1]), E.LW_THIN)
    sh.text(shelf[0] - 6.5, shelf[1] + 0.8, "Д, Е", va="bottom", size=E.S50)
    # ------------------------------------------------------------------ табл. 1 - координаты точек
    rows = [[str(i + 1), X.f2(p[0]), X.f2(p[1])] for i, p in enumerate(pts)]
    ncol = 3
    per = int(math.ceil(len(rows) / ncol))
    tx0, ty0 = 392.0, 560.0
    sh.text(tx0 + (3 * 44 + 2 * 6) / 2, ty0 + 5.5, "Таблица 1 - Координаты точек контура, мм", size=E.S35)
    for c_ in range(ncol):
        part = rows[c_ * per:(c_ + 1) * per]
        X.table_rows(sh, tx0 + c_ * 50, ty0, ["Точка", "X", "Y"], part, [10, 17, 17], h=5.0, hh=7.0)
    sh.keepout.append((tx0, ty0 - 7 - per * 5 - 0.5, tx0 + 2 * 50 + 44, ty0))
    # ------------------------------------------------------------------ табл. 2 - профиль шины
    brow = [["0…100", "3", "6"]] + [[str(y), X.fm(float(r_bead(y)), 2), X.fm(2 * float(r_bead(y)), 2)]
                                     for y in range(110, 200, 10)] + [["200…т. %d" % i_b2, "1,5", "3"]]
    bx0, by0 = 552.0, 560.0
    sh.text(bx0 + 22, by0 + 5.5, "Таблица 2 - Шина", size=E.S35)
    ybb = X.table_rows(sh, bx0, by0, ["Y", "R", "Ø=2R"], brow, [18, 12, 14], h=5.0, hh=7.0)
    sh.keepout.append((bx0, ybb - 0.5, bx0 + 44, by0))
    hrow = [[str(k + 1), X.fm(hx), X.fm(hy), "Ø4,5" if L <= 0 else "паз 4,5×%s" % X.fm(L)]
            for k, (hx, hy, L) in enumerate(HOLES_ARM)]
    hx0, hy0 = 552.0, ybb - 14.0
    sh.text(hx0 + 30, hy0 + 5.5, "Таблица 4 - Отверстия", size=E.S35)
    yhh = X.table_rows(sh, hx0, hy0, ["Отв.", "X", "Y", "Размер"], hrow, [9, 9, 10, 24], h=5.0, hh=7.0)
    sh.keepout.append((hx0, yhh - 0.5, hx0 + 52, hy0))
    # ------------------------------------------------------------------ табл. 3 - исполнения
    ex0, ey0 = 612.0, 560.0
    wex = [44, 150, 26]
    sh.text(ex0 + sum(wex) / 2, ey0 + 5.5, "Таблица 3 - Исполнения", size=E.S35)
    yex = X.table_rows(sh, ex0, ey0, ["Обозначение", "Корень лапы", "Масса, кг"],
                       [[code, "выступ под трубку балуна (виды Д, Ж)", X.fm(m00, 3)],
                        [code + "-01", "перемычка жилы (виды Е, И)", X.fm(m01, 3)]], wex, h=6.0, hh=7.0)
    sh.keepout.append((ex0, yex - 0.5, ex0 + sum(wex), ey0))
    # ------------------------------------------------------------------ сечения кромки (4:1)
    k4 = 4.0
    sy = 470.0
    for j, (let, ys) in enumerate(secs):
        r = float(r_bead(ys))
        Ls = 9.0
        cx0 = 622.0 + j * 70.0 - (r - 1.5) * k4 * 0.5
        w = X.RV(sh, cx0, sy, k4)
        loop = edge_loop(r, Ls)
        draw_section_loop(sh, w, loop, X.HM(1.6), brk_edges=(len(loop) - 1,))
        sh.center(w.p(-1.5, 0), w.p(Ls + 1.5, 0))
        E.view_label(sh, w.p(Ls / 2, 0)[0], sy + 3.0 * k4 + 9, "%s–%s" % (let, let), E.scale_str(k4))
        w.dim((Ls * 0.6, -T / 2), (Ls * 0.6, T / 2), (Ls * 0.4 + 3) * k4, X.fm(T) + "±0,1", "v")
        if r > R0 + 0.01:
            w.dim((r, -r), (r, r), -(r * k4 + 7), "Ø" + X.fm(2 * r, 2), "v")
        else:
            sh.leader(w.p(r - r * 0.707, r * 0.707), (w.p(0, 0)[0] - 18, sy + 13), "R1,5", ha="left")
    # ------------------------------------------------------------------ корень: виды Д (исп. 00), Е (исп. -01) 5:1
    k5 = 5.0
    for j, (var, let, letb) in enumerate((("00", "Д", "Ж"), ("01", "Е", "И"))):
        gx, gy = 616.0 + j * 112.0, 348.0
        w = X.RV(sh, gx, gy, k5)
        rp = root_pts(var)
        ytop = 9.0
        slot = np.column_stack([xs(np.linspace(ytop, 0, 30)), np.linspace(ytop, 0, 30)])
        xbr = 13.5
        body = [tuple(p) for p in slot] + [tuple(p) for p in rp[1:-1]] + [(xbr, 0.0)]
        L = w.pts(body)
        for p, q in zip(L[:-1], L[1:]):
            sh.line(tuple(p), tuple(q), E.LW_MAIN)
        X.wavy(sh, w.p(xbr, 0), w.p(xbr, ytop))
        X.wavy(sh, w.p(xbr, ytop), w.p(float(xs(ytop)), ytop))
        yy2 = np.linspace(0, ytop, 20)
        xt2 = xs(yy2) + RB + math.sqrt(RB ** 2 - R0 ** 2)
        X.polyline(sh, w.pts(np.column_stack([xt2, yy2])), E.LW_THIN)
        sh.center(w.p(0, -5.5), w.p(0, ytop + 1.0))
        sh.center(w.p(XE + RB, -4.5), w.p(XE + RB, 2.0))
        E.view_label(sh, w.p(6, 0)[0], gy + ytop * k5 + 10, let, E.scale_str(k5))
        if var == "00":
            w.dim((0, -YJ), (XF0, -YJ), -9, X.fm(XF0, 2))
            w.dim((XF0, -YJ), (XF1, -YJ), -9, X.fm(XF1 - XF0, 2))
            w.dim((XF1, -YJ), (XF1, 0), (xbr - XF1) * k5 + 6, X.fm(YJ), "v")
            sh.leader(w.p(XE + RB - RB * 0.94, -RB * 0.34), (gx - 14, gy - 4), "R3", ha="right")
        else:
            # торец шины - полусфера R3 (как в модели G8 и у исп. 00): выступает над перемычкой (|z| 1...3)
            X.polyline(sh, w.pts(X.arc_pts((XE + RB, 0.0), RB, 180, 360, 60)), E.LW_MAIN)
            w.dim((XT0, -YJ), (0, -YJ), -9, X.fm(XT0))
            w.dim((XT0, -YJ), (XT1, -YJ), -9, X.fm(XT1 - XT0))
            w.dim((XT1, -YJ), (XT1, 0), (xbr - XT1) * k5 + 6, X.fm(YJ), "v")
            sh.leader(w.p(XT0 + 0.29, -0.29), (gx - 12, gy + 14), "R1 (3 места)", ha="right")
            sh.leader(w.p(XE + RB - RB * 0.94, -RB * 0.34), (gx - 14, gy - 4), "R3", ha="right")
        w.dim((0, ytop - 1), (XE + RB, ytop - 1), 6, X.fm(XE + RB))
        # стрелка вида снизу
        xa_ = w.p(9.5, 0)[0]
        ya_ = gy - YJ * k5 - 24
        sh.line((xa_, ya_), (xa_, ya_ + 10), E.LW_THIN)
        sh.arrow((xa_, ya_ + 10), (0, 1), L=3.5, Wd=1.3)
        sh.text(xa_ + 4.5, ya_ + 4, letb, size=E.S50)
    # виды снизу Ж (исп. 00) и И (исп. -01): x вправо, z вверх, 5:1
    for j, (var, letb) in enumerate((("00", "Ж"), ("01", "И"))):
        gx, gy = 616.0 + j * 112.0, 226.0
        w = X.RV(sh, gx, gy, k5)
        c = (XE + RB, 0.0)
        xbr = 13.5
        zc = math.sqrt(RB ** 2 - R0 ** 2)
        w.circle(c[0], 0, RB)
        for zz in (-R0, R0):
            w.line((c[0] + zc, zz), (xbr, zz))
        X.wavy(sh, w.p(xbr, -R0), w.p(xbr, R0))
        if var == "00":
            fill_front(sh, w, [(XF0, -R0), (XF1, -R0), (XF1, R0), (XF0, R0)])
            w.dim((XF1, -R0), (XF1, R0), (xbr - XF1) * k5 + 10, X.fm(T), "v")
            w.dim((XF0, R0), (XF1, R0), (RB - R0) * k5 + 5, X.fm(XF1 - XF0, 2))
        else:
            stad = list(X.arc_pts((XT1 - 1.0, 0), 1.0, -90, 90, 16)) + list(X.arc_pts((XT0 + 1.0, 0), 1.0, 90, 270, 16))
            fill_front(sh, w, stad)
            w.dim((XT0, -1.0), (XT0, 1.0), -(XT0 * k5 + 8), "2", "v")
            sh.leader(w.p(XT1 - 1 + 0.707, 0.707), (gx + 44, gy + 21), "R1", ha="left")
        sh.center(w.p(-0.8, 0), w.p(xbr + 1.0, 0))
        sh.center(w.p(c[0], -RB - 1.5), w.p(c[0], RB + 1.5))
        w.dim((c[0] - RB, 0), (c[0] + RB, 0), -(RB * k5 + 10), "Ø6")
        E.view_label(sh, w.p(6, 0)[0], gy + RB * k5 + 19, letb, E.scale_str(k5))
    # ------------------------------------------------------------------ технические требования
    tt = [
        "* Размер для справок (от оси антенны).",
        "Контур - по табл. 1: координаты X, Y от точки О (пересечение оси антенны с плоскостью Б), между точками - плавная "
        "кривая, участок %d-%d - прямая. Контур в DXF 1:1: DXF_1-1\\%s_Лапа_исп00.dxf (исп. -01 - "
        "%s_Лапа_исп01.dxf). Предельные отклонения контура ±0,2, кромки щели (т. %d-%d) ±0,1."
        % (i_line, i_line + 1, code, code, i_b2, len(pts)),
        "Заготовка - лист АМг3М 6. Полотно фрезеровать с двух сторон симметрично средней плоскости, "
        "оставляя шину по кромке щели (табл. 2, сеч. А-А, В-В); плоскостность полотна - 1 мм на всей длине.",
        "Шина: ось - эквидистанта кромки щели на расстоянии R (табл. 2), сечение - окружность R симметрично средней "
        "плоскости (±0,1), переход в полотно R0,5...1. От Y = 200 до т. %d - полное скругление кромки листа R1,5 "
        "(сеч. Г-Г). Торец шины у корня - полусфера R3 (виды Д, Е)." % i_b2,
        "Кромка щели и шина - Ra 1,6, без рисок, заусенцев и забоин. Остальные кромки "
        "контура притупить R0,5...1.",
        "Корень: исп. 00 - выступ под трубку балуна (виды Д, Ж), исп. -01 - перемычка жилы толщиной 2 с полным "
        "скруглением R1 (виды Е, И). Кромки выступа и перемычки, кроме граней пайки (Y = -3), притупить R0,5.",
        "Покрытие: корень (Y не более 12) - Хим.Н6.О-Ви(99)9 (под пайку), остальное - Хим.Окс.э.",
        "Отверстия - по табл. 4; отв. 1 - точка фиксации блока изолятора, пазы 2-4 - "
        "компенсация температурного расширения ПЭ.",
        "Маркировать обозначение и исполнение краской на полотне у тыльной кромки (вне блока изолятора).",
    ]
    sh.tnotes(tt)
    return sh


def fm1(x):
    return X.fm(x, 1)


# ============================================================================================ КОРПУС ИЗОЛЯТОРА (МГТУ.731146.103)
SEC_BODY = [("А", -100.0), ("Б", -50.0), ("В", -3.0), ("Г", 50.0), ("Д", 165.0), ("Е", 268.0), ("Ж", 350.0)]


def section_view(sh, cx, cy, k, loops, spec, label, axis=True):
    """Сечение: контуры (x, z) в масштабе k с центром (cx, cy); штриховка spec; обозначение над сечением."""
    w = X.RV(sh, cx, cy, k)
    Ls = []
    for lp in loops:
        L = w.pts(lp)
        sh.poly([tuple(p) for p in L], E.LW_MAIN)
        Ls.append(L)
    X.hatch(sh, Ls, spec)
    if axis:
        sh.center(w.p(0, -TB - 2.5), w.p(0, TB + 2.5))
    if label:                                     # масштаб сечения отличается от масштаба листа (1:1) - указать
        E.view_label(sh, cx, cy + (TB + 1) * k + 9, label, None if k == 1 else E.scale_str(k))
    return w


def hole_rows():
    rows = []
    for (x, y, L) in HOLES_ARM:
        rows.append(["±" + X.fm(x), X.fm(y), "сквозн." if True else ""])
    for (x, y) in HOLES_CAB + HOLES_TNG:
        rows.append(["±" + X.fm(x), X.fm(y), "сквозн."])
    return rows


def plan_cavity(sh, v, lw=E.LW_MAIN):
    """Полость корпуса в плане (без участков на гранях блока |x| = 20 и торце y = -110)."""
    c = cavity_outline()
    keep = []
    for p, q in zip(c, np.roll(c, -1, axis=0)):
        on_side = abs(abs(p[0]) - WB) < 1e-6 and abs(abs(q[0]) - WB) < 1e-6
        on_end = abs(p[1] + LBK) < 1e-6 and abs(q[1] + LBK) < 1e-6
        if not (on_side or on_end):
            keep.append((p, q))
    for p, q in keep:
        sh.line(v.p(*p), v.p(*q), lw)
    for sgn in (1, -1):
        g = groove_line(YCH1, Y_KX - 0.5)
        g = g[np.abs(g[:, 0]) <= WB - 1e-6]
        X.polyline(sh, v.pts(np.column_stack([sgn * g[:, 0], g[:, 1]])), E.LW_THIN)


def sheet_body(nsheet="", nsheets="1"):
    code = C_BODY
    mb, ml = block_masses()
    sh = E.Sheet("A2", "Корпус изолятора", code, "Полиэтилен ПЭ-500, лист 20", E.scale_str(1), X.kg(mb), nsheet,
                 nsheets)
    E.gen_rough(sh, "Ra 3,2")
    k = 1.0
    ox = 45.0 + LBK
    # ---------------------------------------------------------- главный вид (с боковой грани x = +20): y вправо, z вверх
    oz = 380.0
    vm = X.RV(sh, ox, oz, k)
    vm.rect(-LBK, -TB, LB, ZJ)
    op = side_opening()
    loop = [(Y_BX, ZJ)] + [tuple(p) for p in op] + [(Y_KX, ZJ)]
    for p, q in zip(loop[:-1], loop[1:]):
        sh.line(vm.p(*p), vm.p(*q), E.LW_MAIN)
    sh.text(vm.p(-LBK, 0)[0] - 4, oz - 1.5, "А", size=E.S35)
    # базы и размеры главного вида
    vm.dim((-LBK, ZJ), (LB, ZJ), 6, X.fm(LB + LBK) + "±0,2")       # ближе к виду: правее и выше - знак шероховатости
    vm.dim((-LBK, ZJ), (0, ZJ), 13, X.fm(LBK))
    # высота блока 13±0,2 - на сечении А-А (на главном виде у правого торца текст не помещается)
    vm.dim((0, -TB), (Y_BX, -TB), -6, fm1(Y_BX) + "*")          # проём гнезда на боковой грани - от О
    vm.dim((0, -TB), (Y_KX, -TB), -13, fm1(Y_KX) + "*")
    sh.center(vm.p(0, -TB - 3), vm.p(0, ZJ + 3))
    sh.text(vm.p(0, 0)[0] + 3.5, oz + ZJ + 16.5, "О", size=E.S35)        # база Б - на сечении А-А
    # ---------------------------------------------------------- вид сверху (план): y вправо, x вниз
    oyp = 308.0
    vp = X.RV(sh, ox, oyp, k, M=((0, 1), (-1, 0)))
    vp.poly([(-WB, -LBK), (WB, -LBK), (WB, LB), (-WB, LB)])
    plan_cavity(sh, vp)
    sh.center(vp.p(0, -LBK - 4), vp.p(0, LB + 4))
    sh.center(vp.p(-WB - 3, 0), vp.p(WB + 3, 0))
    for (x, y, L) in HOLES_ARM:
        for s in (1, -1):
            vp.circle(s * x, y, D_HOLE / 2)
            sh.cross(vp.p(s * x, y), D_HOLE / 2, 1.5)
    for (x, y) in HOLES_CAB + HOLES_TNG:
        for s in (1, -1):
            vp.circle(s * x, y, D_HOLE / 2)
            sh.cross(vp.p(s * x, y), D_HOLE / 2, 1.5)
    sh.dim(vp.p(WB, LB), vp.p(-WB, LB), 9, "40±0,2", "v")
    E.datum(sh, (vp.p(WB, LB)[0] + 9, vp.p(WB, LB)[1]), (0, -1), "В", 9)     # плоскость симметрии
    # камера и паз - размеры по плану
    # цепочка от торца А: паз Ø10,5 (25), паз Ø8 (77), камера (13) -> камера Y = -8...5 от О (О - 110 от А)
    sh.dim(vp.p(-RG8, YJK), vp.p(-XCH, YCH0), 30, X.fm(YCH0 - YJK), "h")
    sh.dim(vp.p(-XCH, YCH0), vp.p(-XCH, YCH1), (WB - XCH) + 20, X.fm(YCH1 - YCH0), "h")
    sh.dim(vp.p(-RG10, -LBK), vp.p(-RG10, YJK), (WB - RG10) + 20, "25", "h")
    holes_pos(sh, vp.p(HOLES_CAB[2][0] + 1.2, HOLES_CAB[2][1] - 1.2), (vp.p(0, -103)[0], oyp - WB - 30),
              "16 отв. Ø4,5 сквозн. (табл. 1)", ["pos", "Ø0,3", "Б", "В"])
    for let, ys in SEC_BODY:
        sx = vp.p(0, ys)[0]
        for (y0, dz) in ((oyp - WB - 2, -1), (oyp + WB + 2, 1)):
            sh.line((sx, y0), (sx, y0 + dz * 8), 1.0)
            q = (sx, y0 + dz * 6.5)
            sh.line(q, (q[0] + 7, q[1]), E.LW_THIN, track=False)
            sh.arrow((q[0] + 7, q[1]), (1, 0), L=3.0, Wd=1.1)
            sh.text(q[0] + 4.5, q[1] + dz * 4.5, let, size=E.S50)
    # ---------------------------------------------------------- сечения 2:1
    k2 = 2.0
    pos_ = [(80, 214), (180, 214), (280, 214), (380, 214), (480, 214), (80, 124), (180, 124)]
    for (let, ys), (cx, cy) in zip(SEC_BODY, pos_):
        lp = body_section(ys)
        w = section_view(sh, cx, cy, k2, [lp], X.HN(1.8), "%s–%s" % (let, let))
        if let == "А":
            w.dim((-WB, -TB), (-WB, ZJ), -6, X.fm(TB + ZJ) + "±0,2", "v")
            w.dim((-WB, -TB), (WB, -TB), -7, "40±0,2")
            sh.leader(w.p(RG10 * 0.7, -RG10 * 0.714), (cx + 48, cy - 24), "R5,25", ha="left")
            w.dim((-RG10, ZJ), (RG10, ZJ), 5, "10,5")
            E.datum(sh, w.p(WB - 6, ZJ), (0, 1), "Б", 8)
        if let == "Б":
            sh.leader(w.p(RG8 * 0.7, -RG8 * 0.714), (cx + 48, cy - 24), "R4", ha="left")
            w.dim((-RG8, ZJ), (RG8, ZJ), 5, "8")
        if let == "В":
            w.dim((-XCH, ZJ), (XCH, ZJ), 5, "20")
            w.dim((XCH, ZCH), (XCH, ZJ), (WB - XCH) * k2 + 9, X.fm(ZJ - ZCH), "v")
        if let in ("Г", "Д", "Е"):
            xc, R = _metal_feature(ys)
            w.dim((WB, -(R0 + CL)), (WB, ZJ), 6, X.fm(ZJ + R0 + CL), "v")
            xw = xc - R
            w.dim((-xw, ZJ), (xw, ZJ), 5, X.fm(2 * xw, 2) + "*")
            tip = w.p(-(xc + R * math.cos(math.radians(-120))), R * math.sin(math.radians(-120)))
            sh.leader(tip, (cx - 44, cy - 24), "R" + X.fm(R, 2), ha="right")
    # ---------------------------------------------------------- таблица отверстий
    rows = hole_rows()
    tx, ty = 262.0, 150.0
    sh.text(tx + 30, ty + 5.5, "Таблица 1 - Отверстия Ø4,5", size=E.S35)
    yb_ = X.table_rows(sh, tx, ty, ["X", "Y", "Прим."], rows, [14, 14, 32], h=5.0, hh=7.0)
    sh.keepout.append((tx, yb_ - 0.5, tx + 60, ty))
    tt = [
        "* Размеры для справок. Координаты Y - от плоскости О (плоскость питания антенны), X - от оси симметрии; "
        "оси пазов под кабель - в плоскости z = 0 (5 от плоскости Б).",
        "Материал - ПЭ-500 натуральный, первичный, без наполнителей и пигментов, с сертификатом. Поры, "
        "включения, расслоения и трещины не допускаются.",
        "Гнёзда под лапы: контур в плане - контур лапы МГТУ.741314.102 (табл. 1) с зазором 0,1 на сторону, дно "
        "z = -1,6 (6,6 от Б); пазы под шины и кант - по профилю шины (табл. 2 МГТУ.741314.102) и канта МГТУ.715111.105 "
        "с зазором 0,1, шаровой фрезой (сеч. Г-Г, Д-Д, Е-Е). Контуры - DXF_1-1\\%s_Корпус.dxf." % code,
        "Плоскость Б (стык с крышкой) - плоскостность 0,1, Ra 1,6; поверхности гнёзд, пазов и камеры - Ra 1,6, "
        "кромки на плоскость Б притупить 0,2, заусенцы не допускаются.",
        "Наружные рёбра скруглить R2; радиусы внутренних углов гнёзд в плане - не более R1.",
        "Неуказанные предельные отклонения: гнёзд и пазов ±0,05, остальных ±0,2. Размеры - при 20±2 °C; "
        "контрольный обмер - не ранее 24 ч после обработки.",
        "Маркировать обозначение маркером на торце А.",
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ КРЫШКА ИЗОЛЯТОРА (МГТУ.741124.104)
SEC_LID = [("А", -100.0), ("Б", -50.0), ("В", 50.0), ("Г", 165.0), ("Д", 268.0)]


G_LID = 0.05                       # зазор выступов/ребра крышки в гнёздах/пазу корпуса, на сторону


def boss_outline(sgn=1, g=G_LID):
    """Выступ крышки над лапой в плане (правый sgn = 1 / левый -1): гнездо корпуса без камеры, сопрягаемые стенки
    смещены внутрь выступа на g (зазор в гнезде корпуса); стенка у камеры (x = 10) - без смещения."""
    ybx = y_of_xb(WB - CL + g)
    yb = np.linspace(-CL + g, ybx, 60)
    back = np.column_stack([xb(np.maximum(yb, 0)) + CL - g, yb])
    back[-1] = (WB, ybx)
    dk = RSL - R0 + CL - g
    yy = np.linspace(YK0, 330, 20001)
    wk = edge_off(yy, dk)
    ykx = float(np.interp(WB, wk[:, 0], wk[:, 1]))
    kw = edge_off(np.linspace(ykx, YK0, 80), dk)
    kw[0] = (WB, ykx)
    kw = kw[np.r_[True, kw[1:, 0] < WB]]
    sw = edge_off(np.linspace(YK0, YCH1, 200), CL - g)
    pts = [(XCH, -CL + g)] + [tuple(p) for p in back] + [tuple(p) for p in kw] + \
        [tuple(p) for p in sw] + [(XCH, YCH1)]
    return np.array([(sgn * x, y) for x, y in pts])


def lid_side_bottom():
    """Нижняя граница выступа крышки на виде сбоку (x = +20): z(y) от Y_BX до Y_KX."""
    op = side_opening()
    return np.column_stack([op[:, 0], -op[:, 1]])


def sheet_lid(nsheet="", nsheets="1"):
    code = C_LID
    mb, ml = block_masses()
    sh = E.Sheet("A2", "Крышка изолятора", code, "Полиэтилен ПЭ-500, лист 20", E.scale_str(1), X.kg(ml), nsheet,
                 nsheets)
    E.gen_rough(sh, "Ra 3,2")
    k = 1.0
    ox = 45.0 + LBK
    # ---------------------------------------------------------- главный вид (с боковой грани x = +20)
    oz = 370.0
    vm = X.RV(sh, ox, oz, k)
    vm.rect(-LBK, ZJ, LB, TB)
    # выступ над лапой (видимый контур на грани x = 20 и стенке x = xb + 0,1 при y < Y_BX)
    lb = lid_side_bottom()
    pts = [(-CL, ZJ), (-CL, R0 + CL), (Y_BX, R0 + CL)] + [tuple(p) for p in lb] + [(Y_KX, ZJ)]
    for p, q in zip(pts[:-1], pts[1:]):
        sh.line(vm.p(*p), vm.p(*q), E.LW_MAIN)
    # ребро над кабелем 7,9 (низ - кромки ребра на паз R4, z = 0,63, притуплены)
    zr_ = math.sqrt(RG8 ** 2 - (RG8 - G_LID) ** 2)
    for p, q in (((YJK, ZJ), (YJK, zr_)), ((YJK, zr_), (YCH0, zr_)), ((YCH0, zr_), (YCH0, ZJ))):
        sh.line(vm.p(*p), vm.p(*q), E.LW_MAIN)
    sh.center(vm.p(0, -2.5), vm.p(0, TB + 3))
    sh.text(vm.p(0, 0)[0] + 3.5, oz + TB + 4.5, "О", size=E.S35)
    vm.dim((-LBK, TB), (LB, TB), 12, X.fm(LB + LBK) + "±0,2")
    vm.dim((-LBK, TB), (0, TB), 5, X.fm(LBK))
    vm.dim((LB, ZJ), (LB, TB), 8, X.fm(TB - ZJ) + "±0,2", "v")
    vm.dim((Y_KX, R0 + CL), (Y_KX, ZJ), 6, X.fm(ZJ - R0 - CL, 2), "v")
    vm.dim((-LBK, zr_), (YJK, zr_), -8, X.fm(YJK + LBK))
    vm.dim((YJK, zr_), (YCH0, zr_), -8, X.fm(YCH0 - YJK))
    E.datum(sh, vm.p(LB - 60, ZJ), (0, -1), "Б", 8)
    sh.text(vm.p(-LBK, 0)[0] - 4, oz + 6.5, "А", size=E.S35)
    # стрелка вида снизу
    xa_ = vm.p(330, 0)[0]
    sh.line((xa_, oz - 12), (xa_, oz - 2), E.LW_THIN)
    sh.arrow((xa_, oz - 2), (0, 1), L=3.5, Wd=1.3)
    sh.text(xa_ + 5, oz - 8, "Е", size=E.S50)
    # ---------------------------------------------------------- вид Е (снизу): y вправо, x вверх
    oyp = 300.0
    vp = X.RV(sh, ox, oyp, k, M=((0, 1), (1, 0)))
    vp.poly([(-WB, -LBK), (WB, -LBK), (WB, LB), (-WB, LB)])
    E.view_label(sh, vp.p(0, 120)[0], oyp + WB + 9, "Е")
    for sgn in (1, -1):
        bo = boss_outline(sgn)
        for p, q in zip(bo[:-1], bo[1:]):
            if abs(abs(p[0]) - WB) < 1e-6 and abs(abs(q[0]) - WB) < 1e-6:
                continue
            sh.line(vp.p(*p), vp.p(*q), E.LW_MAIN)
        sh.line(vp.p(*bo[-1]), vp.p(*bo[0]), E.LW_MAIN)
        g = groove_line(YCH1, Y_KX - 0.5)
        g = g[np.abs(g[:, 0]) <= WB - 1e-6]
        X.polyline(sh, vp.pts(np.column_stack([sgn * g[:, 0], g[:, 1]])), E.LW_THIN)
        xg = math.sqrt(RG10 ** 2 - ZJ ** 2)
        sh.line(vp.p(sgn * xg, -LBK), vp.p(sgn * xg, YJK), E.LW_THIN)
    vp.rect(-(RG8 - G_LID), YJK, RG8 - G_LID, YCH0)
    sh.center(vp.p(0, -LBK - 4), vp.p(0, LB + 4))
    for (x, y, L) in HOLES_ARM:
        for s in (1, -1):
            vp.circle(s * x, y, D_HOLE / 2)
            sh.cross(vp.p(s * x, y), D_HOLE / 2, 1.5)
    for (x, y) in HOLES_CAB + HOLES_TNG:
        for s in (1, -1):
            vp.circle(s * x, y, D_HOLE / 2)
            sh.cross(vp.p(s * x, y), D_HOLE / 2, 1.5)
    for (x, y) in FILL_HOLES:
        vp.circle(x, y, D_FILL / 2)
        sh.cross(vp.p(x, y), D_FILL / 2, 1.2)
    sh.dim(vp.p(-WB, LB), vp.p(WB, LB), 9, "40±0,2", "v")
    E.datum(sh, (vp.p(WB, LB)[0] + 9, vp.p(WB, LB)[1]), (0, 1), "В", 9)      # плоскость симметрии
    sh.dim(vp.p(RG8 - G_LID, YJK), vp.p(-(RG8 - G_LID), YJK), -(vp.p(RG8, YJK)[0] - vp.p(0, -LBK)[0]) - 8,
           X.fm(2 * (RG8 - G_LID)), "v")
    holes_pos(sh, vp.p(HOLES_CAB[2][0] - 1.2, HOLES_CAB[2][1] - 1.2), (vp.p(0, -80)[0], oyp + WB + 30),
              "16 отв. Ø4,5 сквозн. (табл. 1 МГТУ.731146.103)", ["pos", "Ø0,3", "Б", "В"])
    fx, fy = FILL_HOLES[1]
    sh.leader(vp.p(-fx + 1.1, fy + 1.1), (vp.p(0, 80)[0], oyp - WB - 16), "2 отв. Ø3 (заливка камеры)", ha="left")
    for let, ys in SEC_LID:
        sx = vp.p(0, ys)[0]
        for (y0, dz) in ((oyp - WB - 2, -1), (oyp + WB + 2, 1)):
            sh.line((sx, y0), (sx, y0 + dz * 8), 1.0)
            q = (sx, y0 + dz * 6.5)
            sh.line(q, (q[0] + 7, q[1]), E.LW_THIN, track=False)
            sh.arrow((q[0] + 7, q[1]), (1, 0), L=3.0, Wd=1.1)
            sh.text(q[0] + 4.5, q[1] + dz * 4.5, let, size=E.S50)
    # ---------------------------------------------------------- сечения 2:1 (крышка - выступами вниз, как в сборе)
    k2 = 2.0
    pos_ = [(80, 196), (180, 196), (280, 196), (380, 196), (480, 196)]
    for (let, ys), (cx, cy) in zip(SEC_LID, pos_):
        lp = lid_section(ys)
        w = X.RV(sh, cx, cy, k2)
        L = w.pts(lp)
        sh.poly([tuple(p) for p in L], E.LW_MAIN)
        X.hatch(sh, [L], X.HN(1.8, 0.9))
        sh.center(w.p(0, -1.5), w.p(0, TB + 2.5))
        E.view_label(sh, cx, cy + (TB + 1) * k2 + 9, "%s–%s" % (let, let), E.scale_str(k2))
        if let == "А":
            w.dim((-WB, ZJ), (-WB, TB), -6, X.fm(TB - ZJ) + "±0,2", "v")
            w.dim((-WB, ZJ), (WB, ZJ), -10, "40±0,2")
            sh.leader(w.p(-0.6, RG10 - 0.02), (cx - 30, cy + 26), "R5,25", ha="right")
        if let == "Б":
            sh.leader(w.p(RG8 * 0.7, RG8 * 0.714), (cx + 22, cy + 26), "R4", ha="left")
            xr_ = RG8 - G_LID
            zr_ = math.sqrt(RG8 ** 2 - xr_ ** 2)
            w.dim((-xr_, zr_), (xr_, zr_), -6 - zr_ * k2, X.fm(2 * xr_))
            sh.center(w.p(-RG8 - 1.5, 0), w.p(WB + 2.0, 0))           # ось паза R4 (ось кабеля)
            w.dim((WB, 0), (WB, ZJ), 6, X.fm(ZJ), "v")
        if let in ("В", "Г", "Д"):
            xc, R = _metal_feature(ys)
            w.dim((WB, R0 + CL), (WB, ZJ), 9, X.fm(ZJ - R0 - CL, 2), "v")
            xw = xc - R
            w.dim((-(xw + G_LID), ZJ), (xw + G_LID, ZJ), -(ZJ * k2) - 8, X.fm(2 * (xw + G_LID), 2) + "*")
            tip = w.p(-(xc + R * math.cos(math.radians(60))), R * math.sin(math.radians(60)))
            sh.leader(tip, (cx - 26, cy + 26), "R" + X.fm(R, 2), ha="right")
    tt = [
        "* Размеры для справок. Координаты - как у корпуса МГТУ.731146.103; сечения показаны в положении сборки.",
        "Материал и контроль - по п. 2 ТТ МГТУ.731146.103.",
        "Выступы над лапами (вид Е): контур в плане - контур гнёзд корпуса МГТУ.731146.103 с зазором 0,05 на "
        "сторону, высота до z = 1,6 (3,4 от Б); пазы под шины и кант - по профилю шины (табл. 2 МГТУ.741314.102) "
        "и канта МГТУ.715111.105 с зазором 0,1; ребро над кабелем 7,9 (в паз 8 корпуса) с пазом R4 (сеч. Б-Б). "
        "Контуры в DXF_1-1\\%s_Крышка.dxf - с учётом зазора 0,05 (обрабатывать по контуру без коррекции)."
        % code,
        "Острые кромки выступов и ребра у пазов (касательные выходы на стенку) притупить до толщины 0,3; зазор "
        "заполняется компаундом при сборке.",
        "Плоскость Б - плоскостность 0,1, Ra 1,6; поверхности выступов и пазов - Ra 1,6.",
        "Отверстия Ø4,5 - по табл. 1 МГТУ.731146.103, сверлить совместно с корпусом "
        "допускается; отв. Ø3 - над камерой узла ввода, Y = -1,5, X = ±7.",
        "Наружные рёбра скруглить R2. Неуказанные предельные отклонения: выступов ±0,05, остальных ±0,2; "
        "размеры - при 20±2 °C.",
        "Маркировать обозначение маркером на торце А.",
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ ТРУБКА БАЛУНА (МГТУ.715141.106)
TB_L = TB_Y1 - TB_Y0                               # 92
TB_RM = (TB_OD + TB_ID) / 4                        # средний радиус развёртки


def tube_cut_start():
    """y, где плоскость выреза касается трубки (xcut = -R нар.)."""
    yy = np.linspace(TB_Y0, TB_Y1, 200001)
    return float(np.interp(-TB_OD / 2, xcut(yy), yy))


def tube_unrolled(n=200):
    """Развёртка (по среднему радиусу): контур окна выреза в координатах (s от нижнего торца, c по дуге от линии
    φ = 180°). Возвращает (ys, c_halfwidth)."""
    y0 = tube_cut_start()
    yy = np.linspace(y0, TB_Y1, n)
    ro = TB_OD / 2
    ph = np.arccos(np.clip(xcut(yy) / ro, -1, 1))
    return yy, TB_RM * (math.pi - ph)


def tube_mass():
    ro, ri_ = TB_OD / 2, TB_ID / 2
    yy = np.linspace(TB_Y0, TB_Y1, 2001)
    a = []
    for y in yy:
        ts = tube_section(y)
        if ts is None:
            a.append(0.0)
        elif isinstance(ts, str):
            a.append(math.pi * (ro * ro - ri_ * ri_))
        else:
            a.append(X.poly_area(ts))
    return float(np.trapezoid(a, yy) if hasattr(np, "trapezoid") else np.trapz(a, yy)) * RHO_BR / 1000


def sheet_tube(nsheet="", nsheets="1"):
    code = C_TUBE
    sh = E.Sheet("A3", "Трубка балуна", code, "Труба Л63 8×0,5 ГОСТ 494-2014", E.scale_str(2), X.kg(tube_mass()),
                 nsheet, nsheets)
    E.gen_rough(sh, "Ra 1,6")
    k = 2.0
    ro, ri_ = TB_OD / 2, TB_ID / 2
    y0c = tube_cut_start()
    s = lambda y: y - TB_Y0                         # от нижнего торца
    # ---------------------------------------------------------- главный вид (вдоль Z): s вправо, x вверх
    ox, oy = 52.0, 238.0
    v = X.RV(sh, ox, oy, k)
    yy = np.linspace(y0c, TB_Y1, 120)
    cut = [(s(y), float(xcut(y))) for y in yy]
    outline = [(0, -ro), (s(y0c), -ro)] + cut[1:] + [(TB_L, ro), (0, ro)]
    v.poly(outline)
    v.hidden((0, ri_), (TB_L, ri_))
    v.hidden((0, -ri_), (s(float(np.interp(-ri_, xcut(yy), yy))), -ri_))
    sh.center(v.p(-3, 0), v.p(TB_L + 3, 0))
    v.line((8.0, -ro), (8.0, ro), E.LW_THIN)
    v.dim((0, -ro), (TB_L, -ro), -33, X.fm(TB_L) + "±0,1")
    v.dim((0, ro), (8.0, ro), 5, "8")
    v.dim((0, -ro), (s(y0c), -ro), -24, X.fm(s(y0c), 1) + "*")
    v.dim((s(y0c), -ro), (TB_L, -ro), -24, X.fm(TB_L - s(y0c), 1) + "*")
    v.dim((TB_L, 0), (TB_L, float(xcut(TB_Y1))), 9, X.fm(float(xcut(TB_Y1)), 2), "v")
    v.dim((0, -ro), (0, ro), -10, "Ø" + X.fm(TB_OD, 1) + "h9", "v")   # по невырезанной части (поясок Б)
    ang = math.degrees(math.atan((float(xcut(TB_Y1)) + ro) / (TB_L - s(y0c))))
    sh.text(v.p(4, 0)[0], oy - ro * k - 5, "Б", size=E.S35)
    E.cutmark(sh, v.p(s(-43.0), ro + 2.5), (0, 1), "А", (1, 0), inner=True)
    E.cutmark(sh, v.p(s(-43.0), -ro - 2.5), (0, -1), "А", (1, 0), inner=True)
    xa_ = v.p(36, 0)[0]
    sh.line((xa_, oy - ro * k - 14), (xa_, oy - ro * k - 4), E.LW_THIN)
    sh.arrow((xa_, oy - ro * k - 4), (0, 1), L=3.5, Wd=1.3)
    sh.text(xa_ + 5, oy - ro * k - 10, "Г", size=E.S50)
    # ---------------------------------------------------------- вид Г (со стороны выреза, вдоль +x): s вправо, z вверх
    gy = 172.0
    w = X.RV(sh, ox, gy, k)
    w.rect(0, -ro, TB_L, ro)
    yo = np.linspace(y0c, TB_Y1, 160)
    zo = np.sqrt(np.maximum(ro ** 2 - xcut(yo) ** 2, 0))
    zi = np.sqrt(np.maximum(ri_ ** 2 - np.minimum(xcut(yo), ri_) ** 2, 0) * (xcut(yo) > -ri_))
    X.polyline(sh, w.pts(np.column_stack([s(yo), zo])), E.LW_MAIN)
    X.polyline(sh, w.pts(np.column_stack([s(yo), -zo])), E.LW_MAIN)
    sel = xcut(yo) > -ri_
    X.polyline(sh, w.pts(np.column_stack([s(yo[sel]), zi[sel]])), E.LW_THIN)
    X.polyline(sh, w.pts(np.column_stack([s(yo[sel]), -zi[sel]])), E.LW_THIN)
    sh.center(w.p(-3, 0), w.p(TB_L + 3, 0))
    E.view_label(sh, w.p(TB_L / 2, 0)[0], gy + ro * k + 8, "Г")
    w.dim((TB_L, -zo[-1]), (TB_L, zo[-1]), 9, X.fm(2 * zo[-1], 2) + "*", "v")
    # ---------------------------------------------------------- развёртка (по среднему радиусу)
    uy = 104.0
    u = X.RV(sh, ox, uy, k)
    C = 2 * math.pi * TB_RM
    u.rect(0, -C / 2, TB_L, C / 2)
    ys_, ch = tube_unrolled()
    win = [(s(y), c) for y, c in zip(ys_, ch)] + [(s(y), -c) for y, c in zip(ys_[::-1], ch[::-1])]
    u.poly(win)
    sh.center(u.p(-3, 0), u.p(TB_L + 3, 0))
    E.view_label(sh, u.p(TB_L / 2, 0)[0], uy + C / 2 * k + 8, "Развёртка")
    u.dim((TB_L, -C / 2), (TB_L, C / 2), 9, X.fm(C, 2) + "*", "v")
    u.dim((TB_L, -ch[-1]), (TB_L, ch[-1]), 22, X.fm(2 * ch[-1], 2) + "*", "v")
    u.dim((0, -C / 2), (s(y0c), -C / 2), -7, X.fm(s(y0c), 1) + "*")
    # ---------------------------------------------------------- сечение А-А (5:1)
    k5 = 5.0
    cx, cy = 300.0, 240.0
    ts = tube_section(-43.0)
    z5 = X.RV(sh, cx, cy, k5, M=((1, 0), (0, 1)))
    L = z5.pts(ts)
    sh.poly([tuple(p) for p in L], E.LW_MAIN)
    X.hatch(sh, [L], X.HM(1.2))
    sh.center(z5.p(-ro - 1.5, 0), z5.p(ro + 1.5, 0))
    sh.center(z5.p(0, -ro - 1.5), z5.p(0, ro + 1.5))
    E.view_label(sh, cx, cy + ro * k5 + 10, "А–А", E.scale_str(k5))
    z5.dim((float(xcut(-43.0)), -ro - 0.5), (0, -ro - 0.5), -6, X.fm(-float(xcut(-43.0)), 2))
    sh.diam((cx, cy), ri_ * k5, 35, "Ø" + X.fm(TB_ID, 1) + "H9")
    # ---------------------------------------------------------- таблица выреза
    rows = []
    for sv in list(np.arange(0, TB_L - s(y0c), 5.0)) + [TB_L - s(y0c)]:
        y = TB_Y1 - sv
        xc_ = float(xcut(y))
        wv = 2 * math.sqrt(max(ro * ro - xc_ * xc_, 0))
        rest = 2 * math.degrees(math.acos(max(min(xc_ / ro, 1), -1)))
        rows.append([X.fm(sv, 1), X.f2(xc_), X.f2(wv), X.fm(rest, 1)])
    tx, ty = 262.0, 196.0
    sh.text(tx + 70, ty + 9.5, "Таблица 1 - Плоскость выреза", size=E.S35)
    sh.text(tx + 70, ty + 4.5, "(l - от верхнего торца В; угол выреза к оси %s°%02d' - справочно)" % (int(ang), round((ang - int(ang)) * 60)), size=E.S25)
    yb_ = X.table_rows(sh, tx, ty, ["l, мм", "X среза, мм", "Окно (вид Г), мм", "Остаток, °"], rows,
                       [22, 36, 46, 36], h=4.6, hh=7.0)
    sh.keepout.append((tx, yb_ - 0.5, tx + 140, ty))
    sh.text(v.p(TB_L, 0)[0] + 4.5, oy - ro * k - 4.5, "В", size=E.S35)
    tt = [
        "* Размеры для справок. X - от оси трубки в сторону полосы (к лапе исп. 00).",
        "Наружную поверхность точить, внутреннюю развернуть; разностенность не более 0,03.",
        "Вырез - плоскостью, перпендикулярной плоскости главного вида (след - прямая на главном виде), по табл. 1: "
        "электроэрозионная проволочная резка в оправке или лазер на трубном станке по развёртке "
        "DXF_1-1\\%s_Трубка_развертка.dxf." % code,
        "Кромки выреза и торцов скруглить R0,1...0,2 и заполировать; заусенцы и наплывы не допускаются.",
        "Поясок Б (8 мм) - под пайку оплётки кабеля, торец В (полоса) - под пайку к выступу лапы исп. 00; "
        "облудить ПОС-61 перед сборкой. Остальное без покрытия.",
    ]
    sh.tnotes(tt, x=25, y=10, width=200)
    return sh


# ============================================================================================ КАНТ (МГТУ.715111.105)
def kant_length():
    yy = np.linspace(YK0, YSL, 3000)
    return float(X.arclen(edge_off(yy, -R0))[-1])


KANT_CH = R0 + CL                  # радиус канала 1,6
KANT_SL = T + 2 * CL               # ширина прорези 3,2


def kant_profile():
    """Профиль канта (u - к лапе, v): окружность R3,5, паз шириной 3,2 с полукруглым дном R1,6 (центр в 0)."""
    a = math.degrees(math.asin(KANT_SL / 2 / RSL))
    outer = X.arc_pts((0, 0), RSL, a, 360 - a, 90)
    inner = X.arc_pts((0, 0), KANT_CH, -90, -270, 40)
    return np.array([tuple(p) for p in outer] + [(0.0, -KANT_SL / 2)] + [tuple(p) for p in inner] +
                    [(0.0, KANT_SL / 2)])


def sheet_kant(nsheet="", nsheets="1"):
    code = C_KANT
    Lk = kant_length()
    Lr = math.ceil(Lk / 5.0) * 5.0
    prof = kant_profile()
    mass = X.poly_area(prof) * Lr * RHO_PE / 1000
    sh = E.Sheet("A4", "Кант", code, "Полиэтилен ПЭ-500, пруток Ø8", E.scale_str(1), X.kg(mass), nsheet, nsheets)
    E.gen_rough(sh, "Ra 3,2")
    # ------------------------------------------------ главный вид 1:1 (со стороны паза)
    ox, oy = 30.0, 250.0
    v = X.RV(sh, ox, oy, 1.0)
    v.rect(0, -RSL, Lr, RSL)
    v.line((0, -KANT_SL / 2), (Lr, -KANT_SL / 2))
    v.line((0, KANT_SL / 2), (Lr, KANT_SL / 2))
    sh.center(v.p(-4, 0), v.p(Lr + 4, 0))
    v.dim((0, RSL), (Lr, RSL), 10, X.fm(Lr) + "*")
    E.cutmark(sh, v.p(40, RSL + 3), (0, 1), "А", (1, 0), inner=True)
    E.cutmark(sh, v.p(40, -RSL - 3), (0, -1), "А", (1, 0), inner=True)
    # ------------------------------------------------ сечение А-А 10:1
    k10 = 10.0
    cx, cy = 105.0, 150.0 + 18
    w = X.RV(sh, cx, cy, k10, M=((0, -1), (1, 0)))      # паз вниз
    L = w.pts(prof)
    sh.poly([tuple(p) for p in L], E.LW_MAIN)
    X.hatch(sh, [L], X.HN(2.0))
    sh.center(w.p(-RSL - 0.6, 0), w.p(RSL + 0.6, 0))
    sh.center(w.p(0, -RSL - 0.6), w.p(0, RSL + 0.6))
    E.view_label(sh, cx, cy + RSL * k10 + 24, "А–А", E.scale_str(k10))
    sh.diam((cx, cy), RSL * k10, 135, "Ø" + X.fm(2 * RSL) + "±0,2")
    p1, p2 = w.p(RSL, -KANT_SL / 2), w.p(RSL, KANT_SL / 2)
    sh.dim(p2, p1, -(cy - p1[1]) - RSL * k10 - 8 + (cy - p1[1]), X.fm(KANT_SL, 1), "h")
    yb_ = w.p(RSL, 0)[1]
    ytop = w.p(-KANT_CH, 0)[1]
    sh.dim((cx + RSL * k10 + 2, yb_), (cx + RSL * k10 + 2, ytop), 8, X.fm(RSL + KANT_CH, 1), "v")
    tip = w.p(-KANT_CH * 0.707, KANT_CH * 0.707)
    sh.leader(tip, (tip[0], cy + RSL * k10 + 12), "R" + X.fm(KANT_CH, 1), ha="right")
    tt = [
        "* Размер для справок.",
        "Материал - ПЭ-500 натуральный, первичный, без наполнителей; пруток Ø8 проточить.",
        "Паз - шаровой фрезой Ø3,2 за один проход по всей длине; "
        "кромки паза притупить 0,2, заусенцы не допускаются.",
        "Длина %s - развёрнутая длина по оси канта на кромке щели лапы от Y = %s до Y = %s (~%s мм); "
        "подрезать по месту при сборке, торцы скруглить R2." % (X.fm(Lr), X.fm(YK0), X.fm(YSL), X.fm(Lk, 1)),
        "Изгиб по кромке лапы - при установке (на компаунде), без нагрева.",
        "Поры, включения и трещины не допускаются.",
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ КРОНШТЕЙН (МГТУ.741124.107)
BR_SLOTS = [(9.0, -230.0), (9.0, -255.0)]          # пазы 2×5 под стяжки (пары ±x)


def bracket_outline():
    pts = [(-BR_X, BR_Y0), (BR_X, BR_Y0), (BR_X, BR_Y1), (-BR_X, BR_Y1)]
    return np.array(X.round_poly(pts, {0: 5, 1: 5, 2: 5, 3: 5}, 10))


def bracket_window():
    wx, wy0, wy1 = BR_WIN
    pts = [(-wx, wy0), (wx, wy0), (wx, wy1), (-wx, wy1)]
    return np.array(X.round_poly(pts, {0: 5, 1: 5, 2: 5, 3: 5}, 10))


def rect_pts(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def bracket_mass():
    A = X.poly_area(bracket_outline()) - X.poly_area(bracket_window())
    A -= 4 * math.pi * 3.3 ** 2 + 4 * math.pi * 2.25 ** 2 + 4 * 10
    return A * BR_T * RHO_ST / 1000


def sheet_bracket(nsheet="", nsheets="1"):
    code = C_BR
    sh = E.Sheet("A3", "Кронштейн", code, "Стеклотекстолит СТЭФ-1 10 ГОСТ 12652-74", E.scale_str(1),
                 X.kg(bracket_mass()), nsheet, nsheets)
    E.gen_rough(sh, "Ra 6,3")
    # главный вид: y вправо (верхний конец y = -35 справа), x вверх
    ox, oy = 25.0 - BR_Y0 + 20, 222.0
    v = X.RV(sh, ox, oy, 1.0, M=((0, 1), (1, 0)))
    pv = lambda pts: [tuple(p) for p in pts]
    v.poly(pv(bracket_outline()))
    v.poly(pv(bracket_window()))
    sh.center(v.p(0, BR_Y0 - 4), v.p(0, BR_Y1 + 4))
    holes = [(13.0, -55.0, 0.0), (13.0, -95.0, 7.0)]
    for (hx, hy, L) in holes:
        for s_ in (1, -1):
            if L > 0:
                h = (L - D_HOLE) / 2
                pts = list(X.arc_pts((s_ * hx, hy + h), D_HOLE / 2, 0, 180, 16)) + \
                    list(X.arc_pts((s_ * hx, hy - h), D_HOLE / 2, 180, 360, 16))
                v.poly(pv(pts))
            else:
                v.circle(s_ * hx, hy, D_HOLE / 2)
            sh.cross(v.p(s_ * hx, hy), D_HOLE / 2 + max(L / 2 - D_HOLE / 2, 0), 1.5)
    for (mx, my) in BR_MNT:
        for s_ in (1, -1):
            v.circle(s_ * mx, my, 3.3)
            sh.cross(v.p(s_ * mx, my), 3.3, 1.5)
    for (sx_, sy_) in BR_SLOTS:
        for s_ in (1, -1):
            v.poly(pv(rect_pts(s_ * sx_ - 1.0, sy_ - 2.5, s_ * sx_ + 1.0, sy_ + 2.5)))
            sh.cross(v.p(s_ * sx_, sy_), 1.0, 1.5)
    # размеры (параллельные размерные линии - не ближе 7 мм друг к другу, ГОСТ 2.307)
    sh.dim(v.p(-BR_X, BR_Y0), v.p(-BR_X, BR_Y1), -18, X.fm(BR_Y1 - BR_Y0) + "±0,3", "h")
    # пазы под стяжки: от нижнего торца и между собой, по X - между осями
    (sxa, sya), (sxb, syb) = BR_SLOTS[1], BR_SLOTS[0]
    sh.dim(v.p(BR_X, BR_Y0), v.p(sxa, sya), 9, X.fm(sya - BR_Y0), "h")
    sh.dim(v.p(sxa, sya), v.p(sxb, syb), (BR_X - sxa) + 9, X.fm(syb - sya), "h")
    sh.dim(v.p(sxa, sya), v.p(-sxa, sya), -10, X.fm(2 * sxa), "v")
    sh.dim(v.p(-BR_X, BR_Y1), v.p(BR_X, BR_Y1), 14, X.fm(2 * BR_X) + "±0,3", "v")
    sh.dim(v.p(BR_WIN[0], BR_WIN[1]), v.p(-BR_WIN[0], BR_WIN[1]), -10, X.fm(2 * BR_WIN[0]), "v")
    sh.dim(v.p(BR_WIN[0], BR_WIN[1]), v.p(BR_WIN[0], BR_WIN[2]), 9 + (BR_X - BR_WIN[0]), X.fm(BR_WIN[2] - BR_WIN[1]), "h")
    sh.dim(v.p(BR_WIN[0], BR_WIN[2]), v.p(BR_WIN[0], BR_Y1), 9 + (BR_X - BR_WIN[0]), X.fm(BR_Y1 - BR_WIN[2]), "h")
    sh.dim(v.p(13, -55), v.p(13, BR_Y1), 9 + (BR_X - 13) + 9, "20", "h")
    sh.dim(v.p(13, -95), v.p(13, -55), 9 + (BR_X - 13) + 9, "40", "h")
    sh.dim(v.p(13, -55), v.p(-13, -55), 6, "26", "v")
    sh.dim(v.p(20, -290), v.p(-20, -290), -12, "40", "v")
    sh.dim(v.p(-20, BR_Y0), v.p(-20, -290), -25, "10", "h")
    sh.dim(v.p(-20, -290), v.p(-20, -270), -25, "20", "h")
    sh.leader(v.p(-13 + 1.6, -55 - 1.6), (v.p(0, -70)[0] - 10, oy - 60), "2 отв. Ø4,5", ha="right")
    sh.leader(v.p(-13 + 1.6, -95 - 1.6), (v.p(0, -110)[0] - 10, oy - 60), "2 паза 4,5×7", ha="right")
    sh.leader(v.p(-20 + 2.3, -270 - 2.3), (v.p(0, -265)[0] + 10, oy - 60), "4 отв. Ø6,6", ha="left")
    sh.leader(v.p(-9 + 1.0, -230 - 2.5), (v.p(0, -215)[0] + 10, oy - 72), "4 паза 2×5 (стяжки)", ha="left")
    sh.text(v.p(0, BR_Y1)[0] + 5, oy + BR_X + 6, "В", size=E.S35)
    # вид сбоку (толщина)
    sy = 128.0
    w = X.RV(sh, ox, sy, 1.0)
    w.rect(BR_Y0, -BR_T, BR_Y1, 0)
    sh.dim(w.p(BR_Y1, -BR_T), w.p(BR_Y1, 0), 8, X.fm(BR_T) + "*", "v")      # толщина листа (графа 3)
    E.datum(sh, w.p(-285, 0), (0, 1), "Б", 8)
    tt = [
        "* Размер для справок (толщина листа).",
        "Плоскость Б - к корпусу изолятора МГТУ.731146.103; отв. Ø4,5 - точка фиксации, пазы 4,5×7 - компенсация "
        "расширения ПЭ. Окно - под ферритовые сердечники на кабеле.",
        "4 отв. Ø6,6 - крепление к мачте/штативу (схему и крепёж уточнить по месту установки); металл крепления - "
        "не ближе 140 мм от лап антенны.",
        "Кромки притупить 0,5; торцы и отверстия покрыть лаком (влагозащита). Неуказанные предельные отклонения "
        "±0,3, радиусы углов R5.",
        "Маркировать обозначение краской на торце В.",
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ ОБТЕКАТЕЛЬ (МГТУ.468584.108)
RX = P["xg"] + RG                  # внутренние полуразмеры: x 361
RY0, RY1 = -LBK - 5.0, P["yh"] + RG     # y -115 ... 520
RZ = TB + RG                       # z 48
LIP = 15.0                         # отгибы нижнего края (внутрь) под уплотнение/крепление


def radome_mass():
    A = 2 * (2 * RX * (RY1 - RY0)) + 2 * (2 * RZ * (RY1 - RY0)) + 2 * RX * 2 * RZ + 2 * (2 * RX) * LIP
    return A * RT * RHO_PC / 1000


def radome_blank():
    """Развёртка короба (наружные размеры): верх (x×z) в центре, лицевая/задняя стенки сверху/снизу, боковые
    слева/справа; отгибы LIP по нижнему краю лицевой и задней стенок, клеевые полосы 12 мм на боковых."""
    W, D, H = 2 * (RX + RT), 2 * (RZ + RT), (RY1 - RY0) + RT
    pts = [(-W / 2, -D / 2 - H - LIP), (W / 2, -D / 2 - H - LIP), (W / 2, -D / 2), (W / 2 + H, -D / 2),
           (W / 2 + H, D / 2), (W / 2, D / 2), (W / 2, D / 2 + H + LIP), (-W / 2, D / 2 + H + LIP), (-W / 2, D / 2),
           (-W / 2 - H, D / 2), (-W / 2 - H, -D / 2), (-W / 2, -D / 2)]
    folds = [((-W / 2, -D / 2), (W / 2, -D / 2)), ((-W / 2, D / 2), (W / 2, D / 2)),
             ((W / 2, -D / 2), (W / 2, D / 2)), ((-W / 2, -D / 2), (-W / 2, D / 2)),
             ((-W / 2, -D / 2 - H), (W / 2, -D / 2 - H)), ((-W / 2, D / 2 + H), (W / 2, D / 2 + H))]
    return np.array(pts), folds, (W, D, H)


def sheet_radome(nsheet="", nsheets="1"):
    code = C_RAD
    sh = E.Sheet("A3", "Обтекатель", code, "Поликарбонат монолитный 2 мм", E.scale_str(0.2), X.kg(radome_mass()),
                 nsheet, nsheets)
    k = 0.2
    W, D = 2 * (RX + RT), 2 * (RZ + RT)
    H = RY1 - RY0 + RT
    # главный вид (лицевая стенка, z+): x вправо, y вверх
    ox, oy = 100.0, 142.0
    v = X.RV(sh, ox, oy, k)
    v.rect(-W / 2, RY0, W / 2, RY1 + RT)
    sh.center(v.p(0, RY0 - 15), v.p(0, RY1 + 15))
    v.dim((-W / 2, RY1 + RT), (W / 2, RY1 + RT), 8, X.fm(W) + "±2")
    v.dim((W / 2, RY0), (W / 2, RY1 + RT), 8, X.fm(H) + "±2", "v")
    # вид слева (боковая стенка): z вправо, y вверх
    w = X.RV(sh, ox + W / 2 * k + 30, oy, k)
    w.rect(-D / 2, RY0, D / 2, RY1 + RT)
    sh.center(w.p(0, RY0 - 15), w.p(0, RY1 + 15))
    w.dim((-D / 2, RY1 + RT), (D / 2, RY1 + RT), 8, X.fm(D) + "±2")
    # вид снизу (открытый край, отгибы, вырез под кронштейн нет - дно открыто)
    uy = oy + RY0 * k - 22
    u = X.RV(sh, ox, uy, k, M=((1, 0), (0, -1)))
    u.rect(-W / 2, -D / 2, W / 2, D / 2)
    u.rect(-W / 2 + RT, -D / 2 + RT, W / 2 - RT, D / 2 - RT)
    u.line((-W / 2 + RT, -D / 2 + RT + LIP), (W / 2 - RT, -D / 2 + RT + LIP), E.LW_MAIN)
    u.line((-W / 2 + RT, D / 2 - RT - LIP), (W / 2 - RT, D / 2 - RT - LIP), E.LW_MAIN)
    E.view_label(sh, ox - 40, uy + D / 2 * k + 6, "Е")
    sh.dim(u.p(W / 2, D / 2 - RT - LIP), u.p(W / 2, D / 2), 8, X.fm(LIP + RT) + "*", "v")
    xa_ = v.p(W / 2 - 60, RY0)[0]
    sh.line((xa_, v.p(0, RY0)[1] - 13), (xa_, v.p(0, RY0)[1] - 3), E.LW_THIN)
    sh.arrow((xa_, v.p(0, RY0)[1] - 3), (0, 1), L=3.5, Wd=1.3)
    sh.text(xa_ + 5, v.p(0, RY0)[1] - 9, "Е", size=E.S50)
    # развёртка 1:10
    k10 = 0.05
    bl, folds, (Wb, Db, Hb) = radome_blank()
    gx, gy = 318.0, 190.0
    z = X.RV(sh, gx, gy, k10)
    z.poly([tuple(p) for p in bl])
    for p, q in folds:
        sh.line(z.p(*p), z.p(*q), E.LW_THIN, ls=E.LS_PHANTOM, track=False)
    E.view_label(sh, gx, gy + (Db / 2 + Hb + LIP) * k10 + 8, "Развёртка", E.scale_str(k10))
    sh.dim(z.p(-Wb / 2 - Hb, -Db / 2), z.p(Wb / 2 + Hb, -Db / 2), -(Hb + LIP) * k10 - 10, X.fm(Wb + 2 * Hb) + "*")
    sh.dim(z.p(Wb / 2, -Db / 2 - Hb - LIP), z.p(Wb / 2, Db / 2 + Hb + LIP), Hb * k10 + 8,
           X.fm(Db + 2 * Hb + 2 * LIP) + "*", "v")
    tt = [
        "* Размеры для справок. Внутренние размеры короба %s×%s×%s." % (X.fm(2 * RX), X.fm(RY1 - RY0), X.fm(2 * RZ)),
        "Материал - поликарбонат монолитный 2 мм, УФ-стабилизированный; перед гибкой сушить 120 °C, 4 ч.",
        "Изготовление - из одного листа: раскрой по развёртке (DXF_1-1\\%s_Обтекатель_развертка.dxf), гибка по "
        "линиям сгиба с местным нагревом (R внутр. 2...3), вертикальные швы - склейка клеем для ПК встык с "
        "накладкой изнутри." % code,
        "Дно открыто: антенна вводится снизу; нижний край с отгибами 15 мм внутрь - под уплотнение и крепление к "
        "кронштейну МГТУ.741124.107 (конструкцию уточнить по условиям эксплуатации).",
        "Перекос стенок не более 2 мм.",
    ]
    sh.tnotes(tt, x=25, y=10, width=200)
    return sh


# ============================================================================================ СБОРОЧНЫЙ ЧЕРТЁЖ (МГТУ.464656.101СБ)
SPEC = [  # (раздел, поз, формат, обозначение, наименование, кол., примечание)
    ("Документация", "", "A1", C_ASM + "СБ", "Сборочный чертёж", "", ""),
    ("Детали", 1, "A1", C_ARM, "Лапа", 1, ""),
    ("Детали", 2, "A1", C_ARM + "-01", "Лапа", 1, ""),
    ("Детали", 3, "A2", C_BODY, "Корпус изолятора", 1, ""),
    ("Детали", 4, "A2", C_LID, "Крышка изолятора", 1, ""),
    ("Детали", 5, "A4", C_KANT, "Кант", 2, ""),
    ("Детали", 6, "A3", C_TUBE, "Трубка балуна", 1, ""),
    ("Детали", 7, "A3", C_BR, "Кронштейн", 1, ""),
    ("Детали", 8, "A3", C_RAD, "Обтекатель", 1, "Вне помещ."),
    ("Прочие изделия", 9, "", "", "Кабель РК 50-7-11", 1, "L=1,5 м*"),
    ("Прочие изделия", 10, "", "", "Соединитель коакси-\nальный типа HN\n(вилка кабельная)", 1, "*"),
    ("Прочие изделия", 11, "", "", "Сердечник ферритовый\nразъёмный, мат. 61,\nпод кабель Ø10,3", 3, "*"),
    ("Прочие изделия", 12, "", "", "Винт М4×25 ПА66\nDIN 84", 12, ""),
    ("Прочие изделия", 13, "", "", "Винт М4×35 ПА66\nDIN 84", 4, ""),
    ("Прочие изделия", 14, "", "", "Гайка М4 ПА66 DIN 934", 16, ""),
    ("Прочие изделия", 15, "", "", "Шайба 4 ПА66 DIN 125", 32, ""),
    ("Прочие изделия", 16, "", "", "Хомут-стяжка\nнейлоновый 3,6×200", 2, ""),
    ("Материалы", 17, "", "", "Компаунд кремний-\nорганический\nВиксинт ПК-68", "", "0,05 кг"),
    ("Материалы", 18, "", "", "Припой ПОС-61\nГОСТ 21931-76", "", "0,005 кг"),
    ("Материалы", 19, "", "", "Флюс ФКСп", "", "по ТП"),
]
M4 = dict(dk=7.0, k=2.6, d=4.0, D=9.0, s=0.8, S=7.0, m=3.2)


def clip_poly(poly, x0, y0, x1, y1):
    """Отсечение многоугольника прямоугольником (Сазерленд-Ходжмен)."""
    P_ = [tuple(p) for p in poly]
    for edge in ("l", "r", "b", "t"):
        inside = {"l": lambda p: p[0] >= x0, "r": lambda p: p[0] <= x1,
                  "b": lambda p: p[1] >= y0, "t": lambda p: p[1] <= y1}[edge]

        def inter(a, b):
            if edge in ("l", "r"):
                xc_ = x0 if edge == "l" else x1
                t = (xc_ - a[0]) / (b[0] - a[0])
                return (xc_, a[1] + t * (b[1] - a[1]))
            yc_ = y0 if edge == "b" else y1
            t = (yc_ - a[1]) / (b[1] - a[1])
            return (a[0] + t * (b[0] - a[0]), yc_)
        out = []
        for i in range(len(P_)):
            a, b = P_[i - 1], P_[i]
            if inside(b):
                if not inside(a):
                    out.append(inter(a, b))
                out.append(b)
            elif inside(a):
                out.append(inter(a, b))
        P_ = out
        if len(P_) < 3:
            return None
    return np.array(P_)


def draw_clipped(sh, w, poly, box, lw=E.LW_MAIN, brk=True):
    """Контур, отсечённый окном box (x0, y0, x1, y1): рёбра на границе окна - волнистой линией (обрыв)."""
    c = clip_poly(poly, *box)
    if c is None:
        return None
    L = w.pts(c)
    n = len(c)
    for i in range(n):
        p, q = c[i], c[(i + 1) % n]
        onb = any((abs(p[k] - v) < 1e-6 and abs(q[k] - v) < 1e-6) for k, v in ((0, box[0]), (0, box[2]), (1, box[1]),
                                                                                 (1, box[3])))
        if onb:
            if brk:
                X.wavy(sh, L[i], L[(i + 1) % n])
        else:
            sh.line(tuple(L[i]), tuple(L[(i + 1) % n]), lw)
    return L


def draw_screw(sh, w, x, z_head, L, hole_r=D_HOLE / 2, hole_z=(-TB, TB), nut_z=None):
    """Винт ПА М4 (не рассекается), шайбы и гайка в сечении: ось вдоль z, головка снизу у z_head (опорная плоскость)."""
    h0, h1 = hole_z
    fill = w.pts([(x - hole_r, h0), (x + hole_r, h0), (x + hole_r, h1), (x - hole_r, h1)])
    X.fill_white(sh, [fill], z=2.2)
    for xx in (x - hole_r, x + hole_r):
        X.polyline(sh, w.pts([(xx, h0), (xx, h1)]), E.LW_MAIN, z=2.3)
    s_, D_, k_, dk = M4["s"], M4["D"], M4["k"], M4["dk"]
    parts = []
    zb = z_head - s_                                   # шайба под головкой
    parts.append([(x - D_ / 2, zb), (x + D_ / 2, zb), (x + D_ / 2, z_head), (x - D_ / 2, z_head)])
    parts.append([(x - dk / 2, zb - k_), (x + dk / 2, zb - k_), (x + dk / 2, zb), (x - dk / 2, zb)])
    zt = nut_z if nut_z is not None else h1
    parts.append([(x - D_ / 2, zt), (x + D_ / 2, zt), (x + D_ / 2, zt + s_), (x - D_ / 2, zt + s_)])
    parts.append([(x - M4["S"] / 2, zt + s_), (x + M4["S"] / 2, zt + s_), (x + M4["S"] / 2, zt + s_ + M4["m"]),
                  (x - M4["S"] / 2, zt + s_ + M4["m"])])
    tip = zb + L
    for pp in parts:
        Lp = w.pts(pp)
        X.fill_white(sh, [Lp], z=2.4)
        X.polyline(sh, np.vstack([Lp, Lp[:1]]), E.LW_MAIN, z=2.5)
    for xx in (x - M4["d"] / 2, x + M4["d"] / 2):
        X.polyline(sh, w.pts([(xx, zb), (xx, h0)]), E.LW_MAIN, z=2.5)
        X.polyline(sh, w.pts([(xx, h1), (xx, zt)]), E.LW_MAIN, z=2.5)
        X.polyline(sh, w.pts([(xx, zt + s_ + M4["m"]), (xx, tip)]), E.LW_MAIN, z=2.5)
    X.polyline(sh, w.pts([(x - M4["d"] / 2, tip), (x + M4["d"] / 2, tip)]), E.LW_MAIN, z=2.5)
    for xx in (x - M4["d"] / 2 + 0.35, x + M4["d"] / 2 - 0.35):           # наружный диаметр резьбы - тонкая
        X.polyline(sh, w.pts([(xx, h0 + 0.3), (xx, h1 - 0.3)]), E.LW_THIN, z=2.5)
    sh.center(w.p(x, zb - k_ - 1.5), w.p(x, tip + 1.5))


def section_parts(y, xv):
    """Детали сечения y = const для СБ: список (loop, spec, тип)."""
    out = [(body_section(y), X.HN(1.4, 0.0), "body"), (lid_section(y), X.HN(2.6, 0.5), "lid")]
    if y >= 0:
        for sgn in (1, -1):
            lp, _ = arm_section(y, xv)
            out.append((np.column_stack([sgn * lp[:, 0], lp[:, 1]]), X.HM(1.4, 45 if sgn > 0 else 135), "arm"))
        if YK0 <= y <= YSL:
            for sgn in (1, -1):
                kp = kant_section(y)
                out.append((np.column_stack([sgn * kp[:, 0], kp[:, 1]]), X.HN(1.0, 0.3), "kant"))
    return out


def sheet_sb(nsheet="", nsheets="1"):
    code = C_ASM + "СБ"
    mb, ml = block_masses()
    m_tot = 2 * arm_mass("00") + mb + ml + 2 * 0.0035 + tube_mass() + bracket_mass() + 0.23 + 0.11 + 0.06 + 0.05
    sh = E.Sheet("A1", "Антенна Вивальди ВВ 12 кВ\nСборочный чертёж", code, "", E.scale_str(0.4),
                 X.kg(m_tot), nsheet, nsheets)
    k = 0.4
    ox, oy = 232.0, 262.0
    v = X.RV(sh, ox, oy, k)
    sc = X.Scene(sh)
    P_ = lambda pts: v.pts(np.asarray(pts, float))
    # ------------------------------------------------ главный вид (со стороны крышки, z+)
    sc.add(-13, [P_(bracket_outline()), P_(bracket_window())])
    for (hx, hy) in BR_MNT:
        for s_ in (1, -1):
            sc.add(-13, [P_(X.arc_pts((s_ * hx, hy), 3.3, 0, 360, 24))])
    armR = arm_outline("00", 2.0)
    armL = arm_outline("01", 2.0)
    armL = np.column_stack([-armL[:, 0], armL[:, 1]])
    sc.add(0, [P_(armR)])
    sc.add(0, [P_(armL)])
    yy = np.linspace(YK0, YSL, 80)
    kin = edge_off(yy, RSL - R0)
    kout = edge_off(yy, -(R0 + math.sqrt(RSL ** 2 - R0 ** 2)))
    kband = np.vstack([kin, kout[::-1]])
    for sgn in (1, -1):
        sc.add(1, [P_(np.column_stack([sgn * kband[:, 0], kband[:, 1]]))])
    blk = np.array([(-WB, -LBK), (WB, -LBK), (WB, LB), (-WB, LB)])
    sc.add(5, [P_(blk)])
    for (x, y) in [(h[0], h[1]) for h in HOLES_ARM] + HOLES_CAB + HOLES_TNG:
        for s_ in (1, -1):
            hexp = X.arc_pts((s_ * x, y), M4["S"] / 2 / math.cos(math.pi / 6), 0, 360, 7)[:-1]
            sc.add(10, [P_(X.arc_pts((s_ * x, y), M4["D"] / 2, 0, 360, 24))])
            sc.add(11, [P_(hexp)])
    for (fx, fy) in FILL_HOLES:
        sc.add(9, [P_(X.arc_pts((fx, fy), D_FILL / 2, 0, 360, 16))])
    ycab = -340.0
    cab = np.array([(-5.15, ycab), (5.15, ycab), (5.15, -LBK), (-5.15, -LBK)])
    sc.add(1.5, [P_(cab)], lines=[(P_([(-5.15, ycab), (-5.15, -LBK)]), E.LW_MAIN, "-"),
                                   (P_([(5.15, ycab), (5.15, -LBK)]), E.LW_MAIN, "-")])
    fers = []
    for kf in range(NFER):
        ya = -FER_Y0 - kf * (LFER + FER_GAP)
        rf = RO + 1.0 + TFER
        fp = np.array([(-rf, ya - LFER), (rf, ya - LFER), (rf, ya), (-rf, ya)])
        fers.append(fp)
        sc.add(3, [P_(fp)])
    for ty_ in (-230.0, -255.0):
        tp = np.array([(-9.5, ty_ - 1.8), (9.5, ty_ - 1.8), (9.5, ty_ + 1.8), (-9.5, ty_ + 1.8)])
        sc.add(2.5, [P_(tp)])
    sc.render()
    # обрыв кабеля и вилка HN
    X.wavy(sh, v.p(-5.15, ycab), v.p(5.15, ycab))
    yc2 = ycab - 12.0
    X.wavy(sh, v.p(-5.15, yc2), v.p(5.15, yc2))
    for xx in (-5.15, 5.15):
        sh.line(v.p(xx, yc2), v.p(xx, yc2 - 14), E.LW_MAIN)
    con = [(-11, yc2 - 14), (11, yc2 - 14), (11, yc2 - 40), (12, yc2 - 40), (12, yc2 - 62), (-12, yc2 - 62),
           (-12, yc2 - 40), (-11, yc2 - 40)]
    v.poly(con)
    sh.center(v.p(0, -LBK - 10), v.p(0, P["yh"] + 12))
    sh.center(v.p(-P["xg"] - 10, 0), v.p(P["xg"] + 10, 0))
    # обтекатель (исп. для улицы) - тонкая штрихпунктирная с двумя точками
    rad = [(-RX - RT, RY0 - RT), (RX + RT, RY0 - RT), (RX + RT, RY1 + RT), (-RX - RT, RY1 + RT)]
    Lr = v.pts(rad)
    for i in range(4):
        sh.line(tuple(Lr[i]), tuple(Lr[(i + 1) % 4]), E.LW_THIN, ls=E.LS_PHANTOM, track=False)
    # размеры главного вида
    o00 = arm_outline("00")
    tip = o00[np.argmax(o00[:, 0])]
    top = o00[np.argmax(o00[:, 1])]
    v.dim((-tip[0], top[1]), (tip[0], top[1]), 20, fm1(2 * tip[0]) + "*")
    xdl = v.p(-P["xg"] - 22, 0)[0]
    pa_, pb_ = v.p(-P["xa"], 0), v.p(-top[0], top[1])
    sh.dim(pa_, pb_, xdl - min(pa_[0], pb_[0]), fm1(top[1]) + "*", "v")
    pc_ = v.p(-BR_X, BR_Y0)
    sh.dim(pc_, pa_, xdl - min(pc_[0], pa_[0]), X.fm(-BR_Y0), "v")
    sh.dim(v.p(BR_X, -270), v.p(BR_X, 0), (P["xg"] - BR_X) * k + 22, "270", "v")
    sh.dim(v.p(BR_X, -290), v.p(BR_X, -270), (P["xg"] - BR_X) * k + 22, "20", "v")
    sh.dim(v.p(-20, BR_Y0), v.p(20, BR_Y0), -10, "40", tpos=0.22)
    sh.leader(v.p(-20 + 2.3, -270 - 2.3), (v.p(-90, 0)[0], v.p(0, -330)[1]), "4 отв. Ø6,6", ha="right")
    sh.text(v.p(0, 0)[0] + 3, v.p(0, 0)[1] + 3.5, "О", size=E.S35)
    # номера позиций (главный вид)
    pos_v = [(1, (150, 120), (390, 300), "right"), (2, (-150, 120), (-400, 300), "left"),
             (4, (0, 300), (120, 560), "right"), (5, (-30, 340), (-200, 545), "left"),
             (8, (RX + RT, 200), (400, 200), "right"), (7, (28, -150), (120, -135), "right"),
             (11, (10, -160), (120, -160), "right"), (9, (0, -245), (120, -240), "right"),
             (16, (9, -230), (120, -212), "right"), (14, (-15, 140), (-150, -20), "left"),
             (10, (11, yc2 - 30), (120, yc2 - 30), "right")]
    for n, tipm, shm, side in pos_v:
        X.pos(sh, v.p(*tipm), v.p(*shm), n, side)
    # разрезы на главном виде
    for let, ys in (("А", 80.0), ("Б", -55.0), ("В", 300.0)):
        p0 = v.p(-48, ys)
        p1 = v.p(48, ys)
        sh.line(p0, (p0[0] - 8, p0[1]), 1.0)
        sh.line(p1, (p1[0] + 8, p1[1]), 1.0)
        for pp, sgn in ((p0, -1), (p1, 1)):
            q = (pp[0] + sgn * 6.5, pp[1])
            sh.line(q, (q[0], q[1] + 7), E.LW_THIN, track=False)
            sh.arrow((q[0], q[1] + 7), (0, 1), L=3.0, Wd=1.1)
            sh.text(q[0] + sgn * 4.5, q[1] + 4.5, let, size=E.S50)
    # выносной элемент Г - узел ввода
    E.detail_circle(sh, v.p(0, -6), 9.0, "Г", v.p(70, 22))
    # ------------------------------------------------ вид слева (1:2,5): z вправо, y вверх
    sx0 = 432.0
    s = X.RV(sh, sx0, oy, k)
    sc2 = X.Scene(sh)
    Q_ = lambda pts: s.pts(np.asarray(pts, float))
    # кронштейн, винты кронштейна
    sc2.add(1, [Q_([(-18, BR_Y0), (-8, BR_Y0), (-8, BR_Y1), (-18, BR_Y1)])])
    # блок + крепёж
    sc2.add(2, [Q_([(-TB, -LBK), (TB, -LBK), (TB, LB), (-TB, LB)])])
    for (x, y) in [(h[0], h[1]) for h in HOLES_ARM] + HOLES_CAB + HOLES_TNG:
        zb_ = -TB if (x, y) not in [(13.0, -55.0), (13.0, -95.0)] else -18.0
        sc2.add(3, [Q_([(zb_ - 0.8 - 2.6, y - 3.5), (zb_ - 0.8, y - 3.5), (zb_ - 0.8, y + 3.5), (zb_ - 0.8 - 2.6, y + 3.5)])])
        sc2.add(3, [Q_([(TB + 0.8, y - 3.5), (TB + 4.0, y - 3.5), (TB + 4.0, y + 3.5), (TB + 0.8, y + 3.5)])])
    # лапа (вид с ребра): видна только часть вне блока (x < -20, перед блоком) - от выхода тыльной кромки из
    # блока (Y_BX) до вершины; шина (|x| < 12) целиком внутри блока - не видна
    plate = Q_([(-R0, Y_BX), (R0, Y_BX), (R0, top[1]), (-R0, top[1])])
    sc2.add(4, [plate], lines=[(Q_([(-R0, Y_BX), (-R0, top[1]), (R0, top[1]), (R0, Y_BX)]), E.LW_MAIN, "-")])
    # кант: видимая часть - вне блока (x < -20); силуэт z = ±√(R² - (20 - xk)²) при частичном выходе из блока
    yk = np.linspace(YK0, YSL, 400)
    xk = xs(yk) + R0
    zk = np.where(xk >= WB, RSL, np.sqrt(np.maximum(RSL ** 2 - (WB - xk) ** 2, 0.0)) * (xk + RSL > WB))
    sel = zk > 1e-6
    ykv, zkv = yk[sel], zk[sel]
    kloop = np.vstack([np.column_stack([-zkv, ykv]), np.column_stack([zkv[::-1], ykv[::-1]])])
    sc2.add(5, [Q_(kloop)])
    # кабель, ферриты
    sc2.add(2.5, [Q_([(-5.15, ycab), (5.15, ycab), (5.15, -LBK), (-5.15, -LBK)])])
    for kf in range(NFER):
        ya = -FER_Y0 - kf * (LFER + FER_GAP)
        rf = RO + 1.0 + TFER
        sc2.add(0.5, [Q_([(-rf, ya - LFER), (rf, ya - LFER), (rf, ya), (-rf, ya)])])
    sc2.render()
    X.wavy(sh, s.p(-5.15, ycab), s.p(5.15, ycab))
    sh.center(s.p(0, -LBK - 10), s.p(0, P["yh"] + 12))
    Lr2 = s.pts([(-RZ - RT, RY0 - RT), (RZ + RT, RY0 - RT), (RZ + RT, RY1 + RT), (-RZ - RT, RY1 + RT)])
    for i in range(4):
        sh.line(tuple(Lr2[i]), tuple(Lr2[(i + 1) % 4]), E.LW_THIN, ls=E.LS_PHANTOM, track=False)
    sh.dim(s.p(-18 - 3.4, BR_Y0), s.p(TB + 4.0, BR_Y0), -10, X.fm(TB + 4.0 + 18 + 3.4, 1) + "*")
    s.dim((-RZ - RT, RY1 + RT), (RZ + RT, RY1 + RT), 10, X.fm(2 * (RZ + RT)) + "*")
    # ------------------------------------------------ разрезы 2:1
    k2 = 2.0
    xv = 34.0
    for let, ys, (cx, cy) in (("А", 80.0, (560.0, 520.0)), ("Б", -55.0, (742.0, 520.0)),
                               ("В", 300.0, (560.0, 418.0))):
        w = X.RV(sh, cx, cy, k2)
        box = (-xv, -30, xv, 30)
        for lp, spec, tp in section_parts(ys, xv + 5):
            L = draw_clipped(sh, w, lp, box)
            if L is not None:
                X.hatch(sh, [L], spec)
        if ys < 0:
            # кабель: трубка (вырез), ПЭ кабеля, жила; кронштейн
            ts = tube_section(ys)
            if isinstance(ts, np.ndarray):
                Lt = w.pts(ts)
                sh.poly([tuple(p) for p in Lt], E.LW_MAIN)
                X.hatch(sh, [Lt], X.HS())
            Ld = w.pts(X.arc_pts((0, 0), RD, 0, 360, 72)[:-1])
            Li = w.pts(X.arc_pts((0, 0), RI, 0, 360, 36)[:-1])
            sh.poly([tuple(p) for p in Ld], E.LW_MAIN)
            sh.poly([tuple(p) for p in Li], E.LW_MAIN)
            X.hatch(sh, [Ld, Li], X.HN(0.9, 0.2))
            X.hatch(sh, [Li], X.HM(0.8))
            br = np.array([(-BR_X, -18.0), (BR_X, -18.0), (BR_X, -8.0), (-BR_X, -8.0)])
            Lb = draw_clipped(sh, w, br, box)
            X.hatch(sh, [Lb], {"ang": [30, 150], "step": 3.0, "phase": 0.0})
            for s_ in (1, -1):
                draw_screw(sh, w, s_ * 13.0, -18.0, 35.0, hole_z=(-18.0, TB))
            X.pos(sh, w.p(-13.0, -24.0), (cx - 92, cy - 66), 13, "left")
        else:
            for s_ in (1, -1):
                if ys == 80.0:
                    draw_screw(sh, w, s_ * 15.0, -TB, 25.0, hole_z=(-TB, TB))
            if ys == 80.0:
                X.pos(sh, w.p(-15.0, -12.0), (cx - 92, cy - 50), 12, "left")
                X.pos(sh, w.p(-15.0 - 3.6, -TB - 0.4), (cx - 92, cy - 36), 15, "left")
                X.pos(sh, w.p(10.0, -5.0), (cx + 92, cy - 50), 3, "right")
        sh.center(w.p(-xv - 3, 0), w.p(xv + 3, 0))
        sh.center(w.p(0, -TB - 14 if ys < 0 else -TB - 6), w.p(0, TB + 8))
        E.view_label(sh, cx, cy + (TB + 9) * k2 + 8, "%s–%s" % (let, let), E.scale_str(k2))
    # ------------------------------------------------ узел ввода Г (4:1): сечение плоскостью z = 0
    k4 = 4.0
    gx, gy = 556.0, 222.0
    g = X.RV(sh, gx, gy, k4)
    box = (-12.0, -22.0, 12.0, 10.0)
    cav = cavity_outline()
    winr = np.array([(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])])
    cav_c = clip_poly(cav, *box)
    Lw_ = g.pts(winr)
    Lc_ = g.pts(cav_c)
    X.hatch(sh, [Lw_, Lc_], X.HN(1.4))
    for i in range(len(cav_c)):
        p, q = cav_c[i], cav_c[(i + 1) % len(cav_c)]
        onb = any((abs(p[kk] - vv) < 1e-6 and abs(q[kk] - vv) < 1e-6) for kk, vv in ((0, box[0]), (0, box[2]),
                                                                                      (1, box[1]), (1, box[3])))
        if not onb:
            sh.line(g.p(*p), g.p(*q), E.LW_MAIN)
    for i in range(4):
        X.wavy(sh, Lw_[i], Lw_[(i + 1) % 4])
    # металл: лапы (с выступом / перемычкой)
    aR = draw_clipped(sh, g, arm_outline("00", 0.5), box)
    aL0 = arm_outline("01", 0.5)
    aL = draw_clipped(sh, g, np.column_stack([-aL0[:, 0], aL0[:, 1]]), box)
    X.hatch(sh, [aR], X.HM(1.2, 45))
    X.hatch(sh, [aL], X.HM(1.2, 135))
    # кабель: ПЭ, жила, полоса трубки (x = 3,65...3,9)
    die = np.array([(-RD, box[1]), (RD, box[1]), (RD, -YJ), (-RD, -YJ)])
    inn = np.array([(-RI, box[1]), (RI, box[1]), (RI, -YJ), (-RI, -YJ)])
    stp = np.array([(TB_ID / 2, box[1]), (TB_OD / 2, box[1]), (TB_OD / 2, -YJ), (TB_ID / 2, -YJ)])
    Ld = draw_clipped(sh, g, die, box)
    Li = draw_clipped(sh, g, inn, box)
    Ls_ = draw_clipped(sh, g, stp, box)
    X.hatch(sh, [Ld, Li], X.HN(0.9, 0.3))
    X.hatch(sh, [Li], X.HM(0.8))
    X.hatch(sh, [Ls_], X.HS())
    # компаунд в камере: камера минус металл и кабель
    ch_ = np.array([(-XCH, YCH0), (XCH, YCH0), (XCH, YCH1), (-XCH, YCH1)])
    m1 = clip_poly(arm_outline("00", 0.5), -XCH, YCH0, XCH, YCH1)
    m2 = clip_poly(np.column_stack([-aL0[:, 0], aL0[:, 1]]), -XCH, YCH0, XCH, YCH1)
    m3 = clip_poly(np.array([(-RD, YCH0), (TB_OD / 2, YCH0), (TB_OD / 2, -YJ), (-RD, -YJ)]), -XCH, YCH0, XCH, YCH1)
    X.hatch(sh, [g.pts(ch_), g.pts(m1), g.pts(m2), g.pts(m3)], {"ang": [0, 90], "step": 1.0, "phase": 0.0})
    gap = np.array([(-RG8, box[1]), (-RD, box[1]), (-RD, YCH0), (-RG8, YCH0)])
    X.hatch(sh, [g.pts(gap)], {"ang": [0, 90], "step": 1.0, "phase": 0.0})
    E.view_label(sh, gx, gy + box[3] * k4 + 10, "Г", E.scale_str(k4))
    # позиции на разрезах и узле
    X.pos(sh, g.p(8.0, 4.0), (gx + 62, gy + 52), 1, "right")
    X.pos(sh, g.p(-8.0, 4.0), (gx - 62, gy + 52), 2, "left")
    X.pos(sh, g.p(3.78, -15.0), (gx + 62, gy - 62), 6, "right")
    X.pos(sh, g.p(-2.0, -18.0), (gx - 62, gy - 74), 9, "left")
    X.pos(sh, g.p(-6.0, -6.5), (gx - 62, gy - 30), 17, "left")
    X.pos(sh, g.p(3.4, -3.2), (gx + 62, gy - 20), 18, "right")
    X.pos(sh, g.p(-0.8, -3.2), (gx + 62, gy - 34), 18, "right")
    # ------------------------------------------------ ТТ
    tt = [
        "* Размеры для справок.",
        "Лапы поз. 1, 2 устанавливать в гнёзда корпуса поз. 3 симметрично оси: зазор между шинами в горловине "
        "3,0±0,1 (Y = 0...100), несимметрия кромок не более 0,2; лапы - в одной плоскости (отклонение не более 1 мм).",
        "Узел ввода (вид Г): оплётку кабеля поз. 9 распустить и пропаять на пояске трубки поз. 6; полосу трубки "
        "припаять к выступу лапы поз. 1, жилу - к перемычке лапы поз. 2 (поз. 18, флюс поз. 19, теплоотвод); "
        "торец жилы (многопроволочной) предварительно пропаять в монолит и скруглить R не менее 1; галтели гладкие "
        "R не менее 1, наплывы, острия, торчащие проволоки и шарики припоя не допускаются; остатки флюса удалить.",
        "Все поверхности гнёзд, пазов, выступов и стыков корпуса и крышки, канты поз. 5, трубку и кабель в пазу "
        "покрыть компаундом поз. 17; собрать с выдавливанием излишка, вакуумировать (не более 1 кПа, 15 мин) до "
        "отверждения. Воздушные включения в стыках и в камере не допускаются.",
        "Камеру узла ввода заливать компаундом поз. 17 через отверстия Ø3 крышки поз. 4 под вакуумом.",
        "Винты поз. 12, 13 затягивать моментом 0,4...0,5 Н·м от середины блока к краям; точка фиксации - "
        "отверстия Y = 20 лап и Y = -55 кронштейна.",
        "Канты поз. 5 надеть на кромки щели от Y = 245 до Y = 380 на компаунде, торцы канта - внутри гнезда "
        "корпуса и на уровне торца блока.",
        "Сердечники поз. 11 - на кабель в окне кронштейна поз. 7, первый - в 10 мм от торца блока "
        "(Y = -120...-199), с зазором 2 между ними; кабель крепить к кронштейну хомутами поз. 16.",
        "Металл крепления и заземлённые конструкции - не ближе 140 мм от лап. Обтекатель поз. 8 устанавливать "
        "только при эксплуатации вне помещения.",
        "Проверки: сопротивление изоляции между лапами мегаомметром 2500 В - не менее 10 ГОм; КСВН на ВАЦ - "
        "не более 2,0 в диапазоне 0,3...4,5 ГГц; испытание высоковольтными импульсами ступенями до 24 кВ, не менее 1000 импульсов на "
        "ступени без пробоев и перекрытий, с контролем формы излучённого импульса.",
        "Маркировать обозначение и заводской номер краской на кронштейне поз. 7.",
    ]
    sh.tnotes(tt)
    return sh


# ============================================================================================ СПЕЦИФИКАЦИЯ (МГТУ.464656.101)
SPEC_W = [6, 6, 8, 70, 63, 10, 22]                 # Формат, Зона, Поз., Обозначение, Наименование, Кол., Примечание


def spec_rows():
    """Строки спецификации по ГОСТ 2.106: заголовки разделов (подчёркнуты), пустые строки между разделами."""
    rows = [("", "", "", "", "", "", "", False)]
    last = None
    for sec, pos_, fmt, code, name, qty, note in SPEC:
        if sec != last:
            if last is not None:
                rows += [("", "", "", "", "", "", "", False)] * 2
            rows.append(("", "", "", "", sec, "", "", True))
            rows.append(("", "", "", "", "", "", "", False))
            last = sec
        for k_, nm in enumerate(name.split("\n")):
            if k_ == 0:
                rows.append((fmt, "", str(pos_), code, nm, str(qty), note, False))
            else:
                rows.append(("", "", "", "", "  " + nm, "", "", False))
    rows += [("", "", "", "", "", "", "", False), ("", "", "", "", "* Уточнить при заказе", "", "", False)]
    return rows


def sheet_spec(page=1, npages=2):
    code = C_ASM
    if page == 1:
        sh = X.Sheet2("A4", "Антенна Вивальди\nВВ 12 кВ", code, form="2", sheet=str(page), sheets=str(npages))
        ybot = 45.0
    else:
        sh = X.Sheet2("A4", "", code, form="2a", sheet=str(page))
        ybot = 20.0
    x0, ytop = 20.0, 292.0 - 14.0
    hh, rh = 15.0, 8.0
    W = sum(SPEC_W)
    sh.line((x0, ytop), (x0 + W, ytop), E.LW_S, track=False)
    rows_all = spec_rows()
    n1 = int((ytop - hh - 45.0) // rh)
    rows = rows_all[:n1] if page == 1 else rows_all[n1:]
    nmax = int((ytop - hh - ybot) // rh)
    yb = ybot
    L = lambda p, q, w: sh.line(p, q, w, track=False)
    L((x0, ytop - hh), (x0 + W, ytop - hh), E.LW_S)
    xx = x0
    for wcol in SPEC_W[:-1]:
        xx += wcol
        L((xx, ytop), (xx, yb), E.LW_S)
    for i in range(1, nmax + 1):
        if ytop - hh - i * rh - yb < rh - 1e-6:       # последняя строка - до основной надписи (без узкой полосы)
            break
        L((x0, ytop - hh - i * rh), (x0 + W, ytop - hh - i * rh), E.LW_THIN)
    if page == 2:
        L((x0, yb), (x0 + W, yb), E.LW_S)
    heads = ["Формат", "Зона", "Поз.", "Обозначение", "Наименование", "Кол.", "Приме-\nчание"]
    xx = x0
    for wcol, hd in zip(SPEC_W, heads):
        cxh = xx + wcol / 2
        if wcol <= 10:
            sh.text(cxh, ytop - hh / 2, hd, size=E.S25 if wcol > 6 else 0.6, rot=90, track=False)
        else:
            lines = hd.split("\n")
            for k_, s_ in enumerate(lines):
                sh.text(cxh, ytop - hh / 2 + (len(lines) - 1) * 2.0 - 4.0 * k_, s_, size=E.S35, track=False)
        xx += wcol
    for r, row in enumerate(rows):
        yc = ytop - hh - r * rh - rh / 2
        fmt, zone, pos_, cd, name, qty, note, head = row
        cells = [fmt, zone, pos_, cd, name, qty, note]
        xx = x0
        for c_, (wcol, s_) in enumerate(zip(SPEC_W, cells)):
            if s_:
                if c_ in (3, 4) and not head:
                    sz = min(E.S35, (wcol - 3) / (E.cw(1.0) * max(len(s_), 1)))
                    sh.text(xx + 1.5, yc, s_, ha="left", size=sz, track=False)
                else:
                    sz = min(E.S35, (wcol - 1.5) / (E.cw(1.0) * max(len(s_), 1)))
                    sh.text(xx + wcol / 2, yc, s_, size=sz, track=False)
                    if head:
                        wt = E.cw(E.S35) * len(s_)
                        sh.line((xx + wcol / 2 - wt / 2, yc - 2.2), (xx + wcol / 2 + wt / 2, yc - 2.2), E.LW_THIN,
                                track=False)
            xx += wcol
    return sh


def sheet_spec1():
    return sheet_spec(1, 2)


def sheet_spec2():
    return sheet_spec(2, 2)


# ============================================================================================ DXF 1:1 для станка
def _closed(a):
    a = np.asarray(a, float)
    return np.vstack([a, a[:1]]) if np.hypot(*(a[0] - a[-1])) > 1e-9 else a


def export_dxf11():
    """DXF 1:1 (мм) для станков: слои CONTOUR / HOLES / NOTES (+ POCKET, CUT, FOLD, AXIS)."""
    files = []
    for var in ("00", "01"):
        out = arm_outline(var, 0.5)
        circ, hol = [], []
        for (hx, hy, L) in HOLES_ARM:
            if L <= 0:
                circ.append(("HOLES", (hx, hy), D_HOLE / 2))
            else:
                hol.append(slot_pts(hx, hy, L))
        yy = np.linspace(0, LR2, 200)
        rr = r_bead(yy)
        bead = np.column_stack([xs(yy) + rr + np.sqrt(np.maximum(rr ** 2 - R0 ** 2, 0)), yy])
        fn = DXF11 / ("%s_Лапа_исп%s.dxf" % (C_ARM, var))
        X.write_dxf(fn, {"CONTOUR": [_closed(out)], "HOLES": [_closed(h) for h in hol],
                         "AXIS": [np.array([(0, -15), (0, 480)])], "NOTES": [bead]},
                    texts=[("NOTES", (30, -12), 3.5, "%s%s Лапа, 1:1, мм. О(0,0) - ось антенны в плоскости Б "
                            "(нижний торец)." % (C_ARM, "" if var == "00" else "-01")),
                           ("NOTES", (30, -18), 2.5, "NOTES: линия перехода шины в полотно (шина R3...1,5 - табл. 2 "
                            "чертежа). Контур - внешняя кромка (точки табл. 1).")],
                    circles=circ)
        files.append(fn)
    # корпус
    blk = np.array([(-WB, -LBK), (WB, -LBK), (WB, LB), (-WB, LB)])
    circ = [("HOLES", (s * x, y), D_HOLE / 2) for (x, y, L) in HOLES_ARM for s in (1, -1)] + \
        [("HOLES", (s * x, y), D_HOLE / 2) for (x, y) in HOLES_CAB + HOLES_TNG for s in (1, -1)]
    g = groove_line(YCH1, Y_KX - 0.5)
    g = g[np.abs(g[:, 0]) <= WB - 1e-6]
    fn = DXF11 / ("%s_Корпус.dxf" % C_BODY)
    X.write_dxf(fn, {"CONTOUR": [_closed(blk)], "POCKET": [_closed(cavity_outline())],
                     "NOTES": [g, np.column_stack([-g[:, 0], g[:, 1]])], "AXIS": [np.array([(0, -LBK - 5), (0, LB + 5)])]},
                texts=[("NOTES", (25, -100), 3.5, "%s Корпус изолятора, вид сверху (со стороны стыка Б), 1:1, мм." % C_BODY),
                       ("NOTES", (25, -106), 2.5, "Начало (0,0) - ось антенны в плоскости питания О (110 от торца А). "
                        "POCKET - контур гнёзд/камеры/паза (дно - по разрезам чертежа), NOTES - край паза шины/канта.")],
                circles=circ)
    files.append(fn)
    # крышка
    circ2 = circ + [("HOLES", (x, y), D_FILL / 2) for (x, y) in FILL_HOLES]
    xr_ = RG8 - G_LID                                # ребро 7,9 в паз 8 корпуса
    rib = np.array([(-xr_, YJK), (xr_, YJK), (xr_, YCH0), (-xr_, YCH0)])
    fn = DXF11 / ("%s_Крышка.dxf" % C_LID)
    X.write_dxf(fn, {"CONTOUR": [_closed(blk)], "POCKET": [_closed(boss_outline(1)), _closed(boss_outline(-1)),
                                                            _closed(rib)],
                     "NOTES": [g, np.column_stack([-g[:, 0], g[:, 1]])]},
                texts=[("NOTES", (25, -100), 3.5, "%s Крышка изолятора, вид снизу (со стороны выступов), 1:1, мм." % C_LID),
                       ("NOTES", (25, -106), 2.5, "Начало (0,0) - ось антенны в плоскости питания О. POCKET - "
                        "контуры выступов (высота 3,4) и ребра 7,9 над кабелем - уже с зазором 0,05 на сторону "
                        "в гнёздах/пазу корпуса.")],
                circles=circ2)
    files.append(fn)
    # трубка балуна: развёртка и проекция среза
    C = 2 * math.pi * TB_RM
    ys_, ch = tube_unrolled(400)
    s = lambda y: y - TB_Y0
    win = [(s(y), c) for y, c in zip(ys_, ch)] + [(s(y), -c) for y, c in zip(ys_[::-1], ch[::-1])]
    fn = DXF11 / ("%s_Трубка_развертка.dxf" % C_TUBE)
    X.write_dxf(fn, {"CONTOUR": [_closed(np.array([(0, -C / 2), (TB_L, -C / 2), (TB_L, C / 2), (0, C / 2)]))],
                     "CUT": [_closed(np.array(win))]},
                texts=[("NOTES", (0, -C / 2 - 6), 2.5, "%s Трубка балуна - развёртка по среднему радиусу "
                        "%s мм, 1:1. X - от нижнего торца (поясок Б), Y - по дуге от линии, противоположной полосе. "
                        "CUT - окно выреза." % (C_TUBE, X.fm(TB_RM, 3)))])
    files.append(fn)
    y0c = tube_cut_start()
    yy = np.linspace(y0c, TB_Y1, 200)
    ro = TB_OD / 2
    prof = [(0, -ro), (s(y0c), -ro)] + [(s(y), float(xcut(y))) for y in yy[1:]] + [(TB_L, ro), (0, ro)]
    fn = DXF11 / ("%s_Трубка_срез_проекция.dxf" % C_TUBE)
    X.write_dxf(fn, {"CONTOUR": [_closed(np.array(prof))],
                     "CUT": [np.array([(s(y0c), -ro), (TB_L, float(xcut(TB_Y1)))])],
                     "AXIS": [np.array([(-3, 0), (TB_L + 3, 0)])]},
                texts=[("NOTES", (0, -ro - 6), 2.5, "%s Трубка балуна - проекция вдоль Z, 1:1: след плоскости "
                        "выреза (CUT) для проволочной ЭЭО / фрезерования. X - от нижнего торца, Y - от оси трубки." % C_TUBE)])
    files.append(fn)
    # кронштейн
    circ3 = [("HOLES", (s_ * 13.0, -55.0), D_HOLE / 2) for s_ in (1, -1)] + \
        [("HOLES", (s_ * mx, my), 3.3) for (mx, my) in BR_MNT for s_ in (1, -1)]
    hol3 = [slot_pts(s_ * 13.0, -95.0, 7.0) for s_ in (1, -1)] + \
        [rect_pts(s_ * sx_ - 1.0, sy_ - 2.5, s_ * sx_ + 1.0, sy_ + 2.5) for (sx_, sy_) in BR_SLOTS for s_ in (1, -1)]
    fn = DXF11 / ("%s_Кронштейн.dxf" % C_BR)
    X.write_dxf(fn, {"CONTOUR": [_closed(bracket_outline()), _closed(bracket_window())],
                     "HOLES": [_closed(h) for h in hol3]},
                texts=[("NOTES", (-35, BR_Y0 - 8), 2.5, "%s Кронштейн, СТЭФ-1 10, 1:1, мм. Начало (0,0) - ось "
                        "антенны в плоскости питания О." % C_BR)],
                circles=circ3)
    files.append(fn)
    # обтекатель
    bl, folds, _ = radome_blank()
    fn = DXF11 / ("%s_Обтекатель_развертка.dxf" % C_RAD)
    X.write_dxf(fn, {"CONTOUR": [_closed(bl)], "FOLD": [np.array([p, q]) for p, q in folds]},
                texts=[("NOTES", (-300, -760), 10, "%s Обтекатель - развёртка, ПК 2 мм, 1:1, мм. FOLD - линии "
                        "сгиба (внутрь)." % C_RAD)])
    files.append(fn)
    return files


README = """ВВ-АНТЕННА ВИВАЛЬДИ 12 кВ (вариант G8, 0,3-4,5 ГГц) - КОМПЛЕКТ КД ПО ЕСКД, обозначения МГТУ (блок 101-119)
Сформировано скриптом C:\\WORK\\viv12kv\\drawings_gost.py (геометрия - vivlib.py / vivfeed.py / g8.json, без CST;
оформление - C:\\WORK\\gostlib\\eskd.py + vv12lib.py). Дата: {date}.

СОСТАВ (PDF Чертежи_Вивальди_12кВ_МГТУ.464656.101.pdf, PNG и DXF каждого листа)
{sheets}

DXF 1:1 ДЛЯ СТАНКА (папка DXF_1-1, мм; слои CONTOUR - контур, HOLES - отверстия, NOTES - надписи/вспомогательные,
POCKET - гнёзда/выступы, CUT - вырез, FOLD - линии сгиба, AXIS - ось)
{dxf}
Начало координат: лапа - точка О (ось антенны в плоскости нижнего торца Б); корпус, крышка, кронштейн - ось антенны в
плоскости питания О (у корпуса - 110 мм от торца А); трубка - нижний торец; обтекатель - центр верхней стенки.

ПРИМЕНЁННЫЕ СТАНДАРТЫ
ГОСТ 2.104-2006 (основные надписи: ф.1 - чертежи, ф.2 / 2а - спецификация и последующие листы), ГОСТ 2.106-2019 (форма
спецификации), ГОСТ 2.109-73 (сборочный чертёж, позиции), ГОСТ 2.301 (форматы), ГОСТ 2.302 (масштабы: 1:1, 2:1, 4:1,
5:1, 10:1, 1:2,5, 1:5, 1:20), ГОСТ 2.303 (линии), ГОСТ 2.304 (шрифт тип Б), ГОСТ 2.305 (виды, разрезы, сечения),
ГОСТ 2.306 (штриховка), ГОСТ 2.307 (размеры, таблица координат), ГОСТ 2.308 (базы), ГОСТ 2.309 (шероховатость),
ГОСТ 2.316 (ТТ), ГОСТ 9.306 (обозначения покрытий). Графы «Разраб./Пров./...», литера и организация - пустые.

КОНСТРУКЦИЯ (из модели G8 и отчёта report\\Отчёт_Вивальди_12кВ.md)
- Лапы 2 шт. (МГТУ.741314.102 исп. 00 и -01): АМг3, фрезеровка из листа 6 мм, полотно 3 мм, по кромке щели шина
  R3 (Y 0...100) со сходом к R1,5 (Y 200), далее полное скругление кромки R1,5; скругления углов 60 и 40 мм
  (fc/ft G8); зазор между шинами 3,0 (xe 1,5). Лапы одинаковые (перевёрнутые), отличаются корнем: исп. 00 - выступ
  2,85...5,92 x 3 под полосу трубки балуна (ножка модели), исп. -01 - перемычка жилы 0,5...7,5 x 3 x 2 (лапка модели).
- Изолятор ПЭ-500 40 x 16 x 490 (Y = -110...380): корпус (z -8...5) с гнёздами под лапы/шины/кант, пазом под кабель
  и камерой узла ввода + крышка (z 5...8) с выступами; стык на z = 5 (по отчёту: z >= 5 мм).
- Канты ПЭ (МГТУ.715111.105) - С-профиль Ø7 с пазом 3,2 и дном R1,6 на кромке щели Y 245...380.
- Балун - латунная трубка Ø7,8/7,3 x 92 (МГТУ.715141.106) с прямым вырезом (cut_p = 1, Lbal 80, cut_end 0,6): плоскость
  выреза от касания у Y = -72 до X = 2,35 у верхнего торца (Y = -3); оплётка RG-213 пропаивается на пояске 8 мм.
- Кабель РК 50-7-11 / RG-213, 3 ферритовых сердечника 25 мм (Y -120...-199), кронштейн СТЭФ (МГТУ.741124.107),
  крепёж - винты/гайки ПА66 М4; обтекатель ПК 2 мм с зазором 40 мм (вариант R2 отчёта) - только для улицы.

ДОПУЩЕНИЯ (в модели CST не было, принято конструктивно - УТОЧНИТЬ)
1. Шина в модели - труба по кромке; принято: лапа фрезеруется из листа 6 мм заодно с шиной (отчёт, разд. 11.2).
   Альтернатива - лист 3 мм + приварной/припаянный пруток - не принята (коробление, переходы).
2. В модели скругление кромки только до Y = 380; на чертеже R1,5 по всей кромке щели до точки 52 (на поле не влияет).
3. Соединения узла ввода в модели - касание брусков; принято: пайка ПОС-61 по покрытию Хим.Н6.О-Ви(99)9 корня лап;
   пайка жилы к перемычке встык с галтелью (контакт в модели ~0,5 мм по X) - отработать на макете (допускается
   подогнуть конец жилы под перемычку).
4. Выступ лапы исп. 00 повторяет «ножку» модели (2,85...5,92); у обоих исполнений торец шины - полусфера R3 (как
   в модели), у исп. -01 под ней перемычка 0,5...7,5 x 3 x 2 с полным скруглением R1 (в модели - брусок 2,06).
5. Камера узла ввода 20 x 13 x 10 заливается компаундом (в модели - ПЭ блока, eps 2,3 против ~2,7 у силикона).
6. Зазоры под гель 0,1 мм на сторону (гнёзда корпуса по металлу) и 0,05 мм на сторону (выступы и ребро крышки в
   гнёздах/пазу корпуса, в DXF крышки учтены), крепёж ПА66 (16 винтов), отверстия в лапах (Ø4,5 + пазы 4,5 x 8) и
   кронштейн - в модели не учтены.
7. Трубка балуна Ø7,8/7,3 (стенка 0,25) - по отчёту; в модели оболочка 7,24...7,84 (PEC).
8. Сердечники: в модели трубки Ø9,84/21,84 x 25 (mu 10); реальные - разъёмные под оболочку Ø10,3 (тип уточнить).
9. Обтекатель - короб из одного листа ПК (развёртка), дно открыто; крепление к кронштейну и уплотнение - уточнить.

ОТКРЫТЫЕ ВОПРОСЫ
- Разъём генератора (HN / 7-16 / штатный ВВ) и длина кабеля (в спецификации 1,5 м*).
- Тип ферритовых сердечников (материал 61 или аналог, импеданс 0,2-1 ГГц, без насыщения) - измерить синфазный импеданс.
- Компаунд/гель и подготовка поверхности ПЭ (адгезия), режим вакуумирования - на образце-имитаторе горловины.
- Схема крепления кронштейна к мачте/штативу; условия эксплуатации (нужен ли обтекатель, IP).
- Испытания: КСВН на ВАЦ, мегаомметр 2500 В, ВВ-прогон ступенями до 24 кВ (не менее 1000 импульсов) - по ТТ СБ.
- Температурный диапазон (ПЭ/АМг3 - разное расширение; компенсация пазами 4,5 x 8 рассчитана на ±30 °C).

МАССЫ (расчёт): лапа {m_arm} кг x 2, корпус {m_body} кг, крышка {m_lid} кг, кронштейн {m_br} кг, трубка {m_tube} кг;
антенна без обтекателя ~{m_tot} кг, обтекатель {m_rad} кг.
"""


def write_readme(results, dxf_files):
    import datetime
    mb, ml = block_masses()
    sheets_txt = []
    fmt = {"00": "A4", "01": "A4", "02": "A1", "03": "A1", "04": "A2", "05": "A2", "06": "A4", "07": "A3", "08": "A3",
           "09": "A3"}
    for name, nbad in results:
        sheets_txt.append("  %-46s формат %s, наездов (check): %d" % (name, fmt.get(name[:2], "?"), nbad))
    m_tot = 2 * arm_mass("00") + mb + ml + 2 * 0.0035 + tube_mass() + bracket_mass() + 0.23 + 0.11 + 0.06 + 0.05
    txt = README.format(date=datetime.date.today().strftime("%d.%m.%Y"), sheets="\n".join(sheets_txt),
                        dxf="\n".join("  " + Path(f).name for f in dxf_files),
                        m_arm=X.fm(arm_mass("00"), 3), m_body=X.fm(mb, 3), m_lid=X.fm(ml, 3), m_br=X.fm(bracket_mass(), 2),
                        m_tube=X.fm(tube_mass(), 4), m_tot=X.fm(m_tot, 2), m_rad=X.fm(radome_mass(), 2))
    (OUT / "README.txt").write_text(txt, encoding="utf-8-sig")


# ============================================================================================ main
SHEETS = {
    "arm": ("03_МГТУ.741314.102_Лапа", sheet_arm),
    "body": ("04_МГТУ.731146.103_Корпус_изолятора", sheet_body),
    "lid": ("05_МГТУ.741124.104_Крышка_изолятора", sheet_lid),
    "tube": ("07_МГТУ.715141.106_Трубка_балуна", sheet_tube),
    "kant": ("06_МГТУ.715111.105_Кант", sheet_kant),
    "bracket": ("08_МГТУ.741124.107_Кронштейн", sheet_bracket),
    "radome": ("09_МГТУ.468584.108_Обтекатель", sheet_radome),
    "sb": ("02_МГТУ.464656.101_СБ", sheet_sb),
    "spec1": ("00_МГТУ.464656.101_Спецификация_л1", sheet_spec1),
    "spec2": ("01_МГТУ.464656.101_Спецификация_л2", sheet_spec2),
}


def main():
    OUT.mkdir(exist_ok=True)
    DXF11.mkdir(exist_ok=True)
    full = not sys.argv[1:]
    want = sys.argv[1:] or list(SHEETS)
    results = []
    order = sorted(SHEETS.items(), key=lambda kv: kv[1][0])
    with PdfPages(OUT / ("Чертежи_Вивальди_12кВ_МГТУ.464656.101.pdf" if full else "_preview.pdf")) as pdf:
        for key, (name, fn) in order:
            if key not in want:
                continue
            sh = fn()
            sheet_out(name, sh, pdf, results)
    for n, b in results:
        print("%-40s наездов: %d" % (n, b))
    if full:
        files = export_dxf11()
        write_readme(results, files)
        prev = OUT / "_preview.pdf"
        if prev.exists():
            prev.unlink()
        print("DXF 1:1:", len(files), "файлов; README.txt записан")


if __name__ == "__main__":
    main()
