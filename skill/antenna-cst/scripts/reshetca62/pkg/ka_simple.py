# -*- coding: utf-8 -*-
"""Наглядные (не ЕСКД) чертежи излучателей ФАР Ka 34 ГГц на C:\\WORK\\gostlib\\simple.py (образец - rod143\\simple_rod.py).
sheet(key, ch) - ch: строки характеристик из паспорта пакета. Выход: Наглядный_чертёж.pdf + Наглядный_лист1.png."""
import sys

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\rod143")
sys.path.insert(0, r"C:\WORK\reshetca62\pkg")
import simple as S  # noqa: E402
import rod_eskd as RE  # noqa: E402
from simple_rod import draw_rod, wall, finish, ABS_F, ABS_E, MET_F, MET_E, RED  # noqa: E402
from ka_def import RAD, geom  # noqa: E402

fm = RE.fm


def sheet(key, ch):
    rd, g = RAD[key], geom(key)
    prof, zb, T, Rc, Rp, zp, d = g["prof"], g["zb"], g["T"], g["Rc"], g["Rp"], g["zp"], g["d"]
    L = prof[-1][0]
    ztop = zb + L
    hd = d / 2
    cyl = [(a[0], b[0], a[1]) for a, b in zip(prof[:-1], prof[1:]) if b[0] > a[0] + 1e-6 and abs(a[1] - b[1]) < 1e-6]
    main = max(cyl, key=lambda c: c[2])
    zc = zb + main[1]
    head = "Излучатель стержневой %s решётки Ka 34 ГГц, %s" % (rd["short"], rd["d_ant"])
    foot = ("Размеры в мм. Полная КД (ЕСКД): %s - стержень (Лист1_Стержень), %sМЧ - установка в плиту (Лист2_Установка). "
            "Характеристики - ПАСПОРТ.txt пакета." % (rd["d_rod"], rd["d_ant"]))
    Sm = S.Simple(head, 1)
    fig, ax = Sm.new_sheet(1, "Стержень из ABS в ячейке металлической плиты решётки - разрез, деталь, характеристики", foot)
    # ---- сборка в разрезе, 2,5:1
    k = 2.5
    S.txt(ax, 12, 266, "Сборка в разрезе (плита разрезана вдоль канала), 2,5:1", fs=9, weight="bold")
    V = S.View(48 + T * k, 222, k)
    pts = ([(-T, Rc), (zp, Rc), (zp, Rp), (0, Rp), (0, hd), (-T, hd)] if Rp else [(-T, Rc), (0, Rc), (0, hd), (-T, hd)])
    wall(ax, V, pts, MET_F, MET_E)
    draw_rod(ax, V, prof, zb)
    S.axis_line(ax, V.p(-T - 2, 0), V.p(ztop + 2, 0))
    x_in = V.p(-T, 0)[0]
    ax.annotate("", (x_in + 12, 222), (x_in - 14, 222), arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, x_in - 30, 225, "вход H11", fs=7.5, color=RED)
    xe = V.p(ztop, 0)[0]
    ax.annotate("", (xe + 14, 222), (xe + 2, 222), arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, xe + 1, 228.5, "излучение", fs=7.5, color=RED)
    zr = zb + 0.78 * L
    S.ball(ax, V.p(zr, 0.4 * RE.r_at([(zb + s, r) for s, r in prof], zr)), (V.p(zr, 0)[0] + 6, 248), 1)
    S.lead(ax, V.p(-T * 0.6, hd), (V.p(-T * 0.6, 0)[0] - 4, 248), "плита решётки, канал ⌀%s, ячейка %s×%s" % (fm(2 * Rc), fm(d), fm(d)),
           fs=7.5, ha="right" if False else "left")
    if Rp:
        S.lead(ax, V.p(zp * 0.5, Rp), (V.p(zp * 0.5, 0)[0] + 2, 240), "гнездо ⌀%s глубиной %s" % (fm(2 * Rp), fm(-zp)), fs=7.5)
    yd = 222 - hd * k - 6
    S.hdim(ax, V.p(-T, 0)[0], V.p(0, 0)[0], yd, "плита %s" % fm(T), yf=(222 - hd * k, 222 - hd * k))
    S.hdim(ax, V.p(0, 0)[0], xe, yd, "снаружи %s" % fm(ztop), yf=(222 - hd * k, 222 - prof[-1][1] * k))
    S.txt(ax, V.p(zc, 0)[0] + 2, yd - 9, ("выступ цилиндра ⌀%s над плитой %s" % (fm(2 * main[2]), fm(zc))) if abs(zc) > 0.01 else
          "уступ ⌀%s→⌀5,8 - на торце плиты" % fm(2 * main[2]), fs=7.5)
    # ---- стержень, 4:1
    k2 = 4.0 if L < 52 else 3.0
    S.txt(ax, 12, 166, "Стержень (поз. 1), %s:1 - печать из ABS" % fm(k2), fs=9, weight="bold")
    V2 = S.View(30, 128, k2)
    draw_rod(ax, V2, prof)
    S.axis_line(ax, V2.p(-2, 0), V2.p(L + 2, 0))
    br = []
    for s, _ in prof:
        if not br or abs(s - br[-1]) > 1e-6:
            br.append(s)
    rmax = max(r for _, r in prof)
    yb = 128 - rmax * k2 - 7
    for a, b in zip(br[:-1], br[1:]):
        S.hdim(ax, V2.p(a, 0)[0], V2.p(b, 0)[0], yb, fm(b - a),
               yf=(128 - RE.r_at(prof, a + 1e-6) * k2, 128 - RE.r_at(prof, b - 1e-6) * k2))
    S.hdim(ax, V2.p(0, 0)[0], V2.p(L, 0)[0], yb - 9, "всего %s" % fm(L))
    marks = [((main[0] + main[1]) / 2, 2 * main[2]), (L, 2 * prof[-1][1])]
    if prof[0][1] > 0.3:
        marks.insert(0, (prof[1][0] / 2, 2 * prof[0][1]))
    for c in cyl:
        if abs(c[2] - main[2]) > 1e-3 and c[2] > 1.0:
            marks.insert(1, ((c[0] + c[1]) / 2, 2 * c[2]))
    for s, dd in marks:
        S.lead(ax, (V2.p(s, 0)[0], 128 + RE.r_at(prof, min(s, L - 1e-6)) * k2), (V2.p(s, 0)[0] + 4, 128 + 22), "⌀" + fm(dd), fs=7.5)
    S.txt(ax, 12, 92, ("ступенька ⌀%s - к каналу; цилиндр ⌀%s - в гнездо; конус - наружу" % (fm(2 * prof[0][1]), fm(2 * main[2]))
                       if Rp else "внутренний конус и цилиндр ⌀%s - в канал; уступ на торце плиты; цилиндр ⌀5,8 и конус ⌀5,8→⌀%s - наружу"
                       % (fm(2 * main[2]), fm(2 * prof[-1][1]))), fs=7.5)
    S.txt(ax, 12, 80, "Цвета", fs=9, weight="bold")
    S.swatch_grid(ax, 12, 72, [(ABS_F, ABS_E, "ABS (стержень)"), (MET_F, MET_E, "металл (плита решётки)")], ncol=2, colw=60)
    # ---- правая колонка
    x0 = 268
    S.txt(ax, x0, 266, "Состав", fs=9, weight="bold")
    yb = S.table(ax, x0, 262, [8, 58, 52, 22], [
        ["№", "Что", "Из чего", "Кол."],
        ["1", "Стержень диэлектрический %s" % rd["d_rod"], "ABS, 3D-печать, 100 % заполнение", "1"],
        ["2", "Плита решётки с каналами ⌀%s%s" % (fm(2 * Rc), (" и гнёздами ⌀%s" % fm(2 * Rp)) if Rp else ""),
         "металл, часть решётки (не входит)", "-"],
    ], aligns=["center", "left", "left", "center"])
    S.txt(ax, x0, yb - 3, "Масса стержня ~%s г" % ch["mass_g"], fs=7.5)
    steps = ["Напечатать стержень из сухого ABS: сопло 0,2 мм, заполнение 100 % концентрическое, вертикально.",
             "Отшлифовать цилиндр ⌀%s до посадки %s без зазора." % (fm(2 * main[2]), "в гнездо" if Rp else "в канал")]
    if Rp:
        steps += ["Вставить стержень в гнездо ступенькой ⌀%s к каналу." % fm(2 * prof[0][1]),
                  "Упора нет: выставить выступ цилиндра ⌀%s над плитой %s мм." % (fm(2 * main[2]), fm(zc))]
    else:
        steps += ["Вставить стержень в канал внутренним конусом вперёд.",
                  "Задвинуть до совмещения уступа ⌀%s/⌀5,8 с торцом плиты." % fm(2 * main[2])]
    yb = S.block(ax, x0, yb - 9, steps, 140, fs=7.5, title="Как собрать", num="1.")
    yb = S.block(ax, x0, yb - 3, ch["lines"], 140, fs=7.5, title="Что умеет (ПАСПОРТ.txt)", num="-")
    S.block(ax, x0, yb - 3, ch["notes"], 140, fs=7.3, title="На что обратить внимание", num="-", color="#8a1c1c")
    return fig, ax


def build(key, ch, out):
    return finish([sheet(key, ch)], out)
