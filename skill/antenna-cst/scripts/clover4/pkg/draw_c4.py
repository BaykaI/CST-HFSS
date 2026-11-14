# -*- coding: utf-8 -*-
"""Чертежи пакета clover4: ЕСКД (СБ антенны, плата печатная 2 листа) и наглядный лист. Вызов: make_all(out, bd, res, ANT, BRD)."""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages              # noqa: E402
from matplotlib.patches import Circle, PathPatch                  # noqa: E402
from matplotlib.path import Path as MPath                         # noqa: E402
from shapely.geometry import Point, box                           # noqa: E402

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\gost_redo\patch24")
import eskd as E                                                   # noqa: E402
import eskd_patch24 as EP                                          # noqa: E402
import simple as SI                                                # noqa: E402
import geom_c4 as G                                                # noqa: E402

LOG = EP.LOG
MMCX = "Соединитель коаксиальный типа MMCX (розетка) Molex 73415-2061"


def f2(v, nd=2):
    return EP.f2(v, nd)


def geom_patch(sh, g, tf, hatch="////", lw=E.LW_MAIN, fc="none", z=1):
    """shapely (Multi)Polygon -> PathPatch на листе; tf(x, y) -> мм листа."""
    for p in getattr(g, "geoms", [g]):
        verts, codes = [], []
        for ring in [p.exterior] + list(p.interiors):
            a = [tf(x, y) for x, y in np.array(ring.coords)]
            verts += a
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(a) - 2) + [MPath.CLOSEPOLY]
        sh.ax.add_patch(PathPatch(MPath(verts, codes), fc=fc, ec="k", hatch=hatch, lw=lw * E.PT, zorder=z))


def cutmark(sh, p, d, letter, arrow_dir):
    """Как E.cutmark (штрих 8 мм, стрелка в 2 мм от внешнего конца), но буква чуть дальше от хвоста стрелки."""
    p, d, a = np.array(p, float), np.array(d, float), np.array(arrow_dir, float)
    sh.line(tuple(p), tuple(p + d * 8), 1.0)
    q = p + d * 2.0
    sh.line(tuple(q - a * 9), tuple(q), E.LW_THIN)
    sh.arrow(tuple(q), a, L=3.5, Wd=1.3)
    sh.text(*(q - a * 14.5), letter, size=E.S50)


def label_pos(g, cx, cy):
    """Место для подписи антенны: точка на расстоянии 28-40 мм от центра, дальняя от меди, внутри ячейки."""
    best, bp = -1, (cx, cy - 30)
    for r in (40, 34, 28):
        for a in np.radians(np.arange(0, 360, 15)):
            x, y = cx + r * np.cos(a), cy + r * np.sin(a)
            if abs(x - cx) > 42 or abs(y - cy) > 42:
                continue
            d = box(x - 5, y - 3, x + 5, y + 3).distance(g)
            if d > best + 0.5:
                best, bp = d, (x, y)
    return bp


def mm(x):
    return E.num(round(x, 2))


