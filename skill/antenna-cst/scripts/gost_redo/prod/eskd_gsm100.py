# -*- coding: utf-8 -*-
"""Комплект ЕСКД: печатный диполь B8+B3 на плате 100 x 40 (пакет Диполь_печатный_B8-B3_100x40_...).
Документы: МГТУ.464651.255СБ (антенна, сборочный чертёж), МГТУ.758753.256 (плата печатная, 2 листа).
Геометрия - C:\\WORK\\gsm80\\pkg100x40\\geom100.py + dip\\best_100x40_F.json (тот же источник, что Gerber пакета);
сверка с DXF 1:1 пакета (03_Чертежи\\GSM_B8B3_dipol_100x40.dxf) - вершины контуров меди и отверстия (assert).
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" eskd_gsm100.py"""
import json
import sys

sys.path.insert(0, r"C:\WORK\gost_redo\prod")
sys.path.insert(0, r"C:\WORK\gsm80")
sys.path.insert(0, r"C:\WORK\gsm80\pkg100x40")
import ezdxf                                       # noqa: E402
import diplib as gl                                # noqa: E402
import geom100 as geom                             # noqa: E402
import eskd_prod as K                              # noqa: E402
from eskd_prod import E, fm                        # noqa: E402

NAME = "Диполь_печатный_B8-B3_100x40_торцевой_SMA_FR4_0.88-0.96_1.71-1.88ГГц"
C_ANT, C_PCB = "МГТУ.464651.255", "МГТУ.758753.256"
P = dict(gl.SLEEVE, **json.load(open(gl.ROOT / "best_100x40_F.json", encoding="utf-8")))
G = geom.build(P)
Lb, Wb, TH = P["Lb"], P["Wb"], P["t_sub"]
YS = Wb / 2


def loops(layer):
    out, holes = [], []
    for L in geom.union_loops(G[layer]):
        (out if geom.area(L) > 0 else holes).append([(x, y + YS) for x, y in L])
    return out, holes


TOP, TOPH = loops("top")
BOT, BOTH = loops("bot")
VIAS = [(x, y + YS, d) for x, y, d, _ in G["vias"]]
PADS_T = [(x, y + YS, d) for x, y, d in G["pads_top"]]
PADS_B = [(x, y + YS, d) for x, y, d in G["pads_bot"]]

pkgdir = K.libpath.pkg_dir(NAME)
doc = ezdxf.readfile(str(pkgdir / "03_Чертежи" / "GSM_B8B3_dipol_100x40.dxf"))
dx = {"COPPER_TOP": set(), "COPPER_BOT": set()}
for e in doc.modelspace():
    if e.dxftype() == "LWPOLYLINE" and e.dxf.layer in dx:
        dx[e.dxf.layer] |= {(round(x, 3), round(y, 3)) for x, y, *_ in e.get_points()}
mine = {"COPPER_TOP": {(round(x, 3), round(y - YS, 3)) for L in TOP + TOPH for x, y in L},
        "COPPER_BOT": {(round(x, 3), round(y - YS, 3)) for L in BOT + BOTH for x, y in L}}
for k_ in dx:
    assert dx[k_] == mine[k_], (k_, dx[k_] ^ mine[k_])
drl = sorted((round(e.dxf.center[0], 3), round(e.dxf.center[1], 3)) for e in doc.modelspace()
             if e.dxftype() == "CIRCLE" and e.dxf.layer == "DRILL_PTH")
assert drl == sorted((round(x, 3), round(y - YS, 3)) for x, y, d in VIAS), drl

X0, XV, W2 = G["x0"], G["xv"], G["W2"]
xf, g = P["xf"], P["g"]
tp, hp, L3, w3, s3 = P["tp"], P["hp"], P["L3"], P["w3"], P["s3"]
xn, wn, tn0, yn = P["xn"], P["wn"], P["tn0"], P["yn"]
wcen, ws, Lsl, Lsn, wsn = P["wcen"], P["ws"], P["Lsl"], P["Lsn"], P["wsn"]
skg, sky = P["skg"], P["sky"]
ehd, ehs, ehb = P["ehd"], P["ehs"], P["ehb"]
ec, PULL = P["ec"], geom.PULL
SP = G["sma_pad"]
XE = Lb - ec - ehd - ehs                             # начало прорези концевой нагрузки
# ступени микрополоски (нижний слой): от торца к переходу
LINE = sorted([(r[1], r[2], r[4] - r[3]) for r in G["bot"][:-2]])
CU_T = sum(geom.area(L) for L in geom.union_loops(G["top"]))
CU_B = sum(geom.area(L) for L in geom.union_loops(G["bot"]))
MASS = K.pcb_mass(Lb * Wb, TH, CU_T + CU_B)
MAT = "Стеклотекстолит FR4, 1,0 мм"
HOLE_D, PAD_D = VIAS[0][2], PADS_B[0][2]


