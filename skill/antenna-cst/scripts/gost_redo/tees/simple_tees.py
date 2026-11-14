# -*- coding: utf-8 -*-
r"""Наглядные («простые», не ЕСКД) чертежи семейства tees на C:\WORK\gostlib\simple.py.
  Тройник 14,3 ГГц (МГТУ.468518.161, корпус МГТУ.731146.162) - геометрия C:\WORK\tees_pkg\t143\drawcommon.py;
  Тройник v5 (МГТУ.468518.163, корпус МГТУ.731146.164)       - геометрия C:\WORK\tees_pkg\v5\v5lib.py.
Обе геометрии - те же, что в чертежах ЕСКД (координаты от угла куба). Характеристики - из ПАСПОРТ.txt пакетов.
Выход: <пакет>\03_Чертежи\Наглядный_чертёж.pdf + Наглядный_лист1.png.
Запуск: "C:\Program Files\CST Studio Suite 2026\Python\python.exe" C:\WORK\gost_redo\tees\simple_tees.py [папка для пробы]"""
import sys
from pathlib import Path

from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\tees_pkg\t143")
sys.path.insert(0, r"C:\WORK\tees_pkg\v5")
import simple as S          # noqa: E402
import libpath              # noqa: E402
import drawcommon as T      # noqa: E402
import v5lib as V5          # noqa: E402

BR_F, BR_E = S.COLORS["латунь"]
AIR_F = "#ffffff"
RED, BLUE = S.HV, "#1f5fbf"
CUBE = 35.0


# ------------------------------------------------------------------------------------------ геометрия
def geo_t143():
    G, P = T.G, T.P
    c = G["core"]
    cav = [(G["side"][0], G["side"][1], G["side"][2], G["side"][3], 0.0, c[4]),
           (G["side"][0], G["side"][1], G["side"][2], G["side"][3], c[5], CUBE)]
    cav += [G[k] for k in ("core", "win", "harm", "estep", "earm")]
    met = [G["block"], G["hstep"]]
    posts = [(p["x"], p["z"], p["r"], p["ya"], p["yb"]) for p in (T.CP1, T.CP2, T.POST1)]
    return cav, met, posts


def geo_v5():
    flat = lambda r: (r[0][0], r[0][1], r[1][0], r[1][1], r[2][0], r[2][1])
    cav = [flat(r) for _, *r in V5.CAV]
    met = [flat(r) for _, *r in V5.METAL]
    p = V5.POST
    return cav, met, [(p["xc"], p["zc"], p["r"], p["ybot"], p["ytop"])]


def section(ax, V, geo, plane):
    """Цветное сечение куба: plane='z' - Z = 17,5 (оси X, Y); 'y' - Y = 15 (оси X, Z)."""
    cav, met, posts = geo
    S.fill(ax, V.pts(S.rect(0, 0, CUBE, CUBE)), BR_F, BR_E, lw=0.8, z=2)
    if plane == "z":
        sel = lambda b: b[4] < 17.5 < b[5]
        uv = lambda b: (b[0], b[2], b[1], b[3])
    else:
        sel = lambda b: b[2] < 15.0 < b[3]
        uv = lambda b: (b[0], CUBE - b[5], b[1], CUBE - b[4])      # вид с +Y: X вправо, Z вниз
    for b in cav:
        if sel(b):
            S.fill(ax, V.pts(S.rect(*uv(b))), AIR_F, "none", lw=0, z=3)
    for b in cav:                          # контуры полости поверх заливки (без внутренних стыков)
        if sel(b):
            u0, v0, u1, v1 = uv(b)
            S.fill(ax, V.pts(S.rect(u0, v0, u1, v1)), "none", "#b9b9b9", lw=0.25, z=3.5)
    for b in met:
        if sel(b):
            S.fill(ax, V.pts(S.rect(*uv(b))), BR_F, BR_E, lw=0.5, z=4)
    for xc, zc, r, ya, yb in posts:
        if plane == "z":
            S.fill(ax, V.pts(S.rect(xc - r, ya, xc + r, yb)), BR_F, BR_E, lw=0.5, z=4)
        elif ya < 15.0 < yb:
            ax.add_patch(Circle(V.p(xc, CUBE - zc), r * V.k, fc=BR_F, ec=BR_E, lw=0.5, zorder=4))


def port_arrow(ax, p_out, p_in, s, color, ha="center", dy=4.0):
    ax.annotate("", p_in, p_out, arrowprops=dict(arrowstyle="<|-|>", lw=1.1, color=color, mutation_scale=9),
                zorder=20)
    S.txt(ax, p_out[0], p_out[1] + dy, s, fs=7.5, ha=ha, color=color, weight="bold")