# =============================================================== плата, лист 1 (A2, 1:1): сторона 1 и вид Б
def sheet_board1(pdf, out, bd, BRD):
    S = G.S
    holes = [(x, y, G.MOUNT_D, False) for x, y in G.MOUNT] + [(bd["c"][k][0], bd["c"][k][1], G.VIA_D, True) for k in (1, 2, 3, 4)]
    cu = sum(g.area for g in bd["top"] + bd["bot"] + bd["cpad"])
    mass = bd["mass"]
    sh = E.Sheet("A2", title="Плата печатная", code=BRD, material="Стеклотекстолит FR4, 1,5 мм", scale="1:1",
                 mass=E.num(round(mass, 3)), sheet="1", sheets="2")
    ox1, oy = 52.0, 175.0
    ox2 = 300.0
    t1 = lambda x, y: (ox1 + x, oy + y)
    t2 = lambda x, y: (ox2 + (S - x), oy + y)               # вид Б - со стороны 2, зеркально
    for tf, lay in ((t1, "top"), (t2, "bot")):
        sh.rect(*tf(0, 0) if tf is t1 else tf(S, 0), S, S)
        for g in bd[lay]:
            geom_patch(sh, g, tf)
        if lay == "bot":
            for g in bd["cpad"]:
                geom_patch(sh, g, tf)
        sh.line(tf(S / 2, -3), tf(S / 2, S + 3), E.LW_THIN)
        sh.line(tf(-3, S / 2), tf(S + 3, S / 2), E.LW_THIN)
        for x, y, d, pl in holes:
            sh.ax.add_patch(Circle(tf(x, y), d / 2, fc="white", ec="none", zorder=1.5))
            sh.circle(tf(x, y), d / 2)
    # обозначения антенн - в свободном от меди месте ячейки
    for i, k in enumerate((1, 2, 3, 4)):
        for tf, lay in ((t1, "top"), (t2, "bot")):
            x, y = label_pos(bd[lay][i], *bd["c"][k])
            t = sh.text(*tf(x, y), G.NAMES[k], size=E.S50)
            EP.white(t, 0.4)
    # размеры (вид со стороны 1)
    sh.text(ox1 - 3.5, oy - 3.5, "0", size=E.S35)
    sh.dim(t1(0, 0), t1(S, 0), -14, "200±0,2", tpos=0.72)          # габариты с отклонениями по ТТ (замечание 13.11)
    sh.dim(t1(0, 0), t1(0, S), -16, "200±0,2", orient="v")
    sh.dim(t1(0, 0), t1(50, 0), -7, "50")
    sh.dim(t1(0, 0), t1(0, 50), -9, "50", orient="v")
    sh.dim(t1(S, 0), t1(S, 150), 9, "150", orient="v")
    sh.dim(t1(0, S), t1(150, S), 8, "150")
    E.view_label(sh, ox1 + S / 2, oy + S + 20, "Сторона 1")
    E.view_label(sh, ox2 + S / 2, oy + S + 20, "Б")
    # стрелка взгляда Б на виде сбоку
    ys = oy - 34
    sh.rect(ox1, ys - G.T, S, G.T, hatch=None)
    sh.dim((ox1 + S, ys - G.T), (ox1 + S, ys), 9, "1,5*", orient="v")
    ax_ = ox1 + S * 0.75
    sh.line((ax_, ys - G.T - 13), (ax_, ys - G.T - 2.5), E.LW_THIN)
    sh.arrow((ax_, ys - G.T - 1.0), (0, 1), L=3.5, Wd=1.3)
    sh.text(ax_ - 5, ys - G.T - 9, "Б", size=E.S50)
    # выносные элементы на листе 2
    for k, let, tf in ((4, "А", t1), (4, "Б1", t2)):
        pass
    c4 = bd["c"][4]
    E.detail_circle(sh, t1(*c4), 14, "А", (ox1 + 100, oy + 30))
    E.detail_circle(sh, t2(*c4), 14, "В", (ox2 + 120, oy + 30))
    c1 = bd["c"][1]
    E.detail_circle(sh, t2(*c1), 9, "Г", (ox2 + 92, oy + 182))
    # таблица отверстий
    rows = [[str(i), f2(d), EP.f2z(x), EP.f2z(y), "есть" if pl else "нет"] for i, (x, y, d, pl) in enumerate(holes, 1)]
    sh.table(300, 150, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], rows, [14, 19, 17, 17, 24], h=6.5,
             title="Таблица отверстий")
    for i, (x, y, d, pl) in enumerate(holes, 1):
        px, py = t1(x, y)
        if pl:
            sx_ = -1 if x < S / 2 else 1          # выноска к ближнему углу платы, там меди нет
            sy_ = -1 if y < S / 2 else 1
            sh.leader((px, py), (px + sx_ * 22 - (8 if sx_ < 0 else 0), py + sy_ * 22), str(i))
            continue
        dx = 6 if x < S - 10 else -6
        dy = 6 if y < S - 10 else -6
        t = sh.text(px + dx, py + dy, str(i), size=E.S35)
        EP.white(t, 0.3)
    tt = ["Плата должна соответствовать ГОСТ 23752-79; класс точности 4 по ГОСТ Р 53429-2009.",
          "Фольга медная 35 мкм с двух сторон.",
          "Проводящий рисунок выполнять по файлам фотошаблонов (приложены к документации); размеры на чертеже - для контроля.",
          "Острые углы между лепестками, кольцами и полосками питания одного проводника допускается заливать медью.",
          "Координаты отверстий - от угла 0 (вид со стороны 1); диаметры отверстий - готовые. Отв. 6-9 металлизированные.",
          "Покрытие открытой меди - иммерсионное золото. Паяльную маску и маркировку не наносить.",
          "Неуказанные предельные отклонения координат отверстий ±0,1 мм.",
          "* Размер для справок.",
          "Остальные ТТ по ОСТ 4ГО.070.014."]
    sh.tnotes(EP.nb(tt), x=E.FORMATS["A2"][0] - 5 - 185, y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "02_%s_Плата_печатная_лист1" % BRD)


