# -*- coding: utf-8 -*-
"""Комплект ЕСКД: патч с двумя U-щелями 5,0-6,0 ГГц, 2 платы FR4 KB-6160 1,0 мм, воздушный зазор 3,0 мм на втулках
(пакет Патч_две_U-щели_2платы_зазор3_FR4_KB-6160_5.0-6.0ГГц).
Документы: МГТУ.464656.261СБ (антенна), МГТУ.758753.262 (плата А - питание), МГТУ.758753.263 (плата Б - патч,
2 листа), МГТУ.715111.264 (штырь), МГТУ.713141.265 (втулка).
Геометрия - C:\\WORK\\prod\\patch50\\geom50.py + p50lib.P0 + p50extra.EXTRA_PARAMS (тот же источник, что Gerber и DXF
пакета); сверка с DXF 1:1 пакета (A_FEED.dxf, B_PATCH.dxf: отверстия, вырезы земли, U-щели - assert).
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" eskd_patch50.py"""
import math
import sys

sys.path.insert(0, r"C:\WORK\gost_redo\prod")
sys.path.insert(0, r"C:\WORK\prod\patch50")
import ezdxf                                       # noqa: E402
import p50lib as LB                                # noqa: E402
import p50extra as XE                              # noqa: E402
import geom50                                      # noqa: E402
import eskd_prod as K                              # noqa: E402
from eskd_prod import E, fm                        # noqa: E402

NAME = "Патч_две_U-щели_2платы_зазор3_FR4_KB-6160_5.0-6.0ГГц"
C_ANT, C_A, C_B, C_PIN, C_BUSH = ("МГТУ.464656.261", "МГТУ.758753.262", "МГТУ.758753.263", "МГТУ.715111.264",
                                  "МГТУ.713141.265")
P = dict(LB.P0)
P["t"] = 0.035
P["t_"] = 0.035
XP = dict(XE.EXTRA_PARAMS)
G = geom50.build(P, XP)
W = G["BX"]
C0 = W / 2
H1, H2, H3 = P["h1"], P["h2"], P["h3"]
TS = H1
B_ = lambda x, y: (x + C0, y + C0)

A_TOP = [[B_(*p) for p in poly] for _, poly in G["A"]["top"]]
LINE_W0, LINE_TR = A_TOP[0], A_TOP[1]
SMA_PADS = A_TOP[2:]
PATCH = [B_(*p) for p in G["patch"]]
SLOTS = [[B_(*p) for p in s] for s in G["slots"]]
GND = [B_(*p) for p in G["A"]["bot"]]
GND_CLR = [(B_(x, y), d) for x, y, d in G["A"]["bot_clear"]]
HA = [(B_(x, y), d, n, True) for x, y, d, n in G["A"]["pth"]] + [(B_(x, y), d, n, False) for x, y, d, n in G["A"]["npth"]]
HB = [(B_(x, y), d, n, False) for x, y, d, n in G["B"]["npth"]]
PAD_D = G["A"]["top_pads"][0][2]

# ---- сверка с DXF пакета (координаты DXF - от левого нижнего угла платы)
D3 = K.libpath.pkg_dir(NAME) / "03_Чертежи"
for fn, holes in (("A_FEED.dxf", HA), ("B_PATCH.dxf", HB)):
    doc = ezdxf.readfile(str(D3 / fn))
    got = sorted((round(e.dxf.center[0], 3), round(e.dxf.center[1], 3), round(2 * e.dxf.radius, 3))
                 for e in doc.modelspace() if e.dxftype() == "CIRCLE" and e.dxf.layer == "HOLES")
    assert got == sorted((round(x, 3), round(y, 3), round(d, 3)) for (x, y), d, _, _ in holes), (fn, got)
    tops = [sorted((round(p[0], 3), round(p[1], 3)) for p in e.get_points()) for e in doc.modelspace()
            if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "TOP"]
    mine = [sorted((round(x, 3), round(y, 3)) for x, y in s) for s in (SLOTS + [PATCH] if fn == "B_PATCH.dxf"
                                                                        else SMA_PADS)]
    assert all(m in tops for m in mine), fn
    if fn == "A_FEED.dxf":
        cl = sorted((round(e.dxf.center[0], 3), round(e.dxf.center[1], 3), round(2 * e.dxf.radius, 3))
                    for e in doc.modelspace() if e.dxftype() == "CIRCLE" and e.dxf.layer == "BOTTOM")
        assert cl == sorted((round(x, 3), round(y, 3), round(d, 3)) for (x, y), d in GND_CLR), cl

