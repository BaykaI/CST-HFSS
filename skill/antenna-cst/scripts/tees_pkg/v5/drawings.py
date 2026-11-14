# -*- coding: utf-8 -*-
"""Чертёж корпуса тройника v5 МГТУ.731146.164 (тройник МГТУ.468518.163), 3 листа A3 по ЕСКД (C:\\WORK\\gostlib\\eskd.py + C:\\WORK\\tees_pkg\\eskd_tees.py):
лист 1 (форма 1, 2:1) - виды граней X = 35, Z = 35, Y = 35 с окнами 16×8, следы сечений, таблица портов, ТТ;
лист 2 (форма 2а) - сечения А–А (Z = 17,5) и Б–Б (Y = 15), 2,5:1; лист 3 (форма 2а) - сечение В–В (X = 17,5,
плоскость разъёма), 4:1, таблица элементов полости. Наглядные изображения (рендеры CST) - отдельным рисунком без рамки
(дополнение). Все размеры - из параметров итогового проекта CST (v5lib.P), контуры сечений сверяются с сечением STL.
  drawings.py <папка_вывода> -> Чертежи_Тройник_v5.pdf, Лист1..3.png/.dxf, Сечения_1к1.dxf, Дополнение_Наглядные_виды.png"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\WORK\tees_pkg")
sys.path.insert(0, r"C:\WORK\tees_pkg\v5")
from eskd_tees import E, View, cut_line, white, axes_icon, finish, nb, edges_behind, draw_edges, flat_frame, gap  # noqa: E402
import v5lib as L  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else L.W / "work" / "draw"
OUT.mkdir(parents=True, exist_ok=True)
CUBE = C = L.cube
# обозначения ГОСТ 2.201 (блок 161-169 семейства tees, ПРАВИЛА_КД.md): тройник двойной 468518, корпус-куб 731146
TEE_CODE = "МГТУ.468518.163"          # Тройник волноводный двойной v5 (изделие из одной детали)
CODE = "МГТУ.731146.164"
TITLE = "Корпус тройника\nволноводного v5"
MAT = "Латунь Л63 ГОСТ 15527-2004"
VOL_METAL = 36510.326                         # мм³, объём тела Metal:Cube в CST (work/geo/metal_info.txt)
MASS = E.num(VOL_METAL * 8.5e-6, 2)           # кг, Л63
MASS_D16 = E.num(VOL_METAL * 2.78e-6, 2)      # кг, Д16Т
NSHEETS = "3"
STL_METAL = L.read_stl(L.W / "work" / "geo" / "metal_fine_raw.stl")
PICS = L.W / "work" / "pics"
SECS = []
TOL35 = ("", "-0,62")       # габарит куба 35h14 (ТТ п. 3: остальные размеры H14, h14, ±IT14/2; куб - охватываемый)
LOOK = {"z": -1, "y": -1, "x": 1}     # направление взгляда разрезов А–А (с +Z), Б–Б (с +Y), В–В (с -X)


def F(v, nd=4):
    """Число для чертежа: до 4 знаков, без хвостовых нулей, десятичная запятая."""
    s = ("%." + str(nd) + "f") % (round(v, nd) + 0.0)
    s = s.rstrip("0").rstrip(".")
    return s.replace(".", ",")


# ------------------------------------------------------------------------------------------ сечения
AX = {"x": 0, "y": 1, "z": 2}


def section_rects(axis, value, ua, va):
    """Прямоугольники полости и металла в плоскости coord[axis] = value, в осях (ua, va)."""
    i, iu, iv = AX[axis], AX[ua], AX[va]
    cav, met, circ = [], [], []
    for name, *rg in L.CAV:
        if rg[i][0] < value < rg[i][1]:
            cav.append((rg[iu][0], rg[iu][1], rg[iv][0], rg[iv][1]))
    for name, *rg in L.METAL:
        if rg[i][0] < value < rg[i][1]:
            met.append((rg[iu][0], rg[iu][1], rg[iv][0], rg[iv][1]))
    po = L.POST
    if axis == "y" and po["ybot"] < value < po["ytop"]:
        circ.append((po["xc"], po["zc"], po["r"]) if (ua, va) == ("x", "z") else (po["zc"], po["xc"], po["r"]))
    elif axis in ("x", "z"):
        c = po["xc"] if axis == "x" else po["zc"]
        if abs(value - c) < po["r"]:
            hw = np.sqrt(po["r"] ** 2 - (value - c) ** 2)
            oc = po["zc"] if axis == "x" else po["xc"]
            r = {"y": (po["ybot"], po["ytop"]), ("z" if axis == "x" else "x"): (oc - hw, oc + hw)}
            met.append((r[ua][0], r[ua][1], r[va][0], r[va][1]))
    return cav, met, circ


def draw_section(v, tag, axis, value, ua, va, log):
    cav, met, circ = section_rects(axis, value, ua, va)
    edges = v.section(cav, met, circ)
    # разрез: видимые рёбра полости за секущей плоскостью (замечание рецензента 13.11.2026, п. 7)
    draw_edges(v, edges_behind([r[1:] for r in L.CAV], [r[1:] for r in L.METAL], [L.POST], C, axis, value,
                               LOOK[axis], ua, va))
    SECS.append((tag, edges, circ))
    n, worst = verify(axis, value, ua, va, edges, circ)
    log.append("%s: отрезков сечения STL %d, наибольшее отклонение от чертежа %.4f мм" % (tag, n, worst))


def verify(axis, value, ua, va, edges, circ):
    """Сверка с сечением STL из CST: каждый отрезок сечения STL лежит на границе чертежа (или на окружности штыря)."""
    i, iu, iv = AX[axis], AX[ua], AX[va]
    tri = STL_METAL
    d = tri[:, :, i] - value
    worst, n = 0.0, 0
    for t, s in zip(tri, d):
        pts = []
        for a_, b_ in ((0, 1), (1, 2), (2, 0)):
            if (s[a_] > 0) != (s[b_] > 0):
                u = s[a_] / (s[a_] - s[b_])
                p = t[a_] + u * (t[b_] - t[a_])
                pts.append((p[iu], p[iv]))
        if len(pts) != 2:
            continue
        n += 1
        for q in (pts[0], pts[1], ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)):
            dm = min(seg_dist(q, a, b) for a, b in edges) if edges else 1e9
            for (cu, cv, r) in circ:
                dm = min(dm, abs(np.hypot(q[0] - cu, q[1] - cv) - r))
            worst = max(worst, dm)
    return n, worst


def seg_dist(q, a, b):
    q, a, b = np.array(q), np.array(a), np.array(b)
    ab = b - a
    t = np.clip(np.dot(q - a, ab) / max(np.dot(ab, ab), 1e-12), 0, 1)
    return float(np.linalg.norm(q - (a + t * ab)))


def port_label(sh, corner, s):
    """Надпись «Порт N» в левой верхней четверти окна (corner - левый верхний угол окна на листе)."""
    sh.text(corner[0] + 8, corner[1] - 3.8, s, size=E.S25)


# ================================================================================================ ЛИСТ 1
def sheet1(log):
    k = 2.0
    sh = E.Sheet("A3", TITLE, CODE, MAT, E.scale_str(k), MASS, "1", NSHEETS)
    E.gen_rough(sh, "Ra 1,6")
    o, a, b = L.OX, L.a, L.b
    # ---- вид справа: с +X на грань X = 35 (порт 1, Н-плечо); Z влево, Y вверх; слева от главного
    vr = View(sh, 50, 165, k, fu=True)
    vr.rect(0, C, 0, C)
    vr.rect(L.OZ - a / 2, L.OZ + a / 2, L.OY, L.OY + b)
    vr.center((L.OZ, L.OY - 1.5), (L.OZ, L.OY + b + 1.5))
    vr.center((L.OZ - a / 2 - 1.5, L.OY + b / 2), (L.OZ + a / 2 + 1.5, L.OY + b / 2))
    port_label(sh, vr.p(L.OZ + a / 2, L.OY + b), "Порт 1")
    vr.DH((C, C), (L.OZ + a / 2, C), C + 4.5, F(C - L.OZ - a / 2))
    vr.DH((L.OZ + a / 2, L.OY + b), (L.OZ - a / 2, L.OY + b), L.OY + b + 4, F(a))
    vr.dim((C, 0), (0, 0), -24, "35", tol=TOL35)
    cut_line(sh, vr.p(17.5, 0), vr.p(17.5, C), "А", (1, 0))
    cut_line(sh, vr.p(C, 15.0), vr.p(0, 15.0), "Б", (0, -1))
    axes_icon(sh, (40, 150), "Z", "Y", du=(-1, 0))
    # ---- главный вид: с +Z на грань Z = 35 (порт 4); X вправо, Y вверх
    vm = View(sh, 150, 165, k)
    vm.rect(0, C, 0, C)
    vm.rect(o, o + a, L.OY, L.OY + b)
    vm.center((o + a / 2, L.OY - 1.5), (o + a / 2, L.OY + b + 1.5))
    vm.center((o - 1.5, L.OY + b / 2), (o + a + 1.5, L.OY + b / 2))
    port_label(sh, vm.p(o, L.OY + b), "Порт 4")
    vm.DH((0, C), (o, C), C + 4.5, F(o))
    vm.DH((0, C), (C, C), C + 9.5, "35", tol=TOL35)
    vm.DH((o, L.OY + b), (o + a, L.OY + b), L.OY + b + 4, F(a))
    vm.DV((C, 0), (C, L.OY), C + 4.5, F(L.OY))
    vm.DV((C, L.OY), (C, L.OY + b), C + 4.5, F(b))
    vm.DV((C, 0), (C, C), C + 10, "35", tol=TOL35)
    cut_line(sh, vm.p(17.5, 0), vm.p(17.5, C), "В", (1, 0))
    axes_icon(sh, (137, 155), "X", "Y")
    # ---- вид сверху: с +Y на грань Y = 35 (порт 2, Е-плечо); X вправо, Z вниз; под главным
    vt = View(sh, 150, 72, k, fv=True)
    vt.rect(0, C, 0, C)
    vt.rect(o, o + a, L.OZ - b / 2, L.OZ + b / 2)
    vt.center((o + a / 2, L.OZ - b / 2 - 1.5), (o + a / 2, L.OZ + b / 2 + 1.5))
    vt.center((o - 1.5, L.OZ), (o + a + 1.5, L.OZ))
    port_label(sh, vt.p(o, L.OZ - b / 2), "Порт 2")
    vt.DH((o, L.OZ + b / 2), (o + a, L.OZ + b / 2), L.OZ + b / 2 + 6, F(a))
    vt.DV((C, 0), (C, L.OZ - b / 2), C + 4.5, F(L.OZ - b / 2))
    vt.DV((C, L.OZ - b / 2), (C, L.OZ + b / 2), C + 4.5, F(b))
    axes_icon(sh, (127, 80), "X", "Z", dv=(0, -1))
    # ---- плоскостность присоединительных (фланцевых) граней, ГОСТ 2.308
    E.fcf(sh, 224, 244, ["flat", "0,02"], tip=(227.5, 235.0), side="bottom")     # Y = 35 (по выносной линии)
    # выноски - по нормали к грани (замечание рецензента 13.11.2026, п. 5)
    flat_frame(sh, (220.0, 85.0), (1, 0), dist=4.0)                              # X = 35
    flat_frame(sh, (120.0, 224.0), (1, 0), dist=4.0)                             # Z = 0
    flat_frame(sh, (200.0, 72.0), (0, -1), dist=8.0)                             # Z = 35
    # ---- таблица портов
    sh.table(23, 128, ["Порт", "Плечо", "Грань", "Окно 16×8: центр, ориентация"],
             [["1", "Н-плечо", "X = 35", "Y 17,5; Z 17,5; 16 вдоль Z"],
              ["2", "Е-плечо", "Y = 35", "X 17,5; Z 17,5; 16 вдоль X"],
              ["3", "боковое", "Z = 0", "X 17,5; Y 17,5; 16 вдоль X"],
              ["4", "боковое", "Z = 35", "X 17,5; Y 17,5; 16 вдоль X"]], [12, 20, 18, 50], h=7)
    # ---- технические требования (ГОСТ 2.316): над основной надписью, без заголовка
    sh.tnotes(nb([
        "* Размеры для справок.",
        "Допускается изготовление из двух половин с разъёмом по плоскости X = 17,5 (сечение В–В): половина А "
        "(X 0…17,5) - с бруском, половина Б (X 17,5…35) - с окном, Н-плечом и штырём. Стык - без зазора, "
        "фиксация штифтами.",
        "Неуказанные предельные отклонения размеров каналов ±0,02 мм; остальных размеров - H14, h14, ±IT14/2.",
        "Поверхности полости (каналы, ступеньки, брусок, штырь) - Ra 0,8; кромки каналов без заусенцев и завалов.",
        "Грани X = 0 и Y = 0 глухие. Окно порта 3 (грань Z = 0) выполнять как окно порта 4 (Z = 35). Крепёжные отверстия "
        "фланцев - по ответным фланцам волновода 16 × 8 ГОСТ 13317-89.",
        "Начало координат - угол куба. Точная геометрия полости - по модели 01_STEP_STL (формат STEP).",
        "Секущие плоскости: А–А - Z = 17,5; Б–Б - Y = 15; В–В - X = 17,5.",
        "Покрытие каналов (серебрение) - по требованию заказчика.",
        "Допускается изготовление из сплава Д16Т ГОСТ 4784-2019, масса %s кг." % MASS_D16,
    ]), x=247, width=165, title=None)
    return sh


# ================================================================================================ ЛИСТ 2
def sheet2(log):
    k = 2.5
    sh = E.Sheet("A3", "", CODE, form="2a", sheet="2")
    E.gen_rough(sh, "Ra 1,6")
    o = L.OX
    y0c, y1c = L.C(y=L.y0), L.C(y=L.y1)
    yE0 = L.C(y=L.y1 + L.yV3)
    xE0, xE1 = L.C(x=L.a / 2 - L.xV3 / 2), L.C(x=L.a / 2 + L.xV3 / 2)
    xw1 = L.C(x=L.xV + L.xV2)
    xs1 = L.C(x=L.xV + L.xV2 + L.ls)
    yh0 = L.C(y=0)
    po = L.POST
    x2 = L.C(x=L.x2)
    # ---- А–А: плоскость Z = 17,5, вид с +Z: X вправо, Y вверх
    va = View(sh, 70, 100, k)
    draw_section(va, "AA", "z", 17.5, "x", "y", log)
    va.center((po["xc"], po["ybot"] - 1.2), (po["xc"], po["ytop"] + 1.2))
    xa, ya = va.p(C / 2, C)
    E.view_label(sh, xa, ya + 17.5, "А–А", E.scale_str(k))
    va.DH((0, C), (o, C), C + 3, F(o))
    va.DH((o, C), (o + L.a, C), C + 3, F(L.a) + "*")
    va.DH((xE0, yE0), (xE1, yE0), yE0 + 2.6, F(L.xV3))
    va.DV((x2, y0c), (x2, L.C(y=L.h2)), x2 + 2.4, F(L.h2 - L.y0), tpos=0.75)   # число - выше видимого ребра
    va.DV((27.3, y0c), (27.3, y1c), 27.3, F(L.yV), tpos=0.5001)
    va.DH((xw1, yh0 + L.hs), (xs1, yh0 + L.hs), 17.6, F(L.ls), tpos=0.5001, size=E.S25)
    va.DV((C, 0), (C, yh0), C + 3, F(yh0))
    va.DV((xs1, yh0), (xs1, yh0 + L.hs), C + 3, F(L.hs))
    va.DV((C, yh0), (C, L.C(y=L.b)), C + 7.8, F(L.b))
    va.DV((C, 0), (C, C), C + 12.6, "35*")
    va.DH((0, 0), (C, 0), -3, "35*")
    # высота штыря: полка размерного числа - вниз, по штриховке с разрывом
    va.DV((po["xc"] - po["r"], po["ytop"]), (po["xc"] - po["r"], po["ybot"]), po["xc"] - po["r"] - 1.6,
          F(po["ytop"] - po["ybot"]))
    white(sh)
    sh.leader(va.p(po["xc"] - 0.6, po["ytop"]), (112, 158), "Штырь", ha="left")
    sh.leader(va.p(x2, 24.0), (60, 165), "Брусок", ha="right")
    # ---- Б–Б: плоскость Y = 15, вид с +Y: X вправо, Z вниз
    vb = View(sh, 260, 100, k, fv=True)
    draw_section(vb, "BB", "y", 15.0, "x", "z", log)
    sh.cross(vb.p(po["xc"], po["zc"]), po["r"] * k, ext=2.0)
    xb, yb = vb.p(C / 2, 0)
    E.view_label(sh, xb, yb + 17.5, "Б–Б", E.scale_str(k))
    zw0, zw1 = L.C(z=-L.zV2 / 2), L.C(z=L.zV2 / 2)
    xc1 = L.C(x=L.xV)
    vb.DH((0, 0), (o, 0), -3, F(o) + "*")
    vb.DH((o, 0), (o + L.a, 0), -3, F(L.a) + "*")
    vb.DH((o, 4.0), (xc1, 4.0), 4.0, F(L.xV))
    # длина окна по X: выносные - от угла стенки секции (X = xc1, Z = zw0) и кромки стенки Н-плеча (X = xw1, Z = 9,5)
    vb.DH((xc1, zw0), (xw1, L.C(z=-L.a / 2)), 12.0, F(L.xV2))
    # число на полке пересекает видимое ребро конца ступеньки пола Н-плеча - ребро прерываем (ГОСТ 2.307)
    gap(sh, (vb.p(xs1, 0)[0], vb.p(0, 12.0)[1] + 2.9), "v", half=2.9)
    vb.DV((xw1, zw0), (xw1, zw1), C + 7.8, F(L.zV2))
    vb.DH((o, 30.0), (po["xc"], po["zc"] + po["r"] + 0.8), 31.0, F(L.x1))
    z2a = L.C(z=-L.z2 / 2)
    vb.DH((o, z2a), (x2, z2a), z2a - 1.6, F(L.x2))
    vb.DV((x2, z2a), (x2, L.C(z=L.z2 / 2)), x2 + 2.6, F(L.z2))
    vb.DV((C, 0), (C, L.C(z=-L.a / 2)), C + 3, F(L.C(z=-L.a / 2)) + "*")
    vb.DV((C, L.C(z=-L.a / 2)), (C, L.C(z=L.a / 2)), C + 3, F(L.a) + "*")
    vb.DV((C, 0), (C, C), C + 12.6, "35*")
    vb.DH((0, C), (C, C), C + 8, "35*")
    a45 = 0.7071
    pc = vb.p(po["xc"], po["zc"])
    # полка - влево вниз, в стороне от видимых рёбер Н-плеча
    sh.leader((pc[0] - po["r"] * k * a45, pc[1] - po["r"] * k * a45), (306, 124), "Ø" + F(2 * po["r"]), ha="right")
    # уступ 0,3 и длина секции 34,4 - размерами ГОСТ 2.307 на В–В (лист 3), а не надписью на полке
    return sh


# ================================================================================================ ЛИСТ 3
def sheet3(log):
    k = 4.0
    sh = E.Sheet("A3", "", CODE, form="2a", sheet="3")
    E.gen_rough(sh, "Ra 1,6")
    y0c, y1c = L.C(y=L.y0), L.C(y=L.y1)
    yE0 = L.C(y=L.y1 + L.yV3)
    zs0, zs1 = L.C(z=-L.zV3 / 2), L.C(z=L.zV3 / 2)
    # ---- В–В: плоскость X = 17,5 (плоскость разъёма), вид с -X: Z вправо, Y вверх
    vc = View(sh, 50, 75, k)
    draw_section(vc, "CC", "x", 17.5, "z", "y", log)
    xc, yc = vc.p(C / 2, C)
    E.view_label(sh, xc, yc + 25, "В–В", E.scale_str(k))
    vc.DH((0, C), (L.C(z=-L.b / 2), C), C + 3, F(L.C(z=-L.b / 2)) + "*")
    vc.DH((L.C(z=-L.b / 2), C), (L.C(z=L.b / 2), C), C + 3, F(L.b) + "*")
    vc.DH((zs0, y1c), (zs1, y1c), 18.0, F(L.zV3))
    vc.DV((zs1, y1c), (zs1, yE0), zs1 - 1.0, F(L.yV3))
    # уступ 0,3 и длина секции 34,4 (ГОСТ 2.307: размерами, прежде - надписью «уступ 0,3» на полке выноски) -
    # цепочкой внутри секции, выносные от углов пола вверх; высота секции 6,527* - слева, выносные через проём плеча
    z0c, z1c = L.C(z=-L.zV / 2), L.C(z=L.zV / 2)
    vc.DH((z0c, y0c), (0, L.C(y=0)), 15.8, F(z0c))
    vc.DH((z0c, y0c), (z1c, y0c), 15.8, F(L.zV), tpos=0.85)       # число - в стороне от штыря за плоскостью
    vc.DV((z0c, y0c), (z0c, y1c), -5.0, F(L.yV) + "*")
    vc.DV((C, 0), (C, L.C(y=0)), C + 3, F(L.C(y=0)) + "*")
    vc.DV((C, L.C(y=0)), (C, L.C(y=L.b)), C + 3, F(L.b) + "*")
    vc.DV((C, 0), (C, C), C + 6.5, "35*")
    vc.DH((0, 0), (C, 0), -3, "35*")
    # ---- таблица элементов полости (справочная)
    rows = []
    items = [(n, r) for n, *r in L.CAV] + [(n + " (металл)", r) for n, *r in L.METAL]
    for n, r in items:
        rows.append([n, "%s…%s" % (F(r[0][0]), F(r[0][1])), "%s…%s" % (F(r[1][0]), F(r[1][1])),
                     "%s…%s" % (F(r[2][0]), F(r[2][1]))])
    po = L.POST
    rows.append(["штырь Ø%s (металл), ось ∥ Y" % F(2 * po["r"]), "ось %s" % F(po["xc"]),
                 "%s…%s" % (F(po["ybot"]), F(po["ytop"])), "ось %s" % F(po["zc"])])
    sh.table(224, 262, ["Элемент", "X", "Y", "Z"], rows, [76, 34, 38, 38], h=6.5,
             title="Элементы полости, координаты от угла куба, мм")
    return sh


# ================================================================================================ дополнение
def supplement(path):
    """Наглядные изображения (рендеры CST) - рисунок без рамки, дополнение к чертежу (не документ ЕСКД)."""
    def crop(png, c):
        a_ = mpimg.imread(str(png))
        return a_[c[2]:c[3], c[0]:c[1]]
    fig, axs = plt.subplots(1, 3, figsize=(16, 6.2))
    for ax, (png, c, t) in zip(axs, ((PICS / "metal_clean.png", (280, 1330, 40, 1070), "Деталь, вид с +X +Y +Z"),
                                     (PICS / "halfA_clean.png", (430, 1170, 40, 1060), "Половина А (X 0…17,5)"),
                                     (PICS / "halfB_clean.png", (430, 1170, 40, 1060),
                                      "Половина Б (X 17,5…35), повёрнута"))):
        ax.imshow(crop(png, c))
        ax.set_title(t, fontsize=11)
        ax.axis("off")
    fig.suptitle("Тройник волноводный v5 (МГТУ.468518.163, корпус МГТУ.731146.164) – наглядные изображения, дополнение к чертежу", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def write_sections_dxf(path):
    """Контуры сечений в натуральную величину (мм модели, начало - угол куба в плоскости сечения),
    сечения разнесены по X на 50 мм: А-А (X, Y), Б-Б (X, Z), В-В (Z, Y)."""
    import ezdxf
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for i, (tag, edges, circ) in enumerate(SECS):
        lay = "SEC_" + tag
        doc.layers.add(lay, color=i + 1)
        doc.layers.add(lay + "_CUBE", color=8)
        dx = 50.0 * i
        for a_, b_ in edges:
            msp.add_line((a_[0] + dx, a_[1]), (b_[0] + dx, b_[1]), dxfattribs={"layer": lay})
        for cu, cv, r in circ:
            msp.add_circle((cu + dx, cv), r, dxfattribs={"layer": lay})
        for p0, p1 in (((0, 0), (CUBE, 0)), ((CUBE, 0), (CUBE, CUBE)), ((CUBE, CUBE), (0, CUBE)), ((0, CUBE), (0, 0))):
            msp.add_line((p0[0] + dx, p0[1]), (p1[0] + dx, p1[1]), dxfattribs={"layer": lay + "_CUBE"})
    doc.saveas(str(path))


README = """
03_Чертежи - чертёж МГТУ.731146.164 «Корпус тройника волноводного v5» (13,6–14,4 ГГц, 16×8, куб 35, латунь Л63),
3 листа A3. Тройник волноводный двойной v5 - МГТУ.468518.163: изделие из одной детали (корпуса), отдельного
сборочного чертежа и спецификации не требует. Обозначения - ГОСТ 2.201, код организации МГТУ условный; 468518 -
тройник волноводный двойной, 731146 - корпус призматический (Классификатор ЕСКД).