# =============================================================== плата, лист 2 (A3, форма 2а): выносные элементы 5:1
def detail(sh, bd, k, lay, ctr, kd, mirror, letter, notes):
    cx, cy = bd["c"][k]
    R = 11.0 if k == 4 else 8.0
    win = Point(cx, cy).buffer(R, 128)
    sgn = -1 if mirror else 1
    tf = lambda x, y: (ctr[0] + sgn * kd * (x - cx), ctr[1] + kd * (y - cy))
    for g in bd[lay] + (bd["cpad"] if lay == "bot" else []):
        gi = g.intersection(win)
        if not gi.is_empty:
            geom_patch(sh, gi, tf)
    sh.circle(ctr, R * kd, E.LW_THIN)
    sh.ax.add_patch(Circle(ctr, G.VIA_D / 2 * kd, fc="white", ec="none", zorder=1.5))
    sh.circle(ctr, G.VIA_D / 2 * kd)
    E.view_label(sh, ctr[0], ctr[1] + R * kd + 9, letter, scale=E.scale_str(kd))
    for tip, pos, s in notes(tf):
        sh.leader(tip, pos, s)


def sheet_board2(pdf, out, bd, BRD):
    sh = E.Sheet("A3", title="Плата печатная", code=BRD, form="2a", sheet="2", sheets="2")
    P4, P1 = bd["P"][4], bd["P"][1]
    kd = 5.0
    c4 = bd["c"][4]

    def n_a(tf):
        return [(tf(c4[0] - P4["rtop"] * 0.7, c4[1] + P4["rtop"] * 0.7), (30, 262), "Площадка ⌀%s, отв. ⌀%s" % (f2(2 * P4["rtop"]), f2(G.VIA_D)))]

    def n_b(tf):
        rg4 = bd["gpad_d"][4] / 2
        q = tf(c4[0] - rg4 * 0.75, c4[1] + rg4 * 0.75)
        return [(q, (150, 270), "Площадка земли %s" % G.gnd_txt(bd, 4, True)),
                (tf(c4[0], c4[1] - G.CPAD_D / 2), (180, 254), "Площадка ⌀%s в вырезе ⌀%s" % (f2(G.CPAD_D), f2(2 * P4["ra"])))]
    detail(sh, bd, 4, "top", (85, 165), kd, False, "А", n_a)
    detail(sh, bd, 4, "bot", (215, 165), kd, True, "В", n_b)
    c1 = bd["c"][1]

    def n_g(tf):
        rg = bd["gpad_d"][1] / 2
        return [(tf(c1[0] - rg * 0.7, c1[1] + rg * 0.7), (290, 270), "Площадка земли %s" % G.gnd_txt(bd, 1, True)),
                (tf(c1[0], c1[1] - G.CPAD_D / 2), (320, 254), "Площадка ⌀%s в вырезе ⌀%s" % (f2(G.CPAD_D), f2(2 * P1["ra"])))]
    detail(sh, bd, 1, "bot", (345, 165), kd, True, "Г", n_g)
    sh.text(85, 100, "Антенна А4, сторона 1", size=E.S35)
    sh.text(215, 100, "Антенна А4, сторона 2", size=E.S35)
    sh.text(345, 116, "Антенна А1, сторона 2", size=E.S35)
    tt = ["Площадки земли соединителей на стороне 2: %s. Вырез и площадка ⌀%s центрального контакта - как в элементе Г." % (
              "; ".join("%s %s" % (G.NAMES[k], G.gnd_txt(bd, k)) for k in (1, 2, 3, 4)), f2(G.CPAD_D)),
          "Переходное отверстие в центре каждой антенны соединяет площадку ⌀%s стороны 2 с центральной площадкой стороны 1." % (
              f2(G.CPAD_D))]
    sh.tnotes(EP.nb(tt), x=E.FORMATS["A3"][0] - 5 - 185, y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "03_%s_Плата_печатная_лист2" % BRD)


