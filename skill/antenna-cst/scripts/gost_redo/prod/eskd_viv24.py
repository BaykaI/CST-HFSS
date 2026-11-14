# -*- coding: utf-8 -*-
"""Комплект ЕСКД: антенна Вивальди 2,4 ГГц антиподная, плата FR4 91 x 170,88 x 2,0 мм, торцевой соединитель
(пакет Вивальди_антиподная_91x171_FR4_2.3-2.5ГГц_2.4ГГц). Отдельный скрипт - генератор пакета
C:\\WORK\\prod\\viv24\\make_package.py не запускается (он пересобирает пакет).
Документы: МГТУ.464656.251СБ (антенна), МГТУ.758755.252 (плата печатная, 2 листа).
Геометрия - C:\\WORK\\prod\\viv24\\pkg_geom.py (исправленные DXF_corr, те же, что в модели CST и в Gerber); сверка с DXF
1:1 пакета (03_Чертежи\\ANT_VIV24.dxf: вершины меди, отверстия - assert). Кромки плеч - ломаная из DXF без изменений:
на чертеже - координатная сетка (шаг 10 мм) и контрольные сечения.
  "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" eskd_viv24.py"""
import sys

sys.path.insert(0, r"C:\WORK\gost_redo\prod")
sys.path.insert(0, r"C:\WORK\prod\viv24")
import ezdxf                                       # noqa: E402
import numpy as np                                 # noqa: E402
import pkg_geom as pg                              # noqa: E402
import eskd_prod as K                              # noqa: E402
from eskd_prod import E, fm                        # noqa: E402

NAME = "Вивальди_антиподная_91x171_FR4_2.3-2.5ГГц_2.4ГГц"
C_ANT, C_PCB = "МГТУ.464656.251", "МГТУ.758755.252"
G = pg.build()
XS = -G["x0"]                                        # 45,5: модель (x от оси) -> X от левой кромки платы
W, L, TH = G["W"], G["L"], 2.0
TOP = [[(x + XS, y) for x, y in p] for p in G["top"]["dark"]]
BOT = [[(x + XS, y) for x, y in p] for p in G["bot"]["dark"]]
VIAS = [(x + XS, y, d) for x, y, d in G["vias"]]
assert not G["top"]["clear"] and not G["bot"]["clear"]

# ---- сверка с DXF 1:1 пакета (координаты модели)
D3 = K.libpath.pkg_dir(NAME) / "03_Чертежи"
doc = ezdxf.readfile(str(D3 / "ANT_VIV24.dxf"))
for lay, polys in (("TOP", G["top"]["dark"]), ("BOTTOM", G["bot"]["dark"])):
    got = sorted(sorted((round(p[0], 3), round(p[1], 3)) for p in e.get_points()) for e in doc.modelspace()
                 if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == lay)
    mine = sorted(sorted((round(x, 3), round(y, 3)) for x, y in p) for p in polys)
    assert got == mine, lay
hl = sorted((round(e.dxf.center[0], 3), round(e.dxf.center[1], 3), round(2 * e.dxf.radius, 3))
            for e in doc.modelspace() if e.dxftype() == "CIRCLE" and e.dxf.layer == "HOLES")
assert hl == sorted((round(x, 3), round(y, 3), round(d, 3)) for x, y, d in G["vias"]), hl

# ---- размеры (из полигонов)
MAT = "Стеклотекстолит FR4, 2,0 мм"
CU = sum(abs(K.loop_area(p)) for p in TOP + BOT)
MASS = K.pcb_mass(W * L - len(VIAS) * np.pi / 4, TH, CU)
YP = 5.38                                            # высота площадок соединителя / полосы земли у торца
VX = sorted({round(v[0] - XS, 3) for v in VIAS})     # x переходов от оси
VY = sorted({round(v[1], 3) for v in VIAS})
PAD_X = (2.3, 7.3)                                   # площадки верхнего слоя: |x| 2,3...7,3 (из полигонов)
for p in TOP:
    a = np.array(p)
    if a[:, 0].max() < 0 and len(p) < 20:
        assert abs(a[:, 0].max() + PAD_X[0]) < 1e-6 and abs(a[:, 0].min() + PAD_X[1]) < 1e-6
        assert abs(a[:, 1].max() - YP) < 1e-6