Оформлено по ЕСКД: рамка ГОСТ 2.301; основная надпись ГОСТ 2.104 - форма 1 на листе 1, форма 2а на листах 2 и 3,
доп. графы 19-23 и графа 26; масштабы только из ряда ГОСТ 2.302 (2:1, 2,5:1, 4:1); шрифт ГОСТ 2.304 тип Б (размерные
числа 3,5 мм, ТТ и таблицы 2,5, обозначения изображений 5); линии ГОСТ 2.303; разрезы ГОСТ 2.305 («А–А (2,5:1)», видимые рёбра полости за секущей плоскостью);
штриховка металла 45° ГОСТ 2.306; размеры ГОСТ 2.307 (габарит куба 35-0,62 - h14 по ТТ п. 3; повторяющиеся - справочные, со знаком *); плоскостность фланцевых
граней - рамки ГОСТ 2.308 (выноски по нормали к грани); шероховатость ГОСТ 2.309 (полость Ra 0,8 - ТТ п. 4, остальное Ra 1,6 (√)); технические требования
ГОСТ 2.316 - на листе 1 (в т.ч. перенесённые примечания прежних листов 2 и 3). Графы «Разраб./Пров./Т.контр./Н.контр./Утв.»,
литера и организация оставлены пустыми - заполняются при согласовании. Масса 0,31 кг (Л63; из Д16Т - 0,10 кг).
Все размеры - из параметров итогового проекта CST; контуры сечений сверены с сечениями STL, выгруженного из CST
(расхождение 0,000 мм, у огранённого штыря 0,001 мм).