def board_top(sh, tr):
    K.outline(sh, tr, [(0, 0), (Lb, 0), (Lb, Wb), (0, Wb)])
    K.copper(sh, tr, TOP, holes=TOPH)
    for x, y, d in PADS_T:
        K.disk(sh, tr, x, y, d, hatch="////")
    for x, y, d in VIAS:
        K.hole(sh, tr, x, y, d, cross=False)


def board_bot(sh, tr):
    K.outline(sh, tr, [(0, 0), (Lb, 0), (Lb, Wb), (0, Wb)])
    K.copper(sh, tr, BOT, hatch="\\\\\\\\", holes=BOTH)
    for x, y, d in PADS_B:
        K.disk(sh, tr, x, y, d, hatch="\\\\\\\\")
    for x, y, d in VIAS:
        K.hole(sh, tr, x, y, d, cross=False)


def tt_pcb():
    return [
        "Материал основания - стеклотекстолит фольгированный FR4 (Tg 135) толщиной 1,0 мм, фольга медная 35 мкм "
        "с двух сторон.",
        "Класс точности 4 по ГОСТ Р 53429-2009.",
        "Проводящий рисунок выполнять по файлам фотошаблонов ANT_B8B3_Top.gtl (верхний слой), "
        "ANT_B8B3_Bot.gbl (нижний слой) и файлу сверловки ANT_B8B3_PTH.drl (пакет, папка "
        "01_Gerber_Rezonit\\ANT_B8B3_100x40); начало координат - левый нижний угол платы на главном виде. Размеры на "
        "чертеже - для контроля.",
        "Предельные отклонения размеров элементов проводящего рисунка ±0,03 мм (щели 0,35 мм и проводника 0,33 мм - "
        "с компенсацией подтравливания).",
        "Медь отстоит от кромок платы и от торца X = 0 на %s мм." % fm(ec),
        "Отверстия - по таблице; диаметры указаны после металлизации.",
        "Покрытие открытой меди - иммерсионное золото или горячее лужение. Паяльную маску и маркировку не "
        "наносить.",
        "Проводящий рисунок показан штриховкой; вид Б - нижний слой (вид со стороны нижнего слоя)."]


