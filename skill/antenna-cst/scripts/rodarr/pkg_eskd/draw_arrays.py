# -*- coding: utf-8 -*-
"""Чертежи ЕСКД пакетов решёток: ФАР 1×8 (ФАР8-143.00.000 СБ, ФАР8-143.01.000) и крест 48 (ФАР48-143.00.000 СБ,
ФАР48-143.00.000 Э - схема структурная, ГОСТ 2.701/2.702). Общее - draw_rodarr."""
import numpy as np

from draw_rodarr import E, R, fm, S25, S35, MAT_HOUSING, NB, AX, cut2, cut2h, comp_table, leader_txt

MAT_PLATE = "Д16Т / латунь, Ag 3 мкм"
DIEL = "Rexolite 1422 (ε 2,55)"


# ============================================================================================ ФАР 1×8
def sheets_arr8(root, P, m30):
    G = R.Geo(root, {"metal": "Корпус_плита", "ferrite": "Тороиды_8шт", "insert20": "Вкладыши_e20_8шт",
                     "step1": "Трансформаторы1_e4", "step2": "Трансформаторы2_e11", "fill": "Заполнение_каналов_e2.55",
                     "rods": "Стержни_8шт"})
    N, dx, a, b, bap = int(P["N"]), P["dx"], P["a"], P["b"], P["bap"]
    rb, rt, Lr, Lc, hi, zi, ti = P["rb"], P["rt"], P["Lr"], P["Lc"], P["hi"], P["zi"], P["ti"]
    wt, tw, th, Lf, L1, L2 = P["wt"], P["tw"], P["th"], P["Lf"], P["L1"], P["L2"]
    H = Lc + Lr
    X0b, X1b, Y0b, Y1b, Z0b, _ = G.bbox("metal")
    xc = [(-(N - 1) / 2 + i) * dx for i in range(N)]
    HT = {"metal": R.HM(1.5), "fill": R.HN(2.0), "step1": R.HN(1.0), "step2": R.HN(1.2, 0.6), "ferrite": R.HN(1.0, 0.5),
          "insert20": R.HN(1.4, 0.7), "rods": R.HN(1.6, 0.8)}
    HT_HORN = R.HN(3.0, 1.5)            # вставка рупора поз. 7 (смежна с заполнением поз. 6 и стержнем поз. 8)

    def parts(g, axis, val, uv):
        """[(штриховка, контуры, одна деталь из нескольких тел)] группы g; в «Заполнение_каналов» - две детали:
        заполнение канала (поз. 6, z до -Lfl) и вставка рупора (поз. 7, z от -Lfl до 0) - разная штриховка (ГОСТ 2.306);
        корпус с диафрагмами - одна деталь поз. 1 (без границ между телами)."""
        if g == "fill":
            d = G.section_split(g, axis, val, uv, lambda bb: bb[4] > -20.0)
            return [(HT_HORN if horn else HT["fill"], lps, False) for horn, lps in d.items()]
        return [(HT[g], G.section(g, axis, val, uv), g == "metal")]

    def drawg(V, g, axis, val, uv, shift=None, clipv=None):
        for h, lps, mg in parts(g, axis, val, uv):
            if shift is not None:
                lps = [L - np.asarray(shift) for L in lps]
            if mg:
                V.draw_merged(lps, h, clipv=clipv)
            else:
                V.draw(lps, h, clipv=clipv)
    mass = (G.volume("metal") * R.RHO["Д16Т"] + G.volume("ferrite") * R.RHO["Li-феррит"]
            + (G.volume("insert20") + G.volume("step1") + G.volume("step2")) * R.RHO["керамика"]
            + (G.volume("fill") + G.volume("rods")) * R.RHO["Rexolite"])
    wi, hi_ = wt - 2 * tw, b - 2 * th
    out = []
    # ---------------------------------------------------------------- лист 1: общий вид, СБ, 1:1
    # графа 1: наименование изделия + документа (ГОСТ 2.104); «Общий вид» - не наименование (смешивается с ВО)
    sh = E.Sheet("A3", "Решётка 1×8\nСборочный чертёж", "ФАР8-143.00.000 СБ", "", E.scale_str(1), R.kg(mass), "", "1")
    k = 1.0
    XS, YS = 118, 192
    VS = R.GView(sh, XS, YS, k)                        # А-А: разрез y = 0 (x, z)
    for g in HT:
        drawg(VS, g, 1, 0.0, (0, 2))
    E.view_label(sh, XS, YS + H + 12, "А–А")
    VS.dim((X1b, Z0b), (X1b, 0), 9, fm(-Z0b), "v")
    VS.dim((X1b, 0), (X1b, H), 9, fm(H), "v")
    # позиции - на канале 1, полки колонкой слева
    x1 = xc[0]
    pp = [((x1, 10), "8"), ((X0b + 10, -1), "1"), ((x1, -3), "7"), ((x1, -17.6), "4"), ((x1, -20.1), "5"),
          ((x1 - wt / 2 + tw / 2, -30), "2"), ((x1, -40), "3"), ((x1 - (a + wt) / 4, -50), "6")]
    for i, (tp, t) in enumerate(pp):
        R.pos(sh, VS.p(*tp), (36, 212 - 11 * i), t, side="left")
    # вид сверху (x, y) - под главным
    YT = 62
    VT = R.GView(sh, XS, YT, k)
    VT.box(X0b, X1b, Y0b, Y1b)
    for i, x in enumerate(xc):
        VT.box(x - a / 2, x + a / 2, -bap / 2, bap / 2)
        VT.circle(x, 0, rb)
        VT.circle(x, 0, rt)
        sh.text(*VT.p(x, bap / 2 + 6.2), str(i + 1), size=S35)
    sh.center(VT.p(X0b - 3, 0), VT.p(X1b + 3, 0))
    for i, x in enumerate(xc):
        bot = Y0b - 10.5 if i in (0, N - 1) else -rb - 2.5
        sh.center(VT.p(x, bot), VT.p(x, rb + 2.5))
    VT.dim((xc[0], Y0b - 9), (xc[-1], Y0b - 9), -0.001, "%d×%s = %s" % (N - 1, fm(dx), fm((N - 1) * dx)))
    VT.dim((X0b, Y0b), (X1b, Y0b), -19, fm(X1b - X0b))
    VT.dim((X1b, Y0b), (X1b, Y1b), 20, fm(Y1b - Y0b), "v")
    cut2h(sh, VT.p(X0b - 1, 0), VT.p(X1b + 1, 0), "А", (0, 1))
    # таблицы
    rows = [["1", "Корпус (плита) с диафрагмами", "1", MAT_PLATE],
            ["2", "Тороид %s×%s×%s" % (fm(wt), fm(b), fm(Lf)), str(N), "Li-феррит, 4πMr %s Гс" % fm(P["M4pi"], 0)],
            ["3", "Вкладыш %s×%s×%s" % (fm(wi), fm(hi_), fm(Lf)), str(N), "керамика ε %s" % fm(P["eps_c"])],
            ["4", "Трансформатор %s×%s×%s" % (fm(wt), fm(b), fm(L1)), str(2 * N), "керамика ε %s" % fm(P["eps_t1"])],
            ["5", "Трансформатор %s×%s×%s" % (fm(wt), fm(b), fm(L2)), str(2 * N), "керамика ε %s" % fm(P["eps_t2"])],
            ["6", "Заполнение канала 10×5", str(N), DIEL],
            ["7", "Вставка рупора 10×%s" % fm(bap), str(N), DIEL],
            ["8", "Стержень Ø%s→Ø%s" % (fm(2 * rb), fm(2 * rt)), str(N), DIEL]]
    comp_table(sh, 238, 281, rows, widths=(10, 70, 12, 82), h=6)
    rows_m = [[str(i + 1), "+1,00", ("%+.4f" % m30[i]).replace(".", ",")] for i in range(N)]
    sh.table(238, 214, ["Канал", "m (0°)", "m (30°)"], rows_m, [24, 30, 30], h=6, title="Состояния ФВ, m = M/Mr")
    sh.tnotes([
        "Раскрыв: 8 стержневых излучателей в линию, шаг %s мм; сканирование в плоскости x–z (H-плоскость)." % fm(dx),
        "Каналы: волновод 10×5 ε 2,55 - тороидный ФВ (пакет ФВ_тороид_...) - диафрагма - Е-рупор - стержень.",
        "Фаза луча задаётся только состояниями памяти ФВ; распределитель - синфазный, равноамплитудный.",
        "Металл - Д16Т/латунь с серебрением 3 мкм; разъём корпуса - по месту (см. 01_STEP_STL\\README).",
        "А–А - разрез по оси каналов (y = 0), показаны все детали каналов; ФВ - тороиды в средней части канала.",
        "Вид сверху - со стороны раскрыва; цифры 1…8 - номера каналов.",
        "Входы каналов 10×5 (ε 2,55) - на тыльной грани корпуса (z = %s), от распределителя." % fm(Z0b),
        "Масса - расчётная (корпус Д16Т)."])
    out.append(("Лист1_Общий_вид", sh))

    # ---------------------------------------------------------------- лист 2: канал решётки, 2:1
    sh = E.Sheet("A3", "Канал решётки\n(разрезы)", "ФАР8-143.01.000", "", E.scale_str(2), "", "", "1")
    k = 2.0
    xs = xc[N // 2]
    XZ = 60 - k * Z0b
    V1 = R.GView(sh, XZ, 232, k)                       # А-А: разрез y = 0, (z, x - xs), обрыв по середине стенок
    for g in HT:
        drawg(V1, g, 1, 0.0, (2, 0), shift=(0, xs), clipv=(-dx / 2, dx / 2))
    sh.center(V1.p(Z0b - AX / k, 0), V1.p(H + AX / k, 0))
    E.view_label(sh, V1.p((Z0b + H) / 2, 0)[0], 232 + k * dx / 2 + 26, "А–А")
    zt1, zt2 = -zi - 10, -zi - 10 - Lf
    zt = sorted(v for t in G.shells("ferrite") for v in (t[:, :, 2].min(), t[:, :, 2].max()))
    zt1, zt2 = zt[0], zt[-1]
    V1.dim((zt1, wt / 2), (zt2, wt / 2), (232 + k * dx / 2 + 8) - V1.p(0, wt / 2)[1], fm(zt2 - zt1))
    # выноска «тороид» - под разрезом: не пересекает размер 48; на поле детали - точка (ГОСТ 2.316)
    sh.leader(V1.p(zt1 + 30, -1.9), (V1.p(zt1 + 34, 0)[0], 232 - k * dx / 2 - 10), "тороид", dot=True)
    V2 = R.GView(sh, XZ, 150, k)                       # Б-Б: разрез x = xs (z, y), Е-плоскость
    for g in HT:
        drawg(V2, g, 0, xs + 0.01, (2, 1), clipv=(-8, 8))
    sh.center(V2.p(Z0b - AX / k, 0), V2.p(H + AX / k, 0))
    E.view_label(sh, V2.p((Z0b + H) / 2, 0)[0], 150 + k * 8 + 14, "Б–Б")
    V2.dim((Z0b, -8), (0, -8), -10, fm(-Z0b))
    V2.dim((-zi, -8), (0, -8), -20, fm(zi))
    V2.dim((0, -8), (H, -8), -10, fm(H))
    cut2h(sh, V1.p(Z0b - 0.5, 0), V1.p(H + 0.5, 0), "Б", (0, -1))
    cut2h(sh, V2.p(Z0b - 0.5, 0), V2.p(H + 0.5, 0), "А", (0, 1))
    sh.tnotes([
        "Тороидный ФВ - детали и характеристики в пакете ФВ_тороид_волновод10x5_...",
        "Излучатель линейной решётки: стержень Ø%s→Ø%s, L %s (+%s цилиндр), раскрыв 10×%s, диафрагма %s×%s на %s мм."
        % (fm(2 * rb), fm(2 * rt), fm(Lr), fm(Lc), fm(bap), fm(hi), fm(ti), fm(zi)),
        "Ячейка бесконечной линейки (шаг %s): КСВН ≤ 1,18 (0°) и 1,19 (30° H) в 13,6–15 ГГц (CST, unit cell)." % fm(dx),
        "Показан канал %d (x = %s): А–А - разрез y = 0 с обрывом по середине стенок между каналами; Б–Б%s- разрез x = %s "
        "(Е-плоскость), обрыв при y = ±8." % (N // 2 + 1, fm(xs), NB, fm(xs)),
        "Позиции деталей и материалы - по ФАР8-143.00.000 СБ."])
    out.append(("Лист2_Канал", sh))
    return out


# ============================================================================================ крест 48
def sheets_cross48(root, P, xy, W, rx, ry):
    G = R.Geo(root, {"metal": "Плита_излучателей", "fill": "Вставки_рупоров_e2.55_48шт", "rods": "Стержни_48шт"})
    dx, dy, a, bap, rb, rt, Lr, Lc = P["dx"], P["dy"], P["a"], P["bap"], P["rb"], P["rt"], P["Lr"], P["Lc"]
    H = Lc + Lr
    X0b, X1b, Y0b, Y1b, Z0b, _ = G.bbox("metal")
    HT = {"metal": R.HM(1.5), "fill": R.HN(1.6), "rods": R.HN(2.4, 1.2)}     # поз. 2 и поз. 3 смежны - разный шаг
    mass = G.volume("metal") * R.RHO["Д16Т"] + (G.volume("fill") + G.volume("rods")) * R.RHO["Rexolite"]
    xs = sorted({round(x, 3) for x, y in xy})
    ys = sorted({round(y, 3) for x, y in xy})
    yrow = ys[len(ys) // 2]
    out = []
    # ---------------------------------------------------------------- лист 1: раскрыв, СБ, 1:1
    sh = E.Sheet("A3", "Крест 48. Раскрыв\nСборочный чертёж", "ФАР48-143.00.000 СБ", "", E.scale_str(1), R.kg(mass), "", "1")
    XC = 122
    YS = 246
    VS = R.GView(sh, XC, YS, 1.0)                      # А-А: разрез по ряду y = yrow (x, z), средняя часть
    VS.draw(G.section("metal", 1, yrow, (0, 2)), HT["metal"], clip=(-60, 60))
    VS.draw_merged(G.section("fill", 1, yrow, (0, 2)), HT["fill"])        # вставка поз. 2 (канал + рупор - одна деталь)
    VS.draw(G.section("rods", 1, yrow, (0, 2)), HT["rods"])                # стержень поз. 3 - отдельная деталь
    E.view_label(sh, XC, YS + H + 10, "А–А")
    VS.dim((60, Z0b), (60, 0), 10, fm(-Z0b), "v")
    VS.dim((60, 0), (60, H), 10, fm(H), "v")
    xl = xs[0]
    R.pos(sh, VS.p(xl, 10), (44, 266), "3", side="left")
    R.pos(sh, VS.p(-57, -1), (44, 254), "1", side="left")
    R.pos(sh, VS.p(xl - a / 2 + 1.5, -10), (44, 242), "2", side="left")
    YT = 140
    VT = R.GView(sh, XC, YT, 1.0)                      # вид сверху (со стороны раскрыва)
    VT.box(X0b, X1b, Y0b, Y1b)
    for i, (x, y) in enumerate(xy):
        VT.box(x - a / 2, x + a / 2, y - bap / 2, y + bap / 2)
        VT.circle(x, y, rb)
        VT.circle(x, y, rt)
        sh.text(*VT.p(x, y), str(i + 1), size=S25)
    sh.center(VT.p(X0b - 3, 0), VT.p(X1b + 3, 0))
    sh.center(VT.p(0, Y0b - 3), VT.p(0, Y1b + 3))
    VT.dim((X0b, Y0b), (X1b, Y0b), -18, fm(X1b - X0b))
    yr0 = min(y for x, y in xy if abs(x - xs[0]) < 1e-6)          # нижний ряд крайнего столбца
    for xx_ in xs[:2]:
        sh.center(VT.p(xx_, yr0 - rb - 2.5), VT.p(xx_, Y0b - 10.5))
    VT.dim((xs[0], Y0b - 9), (xs[1], Y0b - 9), -0.001, fm(dx))
    xr0 = min(x for x, y in xy if abs(y - ys[0]) < 1e-6)          # левый столбец нижнего ряда
    for yy_ in ys[:2]:
        xr_ = min(x for x, y in xy if abs(y - yy_) < 1e-6)
        sh.center(VT.p(xr_ - rb - 2.5, yy_), VT.p(X0b - 19.5, yy_))
    VT.dim((X1b, Y0b), (X1b, Y1b), 18, fm(Y1b - Y0b), "v")
    VT.dim((X0b - 18, ys[0]), (X0b - 18, ys[1]), -0.001, fm(dy), "v")
    cut2h(sh, VT.p(X0b - 1, yrow), VT.p(X1b + 1, yrow), "А", (0, 1))
    comp_table(sh, 238, 281, [["1", "Плита излучателей с диафрагмами", "1", MAT_PLATE],
                              ["2", "Вставка рупора 10×%s" % fm(bap), "48", DIEL],
                              ["3", "Стержень Ø%s→Ø%s" % (fm(2 * rb), fm(2 * rt)), "48", DIEL]],
               widths=(10, 72, 12, 80), h=7)
    sh.tnotes([
        "Сетка %s×%s мм; плечи креста по 4 ряда; 48 каналов; поляризация E ∥ y." % (fm(dx), fm(dy)),
        "Канал: распределитель (спад) → вентиль → двухмодовый ФВ (пакет ФВ_двухмодовый_...) → излучатель.",
        "Излучатель - пакет Излучатель_стержень_сетка12x10_... (те же размеры).",
        "Плита - Д16Т с серебрением 3 мкм; вставки и стержни - Rexolite 1422 (ε 2,53–2,55).",
        "Вид сверху - со стороны раскрыва; номера каналов - в центрах стержней.",
        "А–А - разрез по ряду y = %s (средняя часть, обрыв при x = ±60)." % fm(yrow, 1),
        "Масса - расчётная (плита Д16Т)."])
    out.append(("Лист1_Раскрыв", sh))

    # ---------------------------------------------------------------- лист 2: схема структурная канала и спад
    sh = E.Sheet("A3", "Крест 48. Схема канала\nи спад амплитуд\nСхема структурная", "ФАР48-143.00.000 Э", "", "", "", "", "1")
    x0, y0, hb = 40, 232, 22
    blocks = [("Распределитель 1:48", "(спад амплитуд)", 62), ("Вентиль", "0,3 дБ / 20 дБ", 44),
              ("ФВ двухмодовый", "(память, m)", 52), ("Излучатель", "(стержень)", 44)]
    xx = x0
    for i, (t1, t2, w) in enumerate(blocks):
        sh.rect(xx, y0, w, hb)
        sh.text(xx + w / 2, y0 + 14.5, t1, size=S35)
        sh.text(xx + w / 2, y0 + 6.5, t2, size=S35)
        if i < len(blocks) - 1:
            sh.line((xx + w, y0 + hb / 2), (xx + w + 20, y0 + hb / 2))
            sh.arrow((xx + w + 20, y0 + hb / 2), (1, 0), L=4, Wd=1.4)
        xx += w + 20
    sh.text(x0, y0 + hb + 10, "Схема канала (48 одинаковых каналов)", ha="left", size=S35)
    Vt = R.GView(sh, 122, 118, 1.0)
    Vt.box(X0b, X1b, Y0b, Y1b, lw=E.LW_THIN)
    for i, (x, y) in enumerate(xy):
        Vt.box(x - 5.6, x + 5.6, y - 4.6, y + 4.6, lw=E.LW_THIN)
        sh.text(*Vt.p(x, y), ("%.2f" % W[i]).replace(".", ","), size=S25)
    sh.text(122, 118 + Y1b + 8, "Амплитуды распределителя (относительные, косинус на пьедестале 0,35 по x и y)",
            size=S35)
    sh.tnotes([
        "Амплитуда канала w = (0,35 + 0,65·cos²(πx/2Rx))·(0,35 + 0,65·cos²(πy/2Ry)), Rx = %s, Ry = %s%sмм.".replace(" = ", NB + "=" + NB)
        % (fm(rx, 1), fm(ry, 1), NB),
        "Состояния ФВ для лучей - 04_Характеристики\\Элементы_и_состояния.csv (m = M/Mr).",
        "Вентили обязательны: без них КСВН слабых краевых каналов при спаде доходит до 5 (отражения соседей).",
        "Расположение каналов на схеме амплитуд - вид со стороны раскрыва (как на ФАР48-143.00.000%sСБ)." % NB],
        title="")
    out.append(("Лист2_Схема_и_спад", sh))
    return out
