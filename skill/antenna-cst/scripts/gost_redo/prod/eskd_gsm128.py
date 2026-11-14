# -*- coding: utf-8 -*-
"""Комплект ЕСКД: печатный диполь B8+B3 на плате 128,16 x 60 (пакет Диполь_печатный_B8-B3_128x60_...).
Документы: МГТУ.464651.253СБ (антенна, сборочный чертёж), МГТУ.758754.254 (плата печатная, 2 листа).
Геометрия - C:\\WORK\\gsm80\\pkg\\geom.py + final_params.json (тот же источник, что Gerber пакета); сверка с DXF 1:1
пакета (03_Чертежи\\GSM_B8B3_dipol_128x60.dxf) - вершины контуров меди и отверстия совпадают (assert).
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" eskd_gsm128.py"""
import json
import sys

sys.path.insert(0, r"C:\WORK\gost_redo\prod")
sys.path.insert(0, r"C:\WORK\gsm80")
sys.path.insert(0, r"C:\WORK\gsm80\pkg")
import ezdxf                                       # noqa: E402
import diplib as gl                                # noqa: E402
import geom                                        # noqa: E402
import eskd_prod as K                              # noqa: E402
from eskd_prod import E, fm                        # noqa: E402

NAME = "Диполь_печатный_B8-B3_128x60_торцевой_SMA_FR4_0.88-0.96_1.71-1.88ГГц"
C_ANT, C_PCB = "МГТУ.464651.253", "МГТУ.758754.254"
P = dict(gl.SLEEVE, **json.load(open(r"C:\WORK\gsm80\pkg\final_params.json", encoding="utf-8")))
G = geom.build(P)
Lb, Wb, TH = P["Lb"], P["Wb"], P["t_sub"]
YS = Wb / 2                                         # модель (y от оси) -> координаты платы (Y от нижней кромки)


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

# ---- сверка с DXF 1:1 пакета
pkgdir = K.libpath.pkg_dir(NAME)
doc = ezdxf.readfile(str(pkgdir / "03_Чертежи" / "GSM_B8B3_dipol_128x60.dxf"))
dx = {"COPPER_TOP": set(), "COPPER_BOT": set()}
for e in doc.modelspace():
    if e.dxftype() == "LWPOLYLINE" and e.dxf.layer in dx:
        dx[e.dxf.layer] |= {(round(x, 3), round(y, 3)) for x, y, *_ in e.get_points()}
mine = {"COPPER_TOP": {(round(x, 3), round(y - YS, 3)) for L in TOP + TOPH for x, y in L},
        "COPPER_BOT": {(round(x, 3), round(y - YS, 3)) for L in BOT + BOTH for x, y in L}}
for k in dx:
    assert dx[k] == mine[k], (k, dx[k] ^ mine[k])
drl = sorted((round(e.dxf.center[0], 3), round(e.dxf.center[1], 3)) for e in doc.modelspace()
             if e.dxftype() == "CIRCLE" and e.dxf.layer == "DRILL_PTH")
assert drl == sorted((round(x, 3), round(y - YS, 3)) for x, y, d in VIAS), drl

# ---- размеры (из параметров)
X0 = G["x0"]
xf, g = P["xf"], P["g"]
tp, hp, L3, w3, s3 = P["tp"], P["hp"], P["L3"], P["w3"], P["s3"]
xn, wn, tn0, yn = P["xn"], P["wn"], P["tn0"], P["yn"]
ec, PULL = P["ec"], geom.PULL
XV = G["xv"]
SP = G["sma_pad"]
CU_T = sum(geom.area(L) for L in geom.union_loops(G["top"]))
CU_B = sum(geom.area(L) for L in geom.union_loops(G["bot"]))
MASS = K.pcb_mass(Lb * Wb, TH, CU_T + CU_B)
MAT = "Стеклотекстолит FR4, 1,0 мм"
HOLE_D, PAD_D = VIAS[0][2], PADS_B[0][2]


def board_top(sh, tr, notes=True):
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
        "*Размер для справок.",
        "Материал основания - стеклотекстолит фольгированный FR4 (Tg 135) толщиной 1,0 мм, фольга медная 35 мкм "
        "с двух сторон.",
        "Класс точности 3 по ГОСТ Р 53429-2009.",
        "Проводящий рисунок выполнять по файлам фотошаблонов ANT_B8B3_Top.gtl (верхний слой), ANT_B8B3_Bot.gbl "
        "(нижний слой) и файлу сверловки ANT_B8B3_PTH.drl (пакет, папка 01_Gerber_Rezonit\\ANT_B8B3); начало "
        "координат - левый нижний угол платы на главном виде. Размеры на чертеже - для контроля.",
        "Предельные отклонения размеров элементов проводящего рисунка ±0,05 мм.",
        "Медь отстоит от кромок платы на %s мм, от торца X = 0 - на %s мм." % (fm(ec), fm(PULL)),
        "Отверстия - по таблице; диаметры указаны после металлизации.",
        "Покрытие открытой меди - иммерсионное золото или горячее лужение. Паяльную маску и маркировку не "
        "наносить.",
        "Проводящий рисунок показан штриховкой; вид Б - нижний слой (вид со стороны нижнего слоя)."]