MAT = "Стеклотекстолит FR4 KB-6160, 1,0 мм"
w0, wT, L_T = P["w0"], P["w_T"], P["L_T"]
d4 = P["d4"]
SO_X, SO_D, SO_CL, SO_SL = XP["so_x"], XP["so_d"], XP["so_cl"], XP["so_sl"]
SO_HD, SO_HH, SO_ND, SO_NH = XP["so_hd"], XP["so_hh"], XP["so_nd"], XP["so_nh"]
SMA = G["sma"]
PIN_D, PIN_HOLE, PIN_BLANK = P["d1"], geom50.PIN_HOLE, 5.5
EDGE, EDGE_SMA = geom50.EDGE, geom50.EDGE_SMA


def feed_loop():
    """Объединение микрополоски, трансформатора (прямоугольники) - контур; площадка ⌀2,0 рисуется отдельно."""
    (a, b), (c, d) = LINE_W0[0], LINE_W0[2]
    (e, f), (g, h) = LINE_TR[0], LINE_TR[2]
    return [(a, b), (c, b), (c, d), (g, d), (g, h), (e, h), (e, d), (a, d)]


FEED = feed_loop()


def pcb_mass(cu, holes):
    return K.pcb_mass(W * W - sum(math.pi * d * d / 4 for _, d, _, _ in holes), TS, cu)


CU_A = abs(K.loop_area(FEED)) + sum(abs(K.loop_area(p)) for p in SMA_PADS) + math.pi * PAD_D ** 2 / 4 + \
    abs(K.loop_area(GND)) - sum(math.pi * d * d / 4 for _, d in GND_CLR)
CU_B = G["patch_area"]


def holes_rows(H, padmap):
    grp = {}
    for (x, y), d, n, pl in H:
        grp.setdefault((d, pl, n), []).append((x, y))
    rows = []
    for (d, pl, n), pts in sorted(grp.items(), key=lambda t: -t[0][0]):
        pts = sorted(pts)
        for i in range(0, len(pts), 2):
            c = "; ".join("(%s; %s)" % (fm(x), fm(y)) for x, y in pts[i:i + 2])
            rows.append([fm(d), "есть" if pl else "нет", padmap.get(n, "-"), str(len(pts)), c] if i == 0
                        else ["", "", "", "", c])
    return rows


def tt_pcb(gerb, extra, two_side=True):
    return [
        "Материал основания - стеклотекстолит фольгированный FR4 марки KB-6160 толщиной 1,0±0,1 мм "
        "(диэлектрическая проницаемость около 4,45 на частоте 5,5 ГГц; марку не заменять), фольга медная 35 мкм "
        "с двух сторон.",
        "Класс точности 4 по ГОСТ Р 53429-2009.",
        "Проводящий рисунок выполнять по файлам фотошаблонов %s_Top.gtl, %s_Bot.gbl и файлам сверловки "
        "(пакет, папка 01_Gerber_Rezonit\\%s); начало координат - левый нижний угол платы на главном виде. Размеры "
        "на чертеже - для контроля." % (gerb, gerb, gerb),
        "Предельные отклонения размеров элементов проводящего рисунка ±0,03 мм, "
        "диаметров отверстий ±0,05 мм.",
        "Отверстия - по таблице; диаметры указаны после металлизации."] + extra + [
        "Покрытие открытой меди - иммерсионное золото или горячее лужение. Паяльную маску и маркировку не "
        "наносить.",
        "Проводящий рисунок показан штриховкой%s." % ("; вид Б - нижний слой (вид со стороны нижнего слоя)"
                                                     if two_side else "")]


def left_view(sh, xl, oy, k, label=True):
    sh.rect(xl, oy, TS * k, W * k)
    K.hd(sh, (xl, oy + W * k), (xl + TS * k, oy + W * k), oy + W * k + 7, fm(TS))
    if label:
        ya = oy + W * k * 0.5
        sh.line((xl - 11, ya), (xl - 1.2, ya), E.LW_THIN, track=False)
        sh.arrow((xl - 0.7, ya), (1, 0), L=3.5, Wd=1.3)
        sh.text(xl - 7.5, ya + 4.5, "Б", size=E.S50)


def draw_A_top(sh, tr):
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    K.copper(sh, tr, [FEED] + SMA_PADS)
    K.disk(sh, tr, C0, C0, PAD_D, hatch="////")
    for (x, y), d, n, pl in HA:
        K.hole(sh, tr, x, y, d, cross=d > 1)