Чертежи_Тройник_v5.pdf
   Лист1 (2:1, форма 1) - грани X = 35 (порт 1, Н-плечо), Z = 35 (порт 4), Y = 35 (порт 2, Е-плечо) с окнами 16 × 8,
           следы сечений А–А, Б–Б, В–В, таблица портов, плоскостность фланцевых граней, технические требования;
   Лист2 (форма 2а) - разрезы А–А (Z = 17,5: Е-плечо со ступенькой, брусок, штырь, окно, Н-плечо со ступенькой пола)
           и Б–Б (Y = 15: центральная секция, окно, Н-плечо, брусок, штырь Ø3,048), 2,5:1 (прежде 3:1 - не из ряда ГОСТ 2.302);
   Лист3 (форма 2а) - разрез В–В (X = 17,5 - плоскость разъёма половин: секция, ступенька Е-плеча, Е-плечо), 4:1;
           таблица всех элементов полости в координатах куба (справочная).
Лист1..3.png - те же листы картинкой (110 dpi, просмотрены, наездов нет).
Лист1..3.dxf - листы в DXF (мм ЛИСТА, т.е. в масштабе листа): слой CONTOUR - линии, HOLES - окружности, TEXT - надписи.
Дополнение_Наглядные_виды.png - ДОПОЛНЕНИЕ (рисунок без рамки, не документ ЕСКД): 3D-вид детали (с +X +Y +Z)
   и половин А и Б - рендеры, прежде стоявшие на листах 1 и 3.
