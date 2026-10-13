# -*- coding: utf-8 -*-
r"""Наглядные («простые», не ЕСКД) чертежи семейства rod143 на C:\WORK\gostlib\simple.py.
Пакеты: стержень ABS 14,3 ГГц (МГТУ.464658.121) и стержень ABS 34 ГГц по статье Русова (МГТУ.464668.123).
Геометрия - та же, что в ЕСКД (rod_eskd.prof_143 / prof_34, final\metrics.json), характеристики - из ПАСПОРТ.txt пакетов.
Выход: <пакет>\03_Чертежи\Наглядный_чертёж.pdf + Наглядный_лист1.png.
Запуск: "C:\Program Files\CST Studio Suite 2026\Python\python.exe" C:\WORK\rod143\simple_rod.py  [папка для пробы]"""
import json
import sys
from pathlib import Path

import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\rod143")
import simple as S          # noqa: E402
import libpath              # noqa: E402
import rod_eskd as R        # noqa: E402

ABS_F, ABS_E = S.COLORS["PLA/ABS"]
MET_F, MET_E = S.COLORS["алюминий"]
BR_F, BR_E = S.COLORS["латунь"]
RED = S.HV


def rod_poly(prof, z0=0.0):
    """Контур стержня в осевом сечении [(z, y)] (z от внутреннего конца + z0)."""
    up = [(z0 + s, r) for s, r in prof]
    return np.array(up + [(z0 + s, -r) for s, r in reversed(prof)], float)


def draw_rod(ax, V, prof, z0=0.0):
    S.fill(ax, V.pts(rod_poly(prof, z0)), ABS_F, ABS_E, lw=0.7, z=4)
    seen = set()
    for s, r in prof[1:-1]:
        if s in seen:
            continue
        seen.add(s)
        rr = max(rv for sv, rv in prof if abs(sv - s) < 1e-9)
        S.line(ax, [V.p(z0 + s, -rr), V.p(z0 + s, rr)], color=ABS_E, lw=0.5, z=5)


def wall(ax, V, pts, fc=MET_F, ec=MET_E):
    for sg in (1, -1):
        S.fill(ax, V.pts([(z, sg * y) for z, y in pts]), fc, ec, lw=0.6, z=3)


def finish(sh_list, out, name="Наглядный_чертёж.pdf"):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    bad = 0
    with PdfPages(out / name) as pdf:
        for i, (fig, ax) in enumerate(sh_list, 1):
            bad += S.check(fig, ax, "лист %d" % i)
            S.Simple.save(pdf, fig, out / ("Наглядный_лист%d.png" % i))
    return bad