# =============================================================== СБ (A3, 1:2) + разрез по розетке 5:1
def sheet_sb(pdf, out, bd, ANT, BRD):
    S = G.S
    k = 0.5
    sh = E.Sheet("A3", title="Антенна печатная\nчетырёхдиапазонная", code=ANT + "СБ", scale="1:2",
                 mass=E.num(round(bd["mass"] + 4 * 0.00023, 3)))
    ox, oy = 40.0, 125.0
    tf = lambda x, y: (ox + k * x, oy + k * y)
    sh.rect(ox, oy, S * k, S * k)
    for g in bd["top"]:
        geom_patch(sh, g, tf, hatch=None, lw=E.LW_THIN)
    for x, y in G.MOUNT:
        sh.circle(tf(x, y), G.MOUNT_D / 2 * k)
    for kk in (1, 2, 3, 4):
        cx, cy = bd["c"][kk]
        t = sh.text(*tf(cx, cy - 34 if kk in (1, 3) else cy + 34), G.NAMES[kk], size=E.S35)
        EP.white(t, 0.3)
    sh.dim(tf(0, 0), tf(S, 0), -10, "200*")                     # на СБ - справочные (ГОСТ 2.109)
    sh.dim(tf(0, 0), tf(0, S), -10, "200*", orient="v")
    # позиции
    EP.pos(sh, tf(20, 185), (ox + 22, oy + S * k + 14), 1)
    c3 = bd["c"][3]
    for kk in (1, 2, 3, 4):
        cx, cy = bd["c"][kk]
        sh.poly([tf(cx - 1.725, cy - 1.725), tf(cx + 1.725, cy - 1.725), tf(cx + 1.725, cy + 1.725), tf(cx - 1.725, cy + 1.725)],
                E.LW_THIN, ls=E.LS_HIDDEN)
    EP.pos(sh, tf(c3[0] + 1.7, c3[1] + 1.7), (ox + S * k + 12, oy + S * k + 12), 2)
    # разрез А-А по центру антенны А3 (вдоль оси X платы)
    cutmark(sh, tf(-20, c3[1]), (1, 0), "А", (0, -1))
    cutmark(sh, tf(S + 20, c3[1]), (-1, 0), "А", (0, -1))
    kd = 5.0
    cx0, cy0 = 300.0, 215.0
    T = G.T
    a, fh, leg, ctc = 1.725, 5.0, 0.81, 0.355          # Molex 73415-2061: основание 3,45, высота 5, ножки 0,81, контакт ⌀0,71
    P = lambda x, z: (cx0 + kd * x, cy0 + kd * z)
    E.view_label(sh, cx0 - 22, cy0 + 20, "А-А", scale=E.scale_str(kd))
    xe = 9.0
    # плата (неметалл в разрезе - в клетку), обрыв волнистой линией
    for x0, x1 in ((-xe, -G.VIA_D / 2), (G.VIA_D / 2, xe)):
        sh.poly([P(x0, 0), P(x1, 0), P(x1, T), P(x0, T)], E.LW_MAIN, hatch="xxxx")
    for xx in (-xe, xe):
        zz = np.linspace(-0.4, T + 0.4, 25)
        sh.poly([P(xx + 0.25 * np.sin(z * 4.2), z) for z in zz], E.LW_THIN, closed=False)
    gp = bd["gpad_d"][3] / 2
    sh.poly([P(-2.0, T), P(2.0, T), P(2.0, T + 0.12), P(-2.0, T + 0.12)], E.LW_THIN, fill="k")
    for sx in (-1, 1):
        sh.poly([P(sx * gp, -0.12), P(sx * 1.0, -0.12), P(sx * 1.0, 0), P(sx * gp, 0)], E.LW_THIN, fill="k")
    sh.poly([P(-G.VIA_D / 2, -0.12), P(G.VIA_D / 2, -0.12), P(G.VIA_D / 2, T + 0.12), P(-G.VIA_D / 2, T + 0.12)], E.LW_MAIN,
            fill="k")
    # соединитель (упрощённо): основание 3,45 с ножками, ниже гнездо
    sh.poly([P(-a, -0.12), P(a, -0.12), P(a, -0.12 - 1.2), P(-a, -0.12 - 1.2)], E.LW_MAIN)
    sh.poly([P(-a, -1.32), P(a, -1.32), P(a, -0.12 - fh), P(-a, -0.12 - fh)], E.LW_MAIN)
    sh.poly([P(-ctc, -0.12), P(ctc, -0.12), P(ctc, -0.12 - fh + 0.6), P(-ctc, -0.12 - fh + 0.6)], E.LW_THIN)
    sh.line(P(0, T + 1.6), P(0, -0.12 - fh - 1.6), E.LW_THIN, ls=E.LS_CENTER)
    sh.dim(P(a, T + 0.12), P(a, -0.12 - fh), 26, f2(T + 2 * 0.035 + fh, 1) + "*", orient="v")
    EP.pos(sh, P(-6, T / 2), (cx0 - 52, cy0 + 14), 1, left=True)
    EP.pos(sh, P(-a, -0.7), (cx0 - 52, cy0 - 18), 2, left=True)
    sh.leader(P(G.VIA_D / 2, T * 0.5), (cx0 + 14, cy0 + 26), "Переходное отв. ⌀%s" % f2(G.VIA_D))
    # таблица состава (без спецификации)
    rows = [["1", BRD, "Плата печатная", "1"],
            ["2", "", "Соединитель коаксиальный типа MMCX (розетка) Molex 73415-2061", "4"]]
    sh.table(215, 136, ["Поз.", "Обозначение", "Наименование", "Кол."], rows, [10, 36, 100, 10], h=7, title="Состав")
    gd = "; ".join("%s %s" % (G.NAMES[k], G.gnd_txt(bd, k, True)) for k in (1, 2, 3, 4))
    tt = ["Соединители поз. 2 паять на сторону 2 платы соосно переходным отверстиям в центрах антенн: выводы корпуса к "
          "площадке земли (%s), центральный контакт к площадке ⌀%s." % (gd, f2(G.CPAD_D)),
          "Пайка оплавлением паяльной пасты. При ручной пайке сначала выводы корпуса, затем центральный контакт через "
          "переходное отверстие со стороны 1 с заполнением отверстия припоем.",
          "Припой ПОС61 ГОСТ 21931-76.",
          "* Размеры для справок.",
          "Остальные ТТ по ОСТ 4ГО.070.014."]
    sh.tnotes(EP.nb(tt), x=E.FORMATS["A3"][0] - 5 - 185, y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "01_%sСБ_Антенна" % ANT)