def sheet_pcb1(pk):
    sh = E.Sheet("A3", title="Плата", code=C_PCB, material=MAT, scale="1:1", mass=K.kg(MASS), sheet="1", sheets="2")
    k = 1.0
    ox, oy = 45.0, 190.0
    tr = K.T(ox, oy, k)
    board_top(sh, tr)
    Pt = tr
    yT, yB = oy + Wb, oy
    K.vd(sh, Pt(0, 0), Pt(0, Wb), ox - 9, fm(Wb) + "±0,1")
    K.hd(sh, Pt(0, Wb), Pt(Lsn, YS + wcen / 2 + wsn), yT + 8, fm(Lsn))
    K.hd(sh, Pt(0, Wb), Pt(Lsl, YS + wcen / 2 + ws), yT + 16, fm(Lsl))
    K.hd(sh, Pt(0, Wb), Pt(xf, Wb - ec), yT + 24, fm(xf))
    K.hd(sh, Pt(0, Wb), Pt(Lb, Wb), yT + 32, fm(Lb) + "±0,1")
    K.hd(sh, Pt(0, 0), Pt(xf + skg, ec), yB - 8, fm(xf + skg))
    K.hd(sh, Pt(0, 0), Pt(X0 + xn, YS - sky), yB - 16, fm(X0 + xn))
    K.hd(sh, Pt(0, 0), Pt(X0 + L3 + s3, YS - w3 / 2 - s3), yB - 24, fm(X0 + L3 + s3))
    K.hd(sh, Pt(0, 0), Pt(XE, ec), yB - 32, fm(XE))
    K.hd(sh, Pt(0, 0), Pt(Lb - ec, ec), yB - 40, fm(Lb - ec))
    K.dmark(sh, Pt(52.0, YS), 7.5, "А", Pt(60, 29))
    K.dmark(sh, Pt(X0 + L3 + s3, YS), 3.0, "В", Pt(79, 29))
    K.dmark(sh, Pt(Lsn, YS + 5.3), 4.0, "Г", Pt(20, 29.5), right=False)
    K.dmark(sh, Pt(52.5, Wb - 1.2), 4.0, "Ж", Pt(57, Wb + 7))
    K.dmark(sh, Pt(XE + 0.5, YS), 3.0, "И", Pt(94, 29))
    xl = ox + Lb * k + 22
    sh.rect(xl, oy, TH * k, Wb * k)
    K.hd(sh, (xl, oy + Wb * k), (xl + TH * k, oy + Wb * k), oy + Wb * k + 7, fm(TH, 1) + "±0,1")
    ya = oy + Wb * k * 0.5
    sh.line((xl - 11, ya), (xl - 1.2, ya), E.LW_THIN, track=False)
    sh.arrow((xl - 0.7, ya), (1, 0), L=3.5, Wd=1.3)
    sh.text(xl - 7.5, ya + 4.5, "Б", size=E.S50)
    ox2 = 220.0
    trb = K.T(ox2, oy, k, mirror_w=Lb)
    board_bot(sh, trb)
    Q = trb
    E.view_label(sh, ox2 + 12, yT + 10, "Б")
    xs = [a for a, b, w in LINE]
    K.hd(sh, Q(0, Wb), Q(LINE[-1][0], YS + LINE[-1][2] / 2), yT + 8, fm(LINE[-1][0]))
    K.hd(sh, Q(0, Wb), Q(LINE[-1][1], YS + LINE[-1][2] / 2), yT + 16, fm(LINE[-1][1]))
    K.hd(sh, Q(0, 0), Q(XV, YS), yB - 8, fm(XV))
    K.vd(sh, Q(0, 0), Q(XV, YS), ox2 + Lb * k + 9, fm(YS))
    del xs
    K.dmark(sh, Q(4.5, YS), 6.5, "Д", Q(14, 32), right=False)
    K.dmark(sh, Q(LINE[-1][0] + 1.5, YS), 3.0, "Е", Q(58, 30), right=False)
    rows = [[fm(HOLE_D), "есть", fm(PAD_D), "3",
             "(%s; %s), (%s; %s), (%s; %s)" % (fm(VIAS[0][0]), fm(VIAS[0][1]), fm(VIAS[1][0]), fm(VIAS[1][1]),
                                              fm(VIAS[2][0]), fm(VIAS[2][1]))]]
    sh.table(30, 118, ["⌀ отв., мм", "Металлизация", "⌀ площадки, мм", "Кол.", "Координаты центров (X; Y), мм"],
             rows, [22, 25, 28, 12, 105], title="Таблица отверстий")
    sh.tnotes(tt_pcb(), x=234, y=66, width=178)
    pk.add(sh, C_PCB, "Плата", "A3", "1:1", "1", "2", kind="Плата_лист1")


def detail(sh, draw_fn, x0w, y0w, x1w, y1w, k, sx, sy, letter, dims_fn, mirror=None, label_dy=9):
    tr = K.T(sx - k * (x0w if mirror is None else (mirror - x1w)), sy - k * y0w, k, mirror_w=mirror)
    m0 = K.mark(sh)
    draw_fn(sh, tr)
    w, h = (x1w - x0w) * k, (y1w - y0w) * k

    def inside(p):
        u = (p[0] - tr.ox) / k
        if mirror is not None:
            u = mirror - u
        v = (p[1] - tr.oy) / k
        return 0 <= u <= Lb and 0 <= v <= Wb
    K.clip_frame(sh, m0, sx, sy, w, h, inside)
    dims_fn(sh, tr, (sx, sy, sx + w, sy + h))
    E.view_label(sh, sx + w / 2, sy + h + label_dy, letter, E.scale_str(k))
    return tr