Y_SL0, Y_SL1, X_SL0, X_SL1 = 157.38, 170.38, -36.0, -32.0   # прорезь в плече верхнего слоя (из полигона)
arm = np.array(max(G["top"]["dark"], key=len))
assert np.any(np.all(np.isclose(arm, [X_SL0, Y_SL0], atol=1e-3), axis=1)) and \
    np.any(np.all(np.isclose(arm, [X_SL1, Y_SL0], atol=1e-3), axis=1))
YC = [5.0, 20.0, 35.0, 45.38, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0, 110.0, 120.0, 130.0, 140.0, 150.0, 160.0, 168.0]


def sp(polys, y):
    return [(a + XS, b + XS) for a, b in pg.spans(polys, y)]


def board(sh, tr, layer, grid=False):
    K.outline(sh, tr, [(0, 0), (W, 0), (W, L), (0, L)])
    K.copper(sh, tr, TOP if layer == "top" else BOT, hatch="////" if layer == "top" else "\\\\\\\\")
    for x, y, d in VIAS:
        K.hole(sh, tr, x, y, d, cross=False)
    if grid:
        for gx in np.arange(10, W, 10):
            sh.line(tr(gx, 0), tr(gx, L), 0.18, track=False)
        for gy in np.arange(10, L, 10):
            sh.line(tr(0, gy), tr(W, gy), 0.18, track=False)


def grid_labels(sh, tr):
    """Оцифровка координатной сетки (ГОСТ 2.417) через 20 мм: X - под платой, Y - снаружи у кромки X = 0
    (на главном виде - слева, на виде Б (зеркально) - справа)."""
    for gx in range(0, int(W) + 1, 20):
        sh.text(tr(gx, 0)[0], tr(gx, 0)[1] - 3.5, str(gx), size=E.S25, track=False)
    for gy in range(20, int(L) + 1, 20):
        if tr.mw is None:
            sh.text(tr(0, gy)[0] - 2.0, tr(0, gy)[1], str(gy), ha="right", size=E.S25, track=False)
        else:
            sh.text(tr(0, gy)[0] + 2.0, tr(0, gy)[1], str(gy), ha="left", size=E.S25, track=False)


def tt_pcb():
    return [
        "*Размер для справок.",
        "Материал основания - стеклотекстолит фольгированный FR4 (Tg 135) толщиной 2,0 мм, фольга медная 35 мкм с "
        "двух сторон. Допускается толщина 1,5 мм (соединитель - под плату 1,5-1,6 мм).",
        "Класс точности 3 по ГОСТ Р 53429-2009.",
        "Проводящий рисунок выполнять по файлам фотошаблонов ANT_VIV24_Top.gtl (верхний слой), ANT_VIV24_Bot.gbl "
        "(нижний слой) и файлу сверловки ANT_VIV24_PTH.drl (пакет, папка 01_Gerber_Rezonit\\ANT_VIV24); начало "
        "координат - левый нижний угол платы на главном виде. Кромки плеч - ломаные линии по файлам фотошаблонов; "
        "координатная сетка с шагом 10 мм и контрольные сечения (лист 2) - для контроля.",
        "Предельные отклонения размеров элементов проводящего рисунка ±0,05 мм, координат кромок в контрольных "
        "сечениях ±0,1 мм.",
        "Медь обоих слоёв выходит на торец Y = 0 (торец соединителя): контур фрезеровать по меди, заусенцы "
        "удалить. От остальных кромок медь отстоит на 0,5 мм.",
        "Отверстия - по таблице; диаметры указаны после металлизации.",
        "Покрытие открытой меди - иммерсионное золото или горячее лужение. Паяльную маску и маркировку не "
        "наносить.",
        "Проводящий рисунок показан штриховкой; вид Б - нижний слой (вид со стороны нижнего слоя)."]