def sheet(name, codes, geo, ch, notes, halves=False):
    tee, body = codes
    head = "Тройник волноводный двойной %s, %s" % (name, tee)
    foot = ("Размеры в мм, координаты от угла куба. Полная КД (ЕСКД): %s - корпус (Чертежи_*.pdf, 3 листа). "
            "Характеристики - ПАСПОРТ.txt пакета." % body)
    Sm = S.Simple(head, 1)
    fig, ax = Sm.new_sheet(1, "Двойной волноводный тройник (Е-Н) в кубе 35 мм - устройство, подключение, "
                              "характеристики", foot)
    # ---- разрез Z = 17,5
    k = 3.4
    S.txt(ax, 12, 266, "Разрез по середине куба (Z = 17,5), вид спереди", fs=9, weight="bold")
    Va = S.View(30, 125, k)
    section(ax, Va, geo, "z")
    yb, yt = Va.p(0, 0)[1], Va.p(0, CUBE)[1]
    port_arrow(ax, (Va.p(CUBE, 17.5)[0] + 16, Va.p(0, 17.5)[1]), (Va.p(CUBE, 17.5)[0] + 1, Va.p(0, 17.5)[1]),
               "порт 1 (Н)", RED, dy=4.5)
    port_arrow(ax, (Va.p(17.5, 0)[0], yt + 14), (Va.p(17.5, 0)[0], yt + 1), "порт 2 (Е)", BLUE, dy=3.5)
    S.hdim(ax, Va.p(0, 0)[0], Va.p(CUBE, 0)[0], yb - 7, "35", yf=(yb, yb))
    S.vdim(ax, yb, yt, Va.p(0, 0)[0] - 6, "35", xf=(Va.p(0, 0)[0], Va.p(0, 0)[0]))
    # подписи элементов полости (из геометрии)
    cav, met, posts = geo
    blk = met[0]
    S.lead(ax, Va.p((blk[0] + blk[1]) / 2, (blk[2] + blk[3]) / 2), (Va.p(0, 0)[0] + 2, yt + 9),
           "брусок", fs=7.2)
    xc, zc, r, ya, yb_ = posts[-1]
    S.lead(ax, Va.p(xc, yb_), (Va.p(xc, 0)[0] + 4, Va.p(0, 9)[1]), "штырь ⌀%s" % S.fm(2 * r, 3).rstrip("0").rstrip(","), fs=7.2)
    S.lead(ax, Va.p(17.5, 24.5), (Va.p(CUBE, 0)[0] + 2, yt + 8), "ступенька Е-плеча", fs=7.2)
    # ---- разрез Y = 15
    S.txt(ax, 165, 266, "Разрез Y = 15, вид сверху", fs=9, weight="bold")
    k2 = 2.6
    Vb = S.View(172, 152, k2)
    section(ax, Vb, geo, "y")
    x0b, x1b = Vb.p(0, 0)[0], Vb.p(CUBE, 0)[0]
    zb, zt = Vb.p(0, 0)[1], Vb.p(0, CUBE)[1]
    port_arrow(ax, (x1b + 15, Vb.p(0, 17.5)[1]), (x1b + 1, Vb.p(0, 17.5)[1]), "порт 1", RED, dy=4.5)
    port_arrow(ax, (Vb.p(17.5, 0)[0], zb - 12), (Vb.p(17.5, 0)[0], zb - 1), "порт 4", "#2e8b3a", dy=-4.5)
    port_arrow(ax, (Vb.p(17.5, 0)[0], zt + 12), (Vb.p(17.5, 0)[0], zt + 1), "порт 3", "#2e8b3a", dy=3.5)
    S.txt(ax, x0b, zb - 22, "Е-плечо (порт 2) - над этим разрезом,\nнаправлено на зрителя", fs=7.2,
          color=BLUE, va="top")
    # ---- таблица портов
    S.txt(ax, 12, 104, "Порты (все - окна волновода 16 × 8, по центру грани)", fs=9, weight="bold")
    S.table(ax, 12, 100, [14, 22, 22, 92, 102], [
        ["Порт", "Плечо", "Грань", "Если подать сюда", "Применение"],
        ["1", "Н", "X = 35", "делится поровну на 3 и 4, в фазе", "вход суммы Σ / делитель синфазный"],
        ["2", "Е", "Y = 35", "делится поровну на 3 и 4, в противофазе (180°)", "вход разности Δ / делитель 0-180°"],
        ["3, 4", "боковые", "Z = 0, Z = 35", "сумма (в порт 1) и разность (в порт 2)", "сумматор двух сигналов"],
    ], aligns=["center", "center", "center", "left", "left"])
    S.txt(ax, 12, 66, "Порты 1 и 2 развязаны между собой: сигнал Н-плеча не попадает в Е-плечо и наоборот.", fs=7.5)
    S.swatch_grid(ax, 12, 56, [(BR_F, BR_E, "металл (латунь Л63 или Д16Т)"), (AIR_F, "#808080", "полость (воздух)")],
                  ncol=2, colw=70)

    # ---- правая колонка
    x0 = 288
    S.txt(ax, x0, 266, "Состав", fs=9, weight="bold")
    rows = [["№", "Что", "Из чего", "Кол."],
            ["1", "Корпус (куб 35 с полостью) %s" % body, "латунь Л63 (~0,31 кг) или Д16Т (~0,10 кг)", "1"]]
    if halves:
        rows.append(["", "можно из двух половин А и Б, разъём X = 17,5", "штифты, винты - по месту", ""])
    yb2 = S.table(ax, x0, 262, [7, 52, 52, 10], rows, fs=7.0, aligns=["center", "left", "left", "center"])
    yb2 = S.block(ax, x0, yb2 - 5, [
        "Каналы чистые, без заусенцев; фланцевые грани плоские (0,02).",
        "Крепёжные отверстия на гранях просверлить по ответным фланцам волновода 16 × 8.",
        "Присоединить волноводы к граням X = 35 (порт 1), Y = 35 (порт 2), Z = 0 и Z = 35 (порты 3, 4).",
        "Неиспользуемые порты закрыть согласованными нагрузками.",
        "Проверить на векторном анализаторе КСВН всех портов, деление и фазы - сравнить с паспортом.",
    ], 122, fs=7.3, title="Как подключить", num="1.")
    yb2 = S.block(ax, x0, yb2 - 3, ch, 122, fs=7.3, title="Что умеет (ПАСПОРТ.txt, расчёт)", num="-")
    S.block(ax, x0, yb2 - 3, notes, 122, fs=7.1, title="На что обратить внимание", num="-", color="#8a1c1c")
    return fig, ax


