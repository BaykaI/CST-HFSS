# -*- coding: utf-8 -*-
"""Наглядный чертёж (НЕ ГОСТ) набора мер калибровочного волноводного МГТУ.411914.201 (медь М1, 16×8 и 7,2×3,4).

Оформление - C:\\WORK\\gostlib\\simple.py (не изменяется); геометрия и длины - kit.json (те же числа, что в КД).
Выход: C:\\WORK\\calkit\\out\\Наглядный_чертёж.pdf + Наглядный_лист1.png, Наглядный_лист2.png.
Запуск: "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" simple_kit.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gostlib")
import simple as S                                   # noqa: E402
from simple import fill, line, txt, lead, hdim, vdim, block, table, swatch_grid, axis_line, fm  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

ROOT = Path(r"C:\WORK\calkit")
OUT = ROOT / "out"
K = json.loads((ROOT / "kit.json").read_text(encoding="utf-8"))
NS = 2
HEAD = "Набор мер калибровочный волноводный МГТУ.411914.201 (16×8 и 7,2×3,4), медь М1"
FOOT = ("Размеры в мм. Детали показаны в масштабе, указанном у вида. Полная КД - МГТУ.411914.201 (общие данные), "
        "секции МГТУ.468541.201/.202, короткозамыкатели МГТУ.468517.201/.202 (03_Чертежи).")
CU_F, CU_E = S.COLORS["медь"]
AL_F, AL_E = S.COLORS["алюминий"]
BR_F, BR_E = S.COLORS["латунь"]
ST_F, ST_E = S.COLORS["сталь"]
CODE = {"16x8": ("МГТУ.468541.201", "МГТУ.468517.201"), "72x34": ("МГТУ.468541.202", "МГТУ.468517.202")}
C_MM_PS = 0.299792458                               # мм/пс


def c(x, n=3):
    return fm(x, n)


def outline(k):
    """Наружный контур фланца: квадрат W с фасками ch×45° (центр - ось канала)."""
    h, ch = k["W"] / 2, k["ch"]
    return np.array([(-h + ch, -h), (h - ch, -h), (h, -h + ch), (h, h - ch), (h - ch, h), (-h + ch, h), (-h, h - ch),
                     (-h, -h + ch)])


def front(ax, v, k, window=True):
    """Вид с торца детали: медь, окно a×b (у КЗ - пунктир), 4 отверстия."""
    fill(ax, v.pts(outline(k)), CU_F, CU_E, lw=0.7, z=3)
    a, b = k["a"], k["b"]
    win = S.rect(-a / 2, -b / 2, a / 2, b / 2)
    if window:
        fill(ax, v.pts(win), "white", CU_E, lw=0.6, z=4)
    else:
        fill(ax, v.pts(win), "none", "#5a2e08", lw=0.5, z=4, ls="--")
    for sx in (-1, 1):
        for sy in (-1, 1):
            ctr = v.p(sx * k["A"] / 2, sy * k["A1"] / 2)
            ax.add_patch(Circle(ctr, k["d"] / 2 * v.k, fc="white", ec=CU_E, lw=0.6, zorder=4))
    h = k["W"] / 2 + 2
    axis_line(ax, v.p(-h, 0), v.p(h, 0))
    axis_line(ax, v.p(0, -h), v.p(0, h))


def side(ax, v, k, x0, L, window=True):
    """Деталь сбоку (разрез по оси, вертикаль - размер a): медь толщиной L, канал a - белый."""
    h, a = k["W"] / 2, k["a"]
    if window:
        fill(ax, v.pts(S.rect(x0, a / 2, x0 + L, h)), CU_F, CU_E, lw=0.6, z=3)
        fill(ax, v.pts(S.rect(x0, -h, x0 + L, -a / 2)), CU_F, CU_E, lw=0.6, z=3)
    else:
        fill(ax, v.pts(S.rect(x0, -h, x0 + L, h)), CU_F, CU_E, lw=0.6, z=3)


def adapter(ax, v, k, x1, facing=1, label=True):
    """КВП ВАЦ (схематично): фланец у x1 (рабочая плоскость), корпус и коаксиальный соединитель; facing = +1 - фланец
    смотрит вправо (корпус слева), -1 - влево."""
    h, a = k["W"] / 2, k["a"]
    tf = 5.0
    f0, f1 = (x1 - tf, x1) if facing > 0 else (x1, x1 + tf)
    fill(ax, v.pts(S.rect(f0, a / 2, f1, h)), AL_F, AL_E, lw=0.6, z=3)
    fill(ax, v.pts(S.rect(f0, -h, f1, -a / 2)), AL_F, AL_E, lw=0.6, z=3)
    body = (x1 - tf - 18, x1 - tf) if facing > 0 else (x1 + tf, x1 + tf + 18)
    hb = a / 2 + 2.0
    fill(ax, v.pts(S.rect(body[0], -hb, body[1], hb)), AL_F, AL_E, lw=0.6, z=3)
    xc = (body[0] + body[1]) / 2
    fill(ax, v.pts(S.rect(xc - 2.5, hb, xc + 2.5, hb + 6)), BR_F, BR_E, lw=0.6, z=3)
    line(ax, [v.p(xc, hb + 6), v.p(xc, hb + 10)], color="#1e1e1e", lw=1.6, z=3)
    return xc


def bolts(ax, v, k, xa, xb):
    """Установочные болты ГОСТ 13317-89 (условно - тонкие стальные полосы по осям отверстий)."""
    for sy in (-1, 1):
        y = sy * k["A"] / 2
        dd = k["d"] / 2 * 0.85
        fill(ax, v.pts(S.rect(xa, y - dd, xb, y + dd)), ST_F, ST_E, lw=0.4, z=5, alpha=0.85)


# ================================================================================================ лист 1
def sheet1(pdf):
    sh = S.Simple(HEAD, NS)
    fig, ax = sh.new_sheet(1, "Детали набора и их размеры", FOOT)
    rows_y = {"16x8": 205.0, "72x34": 88.0}
    scale = {"16x8": 2.5, "72x34": 3.5}
    for key, k in K.items():
        tag = k["name"]
        ky = scale[key]
        yc = rows_y[key]
        sec, kz = CODE[key]
        txt(ax, 12, yc + k["W"] / 2 * ky + 11, "Сечение %s: %s–%s ГГц (масштаб %s:1)" %
            (tag, c(k["f1"], 2), c(k["f2"], 2), fm(ky, 1).replace(",0", "")), fs=9.5, weight="bold")
        # вид с торца секции
        v = S.View(60, yc, ky)
        front(ax, v, k, True)
        h = k["W"] / 2
        hdim(ax, v.p(-h, 0)[0], v.p(h, 0)[0], v.p(0, h)[1] + 5, fm(k["W"], 0), yf=(v.p(0, h)[1], v.p(0, h)[1]))
        vdim(ax, v.p(0, -h)[1], v.p(0, h)[1], v.p(-h, 0)[0] - 5, fm(k["W"], 0), xf=(v.p(-h, 0)[0], v.p(-h, 0)[0]))
        lead(ax, v.p(k["a"] / 2 - 0.5, -k["b"] / 2 + 0.3), (v.p(h, 0)[0] + 6, yc - 4),
             "окно %s×%s\n(как у волновода)" % (fm(k["a"], 1).replace(",0", ""), fm(k["b"], 1).replace(",0", "")),
             fs=7)
        lead(ax, v.p(k["A"] / 2 + k["d"] / 2 * 0.7, k["A1"] / 2 + k["d"] / 2 * 0.7), (v.p(h, 0)[0] + 6, yc + 14),
             "4 отв. Ø%s - под\nболты фланца" % fm(k["d"], 1), fs=7)
        txt(ax, v.p(0, 0)[0], v.p(0, -h)[1] - 5.5, "секция - вид с торца", fs=7.5, ha="center")
        # сбоку: КЗ, λ/8, λ/4
        x = 150.0
        items = [("КЗ", k["Lsc"], False, kz)] + [(s["lab"], s["L"], True, sec + s["suf"]) for s in k["sec"]]
        for i, (lab, L, win, cd) in enumerate(items):
            vs = S.View(x, yc, ky)
            side(ax, vs, k, 0.0, L, win)
            xm = x + L * ky / 2
            ytop = yc + h * ky
            hdim(ax, x, x + L * ky, ytop + 3.5, fm(L, 3) if win else fm(L, 0), yf=(ytop, ytop), fs=7,
                 small=L * ky < 14)
            name = "КЗ" if not win else "секция " + lab
            txt(ax, xm, yc - h * ky - 4.0, name, fs=7.5, ha="center", weight="bold")
            txt(ax, xm, yc - h * ky - 8.0, cd, fs=6.0, ha="center")
            x += max(L * ky, 18) + 10
        if key == "16x8":
            txt(ax, 150, yc - h * ky - 14.5, "Сбоку - разрез по оси: белое - канал волновода, у КЗ канала нет "
                "(сплошная медь).", fs=7)
    # ---------------------------------------------------------------- состав
    tx = 280.0
    txt(ax, tx, 271.5, "Состав набора (6 деталей, все - медь М1, без покрытия)", fs=8.5, weight="bold")
    rows = [["№", "Что", "Обозначение", "Кол."]]
    n = 1
    for key, k in K.items():
        sec, kz = CODE[key]
        rows.append([str(n), "Короткозамыкатель %s, L = %s" % (k["name"], fm(k["Lsc"], 0)), kz, "1"])
        n += 1
        for s in k["sec"]:
            rows.append([str(n), "Секция %s %s, L = %s" % (k["name"], s["lab"], c(s["L"])), sec + s["suf"], "1"])
            n += 1
    yb = table(ax, tx, 268.5, [7, 62, 52, 10], rows, fs=6.8, aligns=["center", "left", "left", "center"])
    yb = block(ax, tx, yb - 2.0, ["Согласованная нагрузка в набор не входит - используется имеющаяся у "
                                  "пользователя (для методов SOL и SSL).",
                                  "Фланцы - по ГОСТ 13317-89 (16×8: черт. 31; 7,2×3,4: черт. 28). Фланец 16×8 "
                                  "не стыкуется напрямую с WR-62 / UG-419."], 131, fs=7.2, gap=0.6, num="-")
    # ---------------------------------------------------------------- длины и задержки
    yb = block(ax, tx, yb - 2.5, [], 131, title="Длины секций и задержки для ВАЦ (номинал)", tfs=8.5)
    rows = [["Сечение", "Мера", "L, мм", "τ = L/c, пс"]]
    for key, k in K.items():
        d = {s["lab"]: s for s in k["sec"]}
        rows += [[k["name"], "КЗ", "0", "0"]]
        for lab in ("λ/8", "λ/4"):
            rows.append(["", "КЗ + " + lab, c(d[lab]["L"]), c(d[lab]["delay_ps"])])
        L3 = d["λ/8"]["L"] + d["λ/4"]["L"]
        rows.append(["", "КЗ + λ/8 + λ/4 (3λ/8)", c(L3), c(L3 / C_MM_PS)])
    yb = table(ax, tx, yb + 1.0, [22, 50, 28, 31], rows, fs=6.8, aligns=["left", "left", "center", "center"])
    yb = block(ax, tx, yb - 2.0, ["L - длина смещения (толщина секции). У КЗ толщина 7 мм на меру не влияет - "
                                  "отражает поверхность Б.",
                                  "В ВАЦ вводить ФАКТИЧЕСКУЮ L из протокола обмера: τ = L / 0,299792458 (мм/пс)."],
               131, fs=7.2, gap=0.6, num="-")
    yb = block(ax, tx, yb - 2.5, [], 131, title="Цвета", tfs=8.5)
    swatch_grid(ax, tx, yb - 1.5, [(CU_F, CU_E, "медь М1 (детали набора)"), ("white", CU_E, "канал волновода / отверстия"),
                                   (AL_F, AL_E, "переход ВАЦ (не входит)"), (ST_F, ST_E, "болты фланца")],
                fs=7.0, ncol=2, colw=64, dy=5.0)
    bad = S.check(fig, ax, "лист 1")
    sh.save(pdf, fig, OUT / "Наглядный_лист1.png")
    return bad


# ================================================================================================ лист 2
def stack(ax, k, x_fl, yc, ky, parts, title, sub, two_port=False):
    """Схема: КВП ВАЦ (фланец в x_fl) + пакет деталей вправо; parts - список (L, окно, подпись)."""
    v = S.View(0, yc, ky)
    xm = x_fl / ky                       # координата фланца в мм модели (вид с началом x = 0)
    xc = adapter(ax, v, k, xm, +1)
    x = xm
    labs = []
    for L, win, lab in parts:
        side(ax, v, k, x, L, win)
        labs.append((x + L / 2, lab))
        x += L
    xe = x
    if two_port:
        adapter(ax, v, k, x, -1)
        xe = x + 5.0
    bolts(ax, v, k, xm - 5.0 - 1.5, xe + 1.5)
    h = k["W"] / 2
    txt(ax, x_fl - 38, yc + h * ky + 10.0, title, fs=8.3, weight="bold")
    txt(ax, x_fl - 38, yc + h * ky + 5.8, sub, fs=7.0)
    port = v.p(xc, k["a"] / 2 + 11)
    txt(ax, port[0] + 1.5, port[1], "к порту 1 ВАЦ" if two_port else "к порту ВАЦ", fs=6.5, ha="left")
    if two_port:
        xc2 = x + 5.0 + 9.0
        p2 = v.p(xc2, k["a"] / 2 + 11)
        txt(ax, p2[0] + 1.5, p2[1], "к порту 2 ВАЦ", fs=6.5, ha="left")
    return v, labs


def sheet2(pdf):
    sh = S.Simple(HEAD, NS)
    fig, ax = sh.new_sheet(2, "Как собрать меры на фланце перехода и какие меры для каких методов", FOOT)
    k = K["16x8"]
    d = {s["lab"]: s["L"] for s in k["sec"]}
    ky = 1.0
    # ---------------------------------------------------------------- однопортовые меры (левая колонка)
    x_fl = 50.0
    txt(ax, 10, 268.5, "Однопортовые меры (16×8, 1:1)", fs=9, weight="bold")
    one = [("Short - КЗ", "КЗ прямо на фланец перехода", [(k["Lsc"], False, "КЗ")]),
           ("Offset Short λ/8", "секция λ/8 + КЗ", [(d["λ/8"], True, "λ/8"), (k["Lsc"], False, "КЗ")]),
           ("«Open» - КЗ + λ/4", "секция λ/4 + КЗ (на средней частоте - как холостой ход)",
            [(d["λ/4"], True, "λ/4"), (k["Lsc"], False, "КЗ")]),
           ("Offset Short 3λ/8", "секции λ/8 + λ/4 + КЗ", [(d["λ/8"], True, "λ/8"), (d["λ/4"], True, "λ/4"),
                                                           (k["Lsc"], False, "КЗ")])]
    y = 236.0
    for title, sub, parts in one:
        v, labs = stack(ax, k, x_fl, y, ky, parts, title, sub)
        for xm_, lab in labs:
            txt(ax, v.p(xm_, 0)[0], y - k["W"] / 2 * ky - 3.0, lab, fs=6.5, ha="center")
        y -= 50.0
    # ---------------------------------------------------------------- TRL (средняя колонка)
    x2 = 192.0
    txt(ax, x2 - 40, 268.5, "TRL - двухпортовые меры (16×8, 1:1)", fs=9, weight="bold")
    trl = [("Thru", "фланцы двух переходов друг к другу", [], True),
           ("Reflect", "КЗ на каждый порт по очереди", [(k["Lsc"], False, "КЗ")], False),
           ("Line", "секция λ/4 между портами (61…119°)", [(d["λ/4"], True, "λ/4")], True)]
    y = 236.0
    for title, sub, parts, two in trl:
        v, labs = stack(ax, k, x2, y, ky, parts, title, sub, two_port=two)
        for xm_, lab in labs:
            txt(ax, v.p(xm_, 0)[0], y - k["W"] / 2 * ky - 3.0, lab, fs=6.5, ha="center")
        y -= 50.0
    y3 = 236.0 - 50.0 * 2
    lead(ax, (x2 - 14.0 * ky, y3 - 5.0), (x2 - 40, y3 - k["W"] / 2 * ky - 11),
         "переход коаксиал-волновод (КВП)\nиз комплекта ВАЦ - не входит", fs=6.5)
    lead(ax, (x2 + d["λ/4"] * ky + 3.0 * ky, y3 - k["A"] / 2 * ky),
         (x2 + 22, y3 - k["W"] / 2 * ky - 11), "болты фланца\nГОСТ 13317-89", fs=6.5)
    # ---------------------------------------------------------------- как собрать
    yb = block(ax, x2 - 40, 88.0, [
        "Деталь ставить на фланец перехода окно к окну; совместить 4 отверстия.",
        "Вставить установочные болты ГОСТ 13317-89 (16×8: М4 с пояском Ø4,4; 7,2×3,4: М3 с пояском Ø3,4) - "
        "пояски центрируют окна; длина болтов - по толщине пакета.",
        "КЗ - всегда последний, рабочей поверхностью Б к каналу.",
        "Затягивать крест-накрест, одним моментом - при калибровке и при измерении.",
        "Секции складываются: λ/8 + λ/4 = 3λ/8 - отдельной детали 3λ/8 нет."],
        102, fs=7.2, gap=0.6, num="1.", title="Как собрать", tfs=8.5)
    # ---------------------------------------------------------------- методы (правая колонка)
    tx = 300.0
    txt(ax, tx, 271.5, "Какие меры для какого метода", fs=8.5, weight="bold")
    rows = [["Метод", "Меры из набора", "Разнос фаз"],
            ["SOL (Short-Open-Load)", "Short = КЗ; Open = КЗ + λ/4; Load - своя нагрузка", "КЗ и КЗ+λ/4: 120…240°"],
            ["SSL (Short-Short-Load)", "КЗ + λ/8 и КЗ + 3λ/8 (λ/8 + λ/4); Load - своя", "120…240° (на f0 180°)"],
            ["TRL (2 порта)", "Thru - стык фланцев; Reflect - КЗ; Line - секция λ/4", "Line 61…119°"]]
    yb2 = table(ax, tx, 268.5, [30, 55, 30], rows, fs=6.8, aligns=["left", "left", "left"])
    yb2 = block(ax, tx, yb2 - 2.0, ["У 7,2×3,4 на верхнем краю (37,5 ГГц) КЗ + 3λ/8 совпадает с КЗ: в избыточной "
                                    "схеме у верхнего края не считать их разными мерами."],
                115, fs=7.0, gap=0.6, num="-")
    yb2 = block(ax, tx, yb2 - 2.5, [], 115, title="Описание мер в ВАЦ (волновод)", tfs=8.5)
    rows = [["Мера", "Тип", "τ 16×8, пс", "τ 7,2×3,4, пс"]]
    d1 = {s["lab"]: s["delay_ps"] for s in K["16x8"]["sec"]}
    d2 = {s["lab"]: s["delay_ps"] for s in K["72x34"]["sec"]}
    rows += [["КЗ", "Short", "0", "0"],
             ["КЗ + λ/8", "Offset Short", c(d1["λ/8"]), c(d2["λ/8"])],
             ["КЗ + λ/4", "Offset Short (Open)", c(d1["λ/4"]), c(d2["λ/4"])],
             ["КЗ + 3λ/8", "Offset Short", c(d1["λ/8"] + d1["λ/4"]), c(d2["λ/8"] + d2["λ/4"])],
             ["Line λ/4", "Line", c(d1["λ/4"]), c(d2["λ/4"])],
             ["Thru", "Thru", "0", "0"]]
    yb2 = table(ax, tx, yb2 + 1.0, [22, 37, 28, 28], rows, fs=6.8, aligns=["left", "left", "center", "center"])
    yb2 = block(ax, tx, yb2 - 2.0, [
        "Среда - волновод: fc = c / 2a по фактическому a (16×8: %s ГГц; 7,2×3,4: %s ГГц); Z0 смещения 1, потери 0."
        % (c(K["16x8"]["fc"]), c(K["72x34"]["fc"])),
        "Задержки - номинал; вводить по фактической L из протокола обмера (τ = L/c)."],
        115, fs=7.0, gap=0.6, num="-")
    block(ax, tx, yb2 - 2.5, ["Полосы: 16×8 - %s–%s ГГц, 7,2×3,4 - %s–%s ГГц." %
                              (c(K["16x8"]["f1"], 2), c(K["16x8"]["f2"], 2), c(K["72x34"]["f1"], 2),
                               c(K["72x34"]["f2"], 2))], 115, fs=7.2, gap=0.6)
    bad = S.check(fig, ax, "лист 2")
    sh.save(pdf, fig, OUT / "Наглядный_лист2.png")
    return bad


def main():
    OUT.mkdir(exist_ok=True)
    with PdfPages(OUT / "Наглядный_чертёж.pdf") as pdf:
        b1 = sheet1(pdf)
        b2 = sheet2(pdf)
    print("Лист 1 замечаний проверки:", b1)
    print("Лист 2 замечаний проверки:", b2)


if __name__ == "__main__":
    main()