def sheet_pcb1(pk):
    sh = E.Sheet("A3", title="Плата", code=C_PCB, material=MAT, scale="1:1", mass=K.kg(MASS), sheet="1", sheets="2")
    k = 1.0
    ox, oy = 41.0, 84.0
    tr = K.T(ox, oy, k)
    board(sh, tr, "top", grid=True)
    grid_labels(sh, tr)
    K.hd(sh, tr(0, 0), tr(W, 0), oy - 12, fm(W) + "±0,1")
    K.vd(sh, tr(0, 0), tr(0, L), ox - 14, fm(L) + "±0,1")
    # прорезь в плече верхнего слоя
    K.hd(sh, tr(X_SL0 + XS, Y_SL0), tr(0, L), oy + L * k + 8, fm(X_SL0 + XS))
    K.hd(sh, tr(X_SL0 + XS, Y_SL0), tr(X_SL1 + XS, Y_SL0), oy + L * k + 16, fm(X_SL1 - X_SL0))
    K.vd(sh, tr(X_SL1 + XS, Y_SL0), tr(X_SL1 + XS, L), tr(X_SL1 + XS + 10, 0)[0], fm(L - Y_SL0))
    K.dmark(sh, tr(XS, 4.0), 9.0, "А", tr(XS + 20, 18))
    # вид слева
    xl = ox + W * k + 16
    sh.rect(xl, oy, TH * k, L * k)
    K.hd(sh, (xl, oy + L * k), (xl + TH * k, oy + L * k), oy + L * k + 8, fm(TH, 1) + "*")
    ya = oy + 60
    sh.line((xl - 11, ya), (xl - 1.2, ya), E.LW_THIN, track=False)
    sh.arrow((xl - 0.7, ya), (1, 0), L=3.5, Wd=1.3)
    sh.text(xl - 7.5, ya + 4.5, "Б", size=E.S50)
    # вид Б
    ox2 = xl + 20
    trb = K.T(ox2, oy, k, mirror_w=W)
    board(sh, trb, "bot", grid=True)
    grid_labels(sh, trb)
    E.view_label(sh, ox2 + W * k / 2, oy + L * k + 9, "Б")
    gx0, gx1 = XS - 20.0, XS + 20.0
    K.hd(sh, trb(gx1, YP), trb(gx0, YP), oy - 14, fm(gx1 - gx0))
    K.vd(sh, trb(gx0, 0), trb(gx0, YP), trb(gx0, 0)[0] + 8, fm(YP))
    rows = [[fm(VIAS[0][2], 1), "есть", "в площадке", str(len(VIAS)),
             "X: %s" % "; ".join(fm(v + XS) for v in VX)],
            ["", "", "", "", "Y: %s (по 3 в ряду)" % "; ".join(fm(v) for v in VY)]]
    sh.table(268, 281, ["⌀ отв., мм", "Металлизация", "⌀ площадки, мм", "Кол.", "Координаты центров, мм"],
             rows, [14, 20, 20, 8, 82], title="Таблица отверстий")
    sh.tnotes(tt_pcb(), x=268, y=66, width=145)
    pk.add(sh, C_PCB, "Плата", "A3", "1:1", "1", "2", kind="Плата_лист1")