# ============================================================================================ 14,3 ГГц
def sheet_143(P):
    prof, (s1, s2, s3, s4, s5) = R.prof_143(P)
    L0, Lt, Lr, t = P["Lc0"], P["Lt"], P["Lr"], P["tw"]
    hb, hr = P["b"] / 2, P["Dw"] / 2
    Rf, tf, Rs, ts = P["Df"] / 2, P["tf"], P["sq"] / 2, P["tsq"]
    head = "Антенна стержневая диэлектрическая 14,3 ГГц, МГТУ.464658.121"
    foot = ("Размеры в мм. Полная КД (ЕСКД): МГТУ.715111.122 - стержень (Лист1_Стержень), МГТУ.464658.121МЧ - установка "
            "в волновод (Лист2_Установка). Характеристики - ПАСПОРТ.txt пакета.")
    Sm = S.Simple(head, 1)
    fig, ax = Sm.new_sheet(1, "Стержень из ABS в волноводе 16×8 - общий вид, сборка, характеристики", foot)

    # ---- вид 1: сборка в разрезе, 1:1
    S.txt(ax, 12, 266, "Сборка в разрезе (волновод разрезан вдоль), уменьшено", fs=9, weight="bold")
    zr, zt = -(L0 + Lt + Lr), -(L0 + Lt)
    V = S.View(40 + (L0 + Lt + Lr) * 0.8, 222, 0.8)
    body = [(zr, hb), (zt, hb), (-L0, hr), (0, hr), (0, Rf), (-tf, Rf), (-tf, hr + t), (-L0, hr + t),
            (zt, hb + t), (zr + ts, hb + t), (zr + ts, Rs), (zr, Rs)]
    wall(ax, V, body)
    draw_rod(ax, V, prof, -s2)
    ztip = s5 - s2
    S.axis_line(ax, V.p(zr - 4, 0), V.p(ztip + 4, 0))
    # стрелки: вход и излучение
    ax.annotate("", V.p(zr, 0), (V.p(zr, 0)[0] - 14, V.p(zr, 0)[1]),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, V.p(zr, 0)[0] - 22, V.p(zr, 0)[1] + 14, "вход\n(волна H10)", fs=7.5, ha="left", color=RED)
    xe = V.p(ztip, 0)[0]
    ax.annotate("", (xe + 18, 222), (xe + 4, 222),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, xe + 2, 229, "излучение", fs=7.5, color=RED)
    S.ball(ax, V.p(zr + 18, hb + 0.5 * t), (V.p(zr + 18, 0)[0], 252), 2)
    S.ball(ax, V.p(60, 0.4 * R.r_at(prof, s2 + 60)), (V.p(60, 0)[0] + 10, 248), 1)
    S.lead(ax, V.p(zr + 18, hb + t), (V.p(zr + 18, 0)[0] + 8, 256), "прямоугольный 16×8", fs=7)
    S.lead(ax, V.p(-(L0 + Lt / 2), (hb + hr) / 2 + t), (V.p(-(L0 + Lt / 2), 0)[0] + 3, 246), "переход", fs=7)
    S.lead(ax, V.p(-30, hr + t), (V.p(-30, 0)[0] - 4, 246), "круглый ⌀16", fs=7, ha="right")
    S.lead(ax, V.p(0, Rf), (V.p(0, 0)[0] + 6, 256), "срез фланца ⌀36", fs=7)
    # размеры
    yd = 222 - Rf - 6
    S.hdim(ax, V.p(-s2, 0)[0], V.p(0, 0)[0], yd, "42,56", yf=(222 - P["Rtr"], 222 - Rf))
    S.hdim(ax, V.p(0, 0)[0], xe, yd, "%s над фланцем" % S.fm(ztip, 1), yf=(222 - Rf, 222 - P["Rt"]))
    S.hdim(ax, V.p(zr, 0)[0], V.p(0, 0)[0], yd - 9, "%s (волновод заказчика)" % S.fm(L0 + Lt + Lr, 0),
           yf=(222 - Rs, None))

    # ---- вид 2: стержень отдельно, 1:1
    S.txt(ax, 12, 166, "Стержень (поз. 1), увеличено - печать из ABS", fs=9, weight="bold")
    V2 = S.View(40, 128, 1.3)
    draw_rod(ax, V2, prof)
    S.axis_line(ax, V2.p(-4, 0), V2.p(s5 + 4, 0))
    yb = 128 - P["Dw"] / 2 * 1.3 - 7
    for a, b, s in ((0, s1, S.fm(P["Ltr"], 2)), (s1, s3, S.fm(s3 - s1, 2)), (s3, s4, S.fm(P["L1"], 0)),
                    (s4, s5, S.fm(P["Lc"], 0))):
        S.hdim(ax, V2.p(a, 0)[0], V2.p(b, 0)[0], yb, s, yf=(128 - 1.3 * R.r_at(prof, a + 1e-6),
                                                          128 - 1.3 * R.r_at(prof, b - 1e-6)),
               small=(b - a) < 9, tx=(V2.p(a, 0)[0] - 7 if (b - a) < 9 else None))
    S.hdim(ax, V2.p(0, 0)[0], V2.p(s5, 0)[0], yb - 9, "всего %s" % S.fm(s5, 2))
    for s, d in ((s1 - 2.5, 2 * P["Rtr"]), (s1 + 12, P["Dw"]), (s4, 2 * P["R1"]), (s5, 2 * P["Rt"])):
        S.lead(ax, V2.p(s, R.r_at(prof, s) if s != s4 else P["R1"]), (V2.p(s, 0)[0] + 4, 128 + 20),
               "⌀" + S.fm(d, 1).replace(",0", ""), fs=7.5)
    S.txt(ax, 12, 92, "ступенька ⌀7,2 - внутрь волновода (к переходу); цилиндр ⌀16 - плотно в круглый волновод; "
          "дальше два конуса: ⌀16→⌀9 и ⌀9→⌀5", fs=7.5)

    # ---- цвета
    S.txt(ax, 12, 80, "Цвета", fs=9, weight="bold")
    S.swatch_grid(ax, 12, 72, [(ABS_F, ABS_E, "ABS (стержень)"), (MET_F, MET_E, "металл (волновод заказчика)")],
                  ncol=2, colw=60)

    # ---- правая колонка: состав, сборка, характеристики
    x0 = 268
    S.txt(ax, x0, 266, "Состав", fs=9, weight="bold")
    yb = S.table(ax, x0, 262, [8, 58, 52, 22], [
        ["№", "Что", "Из чего", "Кол."],
        ["1", "Стержень диэлектрический МГТУ.715111.122", "ABS, 3D-печать, 100 % заполнение", "1"],
        ["2", "Волновод 16×8 → переход → круглый ⌀16 с фланцем", "изделие заказчика (не входит)", "-"],
    ], aligns=["center", "left", "left", "center"])
    S.txt(ax, x0, yb - 3, "Масса стержня ~15 г", fs=7.5)
    yb = S.block(ax, x0, yb - 9, [
        "Напечатать стержень из сухого ABS: сопло 0,2 мм, заполнение 100 % концентрическое, вертикально вершиной "
        "вверх.",
        "Отшлифовать цилиндр ⌀16 до плотной посадки в круглый волновод (без зазора).",
        "Вставить стержень в волновод ступенькой ⌀7,2 вперёд, к переходу.",
        "Выставить глубину: торец ступеньки - 42,56 ± 0,5 мм от среза фланца (снаружи остаётся 116,2 мм). "
        "Зафиксировать меткой или упором.",
        "Подключить фланец 16×8 к тракту, проверить КСВН (ожидается не более 1,13).",
    ], 140, fs=7.5, title="Как собрать", num="1.")
    yb = S.block(ax, x0, yb - 3, [
        "Полоса 13,9-14,7 ГГц, вход - волновод 16×8 (волна H10)",
        "КСВН: расчёт не более 1,10; измерено не более 1,13 (14,3 ГГц - 1,11)",
        "Усиление по оси 16,2-16,3 дБи",
        "Ширина луча по -3 дБ: 28° (E и H)",
        "Боковое излучение (|θ| ≥ 35°) не выше -20 дБ",
        "КПД излучения 0,80-0,81",
    ], 140, fs=7.5, title="Что умеет (ПАСПОРТ.txt)", num="-")
    S.block(ax, x0, yb - 3, [
        "Главное - диэлектрическая проницаемость пластика: профиль рассчитан на ε = 2,4. Если у партии ABS ε ≥ 2,55 - "
        "усиление падает до 15,8 дБи, боковое излучение растёт; профиль надо пересчитать.",
        "Глубина посадки ±0,5 мм и длины волновода ±1-2 мм почти не влияют (КСВН ≤ 1,12).",
    ], 140, fs=7.3, title="На что обратить внимание", num="-", color="#8a1c1c")
    return fig, ax