def sheet_pcb1(pk):
    sh = E.Sheet("A3", title="Плата", code=C_PCB, material=MAT, scale="1:1", mass=K.kg(MASS), sheet="1", sheets="2")
    k = 1.0
    ox, oy = 45.0, 175.0
    tr = K.T(ox, oy, k)
    board_top(sh, tr)
    Pt = tr
    yT, yB = oy + Wb, oy
    K.vd(sh, Pt(0, 0), Pt(0, Wb), ox - 9, fm(Wb) + "±0,1")
    # размеры по X от левой кромки (база - торец X = 0)
    K.hd(sh, Pt(0, Wb), Pt(xf, Wb - ec), yT + 8, fm(xf))
    K.hd(sh, Pt(0, Wb), Pt(X0 + xn, Wb - ec), yT + 16, fm(X0 + xn))
    K.hd(sh, Pt(0, Wb), Pt(X0 + L3 + s3, YS + w3 / 2 + s3), yT + 24, fm(X0 + L3 + s3))
    K.hd(sh, Pt(0, Wb), Pt(Lb, Wb), yT + 32, fm(Lb) + "±0,1")
    K.hd(sh, Pt(0, 0), Pt(X0, YS - hp), yB - 8, fm(X0))
    K.hd(sh, Pt(0, 0), Pt(X0 + L3, YS - w3 / 2), yB - 16, fm(X0 + L3))
    K.hd(sh, Pt(0, 0), Pt(Lb - ec, ec), yB - 24, fm(Lb - ec))
    # выносные элементы
    c = Pt(64.3, YS); E.detail_circle(sh, c, 7.5, "А", (c[0] + 9, c[1] + 15))
    c = Pt(X0 + L3, YS); E.detail_circle(sh, c, 4.0, "В", (c[0] + 6, c[1] + 11))
    c = Pt(0.6, YS); E.detail_circle(sh, c, 9.5, "Г", (c[0] + 10, c[1] + 15))
    # вид слева (проекционная связь): плата с ребра; стрелка Б - взгляд на нижнюю сторону платы
    xl = ox + Lb * k + 22
    sh.rect(xl, oy, TH * k, Wb * k)
    K.hd(sh, (xl, oy + Wb * k), (xl + TH * k, oy + Wb * k), oy + Wb * k + 7, fm(TH, 1) + "*")
    ya = oy + Wb * k * 0.5
    sh.line((xl - 11, ya), (xl - 1.2, ya), E.LW_THIN, track=False)
    sh.arrow((xl - 0.7, ya), (1, 0), L=3.5, Wd=1.3)
    sh.text(xl - 7.5, ya + 4.5, "Б", size=E.S50)
    # вид Б: нижний слой, вид со стороны нижнего слоя (зеркально; торец X = 0 справа)
    ox2 = 248.0
    trb = K.T(ox2, oy, k, mirror_w=Lb)
    board_bot(sh, trb)
    Q = trb
    E.view_label(sh, ox2 + 20, yT + 10, "Б")
    K.hd(sh, Q(0, Wb), Q(XV + 0.3, YS + 0.95), yT + 8, fm(XV + 0.3))
    K.hd(sh, Q(0, 0), Q(XV, YS), yB - 8, fm(XV))
    K.vd(sh, Q(0, 0), Q(XV, YS), ox2 + Lb * k + 9, fm(YS))
    c = Q(2.2, YS); E.detail_circle(sh, c, 7.0, "Д", (c[0] - 9, c[1] + 15))
    # таблица отверстий
    rows = [[fm(HOLE_D), "есть", fm(PAD_D), "3",
             "(%s; %s), (%s; %s), (%s; %s)" % (fm(VIAS[0][0]), fm(VIAS[0][1]), fm(VIAS[1][0]), fm(VIAS[1][1]),
                                              fm(VIAS[2][0]), fm(VIAS[2][1]))]]
    sh.table(30, 125, ["⌀ отв., мм", "Металлизация", "⌀ площадки, мм", "Кол.", "Координаты центров (X; Y), мм"],
             rows, [22, 25, 28, 12, 105], title="Таблица отверстий")
    sh.tnotes(tt_pcb(), x=234, y=66, width=178)
    pk.add(sh, C_PCB, "Плата", "A3", "1:1", "1", "2", kind="Плата_лист1")


