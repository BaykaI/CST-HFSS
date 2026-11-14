# -*- coding: utf-8 -*-
"""Пакет «Антенны в продакшн»: патч КП 5 ГГц (срезанные углы, щель, язычок питания) под метаповерхностью 4x4 из колец,
2 платы FR4 High Speed (Резонит) 1,5 мм, земля 60x60. Семейство stacked15, номера 421-439.
  01_Gerber_Rezonit  - фотошаблоны и сверловка обеих плат + ЗАКАЗ_README.txt
  02_CST             - проект CST 2026 с результатами + макрос .bas (строит модель с нуля в CST 2024)
  03_Чертежи         - ЕСКД (СБ + 2 платы, PDF/PNG/DXF) + наглядный чертёж
  04_Характеристики  - КСВН, эллиптичность (частота и угол), нормированные ДН, КУ
  ПАСПОРТ.txt
Запуск: "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" make_pkg.py"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages              # noqa: E402
from matplotlib.patches import Circle, Rectangle, Polygon          # noqa: E402

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\gost_redo\patch24")
sys.path.insert(0, r"C:\WORK\prod\patch50")
import eskd as E                                                   # noqa: E402
import eskd_patch24 as EP                                          # noqa: E402
import libpath                                                     # noqa: E402
import simple as SI                                                # noqa: E402
from make_bas50 import make as make_bas                            # noqa: E402

NAME = "Патч_КП_правая_срезы_щель_метаповерхность_4x4_кольца_2платы_FR4_Резонит_4.9-5.1ГГц_5.0ГГц"
OUT = libpath.pkg_dir(NAME)
W = Path(r"C:\WORK\stacked15")
ANT, CA, CB = "МГТУ.464656.421", "МГТУ.758754.422", "МГТУ.758754.423"
ANT_A = "MGTU.464656.421"                 # в файлах фотошаблонов - только ASCII
# ---- геометрия (мм), итог подгонки (final3)
G = dict(Lp=12.48, c=4.624, ls=2.926, ws=0.969, wF=2.632, wl=2.219, p=7.847, g=1.238, s=1.58)
T, TCU, S = 1.5, 0.035, 60.0
C0 = S / 2
EDGE, CLR = 0.3, 0.6                     # отступ меди от контура; зазор меди вокруг крепёжных отверстий
CORNER, CORNER_D, KEY, KEY_D = 26.0, 2.7, (0.0, 26.0), 1.6
PIN_HOLE, RO = 1.5, 2.05                 # отверстие под жилу SMA (метал.), вырез в земле под фторопласт ⌀4,1
h = G["Lp"] / 2
YF = -(h + G["wl"] - G["wF"] / 2)        # штырь: центр конца язычка
OUTER = G["p"] - G["g"]
INNER = OUTER - 2 * G["s"]
H = 2 * T + 3 * TCU


def f2(v, nd=2):
    return EP.f2(v, nd)


def c(x, y):
    return (C0 + x, C0 + y)


def patch_union():
    """Патч со срезами (углы -x-y и +x+y) + язычок на нижней кромке, в координатах от центра."""
    wf, wl, cc = G["wF"] / 2, G["wl"], G["c"]
    return [(-h + cc, -h), (-wf, -h), (-wf, -h - wl), (wf, -h - wl), (wf, -h), (h, -h), (h, h - cc), (h - cc, h),
            (-h, h), (-h, -h + cc)]


def slot_poly():
    k = 0.70710678
    u = np.array([k, -k]) * G["ls"] / 2
    n = np.array([k, k]) * G["ws"] / 2
    return [tuple(u + n), tuple(u - n), tuple(-u - n), tuple(-u + n)]


def rings():
    out = []
    for i in range(4):
        for j in range(4):
            xc, yc = (i - 1.5) * G["p"], (j - 1.5) * G["p"]
            o, q = OUTER / 2, INNER / 2
            out.append(([(xc - o, yc - o), (xc + o, yc - o), (xc + o, yc + o), (xc - o, yc + o)],
                        [(xc - q, yc - q), (xc + q, yc - q), (xc + q, yc + q), (xc - q, yc + q)]))
    return out


MECH = [c(sx * CORNER, sy * CORNER) + (CORNER_D,) for sx in (-1, 1) for sy in (-1, 1)] + [c(*KEY) + (KEY_D,)]


# =================================================================== 01 Gerber
class Gbr(EP.__dict__.get("Gbr", object)):
    pass


def gbr_write(path, func, items, name):
    """items: [('region', pts, pol) | ('circle', x, y, d, pol)] в координатах платы (от угла)."""
    L = ["G04 %s, %s*" % (ANT_A, name), "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func]
    aps = {}
    for it in items:
        if it[0] == "circle" and it[3] not in aps:
            aps[it[3]] = 11 + len(aps)
    L += ["%ADD10C,0.100000*%"] + ["%%ADD%dC,%.6f*%%" % (n, d) for d, n in aps.items()]
    pol = None
    g = lambda v: "%d" % round(v * 1e6)
    for it in items:
        p = it[-1]
        if p != pol:
            L.append("%%LP%s*%%" % p)
            pol = p
        if it[0] == "region":
            pts = it[1]
            L += ["G36*", "X%sY%sD02*" % (g(pts[0][0]), g(pts[0][1]))]
            L += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:] + [pts[0]]]
            L.append("G37*")
        else:
            L += ["D%d*" % aps[it[3]], "X%sY%sD03*" % (g(it[1]), g(it[2]))]
    L.append("M02*")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def outline(path, name):
    g = lambda v: "%d" % round(v * 1e6)
    pts = [(0, 0), (S, 0), (S, S), (0, S), (0, 0)]
    L = ["G04 %s, %s*" % (ANT_A, name), "%FSLAX46Y46*%", "%MOMM*%", "%TF.FileFunction,Profile,NP*%", "%ADD10C,0.100000*%",
         "%LPD*%", "D10*", "X%sY%sD02*" % (g(0), g(0))] + ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:]] + ["M02*"]
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def drill(path, holes, plated):
    tools = sorted({d for _, _, d in holes})
    L = ["M48", ";%s %s" % (ANT_A, "PLATED" if plated else "NON-PLATED"), "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, d) for i, d in enumerate(tools)] + ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (x, y) for x, y, dd in holes if dd == d]
    L.append("M30")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


COMMON = ("Материал FR4 High Speed (Резонит), толщина 1,5 мм, фольга 35 мкм, без паяльной маски, без маркировки,\n"
          "покрытие открытой меди - иммерсионное золото или горячее лужение. Размер 60 x 60 мм, контур - *_Contour.gko.\n"
          "*_NPTH.drl - неметаллизированные отверстия, *_PTH.drl - металлизированные. Координаты в мм от левого нижнего\n"
          "угла платы, вид со стороны 1 (сверху).\n")


def make_gerber(gd):
    gd.mkdir(parents=True)
    fx, fy = c(0, YF)
    # плата А: сверху патч с язычком и пазом, снизу земля
    a = gd / "A_PATCH"
    a.mkdir()
    outline(a / "A_PATCH_Contour.gko", "A_PATCH")
    top = [("region", [c(x, y) for x, y in patch_union()], "D"), ("region", [c(x, y) for x, y in slot_poly()], "C")]
    gbr_write(a / "A_PATCH_Top.gtl", "Copper,L1,Top", top, "A_PATCH")
    bot = [("region", [(EDGE, EDGE), (S - EDGE, EDGE), (S - EDGE, S - EDGE), (EDGE, S - EDGE)], "D"),
           ("circle", fx, fy, 2 * RO, "C")] + [("circle", x, y, d + 2 * CLR, "C") for x, y, d in MECH]
    gbr_write(a / "A_PATCH_Bot.gbl", "Copper,L2,Bot", bot, "A_PATCH")
    drill(a / "A_PATCH_NPTH.drl", MECH, False)
    drill(a / "A_PATCH_PTH.drl", [(fx, fy, PIN_HOLE)], True)
    (a / "README.txt").write_text(
        "Плата А - ПАТЧ, 1 шт. на антенну (нижняя).\n" + COMMON +
        "Сторона 1 (Top): патч со срезанными углами, пазом по диагонали и выступом питания.\n"
        "Сторона 2 (Bot): сплошная земля, вырез ⌀4,1 вокруг отверстия питания, зазор 0,6 вокруг крепёжных отверстий.\n"
        "Отверстие питания ⌀1,5 металлизированное (соединяет только выступ патча; с землёй не соединено).\n", encoding="utf-8")
    # плата Б: сверху 16 колец, снизу без меди
    b = gd / "B_META"
    b.mkdir()
    outline(b / "B_META_Contour.gko", "B_META")
    items = []
    for o, q in rings():
        items += [("region", [c(x, y) for x, y in o], "D"), ("region", [c(x, y) for x, y in q], "C")]
    gbr_write(b / "B_META_Top.gtl", "Copper,L1,Top", items, "B_META")
    drill(b / "B_META_NPTH.drl", MECH, False)
    (b / "README.txt").write_text(
        "Плата Б - МЕТАПОВЕРХНОСТЬ, 1 шт. на антенну (верхняя).\n" + COMMON +
        "Сторона 1 (Top): 16 квадратных колец 4 x 4. Сторона 2 (Bot): без меди. Металлизированных отверстий нет.\n",
        encoding="utf-8")
    (gd / "ЗАКАЗ_README.txt").write_text(
        "Патч 5 ГГц, правая круговая поляризация. Пакет 2 плат FR4 High Speed (Резонит) 1,5 мм, 60 x 60 мм.\n"
        "Файлы фотошаблонов RS-274X и сверловки Excellon, мм.\n\n"
        "Состав на одну антенну (снизу вверх): A_PATCH x1 (земля снизу, патч сверху), B_META x1 (кольца сверху).\n"
        "Общие отверстия обеих плат: 4 x ⌀%s по углам (±%s мм от центра) под полиамидные винты М2,5;\n"
        "ключ ориентации ⌀%s в точке (0; +%s) от центра - совместить на обеих платах, медью вверх.\n"
        "Отверстие питания ⌀%s (металлизированное) - только в плате A_PATCH, точка (0; %s) от центра.\n\n"
        "Материал: FR4 High Speed Резонит (eps 3,9, tg 0,008 на 5 ГГц), фольга 35 мкм, без маски и маркировки.\n"
        "Отверстие питания металлизировано БЕЗ контактной площадки на стороне Bot (внутри выреза ⌀4,1 в земле) - так задумано:\n"
        "жила SMA не должна касаться земли. Площадка только на стороне Top (выступ патча).\n"
        % (f2(CORNER_D), f2(CORNER, 0), f2(KEY_D), f2(KEY[1], 0), f2(PIN_HOLE), f2(YF)), encoding="utf-8")


# =================================================================== 03 ЕСКД
def hole_rows(holes):
    rows = []
    for i, (x, y, d, pl) in enumerate(holes, 1):
        rows.append([str(i), f2(d), EP.f2z(x), EP.f2z(y), "есть" if pl else "нет"])
    return rows


def mass_board(cu_area, holes):
    v = S * S * T - sum(np.pi * d * d / 4 * T for _, _, d, _ in holes)
    return v * EP.RHO_FR4 + cu_area * TCU * EP.RHO_CU


TT_COMMON = ["Плата должна соответствовать ГОСТ 23752-79; класс точности 4 по ГОСТ Р 53429-2009.",
             "Материал - стеклотекстолит FR4 High Speed (Резонит), ε 3,9, tg δ 0,008 на частоте 5 ГГц.",
             "Координаты отверстий - от угла 0 (вид со стороны 1); диаметры отверстий - готовые."]


def board_common(sh, v, holes):
    v.rect(0, 0, S, S)
    v.center((C0, -3), (C0, S + 3))
    v.center((-3, C0), (S + 3, C0))
    for i, (x, y, d, pl) in enumerate(holes, 1):
        sh.ax.add_patch(Circle(v.p(x, y), d / 2 * v.k, fc="white", ec="none", zorder=1.5))
        v.circle(x, y, d / 2)


def hole_numbers(sh, v, holes, skip_near=None):
    for i, (x, y, d, pl) in enumerate(holes, 1):
        dx, dy = np.sign(x - C0) or 1, np.sign(y - C0) or 1
        r = d / 2 * v.k + 2.6
        px, py = v.p(x, y)
        if pl:                                        # отверстие питания - номер слева, вне выступа патча
            t = sh.text(px - r - 3.0, py - 1.5, str(i), size=E.S35)
        else:
            t = sh.text(px + dx * r * 0.85, py + dy * r * 0.85, str(i), size=E.S35)
        EP.white(t, 0.3)


def cutmark(sh, p, d, letter, arrow_dir):
    """Как E.cutmark (штрих 8 мм, стрелка в 2 мм от внешнего конца штриха), но буква на 2 мм дальше от хвоста стрелки:
    при вертикальной стрелке буква библиотеки касается хвоста (check)."""
    p, d, a = np.array(p, float), np.array(d, float), np.array(arrow_dir, float)
    sh.line(tuple(p), tuple(p + d * 8), 1.0)
    q = p + d * 2.0
    sh.line(tuple(q - a * 9), tuple(q), E.LW_THIN)
    sh.arrow(tuple(q), a, L=3.5, Wd=1.3)
    sh.text(*(q - a * 14.5), letter, size=E.S50)


def chamfer_dim_tr(sh, xr, yt, c, s1, count, rise=8.0, shelf=(6.0, 12.0)):
    """Размер среза 45° у правого верхнего угла (xr, yt) - мм листа, c - катет на листе: выносные линии вверх, стрелки
    снаружи, надпись на полке выноски от продолжения размерной линии, под полкой - количество (как eskd.chamfer_dim,
    замечание рецензента 13.11.2026, п. 4)."""
    yd = yt + rise
    sh.line((xr - c, yt), (xr - c, yd + 1.5), E.LW_THIN)
    sh.line((xr, yt - c), (xr, yd + 1.5), E.LW_THIN)
    sh.line((xr - c - 6, yd), (xr + 6, yd), E.LW_THIN)
    sh.arrow((xr - c, yd), (1, 0))
    sh.arrow((xr, yd), (-1, 0))
    pos = (xr + 6 + shelf[0], yd + shelf[1])
    sh.leader((xr + 6, yd), pos, s1, arrow=False)
    wsh = E.cw(E.S35) * len(s1) + 2
    sh.text(pos[0] + wsh / 2, pos[1] - 0.8, count, va="top")


def detail_patch(sh, ctr, k):
    """Выносной элемент А: патч с пазом и выступом, центр патча в ctr (мм листа), масштаб k."""
    P = lambda x, y: (ctr[0] + k * x, ctr[1] + k * y)
    E.view_label(sh, ctr[0], ctr[1] + k * h + 33, "А", scale=E.scale_str(k))
    pts = [P(x, y) for x, y in patch_union()]
    sl = [P(x, y) for x, y in slot_poly()]
    EP.hatch_path(sh, [pts, sl], [(P(0, YF), PIN_HOLE / 2 * k)], EP.HATCH_CU)
    sh.poly(pts, E.LW_MAIN)
    sh.poly(sl, E.LW_MAIN)
    sh.ax.add_patch(Circle(P(0, YF), PIN_HOLE / 2 * k, fc="white", ec="none", zorder=1.5))
    sh.circle(P(0, YF), PIN_HOLE / 2 * k)
    sh.center(P(-h - 3, 0), P(h + 1.5, 0))
    sh.center(P(0, h + 3), P(0, YF - 3.5))
    sh.center(P(-2.5, YF), P(2.5, YF))
    # сторона a (по горизонтали - сверху, по вертикали - справа), срез, паз, выступ, положение отверстия
    sh.dim(P(-h, h), P(h, h - G["c"]), (P(0, h)[1] + 22) - P(-h, h)[1], f2(G["Lp"]))
    sh.dim(P(h, -h), P(h - G["c"], h), (P(h, 0)[0] + 10) - P(h, -h)[0], f2(G["Lp"]), orient="v", tpos=0.75)
    chamfer_dim_tr(sh, P(h, 0)[0], P(0, h)[1], G["c"] * k, f2(G["c"]) + "×45°", "2 угла")
    s_tip = P(G["ls"] * 0.3 * 0.707 + G["ws"] * 0.25, -G["ls"] * 0.3 * 0.707 + G["ws"] * 0.25)
    sh.leader(s_tip, (P(h, 0)[0] + 16, P(0, 0)[1] - 16), "Паз %s×%s" % (f2(G["ls"]), f2(G["ws"])))
    sh.text(P(h, 0)[0] + 16, P(0, 0)[1] - 21.5, "по центру, вдоль диагонали,", size=E.S25, ha="left")
    sh.text(P(h, 0)[0] + 16, P(0, 0)[1] - 25.5, "перпендикулярной срезам", size=E.S25, ha="left")
    sh.dim(P(-G["wF"] / 2, -h - G["wl"]), P(G["wF"] / 2, -h - G["wl"]), -10, f2(G["wF"]))
    sh.dim(P(-G["wF"] / 2, -h), P(-G["wF"] / 2, -h - G["wl"]), -6, f2(G["wl"]), orient="v")
    sh.dim(P(-h, 0), P(-G["wF"] / 2, YF), (P(-h, 0)[0] - 10) - P(-h, 0)[0], f2(-YF), orient="v")


def sheet_A(pdf, out):
    k = 2.0
    holes = [(x, y, d, False) for x, y, d in MECH] + [(c(0, YF) + (PIN_HOLE, True))]
    holes.sort(key=lambda q: (-q[2], round(q[1], 3), round(q[0], 3)))
    pu = patch_union()
    cu = EP.poly_area(pu) - G["ls"] * G["ws"] + (S - 2 * EDGE) ** 2 - np.pi * RO ** 2 - sum(
        np.pi * (d / 2 + CLR) ** 2 for _, _, d in MECH)
    sh = E.Sheet("A3", title="Плата патча", code=CA, material="Стеклотекстолит FR4 High Speed, 1,5 мм",
                 scale=E.scale_str(k), mass=("%.3f" % (mass_board(cu, holes) / 1000)).replace(".", ","))
    x_left, y_top = 50.0, 262.0
    oy = y_top - S * k
    v = EP.VV(sh, x_left, oy, k, S)
    board_common(sh, v, holes)
    pts = [v.p(*c(x, y)) for x, y in pu]
    sl = [v.p(*c(x, y)) for x, y in slot_poly()]
    EP.hatch_path(sh, [pts, sl], [(v.p(*c(0, YF)), PIN_HOLE / 2 * k)], EP.HATCH_CU)
    sh.poly(pts, E.LW_MAIN)
    sh.poly(sl, E.LW_MAIN)
    hole_numbers(sh, v, holes)
    sh.text(x_left - 3.5, oy - 3.5, "0", size=E.S35)
    # размеры: плата, патч, положение питания
    v.dim((0, 0), (0, S), -12, f2(S) + "±0,2", orient="v")         # габариты с отклонениями (замечание 13.11)
    v.dim((0, 0), (S, 0), -10, f2(S) + "±0,2", tpos=0.3)
    # выносной элемент А - патч (4:1)
    dc = v.p(*c(0, -1.2))
    E.detail_circle(sh, dc, 10.0 * k, "А", (x_left + S * k * 0.62, oy + S * k * 0.82))
    detail_patch(sh, (262.0, 212.0), 4.0)
    # вид сбоку
    ys = oy - 24
    sh.rect(x_left, ys - T * k, S * k, T * k)
    sh.dim((x_left + S * k, ys - T * k), (x_left + S * k, ys), 8, f2(T, 1) + "*", orient="v")
    ax_ = x_left + S * k * 0.8
    yb0 = ys - T * k
    sh.line((ax_, yb0 - 13), (ax_, yb0 - 2.5), E.LW_THIN)
    sh.arrow((ax_, yb0 - 1.0), (0, 1), L=3.5, Wd=1.3)
    sh.text(ax_ - 4.5, yb0 - 9, "Б", size=E.S50)
    # вид Б (сторона 2) - земля
    kb = 1.0                                          # вид Б - сплошная земля, масштаб 1:1
    xb, oyb = 347.0, 197.0
    vb = EP.VV(sh, xb, oyb, kb, S, mirror=True)
    E.view_label(sh, xb + S * kb / 2, oyb + S * kb + 9, "Б", scale=E.scale_str(kb))
    k_main, k = k, kb
    vb.rect(0, 0, S, S)
    vb.center((C0, -3), (C0, S + 3))
    vb.center((-3, C0), (S + 3, C0))
    gpts = [vb.p(x, y) for x, y in [(EDGE, EDGE), (S - EDGE, EDGE), (S - EDGE, S - EDGE), (EDGE, S - EDGE)]]
    clears = [(c(0, YF), 2 * RO)] + [((x, y), d + 2 * CLR) for x, y, d in MECH]
    EP.hatch_path(sh, [gpts], [(vb.p(*q), dd / 2 * k) for q, dd in clears], EP.HATCH_CU)
    sh.poly(gpts, E.LW_THIN)
    for q, dd in clears:
        vb.circle(q[0], q[1], dd / 2)
    for x, y, d, pl in holes:
        sh.ax.add_patch(Circle(vb.p(x, y), d / 2 * k, fc="white", ec="none", zorder=1.5))
        vb.circle(x, y, d / 2)
    cc = vb.p(*c(0, YF))
    sh.leader((cc[0] - RO * k * 0.707, cc[1] - RO * k * 0.707), (cc[0] - 2, oyb - 21), "Вырез ⌀%s" % f2(2 * RO),
              ha="right")
    m0 = vb.p(*c(-CORNER, -CORNER))
    r0 = (CORNER_D / 2 + CLR) * k
    sh.leader((m0[0] + r0 * 0.707, m0[1] - r0 * 0.707), (m0[0] - 2, oyb - 31),
              "4 выреза ⌀%s, 1 вырез ⌀%s" % (f2(CORNER_D + 2 * CLR), f2(KEY_D + 2 * CLR)), ha="right")
    k = k_main
    vb.dim((EDGE, 0), (EDGE, S), 0, "", orient="v") if False else None
    # таблицы
    sh.table(25, 108, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], hole_rows(holes), [14, 19, 17, 17, 24],
             h=6.5, title="Таблица отверстий")
    tt = ["Фольга медная 35 мкм; проводящий рисунок - на стороне 1 (патч) и стороне 2 (земля, вид Б)."] + TT_COMMON[:2] + [
        "Проводящий рисунок выполнять по файлам фотошаблонов из папки 01_Gerber_Rezonit\\A_PATCH; размеры на чертеже - "
        "для контроля.",
        TT_COMMON[2] + " Отверстие 6 соединяется только с выступом патча.",
        "Отступ меди стороны 2 от контура платы 0,3 мм; вырезы концентричны отверстиям.",
        "Покрытие открытой меди - иммерсионное золото или горячее лужение.",
        "Паяльную маску и маркировку не наносить.",
        "* Размер для справок.",
        "Остальные ТТ по ОСТ 4ГО.070.014."]
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "02_%s_Плата_патча" % CA)


def sheet_B(pdf, out):
    k = 2.0
    holes = [(x, y, d, False) for x, y, d in MECH]
    holes.sort(key=lambda q: (-q[2], round(q[1], 3), round(q[0], 3)))
    cu = 16 * (OUTER ** 2 - INNER ** 2)
    sh = E.Sheet("A3", title="Плата метаповерхности", code=CB, material="Стеклотекстолит FR4 High Speed, 1,5 мм",
                 scale=E.scale_str(k), mass=("%.3f" % (mass_board(cu, holes) / 1000)).replace(".", ","))
    x_left, y_top = 60.0, 262.0
    oy = y_top - S * k
    v = EP.VV(sh, x_left, oy, k, S)
    board_common(sh, v, holes)
    for o, q in rings():
        po = [v.p(*c(x, y)) for x, y in o]
        pq = [v.p(*c(x, y)) for x, y in q]
        EP.hatch_path(sh, [po, pq], [], EP.HATCH_CU)
        sh.poly(po, E.LW_MAIN)
        sh.poly(pq, E.LW_MAIN)
    hole_numbers(sh, v, holes)
    sh.text(x_left - 3.5, oy - 3.5, "0", size=E.S35)
    v.dim((0, 0), (0, S), -12, f2(S) + "±0,2", orient="v")
    v.dim((0, 0), (S, 0), -10, f2(S) + "±0,2", tpos=0.13)
    p, o2, q2 = G["p"], OUTER / 2, INNER / 2
    # шаг (между центрами двух колонок, по вертикальным осям), наружный и внутренний размер кольца, габарит массива
    x1, x2 = -0.5 * p, -1.5 * p                       # текст размера с допуском выходит влево, подальше от выносок колец
    ytop_ring = 1.5 * p + o2
    sh.dim(v.p(*c(x1, ytop_ring)), v.p(*c(x2, ytop_ring)), (y_top + 8) - v.p(*c(x1, ytop_ring))[1], f2(p) + "±0,05")
    sh.dim(v.p(*c(-1.5 * p - o2, -1.5 * p - o2)), v.p(*c(1.5 * p + o2, -1.5 * p - o2)),
           (oy - 18) - v.p(*c(0, -1.5 * p - o2))[1], f2(4 * p - G["g"]))
    xr = 1.5 * p + o2
    sh.dim(v.p(*c(xr, -1.5 * p)), v.p(*c(xr, -0.5 * p)), (x_left + S * k + 10) - v.p(*c(xr, 0))[0], f2(p) + "±0,05", orient="v")
    sh.dim(v.p(*c(xr, -1.5 * p - o2)), v.p(*c(xr, 1.5 * p + o2)), (x_left + S * k + 22) - v.p(*c(xr, 0))[0],
           f2(4 * p - G["g"]), orient="v")
    # кольцо: наружный и внутренний квадрат - выносками со знаком квадрата (ГОСТ 2.307)
    t1 = v.p(*c(1.5 * p - o2 * 0.3, 1.5 * p + o2))
    sh.leader(t1, (t1[0] + 14, y_top + 17), "16 колец □" + f2(OUTER))
    t2 = v.p(*c(1.5 * p + q2 * 0.3, 1.5 * p + q2))
    sh.leader(t2, (t2[0] + 14, y_top + 8), "□" + f2(INNER))
    # вид сбоку
    ys = oy - 30
    sh.rect(x_left, ys - T * k, S * k, T * k)
    sh.dim((x_left + S * k, ys - T * k), (x_left + S * k, ys), 8, f2(T, 1) + "*", orient="v")
    sh.table(25, 102, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], hole_rows(holes), [14, 19, 17, 17, 24],
             h=6.5, title="Таблица отверстий")
    tt = ["Фольга медная 35 мкм; проводящий рисунок - на стороне 1, сторона 2 без меди."] + TT_COMMON[:2] + [
        "Проводящий рисунок выполнять по файлам фотошаблонов из папки 01_Gerber_Rezonit\\B_META; размеры на чертеже - "
        "для контроля.",
        TT_COMMON[2],
        "Кольца расположить симметрично относительно центра платы.",
        "Покрытие открытой меди - иммерсионное золото или горячее лужение.",
        "Паяльную маску и маркировку не наносить.",
        "* Размер для справок.",
        "Остальные ТТ по ОСТ 4ГО.070.014."]
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "03_%s_Плата_метаповерхности" % CB)


def detail_feed(sh, ctr, k):
    """Выносной элемент Б (разрез А-А у питания): платы, медь, отверстие, соединитель. x в ±9 мм, z от -3,5."""
    X = lambda x: ctr[0] + k * x
    Z = lambda z: ctr[1] + k * z
    XL, XR = -9.0, 9.0
    E.view_label(sh, ctr[0], Z(H) + 12, "Б", scale=E.scale_str(k))
    zA0, zA1, zB0, zB1 = TCU, TCU + T, 2 * TCU + T, 2 * TCU + 2 * T
    for za, zb, hole in ((zA0, zA1, True), (zB0, zB1, False)):
        segs = [(XL, -PIN_HOLE / 2), (PIN_HOLE / 2, XR)] if hole else [(XL, XR)]
        for a, b in segs:
            sh.poly([(X(a), Z(za)), (X(b), Z(za)), (X(b), Z(zb)), (X(a), Z(zb))], E.LW_MAIN, hatch=EP.HATCH_FR4)
    cw = TCU * k * 4                                      # медь 35 мкм - утолщённой линией (условно)
    for a, b in ((XL, -RO), (RO, XR)):
        sh.rect(X(a), Z(0) - cw, (b - a) * k, cw)
    sh.rect(X(-G["wF"] / 2), Z(zA1), G["wF"] * k, cw)
    for i in (1, 2):
        xcn = (i - 1.5) * G["p"]
        a, b = max(XL, xcn - OUTER / 2), min(XR, xcn + OUTER / 2)
        sh.rect(X(a), Z(zB1), (b - a) * k, cw)
    # соединитель (упрощённо): фланец и часть корпуса, жила до верха выступа
    FL, FT = 12.7, 1.6
    sh.ax.add_patch(Rectangle((X(-FL / 2), Z(-FT) - cw), FL * k, FT * k, fc="white", ec="none", zorder=2.6))
    sh.rect(X(-FL / 2), Z(-FT) - cw, FL * k, FT * k)
    sh.line((X(-3.2), Z(-FT) - cw), (X(-3.2), Z(-3.5) - cw))
    sh.line((X(3.2), Z(-FT) - cw), (X(3.2), Z(-3.5) - cw))
    sh.rect(X(-0.635), Z(-3.5) - cw, 1.27 * k, (zA1 + 3.5) * k + 2 * cw)
    for xx in (XL, XR):                                   # линии обрыва
        sh.line((X(xx), Z(-0.6)), (X(xx), Z(H + 0.6)), E.LW_THIN)
    sh.center((X(0), Z(-4.5)), (X(0), Z(H + 1.5)))
    sh.dim((X(XR), Z(zA0)), (X(XR), Z(zA1)), 10, f2(T, 1) + "*", orient="v")       # на СБ - справочные
    sh.dim((X(XL), Z(zB0)), (X(XL), Z(zB1)), -10, f2(T, 1) + "*", orient="v")
    sh.dim((X(-RO), Z(0) - cw), (X(RO), Z(0) - cw), -(3.5 * k + 14), "⌀" + f2(2 * RO) + "*")
    sh.leader((X(-0.635) - 0.2, Z(zA0 + T * 0.75)), (X(-5.0), Z(H) + 7), "⌀" + f2(PIN_HOLE) + "*", ha="right")


def sheet_SB(pdf, out):
    k = 2.0
    sh = E.Sheet("A3", title="Антенна микрополосковая\nСборочный чертёж", code=ANT + "СБ", scale=E.scale_str(k), mass="")
    # ---- разрез А-А: плоскость y = YF (через жилу), взгляд в сторону +y
    xc, z0 = 120.0, 222.0
    X = lambda x: xc + k * x
    Z = lambda z: z0 + k * z
    zA0, zA1 = TCU, TCU + T
    zB0, zB1 = 2 * TCU + T, 2 * TCU + 2 * T
    for za, zb, holes in ((zA0, zA1, [(0, PIN_HOLE)]), (zB0, zB1, [])):
        segs = [(-S / 2, S / 2)]
        for hx, hd in holes:
            segs = [(a, hx - hd / 2) for a, b in segs if a < hx - hd / 2] + [(hx + hd / 2, b) for a, b in segs if b > hx + hd / 2]
        for a, b in segs:
            sh.poly([(X(a), Z(za)), (X(b), Z(za)), (X(b), Z(zb)), (X(a), Z(zb))], E.LW_MAIN, hatch=EP.HATCH_FR4)
    # медь: земля (с вырезом), выступ патча, кольца ряда, пересекаемого плоскостью
    cu_w = 0.9
    for a, b in ((-S / 2 + EDGE, -RO), (RO, S / 2 - EDGE)):
        sh.rect(X(a), Z(0) - cu_w / 2, (b - a) * k, cu_w, lw=E.LW_MAIN)
    sh.rect(X(-G["wF"] / 2), Z(zA1), G["wF"] * k, cu_w, lw=E.LW_MAIN)
    yrow = [j for j in range(4) if abs(YF - (j - 1.5) * G["p"]) <= OUTER / 2][0]
    inner_hit = abs(YF - (yrow - 1.5) * G["p"]) <= INNER / 2
    for i in range(4):
        xcn = (i - 1.5) * G["p"]
        parts = [(xcn - OUTER / 2, xcn - INNER / 2), (xcn + INNER / 2, xcn + OUTER / 2)] if inner_hit else \
            [(xcn - OUTER / 2, xcn + OUTER / 2)]
        for a, b in parts:
            sh.rect(X(a), Z(zB1), (b - a) * k, cu_w, lw=E.LW_MAIN)
    # соединитель SMA (упрощённо)
    FL, FT, BW, BL = 12.7, 1.6, 6.35, 7.2
    sh.ax.add_patch(Rectangle((X(-FL / 2), Z(-FT) - cu_w), FL * k, FT * k, fc="white", ec="none", zorder=2.6))
    for p0, p1 in (((-FL / 2, -FT), (FL / 2, -FT)), ((-FL / 2, -FT), (-FL / 2, 0)), ((FL / 2, -FT), (FL / 2, 0))):
        sh.line((X(p0[0]), Z(p0[1]) - cu_w / 2), (X(p1[0]), Z(p1[1]) - cu_w / 2))
    sh.rect(X(-BW / 2), Z(-FT - BL) - cu_w / 2, BW * k, BL * k)
    for dz in (1.5, 3.0, 4.5, 6.0):
        sh.line((X(-BW / 2), Z(-FT - dz) - cu_w / 2), (X(BW / 2), Z(-FT - dz) - cu_w / 2), E.LW_THIN, track=False)
    sh.rect(X(-0.635), Z(0), 1.27 * k, (zA1 + TCU) * k)
    sh.center((X(0), Z(-FT - BL - 3)), (X(0), Z(H + 3)))
    E.view_label(sh, xc, Z(H) + 22, "А–А")
    sh.dim((X(S / 2), Z(0)), (X(S / 2), Z(H)), 16, f2(H, 2) + "*", orient="v")
    E.detail_circle(sh, (X(0), Z(0.5)), 9.0, "Б", (X(14), Z(H) + 14))
    detail_feed(sh, (322.0, 150.0), 5.0)
    sh.dim((X(-S / 2), Z(0)), (X(S / 2), Z(0)), -26, f2(S) + "*", tpos=0.35)
    # позиции
    L = X(-S / 2) - 16
    R = X(S / 2) + 36
    EP.pos(sh, (X(-18), Z(zA0 + T * 0.5)), (L, Z(-8)), 1, left=True)
    EP.pos(sh, (X(-20), Z(zB0 + T * 0.5)), (L, Z(H + 7)), 2, left=True)
    EP.pos(sh, (X(BW / 2 - 1), Z(-FT - 5.0)), (R, Z(-12)), 3)
    # ---- вид сверху
    yc = 110.0
    Xp = lambda x: xc + k * x
    Yp = lambda y: yc + k * y
    sh.rect(Xp(-S / 2), Yp(-S / 2), S * k, S * k)
    sh.center((Xp(-S / 2 - 4), Yp(0)), (Xp(S / 2 + 4), Yp(0)))
    sh.center((Xp(0), Yp(-S / 2 - 4)), (Xp(0), Yp(S / 2 + 4)))
    for o, q in rings():
        sh.poly([(Xp(x), Yp(y)) for x, y in o], E.LW_MAIN)
        sh.poly([(Xp(x), Yp(y)) for x, y in q], E.LW_MAIN)
    sh.poly([(Xp(x), Yp(y)) for x, y in patch_union()], E.LW_THIN, ls=E.LS_HIDDEN)
    sh.poly([(Xp(x), Yp(y)) for x, y in slot_poly()], E.LW_THIN, ls=E.LS_HIDDEN)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sh.circle((Xp(sx * CORNER), Yp(sy * CORNER)), 4.5 / 2 * k)
    sh.circle((Xp(KEY[0]), Yp(KEY[1])), KEY_D / 2 * k)
    cutmark(sh, (Xp(-S / 2) - 12, Yp(YF)), (1, 0), "А", (0, 1))
    cutmark(sh, (Xp(S / 2) + 12, Yp(YF)), (-1, 0), "А", (0, 1))
    sh.dim((Xp(-S / 2), Yp(-S / 2)), (Xp(S / 2), Yp(-S / 2)), -9, f2(S) + "*", tpos=0.35)
    sh.dim((Xp(0), Yp(0)), (Xp(0), Yp(YF)), -40 - (Xp(0) - Xp(-S / 2)) + 40, f2(-YF) + "*", orient="v") if False else None
    sh.leader((Xp(KEY[0]) - 0.8, Yp(KEY[1]) + 0.8), (Xp(-S / 2) + 4, Yp(S / 2) + 10), "Ключ ⌀%s" % f2(KEY_D), ha="left")
    EP.pos(sh, (Xp(CORNER) + 1.6, Yp(CORNER) + 1.6), (Xp(S / 2) + 14, Yp(S / 2) + 4), 4)
    EP.pos(sh, (Xp(CORNER) + 1.6, Yp(-CORNER) - 1.6), (Xp(S / 2) + 14, Yp(-S / 2) - 2), 5)
    sh.table(246, 287, ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], [
        ["", "", "Документация", "", ""],
        ["", ANT + "СБ", "Сборочный чертёж", "", ""],
        ["", "", "Детали", "", ""],
        ["1", CA, "Плата патча", "1", ""],
        ["2", CB, "Плата метаповерхности", "1", ""],
        ["", "", "Прочие изделия", "", ""],
        ["3", "", "Соединитель коаксиальный типа SMA", "1", "см. п. 1"],
        ["4", "", "Винт М2,5×8 полиамидный", "4", ""],
        ["5", "", "Гайка М2,5 полиамидная", "4", ""],
        ["", "", "Материалы", "", ""],
        ["6", "", "Припой ПОС 61 ГОСТ 21931-76", "", "по потребности"]], [10, 42, 72, 10, 30], h=6.5)
    tt = ["Соединитель поз. 3 - розетка SMA на плату, фланец 12,7×12,7 с 4 отверстиями, жила ⌀1,27, изолятор заподлицо с плоскостью фланца (без выступа). Фланец соединителя поз. 3 припаять к меди стороны 2 платы поз. 1 (земля) припоем поз. 6; жилу пропустить "
          "через отверстие 6 платы поз. 1 и припаять к выступу патча со стороны 1.",
          "Жилу и припой над выступом патча сточить заподлицо с медью; зазор между платами поз. 1 и 2 после стяжки - не более 0,1 мм.",
          "Плату поз. 2 уложить на плату поз. 1 кольцами вверх, совместив контуры, крепёжные и ключевые отверстия ⌀%s обеих плат (по оправке ⌀1,5)." % f2(KEY_D),
          "Пакет стянуть винтами поз. 4 с гайками поз. 5.",
          "* Размеры для справок."]
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "01_%sСБ_Антенна" % ANT)


# =================================================================== наглядный лист
def simple_sheet(out, chars):
    head = "Антенна 5 ГГц с круговой поляризацией и метаповерхностью %s" % ANT
    foot = ("Размеры в мм. Полная КД - %s (сборочный чертёж), платы %s, %s (03_Чертежи). "
            "Файлы для завода - 01_Gerber_Rezonit." % (ANT + "СБ", CA, CB))
    sm = SI.Simple(head, 1)
    fig, ax = sm.new_sheet(1, "Из чего состоит и как собрать", foot)
    FR, FRe = SI.COLORS["FR4"]
    CU, CUe = SI.COLORS["медь"]
    # плата Б (кольца) - вид сверху, слева
    v1 = SI.View(70, 185, 1.6)
    SI.fill(ax, v1.pts([(-S / 2, -S / 2), (S / 2, -S / 2), (S / 2, S / 2), (-S / 2, S / 2)]), FR, FRe, z=2)
    for o, q in rings():
        SI.fill(ax, v1.pts(o), CU, CUe, z=3)
        SI.fill(ax, v1.pts(q), FR, CUe, z=4)
    for x, y, d in [(sx * CORNER, sy * CORNER, CORNER_D) for sx in (-1, 1) for sy in (-1, 1)] + [(0, KEY[1], KEY_D)]:
        ax.add_patch(Circle(v1.p(x, y), d / 2 * v1.k, fc="white", ec="k", lw=0.5, zorder=5))
    SI.txt(ax, 70, 236, "Плата 2 (верхняя): 16 медных колец", fs=9, ha="center")
    SI.hdim(ax, v1.p(-1.5 * G["p"], 0)[0], v1.p(-0.5 * G["p"], 0)[0], v1.p(0, -S / 2)[1] - 6, "шаг " + SI.fm(G["p"], 2))
    SI.lead(ax, v1.p(1.5 * G["p"] + OUTER / 2 - G["s"] / 2, -1.5 * G["p"]), (92, 127),
            "кольцо %s / %s, ширина %s" % (SI.fm(OUTER, 2), SI.fm(INNER, 2), SI.fm(G["s"], 2)), fs=7)
    # плата А (патч) - вид сверху, справа от неё
    v2 = SI.View(185, 185, 1.6)
    SI.fill(ax, v2.pts([(-S / 2, -S / 2), (S / 2, -S / 2), (S / 2, S / 2), (-S / 2, S / 2)]), FR, FRe, z=2)
    SI.fill(ax, v2.pts(patch_union()), CU, CUe, z=3)
    SI.fill(ax, v2.pts(slot_poly()), FR, CUe, z=4)
    ax.add_patch(Circle(v2.p(0, YF), PIN_HOLE / 2 * v2.k, fc="white", ec="k", lw=0.5, zorder=5))
    for x, y, d in [(sx * CORNER, sy * CORNER, CORNER_D) for sx in (-1, 1) for sy in (-1, 1)] + [(0, KEY[1], KEY_D)]:
        ax.add_patch(Circle(v2.p(x, y), d / 2 * v2.k, fc="white", ec="k", lw=0.5, zorder=5))
    SI.txt(ax, 185, 236, "Плата 1 (нижняя): патч сверху, земля снизу", fs=9, ha="center")
    SI.lead(ax, v2.p(h - 1, h - 3), (226, 212), "патч %s, срезы %s" % (SI.fm(G["Lp"], 2), SI.fm(G["c"], 2)), fs=7)
    SI.lead(ax, v2.p(0.3, -0.3), (224, 200), "паз %s × %s" % (SI.fm(G["ls"], 2), SI.fm(G["ws"], 2)), fs=7)
    SI.lead(ax, v2.p(0, YF), (224, 168), "жила SMA (питание)", fs=7)
    SI.lead(ax, v2.p(0, KEY[1]), (194, 219), "ключ", fs=7)
    # разрез пакета
    v3 = SI.View(128, 78, 2.2)
    for za, zb, fc, ec in ((TCU, TCU + T, FR, FRe), (2 * TCU + T, H, FR, FRe)):
        SI.fill(ax, v3.pts([(-S / 2, za), (S / 2, za), (S / 2, zb), (-S / 2, zb)]), fc, ec, z=2)
    SI.fill(ax, v3.pts([(-S / 2 + EDGE, -0.2), (S / 2 - EDGE, -0.2), (S / 2 - EDGE, TCU), (-S / 2 + EDGE, TCU)]), CU, CUe, z=3)
    SI.fill(ax, v3.pts([(-h, TCU + T), (h, TCU + T), (h, TCU + T + 0.25), (-h, TCU + T + 0.25)]), CU, CUe, z=3)
    for i in range(4):
        x0 = (i - 1.5) * G["p"]
        SI.fill(ax, v3.pts([(x0 - OUTER / 2, H), (x0 + OUTER / 2, H), (x0 + OUTER / 2, H + 0.25), (x0 - OUTER / 2, H + 0.25)]),
                CU, CUe, z=3)
    SI.fill(ax, v3.pts([(-0.64, -8), (0.64, -8), (0.64, TCU + T), (-0.64, TCU + T)]), CU, CUe, z=4)
    SI.fill(ax, v3.pts([(-6.35, -1.6), (6.35, -1.6), (6.35, -0.2), (-6.35, -0.2)]), *SI.COLORS["латунь"], z=3)
    SI.fill(ax, v3.pts([(-3.2, -8.8), (3.2, -8.8), (3.2, -1.6), (-3.2, -1.6)]), *SI.COLORS["латунь"], z=3)
    SI.txt(ax, 128, 104, "Разрез пакета (по высоте растянуто)", fs=9, ha="center")
    SI.lead(ax, v3.p(20, H + 0.1), (205, 96), "плата 2, FR4 1,5", fs=7)
    SI.lead(ax, v3.p(22, TCU + T * 0.5), (205, 84), "плата 1, FR4 1,5", fs=7)
    SI.lead(ax, v3.p(25, 0), (205, 72), "земля", fs=7)
    SI.lead(ax, v3.p(3.2, -5), (160, 50), "соединитель SMA", fs=7)
    SI.vdim(ax, v3.p(0, 0)[1], v3.p(0, H)[1], v3.p(-S / 2, 0)[0] - 6, SI.fm(H, 2))
    # правая колонка: состав, сборка, характеристики
    tx = 262
    rows = [["№", "Что", "Из чего", "Шт."], ["1", "Плата патча", "FR4 High Speed 1,5", "1"],
            ["2", "Плата колец", "FR4 High Speed 1,5", "1"], ["3", "Соединитель SMA", "розетка, фланец", "1"],
            ["4", "Винт М2,5×8", "полиамид", "4"], ["5", "Гайка М2,5", "полиамид", "4"]]
    yb = SI.table(ax, tx, 268, [7, 42, 38, 9], rows, fs=7.0, aligns=["center", "left", "left", "center"])
    yb = SI.block(ax, tx, yb - 3, [
        "Фланец SMA припаять к земле платы 1 снизу.",
        "Жилу SMA пропустить через отверстие и припаять к выступу патча сверху; лишнее срезать заподлицо.",
        "Положить плату 2 кольцами вверх, совместить ключевые отверстия.",
        "Стянуть 4 полиамидными винтами М2,5 с гайками.",
        "Зазор между платами - не более 0,1 мм (жилу и припой над выступом сточить заподлицо)."], 140, fs=7.5,
        title="Как собрать", tfs=8.5, num="1.")
    yb = SI.block(ax, tx, yb - 3, chars, 140, fs=7.5, title="Главные характеристики (расчёт)", tfs=8.5, num="-")
    SI.swatch_grid(ax, tx, yb - 4, [(CU, CUe, "медь"), (FR, FRe, "FR4"), (SI.COLORS["латунь"][0], SI.COLORS["латунь"][1],
                                                                          "соединитель")], ncol=3, colw=40)
    bad = SI.check(fig, ax, "наглядный")
    with PdfPages(out / "Наглядный_чертёж.pdf") as pdf:
        sm.save(pdf, fig, out / "Наглядный_лист1.png")
    return bad


# =================================================================== 04 характеристики
def characteristics(rd):
    z = np.load(W / "ms" / "final3_fine.npz")
    f, v, fp, ar = z["f"], z["vswr"], z["fp"], z["ar"]
    kk = 10 ** (-ar / 20)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
    for x in ax:
        x.axvspan(4.9, 5.1, color="0.9")
        x.grid(alpha=.3)
        x.set_xlim(4.6, 5.6)
        x.set_xlabel("Частота, ГГц")
    ax[0].plot(f, v, "k-", lw=1.8)
    ax[0].axhline(1.5, c="gray", ls=":")
    ax[0].set_ylim(1, 3)
    ax[0].set(ylabel="КСВН", title="КСВН (серая полоса — 4,9–5,1 ГГц)")
    ax[1].plot(fp, kk, "k-", lw=1.8)
    ax[1].axhline(0.7, c="gray", ls=":")
    for x in (4.9, 5.0, 5.1, 5.2, 5.3):
        y = np.interp(x, fp, kk)
        ax[1].plot(x, y, "ko", mfc="w")
        ax[1].annotate(("%.2f" % y).replace(".", ","), (x, y), textcoords="offset points", xytext=(0, 7), ha="center",
                       fontsize=9)
    ax[1].set_ylim(0, 1.05)
    ax[1].set(ylabel="Коэффициент эллиптичности", title="Коэффициент эллиптичности на оси (θ = 0)")
    plt.tight_layout()
    plt.savefig(rd / "КСВН_и_эллиптичность.png", dpi=130)
    plt.close()
    shutil.copy(W / "ms" / "Эллиптичность_по_углу.png", rd / "Эллиптичность_по_углу.png")
    shutil.copy(W / "ms" / "ДН_норм_новая.png", rd / "ДН_нормированные.png")
    ff = json.load(open(W / "ms" / "ff_final3.json"))
    rows = []
    for key in ("4.9", "5", "5.1", "5.2", "5.3"):
        d = ff[key]
        g = d["R"][0]
        rows.append((float(key), 10 * np.log10(g), d["rad"], d["tot"], np.interp(float(key), fp, kk),
                     np.interp(float(key), f, v)))
    return rows


# =================================================================== главная
def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    gd, cd, dd, rd = (OUT / n for n in ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики"))
    for d in (cd, dd, rd):
        d.mkdir(parents=True)
    make_gerber(gd)
    # CST
    src = W / "pkg"
    pname = "Antenna_5GHz_CP_metasurface"
    shutil.copy2(src / (pname + ".cst"), cd / (pname + ".cst"))
    shutil.copytree(src / pname, cd / pname, ignore=shutil.ignore_patterns("*.lok", "Temp"))
    make_bas(cd / pname, cd / (pname + "_build_CST2024.bas"),
             "Patch 5 GHz RHCP, truncated corners + slot + feed tab, 4x4 ring metasurface, 2 x FR4 1.5 mm (%s)" % ANT_A)
    bp = cd / (pname + "_build_CST2024.bas")
    bp.write_text(bp.read_text(encoding="ascii").replace(
        "(materials, boards, patch with U-slots, feed line, pin, port, monitors, mesh, solver settings).",
        "(materials, two boards, patch with slot and feed tab, ring metasurface, coax, port, monitors, mesh, solver)."),
        encoding="ascii")
    rows = characteristics(rd)
    # ЕСКД
    bad = []
    with PdfPages(dd / ("Чертежи_ЕСКД_%s.pdf" % ANT)) as pdf:
        bad += sheet_SB(pdf, dd)
        bad += sheet_A(pdf, dd)
        bad += sheet_B(pdf, dd)
    chars = ["КСВН ≤ 1,33 в 4,9–5,1 ГГц, ≤ 1,47 в 4,9–5,3 ГГц",
             "Круговая поляризация правая; коэф. эллиптичности на оси 0,71 / 0,99 / 0,72 на 4,9 / 5,0 / 5,1 ГГц",
             "Усиление на оси %s…%s дБи, КПД %s…%s" % (SI.fm(min(r[1] for r in rows[:3]), 1), SI.fm(max(r[1] for r in rows[:3]), 1),
                                                        SI.fm(min(r[3] for r in rows[:3]), 2), SI.fm(max(r[3] for r in rows[:3]), 2)),
             "Ширина луча по −3 дБ 74–79° (4,9–5,1 ГГц)", "Размер 60 × 60 × %s мм" % SI.fm(H, 2)]
    bad_s = simple_sheet(dd, chars)
    (dd / "README.txt").write_text("\n".join([
        "Чертежи - %s" % NAME, "",
        "ЕСКД (рамка ГОСТ 2.301, А3, основная надпись ГОСТ 2.104 ф.1, шрифт ГОСТ 2.304 тип Б, масштаб 2:1 по ГОСТ 2.302,",
        "штриховка ГОСТ 2.306: медь - 45°, стеклотекстолит - в клетку; платы по ГОСТ 2.417):",
        "  01_%sСБ_Антенна - сборочный чертёж (разрез через жилу, вид сверху, таблица состава)" % ANT,
        "  02_%s_Плата_патча - плата 1 (патч сверху, земля снизу)" % CA,
        "  03_%s_Плата_метаповерхности - плата 2 (16 колец сверху)" % CB,
        "  Чертежи_ЕСКД_%s.pdf - все листы; PNG и DXF каждого листа (мм листа)." % ANT, "",
        "Наглядный чертёж (не ГОСТ): Наглядный_чертёж.pdf, Наглядный_лист1.png.", "",
        "Источник размеров - файлы фотошаблонов 01_Gerber_Rezonit. Графы «Разраб.», «Пров.» и т.д. не заполнены;",
        "код организации МГТУ условный. Соединитель SMA и крепёж показаны упрощённо (покупные изделия).",
        "Масса плат - по плотности FR4 1,85 г/см³; масса антенны не указана (масса SMA неизвестна)."]) + "\n", encoding="utf-8")
    # паспорт
    tbl = "\n".join("  %4.1f ГГц   КСВН %4.2f   коэф. эллипт. %4.2f   КУ на оси %4.1f дБи   КПД излуч. %4.2f, полный %4.2f"
                    % (r[0], r[5], r[4], r[1], r[2], r[3]) for r in rows).replace(".", ",").replace("коэф, эллипт,", "коэф. эллипт.").replace("КПД излуч,", "КПД излуч.")
    (OUT / "ПАСПОРТ.txt").write_text("""ПАСПОРТ