def draw_A_bot(sh, tr):
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    K.copper(sh, tr, [GND], hatch="\\\\\\\\")
    for (x, y), d in GND_CLR:
        K.disk(sh, tr, x, y, d)
    for (x, y), d, n, pl in HA:
        K.hole(sh, tr, x, y, d, cross=d > 1)


def draw_B_top(sh, tr, cross=True):
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    K.copper(sh, tr, [PATCH], holes=SLOTS)
    for (x, y), d, n, pl in HB:
        K.hole(sh, tr, x, y, d, cross=cross and d > 1)


# =============================================================================================== плата А
def sheet_A1(pk):
    k = 4.0
    sh = E.Sheet("A3", title="Плата А", code=C_A, material=MAT, scale="4:1", mass=K.kg(pcb_mass(CU_A, HA)),
                 sheet="1", sheets="2")
    ox, oy = 48.0, 100.0
    tr = K.T(ox, oy, k)
    draw_A_top(sh, tr)
    K.axis(sh, tr(C0, -1.5), tr(C0, W + 1.5))
    K.axis(sh, tr(-1.5, C0), tr(W + 1.5, C0))
    K.hd(sh, tr(0, W), tr(W, W), oy + W * k + 18, fm(W) + "±0,1")
    K.vd(sh, tr(0, 0), tr(0, W), ox - 18, fm(W) + "±0,1")
    K.hd(sh, tr(0, W), tr(C0, C0), oy + W * k + 9, fm(C0))
    K.vd(sh, tr(0, 0), tr(C0, C0), ox - 9, fm(C0))
    a, b = C0 - SO_X, C0 + SO_X
    K.hd(sh, tr(a, a), tr(b, a), oy - 9, fm(2 * SO_X))
    K.vd(sh, tr(b, a), tr(b, b), ox + W * k + 9, fm(2 * SO_X))
    yL = C0 - L_T
    xr = tr(C0 + 8.0, 0)[0]
    K.vd(sh, tr(C0 + wT / 2, yL), tr(C0, C0), xr, fm(L_T))
    K.vd(sh, tr(C0 + w0 / 2, EDGE_SMA), tr(C0 + w0 / 2, yL), xr, fm(yL - EDGE_SMA))
    K.note(sh, tr(C0 - wT / 2, C0 - 2.0), tr(C0 - 6, C0 - 4.5), "%s" % fm(wT), right=False, arrow=True)
    K.note(sh, tr(C0 - w0 / 2, 9.0), tr(C0 - 6, 11.0), "%s" % fm(w0), right=False, arrow=True)
    sh.diam(tr(C0, C0), PAD_D / 2 * k, 135, "⌀%s" % fm(PAD_D))
    K.dmark(sh, tr(C0, 2.4), 6.2 * k, "А", tr(C0 - 9.0, 8.0), right=False)
    left_view(sh, ox + W * k + 30, oy, k)
    sh.table(237, 282, ["⌀ отв., мм", "Металлизация", "⌀ площадки, мм", "Кол.", "Координаты центров (X; Y), мм"],
             holes_rows(HA, {"штырь": "%s (верх)" % fm(PAD_D), "земля SMA": "в площадке"}),
             [18, 24, 26, 10, 97], title="Таблица отверстий")
    tt = tt_pcb("A_FEED", [
        "Отверстие ⌀%s под штырь ⌀%s - без металлизации; площадка ⌀%s только на верхнем слое, в нижнем слое - "
        "вырез меди ⌀%s. Отверстия ⌀%s под винты - без металлизации, в нижнем слое вырезы ⌀%s." % (
            fm(PIN_HOLE), fm(PIN_D), fm(PAD_D), fm(d4), fm(SO_D), fm(SO_D + 2 * SO_CL)),
        "Медь отстоит от кромок платы на %s мм, от торца Y = 0 (торец соединителя) - на %s мм." % (
            fm(EDGE), fm(EDGE_SMA))])
    sh.tnotes(tt, x=234, y=66, width=178)
    pk.add(sh, C_A, "Плата А", "A3", "4:1", "1", "2", kind="Плата_А_лист1")