def detail(sh, draw_fn, x0w, y0w, x1w, y1w, k, sx, sy, letter, dims_fn, mirror=None, label_dy=9):
    """Выносной элемент: окно модели (x0w..x1w, y0w..y1w) в масштабе k, левый нижний угол на листе (sx, sy)."""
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

    def dA(sh, tr, bx):
        x0, y0, x1, y1 = bx
        Y = YS
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.hd(sh, tr(X0, Y + hp), tr(X0 + tp, Y + hp), y1 + 8, fm(tp))
        K.hd(sh, tr(X0 + tn0, Y + yn), tr(X0 + tn0 + wn, Y + yn), y1 + 16, fm(wn))
        K.hd(sh, tr(xf, Y - 6), tr(X0, Y - hp), y0 - 8, fm(g))
        K.hd(sh, tr(X0, Y - hp), tr(X0 + tn0, Y - yn), y0 - 16, fm(tn0))
        K.hd(sh, tr(X0, Y - hp), tr(X0 + xn, Y - 6), y0 - 24, fm(xn))
        K.vd(sh, tr(X0, Y - hp), tr(X0, Y + hp), x0 - 8, fm(2 * hp))
        K.vd(sh, tr(X0 + tn0, Y - yn), tr(X0 + tn0, Y + yn), x0 - 18, fm(2 * yn))
        K.vd(sh, tr(X0 + xn + 0.2, Y + yn - wn), tr(X0 + xn + 0.2, Y + yn), x1 + 8, fm(wn))
        K.vd(sh, tr(X0 + 8, Y - w3 / 2), tr(X0 + 8, Y + w3 / 2), x1 + 8, fm(w3))
        K.vd(sh, tr(X0 + 9, Y - w3 / 2 - s3), tr(X0 + 9, Y + w3 / 2 + s3), x1 + 20, fm(w3 + 2 * s3))
        K.note(sh, tr(XV + 0.25, Y + 0.25), (tr(XV, Y)[0] - 30, y1 + 4), "отв. ⌀%s" % fm(HOLE_D), right=False)
    detail(sh, board_top, 58.5, YS - 6.5, 68.5, YS + 6.5, 10.0, 60, 125, "А", dA, label_dy=24)

    def dB(sh, tr, bx):
        x0, y0, x1, y1 = bx
        Y = YS
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.hd(sh, tr(X0 + L3, Y + w3 / 2), tr(X0 + L3 + s3, Y + w3 / 2 + s3), y1 + 8, fm(s3))
    detail(sh, board_top, X0 + L3 - 2.5, YS - 3.0, X0 + L3 + 2.0, YS + 3.0, 10.0, 180, 160, "В", dB, label_dy=18)

    def dG(sh, tr, bx):
        x0, y0, x1, y1 = bx
        K.axis(sh, (x0 - 3, tr(0, YS)[1]), (x1 + 3, tr(0, YS)[1]))
        K.hd(sh, tr(0, 37), tr(1.0, 37), y1 + 8, fm(1.0))
        K.vd(sh, tr(0, 34), tr(0, 37), x0 - 8, fm(3))
        K.vd(sh, tr(0, 26), tr(0, 34), x0 - 8, fm(8))
        K.vd(sh, tr(0, 23), tr(0, 37), x0 - 18, fm(14))
    detail(sh, board_top, 0, YS - 8.5, 3.5, YS + 8.5, 5.0, 262, 175, "Г", dG, label_dy=22)

    def dD(sh, tr, bx):
        x0, y0, x1, y1 = bx
        Y = YS
        K.axis(sh, (x0 - 3, tr(0, Y)[1]), (x1 + 3, tr(0, Y)[1]))
        K.hd(sh, tr(SP["x2"], Y + SP["y2"]), tr(PULL, Y + SP["y2"]), y1 + 8, fm(SP["x2"] - PULL))
        K.hd(sh, tr(PULL, Y + SP["y2"]), tr(0, Y + SP["y2"]), y1 + 8, fm(PULL))
        K.hd(sh, tr(1.5, Y - 3.4), tr(0, Y - 3.4), y0 - 8, fm(1.5))
        K.vd(sh, tr(SP["x2"], Y + SP["y1"]), tr(SP["x2"], Y + SP["y2"]), x0 - 8, fm(SP["y2"] - SP["y1"]))
        K.vd(sh, tr(SP["x2"], Y - SP["y1"]), tr(SP["x2"], Y + SP["y1"]), x0 - 8, fm(2 * SP["y1"]))
        K.vd(sh, tr(SP["x2"], Y - SP["y2"]), tr(SP["x2"], Y + SP["y2"]), x0 - 18, fm(2 * SP["y2"]))
        K.vd(sh, tr(5.5, Y - 0.95), tr(5.5, Y + 0.95), x0 - 28, fm(1.9))
        K.vd(sh, tr(0, Y - 3.4), tr(0, Y + 3.4), x1 + 10, fm(6.8))
    detail(sh, board_bot, 0, YS - 6.0, 6.0, YS + 6.0, 10.0, 320, 45, "Д", dD, mirror=Lb, label_dy=22)
    sh.tnotes(["А, В, Г - верхний слой; Д - нижний слой (вид Б по листу 1). Надрезы Г и площадки Д симметричны "
               "относительно оси платы."], x=30, y=24, width=190)
    pk.add(sh, C_PCB, "Плата", "A3", "", "2", "2", kind="Плата_лист2")