# =============================================================== наглядный лист
def simple_sheet(out, bd, res, ANT):
    Sm = SI.Simple("Клевер x4 RHCP, MMCX, плата 200x200 (%s)" % ANT, 1)
    fig, ax = Sm.new_sheet(1, "Четыре антенны правой круговой поляризации на одной плате",
                           "Вид сверху (сторона 1); нижние лепестки (сторона 2) показаны пунктиром. КД по ЕСКД - %sСБ." % ANT)
    k = 1.15
    ox, oy = 14.0, 32.0
    tf = lambda x, y: (ox + k * x, oy + k * y)
    SI.fill(ax, [tf(0, 0), tf(200, 0), tf(200, 200), tf(0, 200)], SI.COLORS["FR4"][0], SI.COLORS["FR4"][1], z=1)
    for g in bd["top"]:
        for p in getattr(g, "geoms", [g]):
            SI.fill(ax, [tf(x, y) for x, y in np.array(p.exterior.coords)], SI.COLORS["медь"][0], SI.COLORS["медь"][1], lw=0.4, z=3)
    for g in bd["bot"]:
        for p in getattr(g, "geoms", [g]):
            SI.line(ax, [tf(x, y) for x, y in np.array(p.exterior.coords)], color="#2a6ec8", lw=0.5, ls="--", z=4)
    for x, y in G.MOUNT:
        ax.add_patch(Circle(tf(x, y), G.MOUNT_D / 2 * k, fc="white", ec="k", lw=0.5, zorder=5))
    lab = {1: (-34, 0), 2: (34, 0), 3: (34, 0), 4: (-26, 0)}
    for kk in (1, 2, 3, 4):
        cx, cy = bd["c"][kk]
        ax.add_patch(Circle(tf(cx, cy), 1.8 * k, fc="#909090", ec="k", lw=0.6, zorder=6))
        r = res[str(kk)]
        s = "%s  %d-%d МГц" % (G.NAMES[kk], *G.BAND[kk])
        SI.txt(ax, *tf(cx + (-46 if kk in (1, 4) else 6), cy - 45 if kk in (1, 3) else cy + 41), s, fs=8.5, box=True)
    SI.hdim(ax, ox, ox + 200 * k, oy - 8, "200 мм", yf=(oy, oy))
    SI.vdim(ax, oy, oy + 200 * k, ox + 200 * k + 9, "200 мм", xf=(ox + 200 * k, ox + 200 * k), left=False)
    x0 = 268.0
    rows = [["№", "Что", "Из чего", "Сколько"],
            ["1", "Плата 200x200x1,5, медь с двух сторон", "FR4 Резонит, иммерсионное золото", "1"],
            ["2", "Розетка MMCX вертикальная (SMD)", "Molex 73415-2061 или аналог", "4"],
            ["3", "Винт М3 крепления платы (по месту)", "полиамид (не металл)", "5"]]
    SI.table(ax, x0, 268, [7, 58, 52, 16], rows, fs=7.0)
    yb = SI.block(ax, x0, 238, [
        "Заказать плату по файлам 01_Gerber_Rezonit.",
        "Припаять 4 розетки MMCX на нижнюю сторону, точно по центру антенн: центральный контакт на маленькую площадку в вырезе, 4 вывода корпуса на квадратные площадки.",
        "Заполнить переходные отверстия припоем сверху.",
        "Подключить кабели к розеткам. Балуна нет: кабели вести вниз от платы, лучше перпендикулярно, без петель у платы.",
        "Крепить только неметаллическими винтами и стойками."], 135, fs=7.6, title="Как собрать и подключить", num="1.")
    rows2 = [["Антенна", "Полоса, МГц", "КСВН", "КЭ в зените", "Усиление RHCP"]]
    for kk in (1, 2, 3, 4):
        r = res[str(kk)]
        rows2.append([G.NAMES[kk], "%d-%d" % G.BAND[kk], "до %s" % SI.fm(r["vswr"], 2), "%s...%s" % (SI.fm(r["ke_min"], 2), SI.fm(r.get("ke_max", r["ke_mean"]), 2)),
                      "%s дБи" % SI.fm(r["g_zen"], 1)])
    SI.txt(ax, x0, yb - 6, "Главные характеристики (расчёт CST, вся плата)", fs=9, weight="bold")
    SI.table(ax, x0, yb - 11, [22, 26, 20, 28, 30], rows2, fs=7.2)
    yb2 = yb - 11 - 6 * 5.2
    SI.block(ax, x0, yb2 - 4, ["Поляризация правая круговая в зенит (сторона 1). Вниз антенны излучают левую.",
                               "Развязки между антеннами не хуже %s дБ." % SI.fm(min(-v for kk in (1, 2, 3, 4) for v in res[str(kk)]["iso"].values()), 1),
                               "А4: на 5 ГГц соседние лепестки переизлучают, ДН изрезана, в зените %s дБи (макс. %s дБи)." % (SI.fm(res["4"]["g_zen"], 1), SI.fm(res["4"]["g_max"], 1)),
                               "Экрана нет, плата двусторонняя, излучает вверх и вниз."], 135, fs=7.2, num="-")
    bad = SI.check(fig, ax, "Наглядный")
    pdf_path = out / "Наглядный_чертёж.pdf"
    with PdfPages(pdf_path) as pdf:
        Sm.save(pdf, fig, out / "Наглядный_лист1.png")
    LOG.append("Наглядный: %s" % ("check() = 0" if not bad else "НАЕЗДЫ %d: %s" % (len(bad), bad)))
    return bad


