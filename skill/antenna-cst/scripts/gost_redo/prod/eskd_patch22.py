# -*- coding: utf-8 -*-
"""Комплект ЕСКД: патч с двумя U-щелями 2,2-2,9 ГГц, 2 платы FR4 KB-6160 1,5 мм на стойках 8 мм
(пакет Патч_две_U-щели_2платы_стойки8_FR4_KB-6160_2.2-2.9ГГц).
Документы: МГТУ.464656.257СБ (антенна), МГТУ.758754.258 (плата А - питание, 2 листа), МГТУ.758754.259 (плата Б -
патч, 2 листа), МГТУ.715111.260 (штырь).
Геометрия - C:\\WORK\\prod\\patch22\\geom22.py + runs\\prod\\params.txt (тот же источник, что Gerber и DXF пакета);
сверка с DXF 1:1 пакета (A_FEED.dxf, B_PATCH.dxf) - отверстия, вырезы и контуры меди (assert).
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" eskd_patch22.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\gost_redo\prod")
sys.path.insert(0, r"C:\WORK\prod\patch22")
import ezdxf                                       # noqa: E402
import geom22 as gm                                # noqa: E402
import eskd_prod as K                              # noqa: E402
from eskd_prod import E, fm                        # noqa: E402

NAME = "Патч_две_U-щели_2платы_стойки8_FR4_KB-6160_2.2-2.9ГГц"
C_ANT, C_A, C_B, C_PIN = "МГТУ.464656.257", "МГТУ.758754.258", "МГТУ.758754.259", "МГТУ.715111.260"
RUNS = Path(r"C:\WORK\prod\patch22\runs")
P = {ln.split("=")[0]: float(ln.split("=")[-1].replace(",", ".")) for ln in
     (RUNS / "prod" / "params.txt").read_text(errors="replace").splitlines() if "=" in ln}
G = gm.build(P)
W = G["dX"]                                          # 76,5625 (плата квадратная)
C0 = W / 2                                           # ось штыря в координатах платы
H1, H2, H3 = G["h1"], G["h2"], G["h3"]
TS = 1.5                                             # толщина плат (h1 = h3)
B_ = lambda x, y: (x + C0, y + C0)                   # модель (от оси штыря) -> координаты платы (от левого нижнего угла)

FEED = [B_(*p) for p in G["feed_poly"]]
SMA_PADS = [[B_(x1, y1), B_(x2, y1), B_(x2, y2), B_(x1, y2)] for x1, x2, y1, y2 in G["sma_pads"]]
GND = [B_(G["gnd"][0], G["gnd"][2]), B_(G["gnd"][1], G["gnd"][2]), B_(G["gnd"][1], G["gnd"][3]),
       B_(G["gnd"][0], G["gnd"][3])]
px0, px1, py0, py1 = G["patch"]["rect"]
PATCH = [B_(px0, py0), B_(px1, py0), B_(px1, py1), B_(px0, py1)]
U1 = [B_(*p) for p in G["patch"]["U1"]["poly"]]
U2 = [B_(*p) for p in G["patch"]["U2"]["poly"]]
HA = [(B_(x, y), d, n, pl) for x, y, d, n, pl in G["holes_A"]]
HB = [(B_(x, y), d, n, pl) for x, y, d, n, pl in G["holes_B"]]

# ---- сверка с DXF пакета
D3 = K.libpath.pkg_dir(NAME) / "03_Чертежи"
for fn, holes in (("A_FEED.dxf", G["holes_A"]), ("B_PATCH.dxf", G["holes_B"])):
    doc = ezdxf.readfile(str(D3 / fn))
    got = sorted((round(e.dxf.center[0], 3), round(e.dxf.center[1], 3), round(2 * e.dxf.radius, 3))
                 for e in doc.modelspace() if e.dxftype() == "CIRCLE" and e.dxf.layer.startswith("HOLES"))
    assert got == sorted((round(x, 3), round(y, 3), round(d, 3)) for x, y, d, _, _ in holes), (fn, got)
    if fn == "A_FEED.dxf":
        cl = sorted((round(e.dxf.center[0], 3), round(e.dxf.center[1], 3), round(2 * e.dxf.radius, 3))
                    for e in doc.modelspace() if e.dxftype() == "CIRCLE" and e.dxf.layer == "BOTTOM")
        assert cl == sorted((round(x, 3), round(y, 3), round(d, 3)) for x, y, d in G["gnd_clear"]), cl
    else:
        tops = [[(round(p[0], 3), round(p[1], 3)) for p in e.get_points()] for e in doc.modelspace()
                if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "TOP"]
        mine = [[(round(x, 3), round(y, 3)) for x, y in G["patch"][u]["poly"]] for u in ("U1", "U2")]
        assert all(m in tops for m in mine), "U-щели не совпали с DXF"

MAT = "Стеклотекстолит FR4 KB-6160, 1,5 мм"
L_T, wT, w0, dT = P["L_T"], P["w_T"], P["w0"], G["dT"]
PIN_D, PIN_HOLE, PIN_RING, PIN_L = gm.PIN_D, gm.PIN_HOLE, gm.PIN_RING_B, gm.PIN_BLANK
d4 = G["d4"]
SX, SW, SL, SE = P["sma_x"], P["sma_w"], P["sma_l"], P["sma_e"]
VIA_Y, VIA_D = P["via_y"], P["via_d"]
D_SO, D_CLR, D_KEY, D_KCLR, P_SO, K_X = P["d_hole"], P["d_clr"], P["d_key"], P["d_kclr"], P["p_so"], P["k_x"]


def pcb_mass(cu_mm2):
    holes = sum(math.pi * d * d / 4 for _, d, _, _ in HA)
    return K.pcb_mass(W * W - holes, TS, cu_mm2)


CU_A = abs(K.loop_area(FEED)) + sum(abs(K.loop_area(p)) for p in SMA_PADS) + \
    (G["gnd"][1] - G["gnd"][0]) * (G["gnd"][3] - G["gnd"][2]) - sum(math.pi * d * d / 4 for _, _, d in G["gnd_clear"])
CU_B = gm.patch_area(G) + math.pi * (PIN_RING ** 2 - PIN_HOLE ** 2) / 4


def holes_rows(H):
    grp = {}
    for (x, y), d, n, pl in H:
        grp.setdefault((d, pl, n), []).append((x, y))
    rows = []
    for (d, pl, n), pts in sorted(grp.items(), key=lambda t: -t[0][0]):
        dtxt = fm(d) + ("+0,1" if n == "штырь" else "")
        pad = {"штырь": fm(dT) if H is HA else fm(PIN_RING), "земля SMA": "в площадке"}.get(n, "-")
        pts = sorted(pts)
        for i in range(0, len(pts), 2):
            c = "; ".join("(%s; %s)" % (fm(x), fm(y)) for x, y in pts[i:i + 2])
            rows.append([dtxt, "есть" if pl else "нет", pad, str(len(pts)), c] if i == 0 else ["", "", "", "", c])
    return rows


def tt_pcb(gerb, two_side, extra):
    return [
        "Материал основания - стеклотекстолит фольгированный FR4 марки KB-6160 толщиной 1,5±0,1 мм "
        "(диэлектрическая проницаемость 4,3-4,45 на частоте 2,5 ГГц), фольга медная 35 мкм с двух сторон.",
        "Класс точности 3 по ГОСТ Р 53429-2009.",
        "Проводящий рисунок выполнять по файлам фотошаблонов %s_Top.gtl, %s_Bot.gbl и файлам сверловки "
        "(пакет, папка 01_Gerber_Rezonit\\%s); начало координат - левый нижний угол платы на главном виде. Размеры "
        "на чертеже - для контроля." % (gerb, gerb, gerb),
        "Предельные отклонения размеров элементов проводящего рисунка ±0,05 мм, "
        "неуказанных диаметров отверстий ±0,1 мм.",
        "Отверстия - по таблице; диаметры указаны после металлизации."] + extra + [
        "Покрытие открытой меди - иммерсионное золото (предпочтительно) или горячее лужение. Паяльную маску и "
        "маркировку не наносить.",
        "Проводящий рисунок показан штриховкой%s." % ("; вид Б - нижний слой (вид со стороны нижнего слоя)"
                                                     if two_side else "")]


def left_view(sh, xl, oy, k, label=True):
    """Вид слева (плата с ребра) и стрелка Б на нижнюю сторону."""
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
    for (x, y), d, n, pl in HA:
        K.hole(sh, tr, x, y, d, cross=d > 1)


def draw_A_bot(sh, tr):
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    K.copper(sh, tr, [GND], hatch="\\\\\\\\")
    for x, y, d in G["gnd_clear"]:
        X, Y = B_(x, y)
        K.disk(sh, tr, X, Y, d)
    for (x, y), d, n, pl in HA:
        K.hole(sh, tr, x, y, d, cross=d > 1)


def draw_B_top(sh, tr, cross=True):
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    K.copper(sh, tr, [PATCH], holes=[U1, U2])
    for (x, y), d, n, pl in HB:
        K.hole(sh, tr, x, y, d, cross=cross and d > 1)


def draw_B_bot(sh, tr):
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    K.disk(sh, tr, C0, C0, PIN_RING, hatch="\\\\\\\\")
    for (x, y), d, n, pl in HB:
        K.hole(sh, tr, x, y, d, cross=d > 1)


def hole_dims(sh, tr, yb, xr):
    """Размеры расположения отверстий стоек и ключа (от оси штыря)."""
    a, b = C0 - P_SO, C0 + P_SO
    K.hd(sh, tr(a, a), tr(b, a), yb, fm(2 * P_SO))
    K.vd(sh, tr(b, a), tr(b, b), xr, fm(2 * P_SO))


# =============================================================================================== плата А
def sheet_A1(pk):
    k = 2.0
    sh = E.Sheet("A3", title="Плата А", code=C_A, material=MAT, scale="2:1", mass=K.kg(pcb_mass(CU_A)),
                 sheet="1", sheets="2")
    ox, oy = 45.0, 97.0
    tr = K.T(ox, oy, k)
    draw_A_top(sh, tr)
    K.axis(sh, tr(C0, -3), tr(C0, W + 3))
    K.axis(sh, tr(-3, C0), tr(W + 3, C0))
    K.hd(sh, tr(0, W), tr(W, W), oy + W * k + 18, fm(W) + "±0,1")
    K.vd(sh, tr(0, 0), tr(0, W), ox - 18, fm(W) + "±0,1")
    K.hd(sh, tr(0, W), tr(C0, C0), oy + W * k + 9, fm(C0))
    K.vd(sh, tr(0, 0), tr(C0, C0), ox - 9, fm(C0))
    hole_dims(sh, tr, oy - 9, ox + W * k + 9)
    yL = C0 - L_T
    K.vd(sh, tr(C0 + wT / 2, yL), tr(C0, C0), tr(C0 + 9, 0)[0], fm(L_T))
    K.vd(sh, tr(C0 + w0 / 2, 0), tr(C0 + w0 / 2, yL), tr(C0 + 9, 0)[0], fm(yL))
    K.note(sh, tr(C0 - wT / 2, C0 - 7), tr(C0 - 12, C0 - 4), "%s" % fm(wT), right=False, arrow=True)
    sh.diam(tr(C0, C0), dT / 2 * k, 135, "⌀%s" % fm(dT))
    K.dmark(sh, tr(C0, 4.0), 9.0, "А", tr(C0 - 16, 12), right=False)
    left_view(sh, ox + W * k + 30, oy, k)
    sh.table(245, 280, ["⌀ отв., мм", "Металлизация", "⌀ площадки, мм", "Кол.", "Координаты центров (X; Y), мм"],
             holes_rows(HA), [18, 24, 26, 10, 90], title="Таблица отверстий")
    tt = tt_pcb("A_FEED", True, [
        "Отверстие ⌀%s+0,1 - под штырь ⌀%s; площадка ⌀%s только на верхнем слое, в нижнем слое - вырез меди "
        "⌀%s (по листу 2)." % (fm(PIN_HOLE), fm(PIN_D), fm(dT), fm(d4)),
        "Медь отстоит от кромок платы на %s мм, от торца Y = 0 (торец соединителя) - на %s мм." % (
            fm(gm.EDGE), fm(gm.EDGE_SMA))])
    sh.tnotes(tt, x=234, y=66, width=178)
    pk.add(sh, C_A, "Плата А", "A3", "2:1", "1", "2", kind="Плата_А_лист1")


def sheet_A2(pk):
    sh = E.Sheet("A3", code=C_A, sheet="2", form="2a")
    k = 2.0
    ox, oy = 45.0, 60.0
    tr = K.T(ox, oy, k, mirror_w=W)
    draw_A_bot(sh, tr)
    K.axis(sh, tr(C0, -3), tr(C0, W + 3))
    K.axis(sh, tr(-3, C0), tr(W + 3, C0))
    E.view_label(sh, ox + 10, oy + W * k + 9, "Б")
    sh.diam(tr(C0, C0), d4 / 2 * k, 45, "⌀%s" % fm(d4))
    c = tr(C0 + P_SO, C0 + P_SO)
    sh.diam(c, D_CLR / 2 * k, -45, "4 выреза ⌀%s" % fm(D_CLR))
    c = tr(C0 + K_X, C0)
    sh.diam(c, D_KCLR / 2 * k, 165, "⌀%s" % fm(D_KCLR))
    K.hd(sh, tr(W, 0), tr(W - gm.EDGE, 0), oy - 10, fm(gm.EDGE))
    # выносной элемент А (10:1): ввод соединителя, верхний слой
    k5 = 10.0
    x0w, x1w, y0w, y1w = C0 - 6.0, C0 + 6.0, 0.0, 6.5
    sx, sy = 245.0, 130.0
    trd = K.T(sx - k5 * x0w, sy - k5 * y0w, k5)
    m0 = K.mark(sh)
    draw_A_top(sh, trd)
    w_, h_ = (x1w - x0w) * k5, (y1w - y0w) * k5
    K.clip_frame(sh, m0, sx, sy - 0.0001, w_, h_,
                 lambda p: 0 <= (p[0] - trd.ox) / k5 <= W and 0 <= (p[1] - trd.oy) / k5 <= W)
    xa, xb = C0 + SX - SW / 2, C0 + SX + SW / 2
    y2 = C0 + G["sma_pads"][0][3]
    K.axis(sh, trd(C0, -1), trd(C0, y1w + 1))
    K.hd(sh, trd(xa, y2), trd(xb, y2), sy + h_ + 8, fm(SW))
    K.hd(sh, trd(C0 + w0 / 2, 6.0), trd(xa, y2), sy + h_ + 16, fm(xa - C0 - w0 / 2))
    K.hd(sh, trd(C0 - w0 / 2, 6.0), trd(C0 + w0 / 2, 6.0), sy + h_ + 8, fm(w0))
    K.vd(sh, trd(xb, gm.EDGE_SMA), trd(xb, y2), sx + w_ + 8, fm(y2 - gm.EDGE_SMA))
    K.vd(sh, trd(xb, gm.EDGE_SMA), trd(xb, 0), sx + w_ + 8, fm(gm.EDGE_SMA))
    K.vd(sh, trd(C0 - SX, 0), trd(C0 - SX, VIA_Y), sx - 10, fm(VIA_Y))
    K.hd(sh, trd(C0 - SX, VIA_Y), trd(C0 + SX, VIA_Y), sy - 10, fm(2 * SX))
    E.view_label(sh, sx + w_ / 2, sy + h_ + 30, "А", "10:1")
    sh.tnotes(["Вид Б - нижний слой (земля), вид со стороны нижнего слоя. Выносной элемент А - верхний слой "
               "(место установки соединителя); площадки симметричны относительно оси платы."],
              x=234, y=24, width=178)
    pk.add(sh, C_A, "Плата А", "A3", "2:1", "2", "2", kind="Плата_А_лист2")


# =============================================================================================== плата Б
def sheet_B1(pk):
    k = 2.0
    sh = E.Sheet("A3", title="Плата Б", code=C_B, material=MAT, scale="2:1", mass=K.kg(pcb_mass(CU_B)),
                 sheet="1", sheets="2")
    ox, oy = 45.0, 97.0
    tr = K.T(ox, oy, k)
    draw_B_top(sh, tr)
    K.axis(sh, tr(C0, -3), tr(C0, W + 3))
    K.axis(sh, tr(-3, C0), tr(W + 3, C0))
    K.hd(sh, tr(0, W), tr(W, W), oy + W * k + 18, fm(W) + "±0,1")
    K.vd(sh, tr(0, 0), tr(0, W), ox - 18, fm(W) + "±0,1")
    K.hd(sh, tr(0, W), tr(C0, C0), oy + W * k + 9, fm(C0))
    K.vd(sh, tr(0, 0), tr(C0, C0), ox - 9, fm(C0))
    hole_dims(sh, tr, oy - 9, ox + W * k + 9)
    X0p, X1p, Y0p, Y1p = PATCH[0][0], PATCH[1][0], PATCH[0][1], PATCH[2][1]
    K.hd(sh, tr(X0p, Y1p), tr(X1p, Y1p), tr(0, 68.0)[1], fm(X1p - X0p))
    K.hd(sh, tr(X0p, Y0p), tr(C0, C0), tr(0, 7.8)[1], fm(C0 - X0p))
    K.vd(sh, tr(X0p, Y0p), tr(X0p, Y1p), tr(X0p, 0)[0] - 8, fm(Y1p - Y0p))
    K.dmark(sh, tr(C0 - 4.5, C0), 26.0, "А", tr(X1p + 4, Y1p + 6))
    left_view(sh, ox + W * k + 30, oy, k)
    sh.table(245, 280, ["⌀ отв., мм", "Металлизация", "⌀ площадки, мм", "Кол.", "Координаты центров (X; Y), мм"],
             holes_rows(HB), [18, 24, 26, 10, 90], title="Таблица отверстий")
    tt = tt_pcb("B_PATCH", True, [
        "Отверстие ⌀%s+0,1 - под штырь ⌀%s; в нижнем слое - площадка ⌀%s, остальная медь нижнего слоя "
        "удаляется." % (fm(PIN_HOLE), fm(PIN_D), fm(PIN_RING)),
        "Плата устанавливается проводящим рисунком (патчем) вверх; ключевое отверстие ⌀%s совмещается с "
        "отверстием платы А." % fm(D_KEY)])
    sh.tnotes(tt, x=234, y=66, width=178)
    pk.add(sh, C_B, "Плата Б", "A3", "2:1", "1", "2", kind="Плата_Б_лист1")


def sheet_B2(pk):
    sh = E.Sheet("A3", code=C_B, sheet="2", form="2a")
    k = 4.0
    U1p, U2p = G["patch"]["U1"], G["patch"]["U2"]
    x0w, x1w, y0w, y1w = C0 - 15.0, C0 + 16.5, C0 - 13.5, C0 + 13.5
    sx, sy = 70.0, 60.0
    tr = K.T(sx - k * x0w, sy - k * y0w, k)
    m0 = K.mark(sh)
    draw_B_top(sh, tr, cross=False)
    w, h = (x1w - x0w) * k, (y1w - y0w) * k
    K.clip_frame(sh, m0, sx, sy, w, h, lambda p: True)
    K.axis(sh, tr(C0, y0w - 1), tr(C0, y1w + 1))
    K.axis(sh, tr(x0w - 1, C0), tr(x1w + 1, C0))
    # большая щель U2 (основание у -x, плечи к +x)
    xo2, xi2, xe2, yb2, w2 = U2p["x_out"] + C0, U2p["x_in"] + C0, U2p["x_end"] + C0, U2p["yb"], U2p["w"]
    xo1, xi1, xe1, yb1, w1 = U1p["x_out"] + C0, U1p["x_in"] + C0, U1p["x_end"] + C0, U1p["yb"], U1p["w"]
    ytop = sy + h
    K.hd(sh, tr(xo2, C0 + yb2 + w2 / 2), tr(C0, C0), ytop + 8, fm(C0 - xo2))
    K.hd(sh, tr(C0, C0), tr(xe2, C0 + yb2 + w2 / 2), ytop + 8, fm(xe2 - C0))
    K.hd(sh, tr(xo2, C0 + yb2), tr(xi2, C0 + yb2), ytop + 16, fm(w2))
    K.vd(sh, tr(xo2, C0 - yb2 - w2 / 2), tr(xo2, C0 + yb2 + w2 / 2), sx - 10, fm(2 * yb2 + w2))
    K.vd(sh, tr(xe2, C0 + yb2 - w2 / 2), tr(xe2, C0 + yb2 + w2 / 2), sx - 10, fm(w2))
    # малая щель U1 (основание у +x, плечи к -x)
    K.hd(sh, tr(C0, C0), tr(xe1, C0 - yb1 - w1 / 2), sy - 8, fm(xe1 - C0))
    K.hd(sh, tr(C0, C0), tr(xo1, C0 - yb1 - w1 / 2), sy - 16, fm(xo1 - C0))
    K.hd(sh, tr(xi1, C0 - yb1), tr(xo1, C0 - yb1), sy - 24, fm(w1))
    K.vd(sh, tr(xo1, C0 - yb1 - w1 / 2), tr(xo1, C0 + yb1 + w1 / 2), sx + w + 10, fm(2 * yb1 + w1))
    K.vd(sh, tr(xo1, C0 + yb1 - w1 / 2), tr(xo1, C0 + yb1 + w1 / 2), sx + w + 22, fm(w1))
    E.view_label(sh, sx + w / 2, ytop + 26, "А", "4:1")
    # вид Б (нижний слой) 1:1
    k1 = 1.0
    ox, oy = 300.0, 150.0
    trb = K.T(ox, oy, k1, mirror_w=W)
    draw_B_bot(sh, trb)
    E.view_label(sh, ox + W / 2, oy + W + 9, "Б", "1:1")
    sh.diam(trb(C0, C0), PIN_RING / 2, 45, "⌀%s" % fm(PIN_RING))
    sh.tnotes(["А - верхний слой (патч с U-образными щелями, щели показаны без штриховки); размеры щелей - от оси "
               "отверстия штыря. Щели симметричны относительно горизонтальной оси. Вид Б - нижний слой."],
              x=234, y=24, width=178)
    pk.add(sh, C_B, "Плата Б", "A3", "", "2", "2", kind="Плата_Б_лист2")


# =============================================================================================== штырь
def sheet_pin(pk):
    vol = math.pi * PIN_D ** 2 / 4 * PIN_L
    K.sheet_rod(pk, C_PIN, "Штырь", "Медь М1 ГОСТ 859-2014", "⌀%s" % fm(PIN_D), PIN_D,
                "%s±0,1" % fm(PIN_L, 1), PIN_L, 5.0, vol * K.RHO_CU,
                ["Допускается латунь Л63 ГОСТ 15527-2004.",
                 "Неуказанные предельные отклонения размеров ±IT14/2.",
                 "Заусенцы не допускаются.",
                 "Покрытие - горячее лужение припоем ПОС 61.",
                 "Длина - с припуском: верхний конец после пайки подрезается по месту (по сборочному чертежу %s)."
                 % (C_ANT + "СБ")],
                chamfer=(0.2, "0,2×45°"), kind="Штырь", D_tol=("", "-0,02"))


# =============================================================================================== СБ
def sheet_sb(pk):
    sh = E.Sheet("A3", title="Антенна плоскостная\nСборочный чертёж", code=C_ANT + "СБ", material="",
                 scale="1:1", mass="", sheet="1", sheets="1")
    # ---- вид сверху 1:1 (со стороны платы Б)
    k = 1.0
    ox, oy = 50.0, 160.0
    tr = K.T(ox, oy, k)
    K.outline(sh, tr, [(0, 0), (W, 0), (W, W), (0, W)])
    for L in [PATCH, U1, U2]:
        K.outline(sh, tr, L)
    for (x, y), d, n, pl in HB:
        if n.startswith("стойка"):
            sh.circle(tr(x, y), 5.5 / 2 * k)                        # головка винта (условно)
    sh.circle(tr(C0, C0), PIN_D / 2 * k)
    tr_s = lambda a, b: (ox + k * b, oy + k * a)
    K.sma_plan(sh, tr_s, C0, legs=[(C0 - SX - SW / 2, C0 - SX + SW / 2), (C0 + SX - SW / 2, C0 + SX + SW / 2)],
               contact=(C0 - 0.5, C0 + 0.5))
    K.axis(sh, tr(C0, -14), tr(C0, W + 3))
    K.axis(sh, tr(-3, C0), tr(W + 3, C0))
    K.hd(sh, tr(0, W), tr(W, W), oy + W + 9, fm(W) + "*", tpos=0.25)
    K.vd(sh, tr(0, 0), tr(0, W), ox - 9, fm(W) + "*")
    # секущая плоскость А-А по оси x = 0 (вертикаль через ось штыря), взгляд в сторону +X
    xc = tr(C0, 0)[0]
    E.cutmark(sh, (xc, oy + W + 24), (0, -1), "А", (1, 0))
    E.cutmark(sh, (xc, oy - 26), (0, 1), "А", (1, 0))
    K.posn(sh, tr(C0 + 10, C0 + 20), (ox + W + 14, oy + W + 4), 2)
    K.posn(sh, tr(C0 - SX, -4), (ox - 14, oy - 14), 6, right=False)
    # ---- разрез А-А 2:1: горизонталь u = W - Y (соединитель справа), вертикаль z
    kS = 2.0
    sx, sz = 170.0, 205.0
    S = lambda u, z: (sx + kS * u, sz + kS * z)
    zA0, zA1, zB0, zB1 = 0.0, H1, H1 + H2, H1 + H2 + H3
    ph = PIN_HOLE / 2
    for z0, z1 in ((zA0, zA1), (zB0, zB1)):
        for u0, u1 in ((0, C0 - ph), (C0 + ph, W)):
            sh.poly([S(u0, z0), S(u1, z0), S(u1, z1), S(u0, z1)], hatch="xxxx")
    # штырь (не рассекается), от низа платы А до верха платы Б
    r = PIN_D / 2
    sh.poly([S(C0 - r, zA0), S(C0 + r, zA0), S(C0 + r, zB1), S(C0 - r, zB1)])
    # стойки и винты за секущей плоскостью (x = +32): видимые контуры
    for yy in (-P_SO, P_SO):
        u = C0 - yy
        sh.poly([S(u - 2.75, zA1), S(u + 2.75, zA1), S(u + 2.75, zB0), S(u - 2.75, zB0)])
        sh.poly([S(u - 2.75, zB1), S(u + 2.75, zB1), S(u + 2.75, zB1 + 2.4), S(u - 2.75, zB1 + 2.4)])
        sh.poly([S(u - 2.75, zA0 - 2.4), S(u + 2.75, zA0 - 2.4), S(u + 2.75, zA0), S(u - 2.75, zA0)])
    K.sma_edge(sh, lambda X, Z: S(W - X, Z), TS, center=TS / 2)     # соединитель: X - наружу от торца
    K.axis(sh, S(C0, zA0 - 5), S(C0, zB1 + 5))
    E.view_label(sh, S(W / 2, 0)[0], S(0, zB1)[1] + 30, "А–А", "2:1")
    K.vd(sh, S(0, zA0), S(0, zB1), sx - 10, fm(zB1) + "*")
    K.vd(sh, S(0, zA1), S(0, zB0), sx - 22, fm(H2) + "*")
    yb = S(0, zA0 - 2.4)[1]
    K.posn(sh, S(20, H1 / 2), (S(20, 0)[0] + 6, yb - 12), 1)
    K.posn(sh, S(24, zB0 + H3 / 2), (S(24, 0)[0] + 8, S(0, zB1)[1] + 12), 2)
    K.posn(sh, S(C0, zB0 - 2.0), (S(C0, 0)[0] + 8, S(0, zB1)[1] + 12), 3)
    K.posn(sh, S(C0 - P_SO, zA1 + 3), (S(C0 - P_SO, 0)[0] - 10, S(0, zB1)[1] + 12), 4, right=False)
    K.posn(sh, S(C0 + P_SO, zA0 - 1.2), (S(C0 + P_SO, 0)[0] - 6, yb - 12), 5, right=False)
    K.posn(sh, S(W + 6, TS / 2 + 2), (S(W + 6, 0)[0] + 4, S(0, zB1)[1] + 12), 6)
    rows = [["", "", "Детали", "", ""],
            ["1", C_A, "Плата А", "1", "питание"],
            ["2", C_B, "Плата Б", "1", "патч"],
            ["3", C_PIN, "Штырь", "1", ""],
            ["", "", "Прочие изделия", "", ""],
            ["4", "", "Стойка М3×8 полиамидная", "4", "резьба внутр. с двух"],
            ["", "", "", "", "сторон; 8,0 +0,1/-0,2"],
            ["5", "", "Винт М3×5 полиамидный", "8", ""],
            ["6", "", "Соединитель коаксиальный типа SMA (розетка)", "1", "торцевой, 50 Ом,"],
            ["", "", "", "", "под плату 1,5-1,6 мм"]]
    K.comp_table(sh, 30, 128, rows, widths=(12, 38, 80, 10, 48), h=7)
    tt = ["*Размеры для справок.",
          "Платы поз. 1 и 2 собрать с совмещением ключевых отверстий ⌀%s (X = %s; Y = %s); плату поз. 2 - "
          "проводящим рисунком (патчем) вверх." % (fm(D_KEY), fm(C0 + K_X), fm(C0)),
          "Соединитель поз. 6 установить на торец платы поз. 1: центральный контакт - на микрополоску, выводы "
          "корпуса - на площадки верхнего слоя и на землю нижнего слоя.",
          "Штырь поз. 3 вставить в отверстие платы поз. 1 снизу, нижний торец - заподлицо с нижней стороной платы; "
          "паять к площадке верхнего слоя платы поз. 1, после установки платы поз. 2 - к патчу. Штырь не должен "
          "касаться земли платы поз. 1. Выступающий конец штыря подрезать заподлицо с патчем, выступ не более "
          "0,2 мм.",
          "Паять припоем ПОС 61 ГОСТ 21931-76.",
          "Стойки поз. 4 и винты поз. 5 - только полиамидные; металлические не применять.",
          "КСВН антенны в полосе частот 2,2-2,9 ГГц - не более 1,4 (контроль после сборки).",
          "Соединитель поз. 6, головки винтов и стойки показаны условно."]
    sh.tnotes(tt, x=234, y=66, width=178)
    pk.add(sh, C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", "1:1", kind="Сборочный_чертёж")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pk = K.Pkg(NAME, C_ANT, "антенна плоскостная (патч с двумя U-образными щелями) 2,2-2,9 ГГц, 2 платы FR4 "
                            "KB-6160 1,5 мм на стойках 8 мм")
    sheet_sb(pk)
    sheet_A1(pk)
    sheet_A2(pk)
    sheet_B1(pk)
    sheet_B2(pk)
    sheet_pin(pk)
    K.finish(pk, [(C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", 1, "1:1, разрез А-А 2:1"),
                  (C_A, "Плата А (питание, печатная, ГОСТ 2.417)", "A3", 2, "2:1, выносной элемент 5:1"),
                  (C_B, "Плата Б (патч, печатная, ГОСТ 2.417)", "A3", 2, "2:1, выносной элемент 4:1, вид Б 1:1"),
                  (C_PIN, "Штырь", "A4", 1, "5:1")],
             "Чертежи_Patch_Uslot_2.2-2.9GHz_KB6160.pdf",
             extra=["A_FEED.dxf, B_PATCH.dxf - контур, медь слоёв и отверстия плат А и Б 1:1 (начало координат - ось "
                    "штыря; на чертежах ЕСКД X = x + 38,28, Y = y + 38,28); PIN_shtyr.dxf - контур штыря; "
                    "README_DXF.txt - описание слоёв. Для завода/станка."],
             vis_desc="наглядные листы (5 листов: сборка; плата А верх; плата А низ и сверловка; плата Б; штырь и "
                      "спецификация)",
             notes=["Геометрия - параметры производственной модели (C:\\WORK\\prod\\patch22\\runs\\prod\\params.txt, "
                    "построение geom22.py - тот же источник, что файлы фотошаблонов и DXF пакета); отверстия, вырезы "
                    "земли и U-щели сверены с DXF 1:1 пакета.",
                    "Стойки М3×8 и винты М3×5 полиамидные, соединитель SMA - покупные (прочие изделия), конкретный тип в "
                    "исходных данных не задан; на сборочном чертеже изображены условно (головка винта ⌀5,5).",
                    "Штырь: материал и допуски - по паспорту пакета (⌀3,16 -0,02, заготовка 12,0±0,1, медь М1 или "
                    "латунь Л63, лужёный); неуказанные отклонения ±IT14/2 и шероховатость Ra 3,2 приняты как общие.",
                    "Класс точности 3 по ГОСТ Р 53429 - по допуску травления ±0,05 мм и минимальному зазору 0,9 мм.",
                    "Толщина плат 1,5±0,1 мм и диапазон ε - по паспорту (п. 2: отклонение толщины ±10 % выводит КСВН "
                    "за 1,4 - входной контроль)."])
