# -*- coding: utf-8 -*-
"""Чертежи ЕСКД пакетов излучателей «стержень на Е-рупоре» (МГТУ.468577.135 - сетка 12×10, МГТУ.468577.136 -
треугольная 11×9): лист 1 - ячейка, сборочный чертёж (...СБ), лист 2 - вставка со стержнем, чертёж детали
(МГТУ.715111.156 / .157)."""
import numpy as np

from draw_rodarr import E, R, fm, S35, REX, AX, cut2, cut2h, axes, DES, PART, W5, COLS5, TC

TP = "±0,2"     # длина вставки (пластмасса): допуска в исходных данных нет - ±0,2 (допущение 14.11.2026)

CFG = {"rect": dict(code=DES["rad_rect"], part=PART["r_rect"], lattice="прямоугольная 12×10 мм",
                   plate="участок плиты решётки (для креста 48 - %s)" % PART["c_plate"]),
       "tri": dict(code=DES["rad_tri"], part=PART["r_tri"],
                   lattice="треугольная: шаг в ряду 11 мм, ряды через 9 мм со сдвигом 5,5 мм",
                   plate="участок плиты решётки")}


def sheets_rad(root, P, kind):
    C = CFG[kind]
    G = R.Geo(root, {"metal": "Металл_ячейки_(плита_и_диафрагма)", "fill": "Вставка_рупор_e2.55", "rods": "Стержень_e2.55"})
    a, b, bap, dx, dy = P["a"], P["b"], P["bap"], P["dx"], P["dy"]
    rb, rt, Lr, Lc, Lfl, Lw, hi, zi, ti = P["rb"], P["rt"], P["Lr"], P["Lc"], P["Lfl"], P["Lw"], P["hi"], P["zi"], P["ti"]
    H = Lc + Lr
    HT = {"metal": R.HM(1.6), "ins": R.HN(1.6)}
    m_ins = (G.volume("fill") + G.volume("rods")) * R.RHO["Rexolite"]
    m_cell = G.volume("metal") * R.RHO["Д16Т"] + m_ins
    out = []
    # ---------------------------------------------------------------- лист 1: ячейка, СБ, 4:1
    sh = E.Sheet("A3", "Излучатель стержневой\n(ячейка)\nСборочный чертёж", C["code"] + "СБ", "", E.scale_str(4),
                 R.kg(m_cell), "", "1")
    k = 4.0
    XB, YB = 105, 172                                  # Б-Б: разрез y = 0 (H-плоскость), главное изображение (x, z)
    VB = R.GView(sh, XB, YB, k)
    VB.draw(G.section("metal", 1, 0.0, (0, 2)), HT["metal"])
    VB.draw_merged(G.section("fill", 1, 0.0, (0, 2)) + G.section("rods", 1, 0.0, (0, 2)), HT["ins"])
    VB.center((0, -Lw - AX / k), (0, H + AX / k))
    E.view_label(sh, XB, YB + k * H + 22, "Б–Б")
    VB.dim((-rt, H), (rt, H), 9, "Ø" + fm(2 * rt))
    VB.dim((dx / 2, 0), (rb, Lc), 9, fm(Lc), "v")              # верхняя выносная - от уступа стержня
    sh.leader(VB.p(rb - 0.15, Lc * 0.3), (XB + k * dx / 2 + 6, YB + k * (Lc + 5)), "Ø" + fm(2 * rb))
    XA = 200
    VA = R.GView(sh, XA, YB, k)                        # А-А: разрез x = 0 (E-плоскость), (y, z)
    VA.draw_merged(G.section("metal", 0, 0.0, (1, 2)), HT["metal"])        # плита с диафрагмой - одна деталь поз. 1
    VA.draw_merged(G.section("fill", 0, 0.0, (1, 2)) + G.section("rods", 0, 0.0, (1, 2)), HT["ins"])
    VA.center((0, -Lw - AX / k), (0, H + AX / k))
    E.view_label(sh, XA, YB + k * H + 22, "А–А")
    VA.dim((-b / 2, -Lw), (b / 2, -Lw), -9, fm(b), tpos=0.25)                 # число - в стороне от оси
    VA.dim((-dy / 2, -Lw), (-dy / 2, 0), -19, fm(Lw), "v")
    VA.dim((b / 2, -Lfl), (dy / 2, 0), 9, fm(Lfl), "v")       # нижняя выносная - от конца раскрыва рупора
    VA.dim((-dy / 2, 0), (-rt, H), -9, fm(H), "v")             # верхняя выносная - от торца стержня
    VA.dim((-b / 2, -zi), (-dy / 2, 0), -9, fm(zi), "v")                      # выносная - от диафрагмы
    sh.leader(VA.p(bap / 2 - 0.1, -0.15), (XA + k * dy / 2 + 32, YB + k * 4), "раскрыв %s×%s" % (fm(a), fm(bap)))
    # выносной элемент В (20:1) - диафрагма
    E.detail_circle(sh, VA.p(b / 2 - hi / 2, -zi), 4.5, "В", (XA + k * dy / 2 + 34, YB - k * 6))
    k20 = 20.0
    XV, YV = 352, 196
    Vd = R.GView(sh, XV, YV, k20)
    yc, zc = b / 2, -zi
    lp = [L - np.array([yc, zc]) for L in G.section("metal", 0, 0.0, (1, 2))]
    Vd.draw_merged(lp, HT["metal"], clip=(-1.6, 0.9), clipv=(-1.3, 1.3))      # выступ диафрагмы - часть плиты
    lp = [L - np.array([yc, zc]) for L in G.section("fill", 0, 0.0, (1, 2))]
    Vd.draw(lp, HT["ins"], clip=(-1.6, 0.9), clipv=(-1.3, 1.3))
    E.view_label(sh, XV, YV + k20 * 1.3 + 14, "В (20:1)")
    Vd.dim((-hi, -ti / 2), (0, -ti / 2), -0.001, "") if False else None
    sh.dim(Vd.p(-hi, -ti / 2), Vd.p(0, -ti / 2), -(k20 * (1.3 - ti / 2) + 9), "%s±0,02" % fm(hi))
    sh.dim(Vd.p(-hi, ti / 2), Vd.p(-hi, -ti / 2), -(k20 * (1.6 - hi) + 9), fm(ti), "v")
    # вид сверху (x, y) - под главным, в проекционной связи
    YT = 63
    VT = R.GView(sh, XB, YT, k)
    VT.box(-dx / 2, dx / 2, -dy / 2, dy / 2, lw=E.LW_THIN, ls=E.LS_HIDDEN if False else (0, (4, 2)))
    VT.box(-a / 2, a / 2, -bap / 2, bap / 2)
    VT.circle(0, 0, rb)
    VT.circle(0, 0, rt)
    axes(sh, VT.p(0, 0), k * dx / 2, k * dy / 2)
    VT.dim((-a / 2, -bap / 2), (a / 2, -bap / 2), (YT - k * dy / 2 - 18) - VT.p(0, -bap / 2)[1], fm(a))
    VT.dim((-dx / 2, -dy / 2), (dx / 2, -dy / 2), (YT - k * dy / 2 - 27) - VT.p(0, -dy / 2)[1], fm(dx))
    VT.dim((a / 2, -bap / 2), (a / 2, bap / 2), (XB + k * dx / 2 + 16) - VT.p(a / 2, 0)[0], fm(bap), "v")
    VT.dim((dx / 2, -dy / 2), (dx / 2, dy / 2), 26, fm(dy), "v")
    cut2h(sh, VT.p(-dx / 2 - 0.25, 0), VT.p(dx / 2 + 0.25, 0), "Б", (0, 1))
    cut2(sh, VT.p(0, dy / 2 + 0.25), VT.p(0, -dy / 2 - 0.25), "А", (-1, 0))
    # позиции
    # позиции: точка поз. 1 - в середине стенки; выноски ~27° - не параллельны штриховке 45°/135° (ГОСТ 2.316)
    R.pos(sh, VB.p(-(a / 2 + (dx - a) / 4), -9.0), (XB - k * dx / 2 - 22, YB - k * 6), 1, side="left")
    R.pos(sh, VB.p(-1.5, -Lw + 9), (XB - k * dx / 2 - 22, YB - k * 2), 2, side="left")
    sh.table(238, 281, list(COLS5),
             [["1", "", "Плита (участок ячейки) с диафрагмой", "1", "Д16Т или Л63, покрытие Ср 3"],
              ["2", C["part"], "Вставка со стержнем", "1", "Rexolite 1422"]],
             [10, 30, 66, 10, 58], h=7, title="Состав изделия")
    sh.tnotes([
        "Поляризация линейная, E ∥ y (по узкой стенке 5 мм волновода).",
        "Сетка решётки: %s; штриховой линией на виде сверху - граница ячейки." % C["lattice"],
        "Вставку поз. 2 устанавливать в канал без зазоров (материал - сшитый полистирол, ε 2,53–2,55, "
        "tgδ ≤ 5·10⁻⁴).",
        "Диафрагма - два выступа на широких стенках канала (фрезеровать в плите); неуказанные допуски "
        "канала ±0,02 мм.",
        "Плита поз. 1 - %s, отдельно не изготавливается." % C["plate"],
        "А–А - разрез плоскостью x = 0 (E-плоскость), Б–Б - плоскостью y = 0 (H-плоскость).",
        "Масса - расчётная (плита Д16Т)."])
    out.append(("Лист1_Ячейка", sh))

    # ---------------------------------------------------------------- лист 2: вставка со стержнем, 5:1
    sh = E.Sheet("A3", "Вставка со стержнем", C["part"], "Rexolite 1422 (ε 2,53–2,55)", E.scale_str(5),
                 R.kg(m_ins), "", "1")
    E.gen_rough(sh)
    k = 5.0
    XM, YM = 112, 168                                  # главный вид (y, z); правее графы 26 - не теснить «Ø5,6»
    VM = R.GView(sh, XM, YM, k)
    VM.draw_merged(G.section("fill", 0, 0.0, (1, 2)) + G.section("rods", 0, 0.0, (1, 2)))
    rj = min(rb, bap / 2)
    VM.line((-rj, 0), (rj, 0))
    # ось - с разрывами в местах размерных чисел «5±0,02» и «9,2±0,02» (ГОСТ 2.307: числа не пересекать линиями)
    yb5_, yb9_ = YM - k * Lw - 10, YM - 19 - k * Lw
    ax_ = [YM - k * Lw - 34, yb9_ + 0.4, yb9_ + 6.0, yb5_ + 0.4, yb5_ + 6.0, YM + k * H + AX]
    for y0_, y1_ in zip(ax_[0::2], ax_[1::2]):
        sh.center((XM, y0_), (XM, y1_))
    VM.dim((-rt, H), (rt, H), 9, "Ø" + fm(2 * rt))
    VM.dim((-rb, Lc), (-rt, H), -12, fm(Lr), "v")              # верхняя выносная - от торца стержня
    VM.dim((rb, 0), (rb, Lc), 10, fm(Lc), "v")
    VM.dim((bap / 2, -Lfl), (bap / 2, 0), 10, fm(Lfl), "v")
    VM.dim((b / 2, -Lw), (b / 2, -Lfl), 10 + k * (bap - b) / 2, fm(Lw - Lfl) + "*", "v")
    VM.dim((-b / 2, -Lw), (-rt, H), (XM - 68) - VM.p(-rt, 0)[0], fm(Lw + H) + TP, "v")    # габарит по высоте
    VM.dim((-b / 2, -zi), (-b / 2, 0), -12 - k * (bap - b) / 2, fm(zi), "v")
    VM.dim((-b / 2, -Lw), (b / 2, -Lw), -10, fm(b) + TC)
    VM.dim((-bap / 2, 0), (bap / 2, 0), -(k * Lw + 19), fm(bap) + TC)
    sh.leader(VM.p(rb - 0.1, Lc * 0.3), (XM + k * rb + 14, YM + k * 8), "Ø" + fm(2 * rb))   # круче - мимо числа «1»
    E.rough(sh, (XM + k * rb + 26, YM + k * 13), "Ra 1,6", tip=VM.p((rb + rt) / 2 + 0.05, Lc + Lr / 2))
    # биение - выноска по нормали к образующей конуса (замечание 13.11, п. 5); точка - на образующей
    tz_ = 0.6
    R.fcf_normal(sh, VM.p(-(rb - tz_ * (rb - rt)), Lc + tz_ * Lr), (-Lr, rb - rt), 22.0, ["runout", "0,05", "А"])
    E.datum(sh, VM.p(0, -Lw - 27 / k), (1, 0), "А", 9)
    E.detail_circle(sh, VM.p(b / 2, -zi), 4.0, "Б", (XM + k * bap / 2 + 28, YM - k * 5))
    # вид слева (x, z): ширина вставки
    XL = 203                                           # между главным видом и ТТ (зазоры не менее 5 мм)
    VL = R.GView(sh, XL, YM, k)
    VL.draw_merged(G.section("fill", 1, 0.0, (0, 2)) + G.section("rods", 1, 0.0, (0, 2)))
    VL.line((-rb, 0), (rb, 0))
    VL.line((-a / 2, -Lfl), (a / 2, -Lfl))
    for zz_ in (-zi - (ti + 0.02) / 2, -zi + (ti + 0.02) / 2):   # кромки паза под диафрагму (паз на всю ширину грани)
        VL.line((-a / 2, zz_), (a / 2, zz_))
    VL.center((0, -Lw - AX / k), (0, H + AX / k))
    VL.dim((-a / 2, -Lw), (a / 2, -Lw), -10, fm(a) + TC)
    # выносной элемент Б (20:1): паз под диафрагму
    k20 = 20.0
    XV, YV = 335, 205
    Vd = R.GView(sh, XV, YV, k20)
    yc, zc = b / 2, -zi
    lp = [L - np.array([yc, zc]) for L in G.section("fill", 0, 0.0, (1, 2))]
    Vd.draw(lp, clip=(-1.5, 0.6), clipv=(-1.3, 1.3))
    E.view_label(sh, XV, YV + k20 * 1.3 + 12, "Б (20:1)")
    gh, gt = hi + 0.02, ti + 0.02
    sh.dim(Vd.p(-gh, -gt / 2), Vd.p(0, -gt / 2), -(k20 * (1.3 - gt / 2) + 9), fm(gh))
    sh.dim(Vd.p(-gh, gt / 2), Vd.p(-gh, -gt / 2), -(k20 * (1.5 - gh) + 9), fm(gt), "v")
    sh.tnotes([
        "Деталь из одного куска (вставка + стержень) или две детали, склеенные по плоскости z = 0 (выход рупора).",
        "Пазы под выступы диафрагмы - на обеих широких гранях, на всю ширину вставки.",
        "Размер %s%s - на выходе рупора." % (fm(bap), TC),
        "* Размер для справок."])
    out.append(("Лист2_Вставка", sh))
    return out
