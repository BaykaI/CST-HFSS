# -*- coding: utf-8 -*-
"""Наглядные (не ЕСКД) чертежи излучателей reshetca7 на C:\\WORK\\gostlib\\simple.py (образец - reshetca62\\pkg\\ka_simple.py).
build(key, ch, out): ch - строки характеристик из паспорта пакета. Выход: Наглядный_чертёж.pdf + Наглядный_лист1.png."""
import sys

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\rod143")
sys.path.insert(0, r"C:\WORK\reshetca7\package")
import simple as S  # noqa: E402
import rod_eskd as RE  # noqa: E402
from simple_rod import rod_poly, wall, finish, ABS_F, ABS_E, MET_F, MET_E, RED  # noqa: E402
from r7_def import RAD, geom, RG, WALL, ZF, TP, PS  # noqa: E402

fm = RE.fm


def draw_rod(ax, V, prof, br, z0=0.0):
    S.fill(ax, V.pts(rod_poly(prof, z0)), ABS_F, ABS_E, lw=0.7, z=4)
    for s in br[1:-1]:
        rr = max(rv for sv, rv in prof if abs(sv - s) < 1e-6)
        S.line(ax, [V.p(z0 + s, -rr), V.p(z0 + s, rr)], color=ABS_E, lw=0.5, z=5)