%s  -  Антенна микрополосковая 5 ГГц с круговой поляризацией и метаповерхностью
Папка: %s

1. Назначение
Приёмо-передающая антенна диапазона 4,9-5,1 ГГц с правой круговой поляризацией, одно коаксиальное питание (SMA).

2. Характеристики (расчёт CST, временная область, мелкая сетка; материал FR4 High Speed Резонит eps 3,9, tg 0,008)
  КСВН <= 1,47 в 4,9-5,3 ГГц; КСВН <= 1,5 в 4,83-5,31 ГГц.
  Коэффициент эллиптичности на оси >= 0,7 в 4,90-5,11 ГГц (0,71 / 0,99 / 0,72 на 4,9 / 5,0 / 5,1 ГГц).
  По углу: на 5,0 ГГц ≈ 0,8 и выше во всём конусе ±30°; на 4,9 и 5,1 ГГц в конусе ±30° до 0,56 и 0,62 (график).
  Ширина ДН по -3 дБ 74-79° в 4,9-5,1 ГГц (72-80° в 4,9-5,3 ГГц), максимум на оси.
%s

3. Состав (снизу вверх)
  Плата 1 %s - FR4 1,5 мм: снизу земля 60 x 60 (вырез ⌀4,1 под SMA), сверху патч %s мм со срезами двух углов %s мм,
    пазом %s x %s мм по другой диагонали (в центре) и выступом питания %s x %s мм; отверстие питания ⌀1,5 (металл.)
    в точке (0; %s) от центра.
  Плата 2 %s - FR4 1,5 мм: сверху 16 квадратных колец 4 x 4, шаг %s мм, кольцо %s / %s мм (ширина %s мм), снизу без меди.
  Соединитель SMA: розетка на плату, фланец 12,7 x 12,7 (4 отв.), жила ⌀1,27, изолятор заподлицо с фланцем;
  4 винта М2,5x8 и 4 гайки М2,5 (полиамид). Общая высота пакета %s мм.