def sheet_pcb2(pk):
    sh = E.Sheet("A3", code=C_PCB, sheet="2", form="2a")
    Y = YS

    def dA(sh, tr, bx):
        x0, y0, x1, y1 = bx
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.hd(sh, tr(X0, Y + hp), tr(X0 + tp, Y + hp), y1 + 8, fm(tp))
        K.hd(sh, tr(X0 + tn0, Y + yn), tr(X0 + tn0 + wn, Y + yn), y1 + 16, fm(wn))
        K.hd(sh, tr(xf, Y - 5), tr(X0, Y - hp), y0 - 8, fm(g))
        K.hd(sh, tr(X0, Y - hp), tr(X0 + tn0, Y - yn), y0 - 16, fm(tn0))
        K.hd(sh, tr(X0, Y - hp), tr(X0 + xn, Y - 5), y0 - 24, fm(xn))
        K.vd(sh, tr(X0, Y - hp), tr(X0, Y + hp), x0 - 8, fm(2 * hp))
        K.vd(sh, tr(X0 + tn0, Y - yn), tr(X0 + tn0, Y + yn), x0 - 18, fm(2 * yn))
        K.vd(sh, tr(X0 + xn + 0.2, Y + yn - wn), tr(X0 + xn + 0.2, Y + yn), x1 + 8, fm(wn))
        K.vd(sh, tr(X0 + 12, Y - w3 / 2), tr(X0 + 12, Y + w3 / 2), x1 + 8, fm(w3))
        K.vd(sh, tr(X0 + 13, Y - w3 / 2 - s3), tr(X0 + 13, Y + w3 / 2 + s3), x1 + 20, fm(w3 + 2 * s3))
        K.note(sh, tr(XV + 0.2, Y + 0.2), (tr(XV, Y)[0] - 18, y1 + 4), "отв. ⌀%s" % fm(HOLE_D), right=False)
    detail(sh, board_top, xf - 1.0, Y - 5.0, X0 + xn + 2.0, Y + 5.0, 5.0, 50, 192, "А", dA, label_dy=24)

    def dB(sh, tr, bx):
        x0, y0, x1, y1 = bx
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.hd(sh, tr(X0 + L3, Y + w3 / 2), tr(X0 + L3 + s3, Y + w3 / 2 + s3), y1 + 8, fm(s3))
    detail(sh, board_top, X0 + L3 - 1.5, Y - 2.0, X0 + L3 + 1.5, Y + 2.0, 10.0, 210, 211, "В", dB, label_dy=22)

    def dG(sh, tr, bx):
        x0, y0, x1, y1 = bx
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.vd(sh, tr(Lsn - 1, Y), tr(Lsn - 1, Y + wcen / 2), x0 - 8, fm(wcen / 2))
        K.vd(sh, tr(Lsn - 1, Y + wcen / 2), tr(Lsn - 1, Y + wcen / 2 + wsn), x0 - 8, fm(wsn))
        K.vd(sh, tr(Lsl, Y + wcen / 2), tr(Lsl, Y + wcen / 2 + ws), x1 + 8, fm(ws))
    detail(sh, board_top, Lsn - 4.0, Y - 1.0, Lsl + 2.5, Y + 8.0, 5.0, 45, 100, "Г", dG, label_dy=10)

    def dZh(sh, tr, bx):
        x0, y0, x1, y1 = bx
        K.hd(sh, tr(xf, Wb - ec), tr(xf + skg, Wb - ec), y1 + 8, fm(skg))
        K.vd(sh, tr(X0 + xn + 1, Wb - ec), tr(X0 + xn + 1, YS + sky), x1 + 8, fm(Wb - ec - YS - sky))
    detail(sh, board_top, xf - 2.0, Wb - 4.0, X0 + xn + 2.0, Wb + 1.5, 5.0, 45, 30, "Ж", dZh, label_dy=18)

    def dI(sh, tr, bx):
        x0, y0, x1, y1 = bx
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.hd(sh, tr(XE, Y + 2.5), tr(XE + ehs, Y + 2.5), y1 + 8, fm(ehs))
        K.vd(sh, tr(XE + ehs, Y - ehb / 2), tr(XE + ehs, Y + ehb / 2), x1 + 8, fm(ehb))
    detail(sh, board_top, XE - 1.5, Y - 2.5, XE + ehs + 1.5, Y + 2.5, 10.0, 270, 211, "И", dI, label_dy=22)

    def dD(sh, tr, bx):
        x0, y0, x1, y1 = bx
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        a0, b0, w0 = LINE[0]
        a1, b1, w1 = LINE[1]
        K.hd(sh, tr(SP["x2"], Y + SP["y2"]), tr(PULL, Y + SP["y2"]), y1 + 8, fm(SP["x2"] - PULL))
        K.hd(sh, tr(a1, Y + w1 / 2), tr(0, Y + 5.0), y1 + 16, fm(a1))
        K.hd(sh, tr(b1, Y + w1 / 2), tr(0, Y + 5.0), y1 + 24, fm(b1))
        K.hd(sh, tr(1.5, Y - 3.0), tr(0, Y - 3.0), y0 - 8, fm(1.5))
        K.vd(sh, tr(SP["x2"], Y + SP["y1"]), tr(SP["x2"], Y + SP["y2"]), x0 - 8, fm(SP["y2"] - SP["y1"]))
        K.vd(sh, tr(SP["x2"], Y - SP["y1"]), tr(SP["x2"], Y + SP["y1"]), x0 - 8, fm(2 * SP["y1"]))
        K.vd(sh, tr(SP["x2"], Y - SP["y2"]), tr(SP["x2"], Y + SP["y2"]), x0 - 18, fm(2 * SP["y2"]))
        K.vd(sh, tr(2.5, Y - w0 / 2), tr(2.5, Y + w0 / 2), x1 + 8, fm(w0))
        K.vd(sh, tr(7, Y - w1 / 2), tr(7, Y + w1 / 2), x0 - 28, fm(w1))
        K.vd(sh, tr(9.6, Y - LINE[2][2] / 2), tr(9.6, Y + LINE[2][2] / 2), x0 - 38, fm(LINE[2][2]))
        K.vd(sh, tr(0, Y - 3.0), tr(0, Y + 3.0), x1 + 18, fm(6))
    detail(sh, board_bot, 0, Y - 5.5, 10.0, Y + 5.5, 5.0, 300, 85, "Д", dD, mirror=Lb, label_dy=37)

    def dE(sh, tr, bx):
        x0, y0, x1, y1 = bx
        a, b, w = LINE[-1]
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.vd(sh, tr(a + 0.8, Y - w / 2), tr(a + 0.8, Y + w / 2), x1 + 8, fm(w))
        K.hd(sh, tr(b, Y + w / 2), tr(a, Y + LINE[-2][2] / 2), y1 + 8, fm(b - a))
    detail(sh, board_bot, LINE[-1][0] - 1.0, Y - 2.0, LINE[-1][1] + 1.0, Y + 2.0, 10.0, 330, 211, "Е", dE,
           mirror=Lb, label_dy=22)
    sh.tnotes(["А, В, Г, Ж, И - верхний слой; Д, Е - нижний слой (вид Б по листу 1). Щели Г, юбки Ж и площадки Д "
               "симметричны относительно оси платы; прорезь И проходит через всю ширину медного "
               "поля."], x=150, y=40, width=75)
    pk.add(sh, C_PCB, "Плата", "A3", "", "2", "2", kind="Плата_лист2")