def sheet_A2(pk):
    sh = E.Sheet("A3", code=C_A, sheet="2", form="2a")
    k2 = 4.0
    ox2, oy2 = 45.0, 60.0
    trb = K.T(ox2, oy2, k2, mirror_w=W)
    draw_A_bot(sh, trb)
    K.axis(sh, trb(C0, -1.5), trb(C0, W + 1.5))
    K.axis(sh, trb(-1.5, C0), trb(W + 1.5, C0))
    E.view_label(sh, ox2 + 10, oy2 + W * k2 + 9, "Б")
    sh.diam(trb(C0, C0), d4 / 2 * k2, 45, "⌀%s" % fm(d4))
    c = trb(C0 + SO_X, C0 + SO_X)
    sh.diam(c, (SO_D + 2 * SO_CL) / 2 * k2, -45, "4 выреза ⌀%s" % fm(SO_D + 2 * SO_CL))
    K.hd(sh, trb(W, 0), trb(W - EDGE, EDGE), oy2 - 9, fm(EDGE))
    # выносной элемент А (10:1): место установки соединителя, верхний слой
    k5 = 10.0
    x0w, x1w, y0w, y1w = C0 - 7.0, C0 + 7.0, 0.0, 6.0
    sx, sy = 245.0, 140.0
    trd = K.T(sx - k5 * x0w, sy - k5 * y0w, k5)
    m0 = K.mark(sh)
    draw_A_top(sh, trd)
    w_, h_ = (x1w - x0w) * k5, (y1w - y0w) * k5
    K.clip_frame(sh, m0, sx, sy - 0.0001, w_, h_,
                 lambda p: 0 <= (p[0] - trd.ox) / k5 <= W and 0 <= (p[1] - trd.oy) / k5 <= W)
    K.axis(sh, trd(C0, -1), trd(C0, y1w + 1))
    g0, g1, y1, y2 = SMA["g0"], SMA["g1"], SMA["y1"] + C0, SMA["y2"] + C0
    vx = SMA["xc"]
    yt = sy + h_
    K.hd(sh, trd(C0 + g0, y2), trd(C0 + g1, y2), yt + 8, fm(g1 - g0))
    K.hd(sh, trd(C0 + w0 / 2, 5.5), trd(C0 + g0, y2), yt + 16, fm(g0 - w0 / 2))
    K.hd(sh, trd(C0 - w0 / 2, 5.5), trd(C0 + w0 / 2, 5.5), yt + 8, fm(w0))
    K.vd(sh, trd(C0 + g1, y1), trd(C0 + g1, y2), sx + w_ + 8, fm(y2 - y1))
    K.vd(sh, trd(C0 + g1, y1), trd(C0 + g1, 0), sx + w_ + 8, fm(y1))
    K.vd(sh, trd(C0 - vx, y1 + 0.8), trd(C0 - vx, y2 - 0.8), sx - 10, fm(y2 - y1 - 1.6))
    K.vd(sh, trd(C0 - vx, y1 + 0.8), trd(C0 - vx, 0), sx - 10, fm(y1 + 0.8))
    K.vd(sh, trd(C0 - w0 / 2, EDGE_SMA), trd(C0 - w0 / 2, 0), sx - 22, fm(EDGE_SMA))
    K.hd(sh, trd(C0 - vx, y1 + 0.8), trd(C0 + vx, y1 + 0.8), sy - 10, fm(2 * vx))
    E.view_label(sh, sx + w_ / 2, yt + 30, "А", "10:1")
    sh.tnotes(["Вид Б - нижний слой (земля), вид со стороны нижнего слоя. Выносной элемент А - верхний слой "
               "(место установки соединителя); площадки и переходные отверстия симметричны относительно оси платы."],
              x=234, y=24, width=178)
    pk.add(sh, C_A, "Плата А", "A3", "4:1", "2", "2", kind="Плата_А_лист2")