def make_all(out, bd, res, ANT, BRD):
    out.mkdir(parents=True, exist_ok=True)
    holes = [(x, y, G.MOUNT_D) for x, y in G.MOUNT] + [(bd["c"][k][0], bd["c"][k][1], G.VIA_D) for k in (1, 2, 3, 4)]
    cu = sum(g.area for g in bd["top"] + bd["bot"] + bd["cpad"])
    bd["mass"] = EP.mass_board(G.S, G.T, holes, cu) / 1000
    LOG.clear()
    with PdfPages(out / ("Чертежи_ЕСКД_%s.pdf" % ANT)) as pdf:
        sheet_sb(pdf, out, bd, ANT, BRD)
        sheet_board1(pdf, out, bd, BRD)
        sheet_board2(pdf, out, bd, BRD)
    simple_sheet(out, bd, res, ANT)
    (out / "README.txt").write_text(
        "Чертежи по ЕСКД (PDF всех листов, PNG и DXF по листам):\n"
        "  01 %sСБ - антенна печатная четырёхдиапазонная, сборочный чертёж (плата + 4 розетки MMCX), разрез по розетке;\n"
        "  02, 03 %s - плата печатная, лист 1 (стороны 1 и 2, отверстия, ТТ), лист 2 (выносные элементы 5:1).\n"
        "Наглядный_чертёж.pdf / Наглядный_лист1.png - простой чертёж-пояснение (не ГОСТ).\n"
        "Проводящий рисунок - по файлам фотошаблонов 01_Gerber_Rezonit, на чертежах он показан для контроля.\n"
        "Графы «Разраб./Пров./...» не заполнены.\n" % (ANT, BRD), encoding="utf-8")
    print("\n".join(LOG))
    return list(LOG)