def tt_sb():
    return [
        "*Размеры для справок.",
        "Соединитель поз. 2 установить на торец платы X = 0 по оси микрополоски: центральный контакт - на "
        "микрополоску нижнего слоя, выводы корпуса - на две площадки нижнего слоя и на центральную полосу "
        "верхнего слоя.",
        "Паять припоем ПОС 61 ГОСТ 21931-76; пропаять все выводы соединителя. Припой не должен замыкать щели "
        "шириной %s мм верхнего слоя." % fm(wsn),
        "КСВН антенны в полосах частот 0,88-0,96 и 1,71-1,88 ГГц - не более 1,5 (контроль после сборки).",
        "Соединитель поз. 2 показан условно; требования к нему - в таблице состава."]


ROWS_SB = [["", "", "Детали", "", ""],
           ["1", C_PCB, "Плата", "1", ""],
           ["", "", "Прочие изделия", "", ""],
           ["2", "", "Соединитель коаксиальный типа SMA (розетка)", "1", "торцевой, 50 Ом,"],
           ["", "", "", "", "под плату 1,0 мм"]]
LEGS = [(YS + SP["y1"], YS + SP["y2"]), (YS - SP["y2"], YS - SP["y1"])]


def sheet_sb(pk):
    sh = E.Sheet("A3", title="Антенна печатная дипольная\nСборочный чертёж", code=C_ANT + "СБ", material="",
                 scale="1:1", mass="", sheet="1", sheets="1")
    k = 1.0
    ox, oy = 60.0, 200.0
    tr = K.T(ox, oy, k)
    K.outline(sh, tr, [(0, 0), (Lb, 0), (Lb, Wb), (0, Wb)])
    K.sma_plan(sh, tr, YS, legs=LEGS, dash=[(YS - 0.4, YS + 0.4)])
    K.axis(sh, tr(-K.SMA_FL - K.SMA_BL - 3, YS), tr(Lb + 4, YS))
    K.hd(sh, tr(0, 0), tr(Lb, 0), oy - 10, fm(Lb) + "*")
    K.vd(sh, tr(Lb, 0), tr(Lb, Wb), ox + Lb + 10, fm(Wb) + "*")
    K.posn(sh, tr(30, 32), (ox + 40, oy + Wb + 18), 1)
    K.posn(sh, tr(-6, YS + 2.0), (ox - 18, oy + Wb + 12), 2, right=False)
    xa = ox + 3
    sh.line((xa, oy + Wb + 12), (xa, oy + Wb + 1.5), E.LW_THIN, track=False)
    sh.arrow((xa, oy + Wb + 0.8), (0, -1), L=3.5, Wd=1.3)
    sh.text(xa + 4.5, oy + Wb + 9, "А", size=E.S50)
    kA = 4.0
    ax0, az0 = 95.0, 135.0
    trA = K.T(ax0, az0, kA)
    K.sma_edge(sh, trA, TH, center=TH / 2)
    Xb = 14.0
    for p_, q_ in (((0, 0), (Xb, 0)), ((0, TH), (Xb, TH)), ((0, 0), (0, TH))):
        sh.line(trA(*p_), trA(*q_), E.LW_MAIN)
    wv = K.wavy(trA(Xb, -0.6), trA(Xb, TH + 0.6), amp=0.5, per=5)
    for i in range(len(wv) - 1):
        sh.line(tuple(wv[i]), tuple(wv[i + 1]), E.LW_THIN, track=False)
    K.axis(sh, trA(-K.SMA_FL - K.SMA_BL - 3, TH / 2), trA(Xb + 3, TH / 2))
    E.view_label(sh, trA(2, 0)[0], az0 + 34, "А", "4:1")
    K.posn(sh, trA(8, TH / 2), (trA(8, 0)[0] + 10, az0 + 22), 1)
    K.posn(sh, trA(-6, TH / 2 + 2), (trA(-6, 0)[0] - 8, az0 + 26), 2, right=False)
    K.comp_table(sh, 30, 95, ROWS_SB, widths=(12, 38, 80, 10, 40))
    sh.tnotes(tt_sb(), x=234, y=66, width=178)
    pk.add(sh, C_ANT + "СБ", "Антенна печатная дипольная. Сборочный чертёж", "A3", "1:1", kind="Сборочный_чертёж")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pk = K.Pkg(NAME, C_ANT, "антенна печатная дипольная 0,88-0,96 / 1,71-1,88 ГГц, плата 100 x 40 x 1,0 мм")
    sheet_sb(pk)
    sheet_pcb1(pk)
    sheet_pcb2(pk)
    K.finish(pk, [(C_ANT + "СБ", "Антенна печатная дипольная. Сборочный чертёж", "A3", 1, "1:1, вид А 4:1"),
                  (C_PCB, "Плата (печатная, ГОСТ 2.417)", "A3", 2, "1:1, выносные элементы 5:1 и 10:1")],
             "Чертежи_GSM_B8B3_dipol_100x40.pdf",
             extra=["GSM_B8B3_dipol_100x40.dxf - контур, медь слоёв и отверстия 1:1 (координаты модели: x - вдоль платы "
                    "от торца соединителя, y - от оси платы; на чертеже ЕСКД Y = y + 20) - для завода/станка."],
             vis_desc="наглядные листы (4 листа: общий вид и установка; верхний слой с таблицей; узлы верхнего слоя; "
                      "нижний слой и сверловка)",
             notes=["Геометрия - параметры итоговой модели (C:\\WORK\\gsm80\\dip\\best_100x40_F.json, построение "
                    "geom100.py - тот же источник, что файлы фотошаблонов); вершины контуров меди и отверстия сверены с "
                    "DXF 1:1 пакета.",
                    "Соединитель SMA - покупной, тип в исходных данных не задан; изображён условно.",
                    "Класс точности 4 по ГОСТ Р 53429 принят по требованию паспорта (допуск ±0,03 мм на щель 0,35 и "
                    "проводник 0,33 мм); толщина FR4 1,0±0,1 мм - по паспорту п. 2."])