def sheet_pcb2(pk):
    sh = E.Sheet("A3", code=C_PCB, sheet="2", form="2a")
    # выносной элемент А (5:1): ввод соединителя, верхний слой
    k = 10.0
    x0w, x1w, y0w, y1w = XS - 8.5, XS + 8.5, 0.0, 7.5
    sx, sy = 45.0, 120.0
    tr = K.T(sx - k * x0w, sy - k * y0w, k)
    m0 = K.mark(sh)
    board(sh, tr, "top")
    w_, h_ = (x1w - x0w) * k, (y1w - y0w) * k
    K.clip_frame(sh, m0, sx, sy - 0.0001, w_, h_,
                 lambda p: 0 <= (p[0] - tr.ox) / k <= W and 0 <= (p[1] - tr.oy) / k <= L)
    K.axis(sh, tr(XS, -1), tr(XS, y1w + 1))
    yt = sy + h_
    K.hd(sh, tr(XS - 1.2, 3.0), tr(XS + 1.2, 3.0), yt + 8, fm(2.4))
    K.hd(sh, tr(XS + 1.2, 3.0), tr(XS + PAD_X[0], YP), yt + 16, fm(PAD_X[0] - 1.2))
    K.hd(sh, tr(XS + PAD_X[0], YP), tr(XS + PAD_X[1], YP), yt + 8, fm(PAD_X[1] - PAD_X[0]))
    K.hd(sh, tr(XS - 1.375, 7.0), tr(XS + 1.375, 7.0), yt + 24, fm(2.75))
    K.vd(sh, tr(XS + PAD_X[1], 0), tr(XS + PAD_X[1], YP), sx + w_ + 8, fm(YP))
    vx = [v for v in VX if v > 0]
    K.hd(sh, tr(XS, VY[0]), tr(XS + vx[0], VY[0]), sy - 8, fm(vx[0]))
    K.hd(sh, tr(XS + vx[0], VY[0]), tr(XS + vx[1], VY[0]), sy - 8, fm(vx[1] - vx[0]))
    K.hd(sh, tr(XS + vx[1], VY[0]), tr(XS + vx[2], VY[0]), sy - 8, fm(vx[2] - vx[1]))
    K.vd(sh, tr(XS - vx[2], 0), tr(XS - vx[2], VY[0]), sx - 10, fm(VY[0]))
    K.vd(sh, tr(XS - vx[2], VY[0]), tr(XS - vx[2], VY[1]), sx - 10, fm(VY[1] - VY[0]))
    K.vd(sh, tr(XS - vx[2], VY[1]), tr(XS - vx[2], VY[2]), sx - 10, fm(VY[2] - VY[1]))
    E.view_label(sh, sx + w_ / 2, yt + 40, "А", "10:1")
    # контрольные сечения
    rows = []
    for y in YC:
        t = ", ".join("%s...%s" % (fm(a), fm(b)) for a, b in sp(G["top"]["dark"], y))
        b_ = ", ".join("%s...%s" % (fm(a), fm(b)) for a, b in sp(G["bot"]["dark"], y))
        rows.append([fm(y), t, b_])
    sh.table(248, 278, ["Y, мм", "Верхний слой: медь по X, мм", "Нижний слой: медь по X, мм"], rows,
             [16, 74, 74], h=6, title="Контрольные сечения проводящего рисунка")
    sh.tnotes(["Выносной элемент А - верхний слой (место установки соединителя); площадки и переходные отверстия "
               "симметричны относительно оси микрополоски (X = %s)." % fm(XS),
               "Контрольные сечения: участки меди по X на линиях Y = const (вид со стороны верхнего слоя, X - от "
               "левой кромки платы)."], x=30, y=24, width=190)
    pk.add(sh, C_PCB, "Плата", "A3", "", "2", "2", kind="Плата_лист2")


def tt_sb():
    return [
        "*Размеры для справок.",
        "Соединитель поз. 2 установить на торец платы Y = 0 по оси микрополоски: центральный контакт - на "
        "микрополоску верхнего слоя, выводы корпуса - на две площадки верхнего слоя и на землю нижнего слоя.",
        "Паять припоем ПОС 61 ГОСТ 21931-76; пропаять все выводы соединителя.",
        "КСВН антенны в полосе частот 2,3-2,5 ГГц - не более 1,5 (контроль после сборки).",
        "Соединитель поз. 2 показан условно; требования к нему - в таблице состава."]