4. Сборка
  1) Фланец SMA припаять к земле платы 1 снизу. 2) Жилу пропустить через отверстие питания и припаять к выступу патча,
  сточить жилу и припой заподлицо с медью. 3) Плату 2 положить сверху кольцами вверх, совместив контуры и отверстия (ключ ⌀1,6 -
  по оправке ⌀1,5). 4) Стянуть полиамидными винтами М2,5 с гайками; зазор между платами не более 0,1 мм. Металлический
  крепёж не применять.

5. Замечания
  - Запас по эллиптичности на 4,9 ГГц мал (0,71 при требовании 0,7); разброс eps FR4 (±0,1) сдвигает полосу примерно на
    ±65 МГц - на первой партии проверить измерением. Допуски в расчёте не оценивались.
  - Крепёжные и ключевое отверстия (±26 мм от центра) в модели CST не учтены: удалены от колец более чем на 10 мм.
  - Для левой круговой поляризации - зеркально отразить рисунок платы 1 (срезы и паз); плата 2 симметрична.
  - В модели: зазор между платами нулевой (влияние зазора до 0,1 мм не рассчитывалось), медь земли - до края платы
    (в фотошаблонах отступ 0,3 мм, влияние пренебрежимо).
  - Конструкция по идее: Ta S. X., Park I., Low-Profile Broadband CP Patch Antenna Using Metasurface, IEEE TAP, 2015,
    с кольцевой метаповерхностью, пазом и выступом питания (схема заказчика).

6. Файлы
  01_Gerber_Rezonit - фотошаблоны и сверловка (A_PATCH, B_META), ЗАКАЗ_README.txt.
  02_CST - проект CST 2026 с результатами; *_build_CST2024.bas - макрос, строящий модель с нуля в CST 2024.
  03_Чертежи - ЕСКД (%sСБ, %s, %s) и наглядный чертёж.
  04_Характеристики - КСВН и эллиптичность по частоте, эллиптичность по углу, нормированные ДН.
""" % (ANT, NAME, tbl, CA, f2(G["Lp"]), f2(G["c"]), f2(G["ls"]), f2(G["ws"]), f2(G["wF"]), f2(G["wl"]), f2(YF), CB,
       f2(G["p"]), f2(OUTER), f2(INNER), f2(G["s"]), f2(H), ANT, CA, CB), encoding="utf-8")
    print("\n".join(EP.LOG))
    print("наглядный: наездов", bad_s)
    print("->", OUT)


if __name__ == "__main__":
    main()