14.11.2026 (замечания рецензента 13.11 к набору мер, применены ко всем чертежам): габариты с отклонениями, выноски рамок
   по нормали, знак «Ra 1,6 (√)» с полкой над скобками, сечения заменены разрезами с видимыми рёбрами полости, из ТТ
   убраны дубли поля чертежа; шероховатость полости - одним пунктом ТТ (знаки Ra 0,8 на разрезах сняты как дубль).
Сечения_1к1.dxf - контуры сечений А-А, Б-Б, В-В в НАТУРАЛЬНУЮ величину (мм детали, начало - угол куба в плоскости
   сечения; оси: А-А - X, Y; Б-Б - X, Z; В-В - Z, Y), сечения разнесены на 50 мм по горизонтали;
   слои SEC_AA / SEC_BB / SEC_CC - границы металл/полость, *_CUBE - контур куба. Для ЧПУ брать STEP (01_STEP_STL).
Листы строятся скриптом C:\\WORK\\tees_pkg\\v5\\drawings.py (библиотеки C:\\WORK\\gostlib\\eskd.py и
C:\\WORK\\tees_pkg\\eskd_tees.py).
Наглядный_чертёж.pdf, Наглядный_лист1.png - простой цветной чертёж-пояснение (не ЕСКД): общий вид, порты, главные
   размеры, подключение и характеристики из ПАСПОРТ.txt (C:\\WORK\\gost_redo\\tees\\simple_tees.py).
"""


def main():
    log = []
    with PdfPages(OUT / "Чертежи_Тройник_v5.pdf") as pdf:
        for i, fn in enumerate((sheet1, sheet2, sheet3), 1):
            sh = fn(log)
            finish(sh, pdf, OUT, "Лист%d" % i, log)
    write_sections_dxf(OUT / "Сечения_1к1.dxf")
    supplement(OUT / "Дополнение_Наглядные_виды.png")
    print("\n".join(log))
    (OUT / "check.txt").write_text("\n".join(log), encoding="utf-8")
    (OUT / "README.txt").write_text(README.strip("\n") + "\n", encoding="utf-8-sig")


if __name__ == "__main__":
    main()