def sheet_sb(pk):
    sh = E.Sheet("A3", title="Антенна плоскостная\nСборочный чертёж", code=C_ANT + "СБ", material="",
                 scale="1:1", mass="", sheet="1", sheets="1")
    k = 1.0
    ox, oy = 60.0, 84.0
    tr = K.T(ox, oy, k)
    K.outline(sh, tr, [(0, 0), (W, 0), (W, L), (0, L)])
    for p in TOP:
        K.outline(sh, tr, p, lw=E.LW_THIN)
    tr_s = lambda a, b: (ox + k * b, oy + k * a)
    K.sma_plan(sh, tr_s, XS, legs=[(XS - PAD_X[1] + 0.5, XS - PAD_X[0] - 0.5), (XS + PAD_X[0] + 0.5, XS + PAD_X[1] - 0.5)],
               contact=(XS - 0.5, XS + 0.5))
    K.axis(sh, tr(XS, -14), tr(XS, L + 3))
    K.hd(sh, tr(0, L), tr(W, L), oy + L + 9, fm(W) + "*")
    K.vd(sh, tr(W, 0), tr(W, L), ox + W + 10, fm(L) + "*")
    K.posn(sh, tr(65, 120), (ox + W + 20, oy + L - 20), 1)
    K.posn(sh, tr(XS + 2, -6), (ox + 15, oy - 22), 2, right=False)
    # стрелка вида А - на ребро платы у соединителя (взгляд вдоль +X)
    ya = oy + 6
    sh.line((ox - 12, ya), (ox - 1.2, ya), E.LW_THIN, track=False)
    sh.arrow((ox - 0.7, ya), (1, 0), L=3.5, Wd=1.3)
    sh.text(ox - 8, ya + 4.5, "А", size=E.S50)
    # вид А (4:1): горизонталь - Z (толщина), вертикаль - Y (вдоль платы), соединитель внизу
    kA = 4.0
    ax0, az0 = 200.0, 175.0
    trA = lambda X, Z: (ax0 + kA * Z, az0 + kA * X)
    K.sma_edge(sh, trA, TH, center=TH / 2)
    Yb = 16.0
    for p_, q_ in (((0, 0), (Yb, 0)), ((0, TH), (Yb, TH)), ((0, 0), (0, TH))):
        sh.line(trA(*p_), trA(*q_), E.LW_MAIN)
    wv = K.wavy(trA(Yb, -0.8), trA(Yb, TH + 0.8), amp=0.5, per=5)
    for i in range(len(wv) - 1):
        sh.line(tuple(wv[i]), tuple(wv[i + 1]), E.LW_THIN, track=False)
    K.axis(sh, trA(-K.SMA_FL - K.SMA_BL - 3, TH / 2), trA(Yb + 3, TH / 2))
    E.view_label(sh, trA(Yb, TH / 2)[0], trA(Yb + 3, 0)[1] + 12, "А", "4:1")
    K.posn(sh, trA(10, TH / 2), (trA(10, TH)[0] + 16, trA(10, 0)[1] + 10), 1)
    K.posn(sh, trA(-6, TH / 2 + 2.5), (trA(-6, TH)[0] + 20, trA(-6, 0)[1] - 6), 2)
    rows = [["", "", "Детали", "", ""],
            ["1", C_PCB, "Плата", "1", ""],
            ["", "", "Прочие изделия", "", ""],
            ["2", "", "Соединитель коаксиальный типа SMA (розетка)", "1", "торцевой, 50 Ом,"],
            ["", "", "", "", "под плату 2,0 мм"]]
    K.comp_table(sh, 237, 285, rows, widths=(12, 36, 78, 10, 40))
    sh.tnotes(tt_sb(), x=234, y=66, width=178)
    pk.add(sh, C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", "1:1", kind="Сборочный_чертёж")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pk = K.Pkg(NAME, C_ANT, "антенна плоскостная Вивальди (антиподная) 2,3-2,5 ГГц, плата FR4 91 x 170,88 x 2,0 мм")
    sheet_sb(pk)
    sheet_pcb1(pk)
    sheet_pcb2(pk)
    K.finish(pk, [(C_ANT + "СБ", "Антенна плоскостная. Сборочный чертёж", "A3", 1, "1:1, вид А 4:1"),
                  (C_PCB, "Плата (печатная, ГОСТ 2.417)", "A3", 2, "1:1, выносной элемент 10:1")],
             "Чертежи_Vivaldi_2.4GHz_91x171.pdf",
             extra=["ANT_VIV24.dxf - контур, медь слоёв и отверстия 1:1 (координаты модели: x - от оси микрополоски, "
                    "y - от торца соединителя; на чертежах ЕСКД X = x + 45,5, Y = y) - для завода/станка."],
             vis_desc="наглядные листы (4 листа: общий вид, разрез у разъёма, установка; верхний слой; нижний слой и "
                      "сверловка; контрольные сечения профиля)",
             notes=["Геометрия - исправленные DXF разработчика (DXF_corr, те же, что в модели CST и в файлах "
                    "фотошаблонов), разбор C:\\WORK\\prod\\viv24\\pkg_geom.py; вершины контуров меди и отверстия сверены "
                    "с DXF 1:1 пакета. Кромки плеч - ломаная (дуг нет): размеры заданы координатной сеткой и "
                    "контрольными сечениями.",
                    "Соединитель SMA - покупной, тип в исходных данных не задан; изображён условно.",
                    "Класс точности 3 по ГОСТ Р 53429 - по минимальному зазору 0,925 мм и допуску травления ±0,05 мм.",
                    "Толщина 2,0 мм - нестандартная для заказа (паспорт, п. 5); допускается 1,5 мм (расчёт КСВН <= 1,27 "
                    "в 2,3-2,5 ГГц).",
                    "КСВН <= 1,5 в ТТ сборочного чертежа - контрольная граница (измеренный образец 1,13-1,20, "
                    "расчёт 1,10-1,26)."])