def finish(fa, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    fig, ax = fa
    bad = S.check(fig, ax, out.parent.name[:30])
    with PdfPages(out / "Наглядный_чертёж.pdf") as pdf:
        S.Simple.save(pdf, fig, out / "Наглядный_лист1.png")
    return bad


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    o143 = base / "t143" if base else libpath.pkg_dir("Тройник_14.3ГГц_13.9-14.7_куб35") / "03_Чертежи"
    ov5 = base / "v5" if base else libpath.pkg_dir("Тройник_v5_13.6-14.4ГГц_куб35") / "03_Чертежи"
    n = finish(sheet("14,3 ГГц (13,9-14,7 ГГц)", ("МГТУ.468518.161", "МГТУ.731146.162"), geo_t143(), [
        "Полоса 13,9-14,7 ГГц, волновод 16 × 8 на всех портах",
        "КСВН не более: порт 1 - 1,113; порт 2 - 1,150; порты 3, 4 - 1,074",
        "Деление из Н и Е: -3,01…-3,03 дБ (идеал -3,01), разбаланс не более 0,004 дБ",
        "Фазы выходов: из Н 0°, из Е 180° (точность 0,01°)",
        "Развязка Е/Н не хуже -73 дБ (в изделии - определяется точностью изготовления)",
        "Развязка боковых плеч не хуже -25,9 дБ",
    ], [
        "Ширина ступеньки Е-плеча (14,32) должна совпадать с шириной центральной секции - иначе КСВН Е-плеча "
        "резко растёт.",
        "Длину центральной секции 34,4 не уменьшать.",
        "Полость закрытая: цельной фрезеровкой не сделать - две половины или 3D-печать металлом (см. паспорт).",
    ]), o143)
    n += finish(sheet("v5 (13,6-14,4 ГГц)", ("МГТУ.468518.163", "МГТУ.731146.164"), geo_v5(), [
        "Полоса 13,6-14,4 ГГц, волновод 16 × 8 на всех портах",
        "КСВН не более: порт 1 - 1,117; порт 2 - 1,159; порты 3, 4 - 1,068",
        "Деление из Н и Е: -3,01…-3,04 дБ (идеал -3,01), разбаланс не более 0,0013 дБ",
        "Фазы выходов: из Н 0°, из Е 180° (точность 0,01°)",
        "Развязка Е/Н -87 дБ - для идеально симметричной детали; в изделии хуже",
        "Развязка боковых плеч не хуже -23,9 дБ",
    ], [
        "Ширина ступеньки Е-плеча (14,884) должна совпадать с шириной центральной секции - иначе КСВН Е-плеча "
        "1,5-1,7.",
        "Симметрия относительно Z = 17,5 (штырь, брусок, окно) - от неё зависят развязка Е/Н и баланс выходов.",
    ], halves=True), ov5)
    print("замечаний check() наглядных:", n)


if __name__ == "__main__":
    main()