def sheet(key, ch):
    rd, g = RAD[key], geom(key)
    prof, br, zb, zc, ztop = g["prof"], g["br"], g["zb"], g["zc"], g["ztop"]
    L = prof[-1][0]
    hp = PS / 2
    head = "Излучатель стержневой %s решётки Ka 34 ГГц, %s" % (rd["short"], rd["d_ant"])
    foot = ("Размеры в мм. Полная КД (ЕСКД): %s - стержень (Лист1_Стержень), %sМЧ - установка в волновод (Лист2_Установка). "
            "Характеристики - ПАСПОРТ.txt пакета." % (rd["d_rod"], rd["d_ant"]))
    Sm = S.Simple(head, 1)
    fig, ax = Sm.new_sheet(1, "Стержень ε 2,4 в волноводе ⌀6,2 (трубка ⌀7, пластина 30×30×2) - разрез, деталь, характеристики", foot)
    # ---- сборка в разрезе
    k = 2.0
    yc = 215
    S.txt(ax, 12, 266, "Сборка в разрезе (трубка и пластина разрезаны по оси), 2:1", fs=9, weight="bold")
    x0 = 30 - ZF * k
    V = S.View(x0, yc, k)
    wall(ax, V, [(ZF, RG), (-TP, RG), (-TP, RG + WALL), (ZF, RG + WALL)])
    wall(ax, V, [(-TP, RG), (0, RG), (0, hp), (-TP, hp)])
    draw_rod(ax, V, prof, br, zb)
    S.axis_line(ax, V.p(ZF - 2, 0), V.p(ztop + 2, 0))
    x_in = V.p(ZF, 0)[0]
    ax.annotate("", (x_in + 10, yc), (x_in - 12, yc), arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, x_in - 18, yc + 5, "вход H11", fs=7.5, color=RED)
    xe = V.p(ztop, 0)[0]
    ax.annotate("", (xe + 14, yc), (xe + 2, yc), arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, xe + 1, yc + 6.5, "излучение", fs=7.5, color=RED)
    zr = zb + (0.8 * L if g["head"] is None else 0.7 * g["sc"][0])
    S.ball(ax, V.p(zr, 0.4 * RE.r_at([(zb + s, r) for s, r in prof], zr)), (V.p(zr, 0)[0] + 6, yc - 20), 1)
    S.lead(ax, V.p(ZF + 8, RG + WALL), (V.p(ZF + 8, 0)[0] - 2, yc + 22), "2 - трубка ⌀7×0,4 (волновод ⌀6,2)", fs=7.5, ha="left")
    S.lead(ax, V.p(-TP / 2, hp * 0.8), (V.p(-TP / 2, 0)[0] + 8, yc + hp * k + 4), "3 - пластина 30×30×2, отверстие ⌀6,2", fs=7.5)
    yd = yc - hp * k - 6
    S.hdim(ax, V.p(ZF, 0)[0], V.p(0, 0)[0], yd, "трубка + пластина %s" % fm(-ZF), yf=(yc - (RG + WALL) * k, yc - hp * k))
    S.hdim(ax, V.p(0, 0)[0], xe, yd, "снаружи %s" % fm(ztop), yf=(yc - hp * k, yc - max(prof[-1][1], 0.02) * k))
    S.txt(ax, 12, yd - 8, ("выступ цилиндра ⌀6,2 над пластиной %s" % fm(zc)) if zc > 0.01 else
          "цилиндр ⌀6,2 кончается в плоскости пластины", fs=7.5)
    # ---- стержень
    k2 = 3.0 if L < 52 else 2.0
    ys = 122
    S.txt(ax, 12, 160, "Стержень (поз. 1), %s:1 - печать, ε 2,4" % fm(k2), fs=9, weight="bold")
    V2 = S.View(30, ys, k2)
    draw_rod(ax, V2, prof, br)
    S.axis_line(ax, V2.p(-2, 0), V2.p(L + 2, 0))
    yb = ys - RG * k2 - 7
    for a, b in zip(br[:-1], br[1:]):
        S.hdim(ax, V2.p(a, 0)[0], V2.p(b, 0)[0], yb, fm(b - a),
               yf=(ys - RE.r_at(prof, a + 1e-6) * k2, ys - RE.r_at(prof, b - 1e-6) * k2), small=(b - a) * k2 < 10)
    S.hdim(ax, V2.p(0, 0)[0], V2.p(L, 0)[0], yb - 9, "всего %s" % fm(L))
    sa, sb = g["sc"]
    marks = [((sa + sb) / 2, 2 * RG)]
    if prof[0][1] > 0.3:
        marks.insert(0, (prof[1][0] / 2, 2 * prof[0][1]))
    for s in br[1:-1]:
        rr = max(r for sv, r in prof if abs(sv - s) < 1e-6)
        if rr < RG - 1e-3 and s > sa:
            marks.append((s, 2 * rr))
    if prof[-1][1] > 0.1:
        marks.append((L, 2 * prof[-1][1]))
    for i, (s, dd) in enumerate(marks):
        S.lead(ax, (V2.p(s, 0)[0], ys + RE.r_at(prof, min(max(s, 1e-6), L - 1e-6)) * k2), (V2.p(s, 0)[0] + 4, ys + 20 + 7 * (i % 2)),
               "⌀" + fm(dd), fs=7.5)
    if g["head"]:
        S.txt(ax, 12, 86, "головка - полуэллипсоид ⌀6,2 высотой %s; внутренний конус - в волновод" % fm(g["head"][1]), fs=7.5)
    elif prof[0][1] > 0.3:
        S.txt(ax, 12, 86, "ступень ⌀%s и цилиндр ⌀6,2 - в волновод; конус - наружу" % fm(2 * prof[0][1]), fs=7.5)
    else:
        S.txt(ax, 12, 86, "внутренний конус и цилиндр ⌀6,2 - в волновод; наружный конус - над пластиной", fs=7.5)
    S.txt(ax, 12, 76, "Цвета", fs=9, weight="bold")
    S.swatch_grid(ax, 12, 68, [(ABS_F, ABS_E, "диэлектрик ε 2,4 (стержень)"), (MET_F, MET_E, "металл (трубка, пластина)")], ncol=2, colw=70)
    # ---- правая колонка
    x0 = 268
    S.txt(ax, x0, 266, "Состав", fs=9, weight="bold")
    yb = S.table(ax, x0, 262, [8, 58, 52, 22], [
        ["№", "Что", "Из чего", "Кол."],
        ["1", "Стержень диэлектрический %s" % rd["d_rod"], "ABS (ε 2,4), 3D-печать, 100 % заполнение", "1"],
        ["2", "Трубка ⌀7×0,4, длина 32 (волновод ⌀6,2)", "металл, тракт питания (не входит)", "-"],
        ["3", "Пластина 30×30×2 с отверстием ⌀6,2", "металл, экран (не входит)", "-"],
    ], aligns=["center", "left", "left", "center"])
    S.txt(ax, x0, yb - 3, "Масса стержня ~%s г" % ch["mass_g"], fs=7.5)
    steps = ["Напечатать стержень из сухого ABS: сопло 0,2 мм, заполнение 100 % концентрическое, вертикально.",
             "Отшлифовать цилиндр ⌀6,2 до посадки в волновод без зазора.",
             "Вставить стержень сверху через отверстие пластины в волновод %s вперёд." % ("ступенью" if prof[0][1] > 0.3 else "внутренним конусом")]
    steps += ["Выставить выступ цилиндра ⌀6,2 над пластиной %s мм." % fm(zc)] if zc > 0.01 else \
        ["Совместить начало наружного конуса с плоскостью пластины."]
    yb = S.block(ax, x0, yb - 9, steps, 140, fs=7.5, title="Как собрать", num="1.")
    yb = S.block(ax, x0, yb - 3, ch["lines"], 140, fs=7.5, title="Что умеет (ПАСПОРТ.txt)", num="-")
    S.block(ax, x0, yb - 3, ch["notes"], 140, fs=7.3, title="На что обратить внимание", num="-", color="#8a1c1c")
    return fig, ax


def build(key, ch, out):
    return finish([sheet(key, ch)], out)