def tt_sb():
    return [
        "*Размеры для справок.",
        "Соединитель поз. 2 установить на торец платы X = 0 по оси микрополоски: центральный контакт - на "
        "микрополоску нижнего слоя, выводы корпуса - на две площадки нижнего слоя и на медь верхнего слоя.",
        "Паять припоем ПОС 61 ГОСТ 21931-76; пропаять все выводы соединителя.",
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
    ox, oy = 60.0, 185.0
    tr = K.T(ox, oy, k)
    K.outline(sh, tr, [(0, 0), (Lb, 0), (Lb, Wb), (0, Wb)])
    K.sma_plan(sh, tr, YS, legs=LEGS, dash=[(YS - 0.4, YS + 0.4)])
    K.axis(sh, tr(-K.SMA_FL - K.SMA_BL - 3, YS), tr(Lb + 4, YS))
    K.hd(sh, tr(0, 0), tr(Lb, 0), oy - 10, fm(Lb) + "*")
    K.vd(sh, tr(Lb, 0), tr(Lb, Wb), ox + Lb + 10, fm(Wb) + "*")
    K.posn(sh, tr(30, 45), (ox + 40, oy + Wb + 22), 1)
    K.posn(sh, tr(-6, YS + 2.0), (ox - 18, oy + Wb + 14), 2, right=False)
    # стрелка вида А (взгляд сверху на ребро платы у соединителя)
    xa = ox + 3
    sh.line((xa, oy + Wb + 12), (xa, oy + Wb + 1.5), E.LW_THIN, track=False)
    sh.arrow((xa, oy + Wb + 0.8), (0, -1), L=3.5, Wd=1.3)
    sh.text(xa + 4.5, oy + Wb + 9, "А", size=E.S50)
    # вид А (4:1): плата с ребра у торца, соединитель
    kA = 4.0
    ax0, az0 = 95.0, 120.0
    trA = K.T(ax0, az0, kA)
    m0 = K.mark(sh)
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
    pk = K.Pkg(NAME, C_ANT, "антенна печатная дипольная 0,88-0,96 / 1,71-1,88 ГГц, плата 128,16 x 60 x 1,0 мм")
    sheet_sb(pk)
    sheet_pcb1(pk)
    sheet_pcb2(pk)
    K.finish(pk, [(C_ANT + "СБ", "Антенна печатная дипольная. Сборочный чертёж", "A3", 1, "1:1, вид А 4:1"),
                  (C_PCB, "Плата (печатная, ГОСТ 2.417)", "A3", 2, "1:1, выносные элементы 5:1 и 10:1")],
             "Чертежи_GSM_B8B3_dipol_128x60.pdf",
             extra=["GSM_B8B3_dipol_128x60.dxf - контур, медь слоёв и отверстия 1:1 (координаты модели: x - вдоль платы "
                    "от торца соединителя, y - от оси платы; на чертеже ЕСКД Y = y + 30) - для завода/станка."],
             vis_desc="наглядные листы (3 листа: общий вид, состав, установка; верхний слой; нижний слой и сверловка)",
             notes=["Геометрия - параметры итоговой модели (C:\\WORK\\gsm80\\pkg\\final_params.json, построение "
                    "geom.py - тот же источник, что файлы фотошаблонов); вершины контуров меди и отверстия сверены с DXF 1:1 "
                    "пакета.",
                    "Соединитель SMA - покупной, тип в исходных данных не задан; изображён условно (размеры корпуса и "
                    "фланца на чертеже не регламентируются).",
                    "Класс точности 3 по ГОСТ Р 53429 принят по допуску травления ±0,05 мм и минимальному зазору 0,3 мм."])