# =============================================================================================== плата Б
def sheet_B1(pk):
    k = 4.0
    sh = E.Sheet("A3", title="Плата Б", code=C_B, material=MAT, scale="4:1", mass=K.kg(pcb_mass(CU_B, HB)),
                 sheet="1", sheets="2")
    ox, oy = 48.0, 100.0
    tr = K.T(ox, oy, k)
    draw_B_top(sh, tr)
    K.axis(sh, tr(C0, -1.5), tr(C0, W + 1.5))
    K.axis(sh, tr(-1.5, C0), tr(W + 1.5, C0))
    K.hd(sh, tr(0, W), tr(W, W), oy + W * k + 18, fm(W) + "±0,1")
    K.vd(sh, tr(0, 0), tr(0, W), ox - 18, fm(W) + "±0,1")
    K.hd(sh, tr(0, W), tr(C0, C0), oy + W * k + 9, fm(C0))
    K.vd(sh, tr(0, 0), tr(C0, C0), ox - 9, fm(C0))
    a, b = C0 - SO_X, C0 + SO_X
    K.hd(sh, tr(a, a), tr(b, a), oy - 9, fm(2 * SO_X))
    K.vd(sh, tr(b, a), tr(b, b), ox + W * k + 9, fm(2 * SO_X))
    X0p, X1p, Y0p, Y1p = PATCH[0][0], PATCH[1][0], PATCH[0][1], PATCH[2][1]
    K.hd(sh, tr(X0p, Y1p), tr(X1p, Y1p), tr(0, Y1p + 2.6)[1], fm(X1p - X0p), tpos=0.3)
    K.hd(sh, tr(X0p, Y0p), tr(C0, C0), tr(0, Y0p - 2.5)[1], fm(C0 - X0p))
    K.vd(sh, tr(X0p, Y0p), tr(X0p, Y1p), tr(X0p - 2.5, 0)[0], fm(Y1p - Y0p), tpos=0.3)
    K.dmark(sh, tr(C0 + 0.3, C0), 6.2 * k, "А", tr(X1p + 1.5, Y1p + 1.5))
    left_view(sh, ox + W * k + 30, oy, k, label=False)
    sh.table(237, 282, ["⌀ отв., мм", "Металлизация", "⌀ площадки, мм", "Кол.", "Координаты центров (X; Y), мм"],
             holes_rows(HB, {}), [18, 24, 26, 10, 97], title="Таблица отверстий")
    tt = tt_pcb("B_PATCH", [
        "Медь нижнего слоя удаляется полностью.",
        "Отверстие ⌀%s под штырь ⌀%s и отверстия ⌀%s под винты - без металлизации." % (
            fm(PIN_HOLE), fm(PIN_D), fm(SO_D)),
        "Плата устанавливается проводящим рисунком (патчем) вверх."], two_side=False)
    sh.tnotes(tt, x=234, y=66, width=178)
    pk.add(sh, C_B, "Плата Б", "A3", "4:1", "1", "2", kind="Плата_Б_лист1")


def sheet_B2(pk):
    sh = E.Sheet("A3", code=C_B, sheet="2", form="2a")
    k = 10.0
    s1, s2 = [[(x - C0, y - C0) for x, y in s] for s in SLOTS]
    xs1, ys1 = [p[0] for p in s1], [p[1] for p in s1]
    xs2, ys2 = [p[0] for p in s2], [p[1] for p in s2]
    x0w, x1w, y0w, y1w = C0 + min(xs2) - 1.2, C0 + max(xs1 + xs2) + 1.2, C0 - 5.2, C0 + 5.2
    sx, sy = 80.0, 70.0
    tr = K.T(sx - k * x0w, sy - k * y0w, k)
    m0 = K.mark(sh)
    draw_B_top(sh, tr, cross=False)
    w_, h_ = (x1w - x0w) * k, (y1w - y0w) * k
    K.clip_frame(sh, m0, sx, sy, w_, h_)
    K.axis(sh, tr(C0, y0w - 0.5), tr(C0, y1w + 0.5))
    K.axis(sh, tr(x0w - 0.5, C0), tr(x1w + 0.5, C0))
    U = lambda x, y: tr(C0 + x, C0 + y)
    # большая щель (2): основание слева, плечи вправо; малая (1): основание справа, плечи влево
    xo2, xi2, xe2 = min(xs2), sorted(set(round(v, 6) for v in xs2))[1], max(xs2)
    yo2, yi2 = max(ys2), sorted(set(round(v, 6) for v in ys2 if v > 0))[0]
    xe1, xi1, xo1 = min(xs1), sorted(set(round(v, 6) for v in xs1))[1], max(xs1)
    yo1, yi1 = max(ys1), sorted(set(round(v, 6) for v in ys1 if v > 0))[0]
    ytop = sy + h_
    K.hd(sh, U(xo2, yo2), U(0, 0), ytop + 8, fm(-xo2))
    K.hd(sh, U(0, 0), U(xe2, yo2), ytop + 8, fm(xe2))
    K.hd(sh, U(xo2, yo2), U(xi2, yi2), ytop + 16, fm(xi2 - xo2))
    K.vd(sh, U(xo2, -yo2), U(xo2, yo2), sx - 10, fm(2 * yo2))
    K.vd(sh, U(xe2, yi2), U(xe2, yo2), sx + w_ + 10, fm(yo2 - yi2))
    K.hd(sh, U(0, 0), U(xe1, -yo1), sy - 8, fm(xe1))
    K.hd(sh, U(0, 0), U(xo1, -yo1), sy - 16, fm(xo1))
    K.hd(sh, U(xi1, -yi1), U(xo1, -yo1), sy - 24, fm(xo1 - xi1))
    K.vd(sh, U(xo1, -yo1), U(xo1, yo1), sx + w_ + 22, fm(2 * yo1))
    K.vd(sh, U(xe1, yi1), U(xe1, yo1), sx + w_ + 34, fm(yo1 - yi1))
    E.view_label(sh, sx + w_ / 2, ytop + 26, "А", "10:1")
    sh.tnotes(["Щели показаны без штриховки (меди нет); размеры щелей - от оси отверстия штыря (X = Y = %s). Щели "
               "симметричны относительно горизонтальной оси." % fm(C0)], x=234, y=24, width=178)
    pk.add(sh, C_B, "Плата Б", "A3", "", "2", "2", kind="Плата_Б_лист2")