# ============================================================================================ 34 ГГц
def sheet_34(P=R.P34):
    prof = R.prof_34(P)
    R1, R2, t, Lkr, L4, Lw, L5 = P["R1"], P["R2"], P["t"], P["Lkr"], P["L4"], P["Lw"], P["L5"]
    head = "Антенна стержневая диэлектрическая 34 ГГц (по статье Русова Ю.С. и др.), МГТУ.464668.123"
    foot = ("Размеры в мм. Полная КД (ЕСКД): МГТУ.715111.124 - стержень (Лист1_Стержень), МГТУ.464668.123МЧ - установка "
            "в гильзу (Лист2_Установка). Характеристики - ПАСПОРТ.txt пакета.")
    Sm = S.Simple(head, 1)
    fig, ax = Sm.new_sheet(1, "Стержень из ABS в гильзе волновода ⌀5,8 - общий вид, сборка, характеристики", foot)
    k = 3.0
    S.txt(ax, 12, 266, "Сборка в разрезе (волновод и гильза разрезаны вдоль), 3:1", fs=9, weight="bold")
    V = S.View(12 + (Lw + 6) * k, 222, k)
    wall(ax, V, [(-Lw, R2), (0, R2), (0, R1), (Lkr, R1), (Lkr, R1 + t), (-Lw, R1 + t)], BR_F, BR_E)
    draw_rod(ax, V, prof)
    S.axis_line(ax, V.p(-Lw - 2, 0), V.p(L5 + 2, 0))
    x_in = V.p(-Lw, 0)[0]
    ax.annotate("", (x_in + 12, 222), (x_in - 2, 222),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, x_in + 1, 228.5, "вход (волна H11)", fs=7.5, color=RED)
    xe = V.p(L5, 0)[0]
    ax.annotate("", (xe + 16, 222), (xe + 3, 222),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=RED, mutation_scale=9), zorder=20)
    S.txt(ax, xe + 2, 228.5, "излучение", fs=7.5, color=RED)
    S.ball(ax, V.p(30, 0.5 * R.r_at(prof, 30)), (V.p(30, 0)[0] + 8, 252), 1)
    S.lead(ax, V.p(-10, R1 + t), (V.p(-10, 0)[0] - 10, 254), "волновод ⌀5,8", fs=7.5, ha="right")
    S.lead(ax, V.p(8, R1 + t), (V.p(8, 0)[0] + 4, 254), "гильза ⌀7,2, стенка 0,6", fs=7.5)
    yd = 222 - (R1 + t) * k - 6
    S.hdim(ax, V.p(0, 0)[0], V.p(Lkr, 0)[0], yd, "16,5 (гильза)", yf=(222 - R1 * k, 222 - (R1 + t) * k))
    S.hdim(ax, V.p(Lkr, 0)[0], V.p(L4, 0)[0], yd, "", yf=(None, 222 - R1 * k), small=True)
    S.txt(ax, V.p(L4, 0)[0] + 2, yd + 3.5, "0,5 - выступ ⌀7,2 из гильзы", fs=7.5)
    S.hdim(ax, V.p(Lkr, 0)[0], xe, yd - 10, "28,5 снаружи", yf=(None, 222 - P["Rtip"] * k))

    S.txt(ax, 12, 166, "Стержень (поз. 1), 4:1 - печать из ABS", fs=9, weight="bold")
    k2 = 4.0
    V2 = S.View(40, 128, k2)
    draw_rod(ax, V2, prof)
    S.axis_line(ax, V2.p(-2, 0), V2.p(L5 + 2, 0))
    yb = 128 - R1 * k2 - 7
    for a, b, s in ((0, P["Ltr"], "2,42"), (P["Ltr"], L4, "14,58"), (L4, L5, "28")):
        S.hdim(ax, V2.p(a, 0)[0], V2.p(b, 0)[0], yb, s,
               yf=(128 - R.r_at(prof, a + 1e-6) * k2, 128 - R.r_at(prof, b - 1e-6) * k2))
    S.hdim(ax, V2.p(0, 0)[0], V2.p(L5, 0)[0], yb - 9, "всего 45")
    for s, d in ((1.2, 2 * P["Rtr"]), (8, 2 * R1), (L5, 2 * P["Rtip"])):
        S.lead(ax, (V2.p(s, 0)[0], 128 + R.r_at(prof, min(s, L5 - 1e-6)) * k2), (V2.p(s, 0)[0] + 4, 128 + 22),
               "⌀" + S.fm(d, 2).rstrip("0").rstrip(","), fs=7.5)
    S.txt(ax, 12, 92, "ступенька ⌀2,82 - в сторону волновода; цилиндр ⌀7,2 - в гильзу; конус ⌀7,2→⌀2 - наружу", fs=7.5)
    S.txt(ax, 12, 80, "Цвета", fs=9, weight="bold")
    S.swatch_grid(ax, 12, 72, [(ABS_F, ABS_E, "ABS (стержень)"), (BR_F, BR_E, "металл: гильза - латунь, волновод")],
                  ncol=2, colw=60)

    x0 = 268
    S.txt(ax, x0, 266, "Состав", fs=9, weight="bold")
    yb = S.table(ax, x0, 262, [8, 58, 52, 22], [
        ["№", "Что", "Из чего", "Кол."],
        ["1", "Стержень диэлектрический МГТУ.715111.124", "ABS, 3D-печать, 100 % заполнение", "1"],
        ["2", "Волновод ⌀5,8 с гильзой ⌀7,2 и переходом с прямоугольного", "металл (гильза - латунь), изделие разработчика (не входит)",
         "-"],
    ], aligns=["center", "left", "left", "center"])
    S.txt(ax, x0, yb - 3, "Масса стержня ~1,2 г", fs=7.5)
    yb = S.block(ax, x0, yb - 9, [
        "Напечатать стержень из сухого ABS: сопло 0,2 мм, заполнение 100 % концентрическое, вертикально.",
        "Отшлифовать цилиндр ⌀7,2 до посадки в гильзу без зазора.",
        "Вставить стержень в гильзу ступенькой ⌀2,82 к волноводу.",
        "Упора нет: выставить выступ цилиндра ⌀7,2 из гильзы 0,5 мм (снаружи всего 28,5 мм).",
        "Подключить волновод через переход с прямоугольного на круглый ⌀5,8 (документация разработчика).",
    ], 140, fs=7.5, title="Как собрать", num="1.")
    yb = S.block(ax, x0, yb - 3, [
        "Полоса 33-35 ГГц, вход - круглый волновод ⌀5,8 (волна H11)",
        "КСВН: пересчёт не более 1,32 (34 ГГц - 1,16); измерено авторами статьи 1,04-1,14",
        "Усиление по оси 11,3-13,1 дБи (34 ГГц - 12,8)",
        "Ширина луча по -3 дБ на 34 ГГц: 33°",
        "КПД излучения 0,76-0,80",
    ], 140, fs=7.5, title="Что умеет (ПАСПОРТ.txt)", num="-")
    S.block(ax, x0, yb - 3, [
        "Боковые «плечи» диаграммы около ±40-50° на уровне -7…-10 дБ - излучение среза гильзы (стержень выходит "
        "сразу диаметром ⌀7,2). Лучше - профиль Цукера, как у антенны 14,3 ГГц.",
    ], 140, fs=7.3, title="На что обратить внимание", num="-", color="#8a1c1c")
    return fig, ax


def main():
    P143 = json.load(open(r"C:\WORK\rod143\final\metrics.json", encoding="utf-8"))["params"]
    if len(sys.argv) > 1:
        o143, o34 = Path(sys.argv[1]) / "143", Path(sys.argv[1]) / "34"
    else:
        o143 = libpath.pkg_dir("Rod_ABS_14.3GHz_WG16x8-D16") / "03_Чертежи"
        o34 = libpath.pkg_dir("Rod_ABS_34GHz_статья") / "03_Чертежи"
    n = finish([sheet_143(P143)], o143) + finish([sheet_34()], o34)
    print("замечаний check() наглядных:", n)


if __name__ == "__main__":
    main()