# =============================================================================================== детали
def sheet_pin(pk):
    vol = math.pi * PIN_D ** 2 / 4 * PIN_BLANK
    K.sheet_rod(pk, C_PIN, "Штырь", "Медь М1 ГОСТ 859-2014", "⌀%sh9" % fm(PIN_D), PIN_D,
                "%s±0,15" % fm(PIN_BLANK), PIN_BLANK, 10.0, vol * K.RHO_CU,   # габарит: ±IT14/2 (общий допуск ТТ)
                ["Допускается латунь Л63 ГОСТ 15527-2004.",
                 "Неуказанные предельные отклонения размеров ±IT14/2.",
                 "Торцы без заусенцев; фаска 0,1×45° на торцах допускается.",
                 "Покрытие - горячее лужение припоем ПОС 61.",
                 "Длина - с припуском: верхний конец после пайки подрезается по месту (по сборочному чертежу %s)."
                 % (C_ANT + "СБ")], kind="Штырь", D_tol=("", "-0,025"))


def sheet_bush(pk):
    vol = math.pi / 4 * (SO_SL ** 2 - SO_D ** 2) * H2
    K.sheet_rod(pk, C_BUSH, "Втулка", "Полиамид ПА 6", "⌀%s±0,15" % fm(SO_SL), SO_SL, "%s±0,05" % fm(H2, 1), H2,
                10.0, vol * 1.14e-3,                                # габарит ⌀: ±IT14/2 (общий допуск ТТ)
                ["Неуказанные предельные отклонения размеров ±IT14/2.",
                 "Торцы без заусенцев и перекоса.",
                 "Применение металла не допускается."],
                hole=(SO_D, "⌀%s" % fm(SO_D)), kind="Втулка")


# =============================================================================================== СБ
def sheet_sb(pk):
    sh = E.Sheet("A3", title="Антенна плоскостная\nСборочный чертёж", code=C_ANT + "СБ", material="",
                 scale="2:1", mass="", sheet="1", sheets="1")
    k = 2.0
    ox, oy = 55.0, 175.0
    tr = K.T(ox, oy, k)
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    for L in [PATCH] + SLOTS:
        K.outline(sh, tr, L)
    for (x, y), d, n, pl in HB:
        if n == "стойка":
            sh.circle(tr(x, y), SO_HD / 2 * k)
    sh.circle(tr(C0, C0), PIN_D / 2 * k)
    tr_s = lambda a, b: (ox + k * b, oy + k * a)
    K.sma_plan(sh, tr_s, C0, legs=[(C0 - SMA["g1"], C0 - SMA["g0"]), (C0 + SMA["g0"], C0 + SMA["g1"])],
               contact=(C0 - 0.5, C0 + 0.5))
    K.axis(sh, tr(C0, -12), tr(C0, W + 2))
    K.axis(sh, tr(-2, C0), tr(W + 2, C0))
    K.hd(sh, tr(0, W), tr(W, W), oy + W * k + 9, fm(W) + "*", tpos=0.25)
    K.vd(sh, tr(0, 0), tr(0, W), ox - 9, fm(W) + "*")
    xc = tr(C0, 0)[0]
    E.cutmark(sh, (xc, oy + W * k + 24), (0, -1), "А", (1, 0))
    E.cutmark(sh, (xc, oy - 34), (0, 1), "А", (1, 0))
    K.posn(sh, tr(C0 + 4, C0 + 8), (ox + W * k + 12, oy + W * k + 4), 2)
    K.posn(sh, tr(C0 - SMA["xc"], -6), (ox - 12, oy - 22), 7, right=False)
    # ---- разрез А-А 4:1
    kS = 4.0
    sx, sz = 172.0, 205.0
    S = lambda u, z: (sx + kS * u, sz + kS * z)
    zA0, zA1, zB0, zB1 = 0.0, H1, H1 + H2, H1 + H2 + H3
    ph = PIN_HOLE / 2
    for z0, z1 in ((zA0, zA1), (zB0, zB1)):
        for u0, u1 in ((0, C0 - ph), (C0 + ph, W)):
            sh.poly([S(u0, z0), S(u1, z0), S(u1, z1), S(u0, z1)], hatch="xxxx")
    r = PIN_D / 2
    sh.poly([S(C0 - r, zA0), S(C0 + r, zA0), S(C0 + r, zB1), S(C0 - r, zB1)])
    for yy in (-SO_X, SO_X):
        u = C0 - yy
        R = SO_SL / 2
        sh.poly([S(u - R, zA1), S(u + R, zA1), S(u + R, zB0), S(u - R, zB0)])
        Rh = SO_HD / 2
        sh.poly([S(u - Rh, zB1), S(u + Rh, zB1), S(u + Rh, zB1 + SO_HH), S(u - Rh, zB1 + SO_HH)])
        Rn = SO_ND / 2
        sh.poly([S(u - Rn, zA0 - SO_NH), S(u + Rn, zA0 - SO_NH), S(u + Rn, zA0), S(u - Rn, zA0)])
    K.sma_edge(sh, lambda X, Z: S(W - X, Z), TS, center=TS / 2)
    K.axis(sh, S(C0, zA0 - 3), S(C0, zB1 + 3))
    ztop = S(0, zB1 + SO_HH)[1]
    zbot = S(0, zA0 - SO_NH)[1]
    E.view_label(sh, S(W / 2, 0)[0], ztop + 34, "А–А", "4:1")
    K.vd(sh, S(0, zA0), S(0, zB1), sx - 10, fm(zB1) + "*")
    K.vd(sh, S(0, zA1), S(0, zB0), sx - 22, fm(H2) + "*")
    K.posn(sh, S(7, H1 / 2), (S(7, 0)[0] + 6, zbot - 26), 1)
    K.posn(sh, S(9, zB0 + H3 / 2), (S(9, 0)[0] + 8, ztop + 16), 2)
    K.posn(sh, S(C0, zB0 - 1.0), (S(C0, 0)[0] + 8, ztop + 16), 3)
    K.posn(sh, S(C0 - SO_X, zA1 + 1.5), (S(C0 - SO_X, 0)[0] - 10, ztop + 16), 4, right=False)
    K.posn(sh, S(C0 + SO_X, zB1 + SO_HH / 2), (S(C0 + SO_X, 0)[0] - 4, ztop + 16), 5, right=False)
    K.posn(sh, S(C0 + SO_X, zA0 - SO_NH / 2), (S(C0 + SO_X, 0)[0] - 8, zbot - 26), 6, right=False)
    K.posn(sh, S(W + 6, TS / 2 + 2), (S(W + 6, 0)[0] + 4, ztop + 16), 7)
    rows = [["", "", "Детали", "", ""],
            ["1", C_A, "Плата А", "1", "питание"],
            ["2", C_B, "Плата Б", "1", "патч"],
            ["3", C_PIN, "Штырь", "1", ""],
            ["4", C_BUSH, "Втулка", "4", ""],
            ["", "", "Прочие изделия", "", ""],
            ["5", "", "Винт М2,5×8 полиамидный", "4", "допускается М2,5×10"],
            ["6", "", "Гайка М2,5 полиамидная", "4", ""],
            ["7", "", "Соединитель коаксиальный типа SMA (розетка)", "1", "торцевой, 50 Ом,"],
            ["", "", "", "", "под плату 1,0 мм"]]
    K.comp_table(sh, 30, 120, rows, widths=(12, 38, 80, 10, 48), h=7)
    tt = ["*Размеры для справок.",
          "Плату поз. 2 устанавливать проводящим рисунком (патчем) вверх; винты поз. 5 - со стороны платы поз. 2, "
          "гайки поз. 6 - снизу.",
          "Соединитель поз. 7 установить на торец платы поз. 1: центральный контакт - на микрополоску, выводы "
          "корпуса - на площадки верхнего слоя и на землю нижнего слоя; верхние выводы - целиком на площадках.",
          "Штырь поз. 3 вставить в отверстие платы поз. 1, нижний торец - заподлицо с нижней стороной платы; "
          "паять к площадке верхнего слоя платы поз. 1, после установки платы поз. 2 - к патчу. Штырь "
          "перпендикулярен платам и не касается земли платы поз. 1. Выступающий конец штыря подрезать заподлицо с "
          "патчем, наплыв припоя не более 0,3 мм.",
          "Паять припоем ПОС 61 ГОСТ 21931-76.",
          "Воздушный зазор между платами %s мм обеспечивается втулками поз. 4; платы параллельны. Втулки, винты и "
          "гайки - только полиамидные; металлические не применять." % fm(H2, 1),
          "КСВН антенны в полосе частот 5,0-6,0 ГГц - не более 1,3 (контроль после сборки).",
          "Соединитель поз. 7, винты и гайки показаны условно."]
    sh.tnotes(tt, x=234, y=66, width=178)
    pk.add(sh, C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", "2:1", kind="Сборочный_чертёж")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pk = K.Pkg(NAME, C_ANT, "антенна плоскостная (патч с двумя U-образными щелями) 5,0-6,0 ГГц, 2 платы FR4 "
                            "KB-6160 1,0 мм, воздушный зазор 3,0 мм")
    sheet_sb(pk)
    sheet_A1(pk)
    sheet_A2(pk)
    sheet_B1(pk)
    sheet_B2(pk)
    sheet_pin(pk)
    sheet_bush(pk)
    K.finish(pk, [(C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", 1, "2:1, разрез А-А 4:1"),
                  (C_A, "Плата А (питание, печатная, ГОСТ 2.417)", "A3", 2, "4:1, выносной элемент 10:1"),
                  (C_B, "Плата Б (патч, печатная, ГОСТ 2.417)", "A3", 2, "4:1, выносной элемент 10:1"),
                  (C_PIN, "Штырь", "A4", 1, "10:1"),
                  (C_BUSH, "Втулка", "A4", 1, "10:1")],
             "Чертежи_Patch_Uslot_5.0-6.0GHz_KB6160.pdf",
             extra=["A_FEED.dxf, B_PATCH.dxf - контур, медь слоёв и отверстия плат А и Б 1:1 (начало координат - левый "
                    "нижний угол платы, как на чертежах ЕСКД и в файлах фотошаблонов); PIN.dxf - контур штыря; "
                    "README_DXF.txt - описание слоёв. Для завода/станка."],
             vis_desc="наглядные листы (6 листов: общий вид и сборка; плата А верх; плата А низ и сверловка; плата Б; "
                      "координаты вершин щелей; штырь, стойки и требования к соединителю)",
             notes=["Геометрия - параметры модели разработчика и производственные дополнения (C:\\WORK\\prod\\patch50: "
                    "p50lib.P0, p50extra.EXTRA_PARAMS, построение geom50.py - тот же источник, что файлы фотошаблонов и "
                    "DXF пакета); отверстия, вырезы земли, площадки соединителя, патч и щели сверены с DXF 1:1 пакета.",
                    "Втулка ⌀5/⌀2,7×3,0±0,05 оформлена как изготавливаемая деталь (паспорт: высота ±0,05 - точнее "
                    "типовых покупных проставок); допускается покупная полиамидная проставка тех же размеров при "
                    "подтверждении высоты 3,0±0,05. Материал ПА 6 - принят (в паспорте «полиамид (нейлон)», "
                    "ε 3,2 в модели).",
                    "Винты М2,5×8 и гайки М2,5 полиамидные, соединитель SMA - покупные (прочие изделия), тип в исходных "
                    "данных не задан; на сборочном чертеже изображены условно (головка ⌀4,5×1,7, гайка ⌀5×2 - как в "
                    "модели CST).",
                    "Штырь ⌀1,5h9 - по паспорту (наглядный лист 6); длина заготовки 5,5 мм (номинал в сборе 5,07); "
                    "неуказанные отклонения ±IT14/2 и шероховатость Ra 3,2 приняты как общие.",
                    "Класс точности 4 по ГОСТ Р 53429 - по допуску травления ±0,03 мм (паспорт, п. 2); допуск толщины "
                    "плат ±0,1 мм - по паспорту. Нижний слой платы Б без меди (по файлам фотошаблонов)."])
