# -*- coding: utf-8 -*-
"""Пакет «Антенны в продакшн»: антенна 2,45 ГГц на метаповерхности 4x4 из щелевых валькнутов (медный квадрат с
вырезанным щелями плетёным валькнутом), под ней узкий прямоугольный патч со штырём SMA. Пакет 4 плат FR4 Резонит 1,5 мм,
100 x 100 мм. Семейство valknut, номера 441-459.
  01_Gerber_Rezonit  - фотошаблоны и сверловка 4 плат + ЗАКАЗ_README.txt
  02_CST             - проект CST 2026 с результатами + макрос .bas (строит модель с нуля в CST 2024)
  03_Чертежи         - ЕСКД (СБ + 3 платы + прокладка, PDF/PNG/DXF) + наглядный чертёж
  04_Характеристики  - КСВН/S11, КУ и КПД по частоте, нормированные ДН
  ПАСПОРТ.txt
Данные - final.json (рядом): {"tag": итоговый прогон мелкой сетки (runs/<tag>), "params": {...}, "tol": {...}}.
Запуск: "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" make_pkg_vk.py"""
import json
import math
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages              # noqa: E402
from matplotlib.patches import Circle, Rectangle                  # noqa: E402

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\gost_redo\patch24")
sys.path.insert(0, r"C:\WORK\prod\patch50")
import eskd as E                                                   # noqa: E402
import eskd_patch24 as EP                                          # noqa: E402
import libpath                                                     # noqa: E402
import simple as SI                                                # noqa: E402
from make_bas50 import make as make_bas                            # noqa: E402

W = Path(r"C:\WORK\valknut")
HERE = Path(__file__).resolve().parent
FIN = json.load(open(os.environ.get("VK_FINAL") or (HERE / "final.json"), encoding="utf-8"))
P = FIN["params"]
BAND = tuple(FIN.get("band", (2.30, 2.70)))
NAME = FIN.get("name", "Патч_метаповерхность_4x4_щелевые_валькнуты_4платы_FR4_Резонит_2.4ГГц")
OUT = Path(os.environ["VK_OUT"]) if os.environ.get("VK_OUT") else libpath.pkg_dir(NAME)
ANT, CG, CP, CS, CM = FIN.get("codes", ["МГТУ.464656.441", "МГТУ.758755.442", "МГТУ.758755.443", "МГТУ.741124.444",
                                          "МГТУ.758755.445"])
ANT_A = ANT.replace("МГТУ", "MGTU")
CPOL = bool(FIN.get("cp"))                 # круговая поляризация (повёрнутый патч, растянутые ячейки)
# ---- геометрия, мм (центр платы - начало координат модели)
T, TCU, S = 1.5, 0.035, float(P["GND"])
C0 = S / 2
Lp, Wp = float(P["Lp"]), float(P.get("Wp") or P["Lp"])
PA = float(P.get("pa", 0) or 0)            # поворот патча, град
_y0 = float(P["yf"])
if PA and float(P.get("rotfeed", 1)):
    FX, YF = -_y0 * math.sin(math.radians(PA)), _y0 * math.cos(math.radians(PA))
else:
    FX, YF = 0.0, _y0                      # точка питания (штырь) в координатах платы от центра
PITCH, FS, N = float(P["p"]), float(P["fs"]), int(P["N"])
FSY = float(P.get("fsy") or FS)
MSX, MSY = float(P.get("msx", 0)), float(P.get("msy", 0))
KC = PITCH / 16 * FS                       # масштаб рисунка ячейки по x (cell_slot.json задан при шаге 16)
KCY = PITCH / 16 * FSY                     # масштаб по y (растяжение ячейки для круговой поляризации)
SQ = 14.5 * KC                             # сторона медного прямоугольника ячейки по x
SQY = 14.5 * KCY                           # по y
RR = float(FIN.get("relief_r", 2.0))       # разгрузочное отверстие в прокладке над штырём (под бугор припоя)
VARS = FIN.get("meta_variants") or [dict(fs=FS, suf="", name="D_META", note="номинал")]


PVARS = FIN.get("patch_variants") or [dict(Lp=float(P["Lp"]), suf="", name="B_PATCH", note="")]


def set_lp(lv):
    """Переключить длину патча (исполнения платы Б)."""
    global Lp
    Lp = float(lv)


def set_fs(fsv):
    """Переключить масштаб рисунка ячейки (исполнения платы Г)."""
    global KC, SQ, KCY, SQY
    KC = PITCH / 16 * fsv
    SQ = 14.5 * KC
    KCY = PITCH / 16 * FSY * fsv / FS
    SQY = 14.5 * KCY
CELL = json.load(open(W / "cell_slot.json"))
EDGE, CLR = 0.3, 0.6                       # отступ меди от контура; зазор меди вокруг крепёжных отверстий
CORNER, CORNER_D, KEY_D = S / 2 - 5.0, 2.7, 1.6
KEY = tuple(FIN.get("key", (0.0, S / 2 - 5.0)))   # ключ; вне оси симметрии - защита от зеркальной сборки
PIN_HOLE, RO = 1.5, 2.05
H = 4 * T + 3 * TCU                        # медь: земля снизу A, патч сверху B, ячейки сверху D
EPS, TAND = float(P["eps"]), float(P["tand"])


def f2(v, nd=2):
    return EP.f2(v, nd)


def fm(v, nd=2):
    return SI.fm(v, nd)


def c(x, y):
    return (C0 + x, C0 + y)


def patch_poly(rot=True):
    pp = [(-Wp / 2, -Lp / 2), (Wp / 2, -Lp / 2), (Wp / 2, Lp / 2), (-Wp / 2, Lp / 2)]
    if not (PA and rot):
        return pp
    ca, sa = math.cos(math.radians(PA)), math.sin(math.radians(PA))
    return [(x * ca - y * sa, x * sa + y * ca) for x, y in pp]


def cell_center(i, j):
    return ((i - (N - 1) / 2) * PITCH + MSX, (j - (N - 1) / 2) * PITCH + MSY)


def cells():
    """[(ext, [holes...])] в координатах модели."""
    out = []
    for i in range(N):
        for j in range(N):
            cx, cy = cell_center(i, j)
            for pg in CELL:
                ext = [(cx + KC * x, cy + KCY * y) for x, y in pg["ext"]]
                hl = [[(cx + KC * x, cy + KCY * y) for x, y in h] for h in pg["holes"]]
                out.append((ext, hl))
    return out


def scan(poly, y):
    """Отрезки пересечения горизонтали y с многоугольником (чёт-нечет)."""
    xs = []
    n = len(poly)
    for k in range(n):
        (x1, y1), (x2, y2) = poly[k], poly[(k + 1) % n]
        if (y1 <= y < y2) or (y2 <= y < y1):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return [(xs[k], xs[k + 1]) for k in range(0, len(xs) - 1, 2)]


def minus(segs, cut):
    out = []
    for a, b in segs:
        cur = [(a, b)]
        for p, q in cut:
            nxt = []
            for u, v in cur:
                if q <= u or p >= v:
                    nxt.append((u, v))
                else:
                    if p > u:
                        nxt.append((u, p))
                    if q < v:
                        nxt.append((q, v))
            cur = nxt
        out += cur
    return out


def cells_cut(y):
    """Медь ячеек на линии y (для разреза)."""
    segs = []
    for ext, hl in cells():
        s = scan(ext, y)
        for h in hl:
            s = minus(s, scan(h, y))
        segs += s
    return segs


SCREWS = [(sx * CORNER, sy * CORNER) for sx in (-1, 1) for sy in (-1, 1)] + [(-CORNER, 0.0), (CORNER, 0.0), (0.0, -CORNER)]
MECH = [c(x, y) + (CORNER_D,) for x, y in SCREWS] + [c(*KEY) + (KEY_D,)]


# =================================================================== 01 Gerber
def gbr_write(path, func, items, name):
    """items: [('region', pts, pol) | ('circle', x, y, d, pol)] в координатах платы (от угла)."""
    L = ["G04 %s, %s*" % (ANT_A, name), "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func]
    aps = {}
    for it in items:
        if it[0] == "circle" and it[3] not in aps:
            aps[it[3]] = 11 + len(aps)
    L += ["%ADD10C,0.100000*%"] + ["%%ADD%dC,%.6f*%%" % (n, d) for d, n in aps.items()]
    pol = None
    g = lambda v: "%d" % round(v * 1e6)
    for it in items:
        p = it[-1]
        if p != pol:
            L.append("%%LP%s*%%" % p)
            pol = p
        if it[0] == "region":
            pts = list(it[1])
            L += ["G36*", "X%sY%sD02*" % (g(pts[0][0]), g(pts[0][1]))]
            L += ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:] + [pts[0]]]
            L.append("G37*")
        else:
            L += ["D%d*" % aps[it[3]], "X%sY%sD03*" % (g(it[1]), g(it[2]))]
    L.append("M02*")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def outline(path, name):
    g = lambda v: "%d" % round(v * 1e6)
    pts = [(0, 0), (S, 0), (S, S), (0, S), (0, 0)]
    L = ["G04 %s, %s*" % (ANT_A, name), "%FSLAX46Y46*%", "%MOMM*%", "%TF.FileFunction,Profile,NP*%", "%ADD10C,0.100000*%",
         "%LPD*%", "D10*", "X%sY%sD02*" % (g(0), g(0))] + ["X%sY%sD01*" % (g(x), g(y)) for x, y in pts[1:]] + ["M02*"]
    path.write_text("\n".join(L) + "\n", encoding="ascii")


def drill(path, holes, plated):
    tools = sorted({d for _, _, d in holes})
    L = ["M48", ";%s %s" % (ANT_A, "PLATED" if plated else "NON-PLATED"), "METRIC,LZ", "FMAT,2"]
    L += ["T%dC%.3f" % (i + 1, d) for i, d in enumerate(tools)] + ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        L += ["X%.4fY%.4f" % (x, y) for x, y, dd in holes if dd == d]
    L.append("M30")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


COMMON = ("Материал FR4 Tg135 (Резонит), толщина 1,5 мм, фольга 35 мкм, без паяльной маски, без маркировки,\n"
          "покрытие открытой меди - только иммерсионное золото (не лужение). Размер %s x %s мм, контур - *_Contour.gko.\n"
          "Платы ОДНОСТОРОННИЕ: медь только на указанной стороне, на второй стороне медь стравить полностью.\n"
          "*_NPTH.drl - неметаллизированные отверстия, *_PTH.drl - металлизированные. Координаты в мм от левого нижнего\n"
          "угла платы, вид со стороны 1 (сверху).\n" % (fm(S, 0), fm(S, 0)))


def make_gerber(gd):
    gd.mkdir(parents=True)
    fx, fy = c(FX, YF)
    # A - земля: снизу сплошная медь с вырезом под SMA, сверху без меди; отверстие под жилу - без металлизации
    a = gd / "A_GND"
    a.mkdir()
    outline(a / "A_GND_Contour.gko", "A_GND")
    bot = [("region", [(EDGE, EDGE), (S - EDGE, EDGE), (S - EDGE, S - EDGE), (EDGE, S - EDGE)], "D"),
           ("circle", fx, fy, 2 * RO, "C")] + [("circle", x, y, d + 2 * CLR, "C") for x, y, d in MECH]
    gbr_write(a / "A_GND_Bot.gbl", "Copper,L2,Bot", bot, "A_GND")
    drill(a / "A_GND_NPTH.drl", MECH + [(fx, fy, PIN_HOLE)], False)
    (a / "README.txt").write_text(
        "Плата А - ЗЕМЛЯ, 1 шт. на антенну (нижняя).\n" + COMMON +
        "Сторона 1 (Top): без меди (файла нет). Сторона 2 (Bot): сплошная земля, вырез ⌀4,1 вокруг отверстия под жилу SMA,\n"
        "зазор 0,6 вокруг крепёжных отверстий. Все отверстия неметаллизированные.\n", encoding="utf-8")
    # B - патч сверху, снизу без меди; отверстие питания металлизированное (площадка - патч)
    for pv in PVARS:
        set_lp(pv["Lp"])
        nb_ = pv["name"]
        b = gd / nb_
        b.mkdir()
        outline(b / (nb_ + "_Contour.gko"), nb_)
        gbr_write(b / (nb_ + "_Top.gtl"), "Copper,L1,Top", [("region", [c(x, y) for x, y in patch_poly()], "D")], nb_)
        drill(b / (nb_ + "_NPTH.drl"), MECH + [(fx, fy, PIN_HOLE)], False)
        (b / "README.txt").write_text(
            "Плата Б - ПАТЧ%s, 1 шт. на антенну (вторая снизу). %s\n" % (pv["suf"], pv["note"]) + COMMON +
            "Сторона 1 (Top): прямоугольный патч %s x %s мм%s. Сторона 2 (Bot): без меди (файла нет).\n"
            "Отверстие питания ⌀1,5 БЕЗ металлизации (жила SMA паяется к меди патча сверху); металлизированных отверстий нет.\n" % (
                fm(Wp), fm(Lp), (", повёрнут на %g° относительно осей платы" % PA) if PA else ""), encoding="utf-8")
    set_lp(PVARS[0]["Lp"])
    # C - прокладка без меди
    s_ = gd / "C_SPACER"
    s_.mkdir()
    outline(s_ / "C_SPACER_Contour.gko", "C_SPACER")
    drill(s_ / "C_SPACER_NPTH.drl", MECH + [(fx, fy, 2 * RR)], False)
    (s_ / "README.txt").write_text(
        "Плата В - ПРОКЛАДКА, 1 шт. на антенну (третья снизу).\n" + COMMON +
        "Медь на обеих сторонах удалить полностью (файлов меди нет): заготовка FR4 с крепёжными отверстиями\n"
        "и разгрузочным отверстием ⌀%s над точкой питания (под припой жилы SMA).\n" % f2(2 * RR),
        encoding="utf-8")
    # D - метаповерхность: 16 квадратов с вырезанным валькнутом; исполнения - разный масштаб рисунка (fs)
    for vv in VARS:
        set_fs(vv["fs"])
        nm = vv["name"]
        d = gd / nm
        d.mkdir()
        outline(d / (nm + "_Contour.gko"), nm)
        items = []
        for ext, hl in cells():
            items.append(("region", [c(x, y) for x, y in ext], "D"))
            items += [("region", [c(x, y) for x, y in h], "C") for h in hl]
        gbr_write(d / (nm + "_Top.gtl"), "Copper,L1,Top", items, nm)
        drill(d / (nm + "_NPTH.drl"), MECH, False)
        (d / "README.txt").write_text(
            "Плата Г - МЕТАПОВЕРХНОСТЬ%s, 1 шт. на антенну (верхняя). %s\n" % (vv["suf"], vv["note"]) + COMMON +
            "Сторона 1 (Top): %d медных %s мм (%d x %d, шаг %s), в каждом щелями вырезан плетёный валькнут\n"
            "(щели ~%s мм, перемычки плетения ~%s мм - минимальный элемент рисунка). Центр сетки - (%s; %s) мм от угла\n"
            "(сдвинут от центра платы намеренно). Сторона 2 (Bot): без меди.\n"
            % (N * N, ("прямоугольников %s x %s" % (fm(SQ), fm(SQY))) if CPOL else ("квадратов " + fm(SQ)), N, N, fm(PITCH),
               fm(1.075 * KC), fm(0.30 * KC), f2(C0 + MSX), f2(C0 + MSY)), encoding="utf-8")
    set_fs(FS)
    (gd / "ЗАКАЗ_README.txt").write_text(
        "Антенна 2,45 ГГц%s на метаповерхности из щелевых валькнутов. Пакет 4 плат FR4 Tg135 (Резонит) 1,5 мм, %s x %s мм.\n"
        "Файлы фотошаблонов RS-274X и сверловки Excellon, мм.\n\n"
        "Состав на одну антенну (снизу вверх): A_GND x1 (земля снизу), %s x1 (патч сверху), C_SPACER x1 (без меди),\n"
        "%s x1 (валькнуты сверху).\n"
        "Общие отверстия всех плат: 7 x ⌀%s (4 по углам и 3 по серединам сторон, ±%s мм от центра) под полиамидные винты М2,5;\n"
        "ключ ориентации ⌀%s в точке (%s; +%s) от центра - совместить на всех платах (A_GND - землёй вниз, остальные - рисунком вверх).\n"
        "Отверстие под жилу SMA ⌀%s в точке (%s; %s) от центра: в A_GND - без металлизации (внутри выреза ⌀4,1 в земле),\n"
        "в B_PATCH - без металлизации (жила паяется к патчу сверху). В C_SPACER - разгрузочное ⌀%s (без металлизации), в D_META нет.\n\n"
        "Материал: FR4 Tg135 Резонит (Dk ~4,5, tg ~0,022 на 2,45 ГГц), фольга 35 мкм, без маски и маркировки.\n"
        "Минимальный элемент рисунка D_META - перемычки ~%s мм, щели ~%s мм (класс точности 4).\n"
        % (", правая круговая поляризация" if CPOL else "", fm(S, 0), fm(S, 0),
           "B_PATCH" if len(PVARS) == 1 else "одно из исполнений " + ", ".join("%s (%s)" % (q["name"], q["note"]) for q in PVARS),
           "D_META" if len(VARS) == 1 else "одно из исполнений " + ", ".join("%s (%s)" % (vv["name"], vv["note"]) for vv in VARS),
           f2(CORNER_D), fm(CORNER, 0), f2(KEY_D), fm(KEY[0], 0), fm(KEY[1], 0), f2(PIN_HOLE), f2(FX), f2(YF), f2(2 * RR),
           fm(0.30 * KC), fm(1.075 * KC))
        + ("\nНа первую партию заказать все исполнения %s (по 1-2 шт.): после сборки по измеренному КСВН выбрать нужное\n"
           "(см. ПАСПОРТ, п. 5).\n" % ("D_META" if len(VARS) > 1 else "B_PATCH") if len(VARS) > 1 or len(PVARS) > 1 else ""),
        encoding="utf-8")


# =================================================================== 03 ЕСКД
def hole_rows(holes):
    return [[str(i), f2(d), EP.f2z(x), EP.f2z(y), "есть" if pl else "нет"] for i, (x, y, d, pl) in enumerate(holes, 1)]


def mass_board(cu_area, holes):
    v = S * S * T - sum(np.pi * d * d / 4 * T for _, _, d, _ in holes)
    return v * EP.RHO_FR4 + cu_area * TCU * EP.RHO_CU


TT_COMMON = ["Плата должна соответствовать ГОСТ 23752-79; класс точности 3 по ГОСТ Р 53429-2009; коробление не более 0,3 %.",
             "Материал - стеклотекстолит FR4 Tg135 (Резонит), ε 4,5, tg δ 0,02 на частоте 2,45 ГГц.",
             "Координаты отверстий - от угла 0 (вид со стороны 1); диаметры отверстий - готовые."]


def board_common(sh, v, holes, numbers=True):
    v.rect(0, 0, S, S)
    v.center((C0, -3), (C0, S + 3))
    v.center((-3, C0), (S + 3, C0))
    for x, y, d, pl in holes:
        sh.ax.add_patch(Circle(v.p(x, y), d / 2 * v.k, fc="white", ec="none", zorder=1.5))
        v.circle(x, y, d / 2)
    if numbers:
        for i, (x, y, d, pl) in enumerate(holes, 1):
            dx, dy = np.sign(x - C0) or 1, np.sign(y - C0) or 1
            r = d / 2 * v.k + 2.6
            px, py = v.p(x, y)
            if abs(x - (C0 + FX)) < 1e-6 and abs(y - (C0 + YF)) < 1e-6:          # отверстие питания - номер слева, за краем патча
                t = sh.text(px - Wp / 2 * v.k - 4.0, py, str(i), size=E.S35)
                sh.line((px - Wp / 2 * v.k - 2.2, py), (px - d / 2 * v.k, py), E.LW_THIN)
            else:
                t = sh.text(px + dx * r * 0.85, py + dy * r * 0.85, str(i), size=E.S35)
            EP.white(t, 0.3)


def holes_of(feed, plated, relief=False):
    hs = [(x, y, d, False) for x, y, d in MECH]
    if feed:
        hs.append(c(FX, YF) + (PIN_HOLE, plated))
    if relief:
        hs.append(c(FX, YF) + (2 * RR, False))
    hs.sort(key=lambda q: (-q[2], round(q[1], 3), round(q[0], 3)))
    return hs


# габариты плат и прокладки - с предельными отклонениями (замечание рецензента 13.11.2026, ПРАВИЛА_КД разд. 7 п. 2);
# в исходных данных допуска контура нет - принят общий для деталей из пластмассы (FR4) ±0,2 (допущение 14.11.2026)
TOL_C = "±0,2"


def side_view(sh, x_left, ys, k, label_b=False):
    sh.rect(x_left, ys - T * k, S * k, T * k)
    sh.dim((x_left + S * k, ys - T * k), (x_left + S * k, ys), 8, f2(T, 1) + "*", orient="v")      # толщина материала - справочно (допуска толщины в ТТ нет)


def sheet_gnd(pdf, out):
    k = 1.0
    holes = holes_of(True, False)
    cu = (S - 2 * EDGE) ** 2 - np.pi * RO ** 2 - sum(np.pi * (d / 2 + CLR) ** 2 for _, _, d in MECH)
    sh = E.Sheet("A3", title="Плата земли", code=CG, material="Стеклотекстолит FR4, 1,5 мм",
                 scale=E.scale_str(k), mass=("%.3f" % (mass_board(cu, holes) / 1000)).replace(".", ","))
    x_left, oy = 45.0, 160.0
    v = EP.VV(sh, x_left, oy, k, S)
    board_common(sh, v, holes)
    sh.text(x_left - 3.5, oy - 3.5, "0", size=E.S35)
    v.dim((0, 0), (0, S), -12, fm(S, 0) + TOL_C, orient="v")
    v.dim((0, 0), (S, 0), -10, fm(S, 0) + TOL_C)
    sh.text(x_left + S * k / 2, oy + S * k + 8, "Сторона 1 - без меди", size=E.S35)
    ys = oy - 24
    side_view(sh, x_left, ys, 1.0)
    ax_ = x_left + S * 0.8
    yb0 = ys - T * 1.0
    sh.line((ax_, yb0 - 13), (ax_, yb0 - 2.5), E.LW_THIN)
    sh.arrow((ax_, yb0 - 1.0), (0, 1), L=3.5, Wd=1.3)
    sh.text(ax_ - 4.5, yb0 - 9, "Б", size=E.S50)
    # вид Б - сторона 2 (земля), зеркально
    xb, oyb = 215.0, 160.0
    vb = EP.VV(sh, xb, oyb, k, S, mirror=True)
    E.view_label(sh, xb + S * k / 2, oyb + S * k + 9, "Б")
    vb.rect(0, 0, S, S)
    vb.center((C0, -3), (C0, S + 3))
    vb.center((-3, C0), (S + 3, C0))
    gpts = [vb.p(x, y) for x, y in [(EDGE, EDGE), (S - EDGE, EDGE), (S - EDGE, S - EDGE), (EDGE, S - EDGE)]]
    clears = [(c(FX, YF), 2 * RO)] + [((x, y), d + 2 * CLR) for x, y, d in MECH]
    EP.hatch_path(sh, [gpts], [(vb.p(*q), dd / 2 * k) for q, dd in clears], EP.HATCH_CU)
    sh.poly(gpts, E.LW_THIN)
    for q, dd in clears:
        vb.circle(q[0], q[1], dd / 2)
    for x, y, d, pl in holes:
        sh.ax.add_patch(Circle(vb.p(x, y), d / 2 * k, fc="white", ec="none", zorder=1.5))
        vb.circle(x, y, d / 2)
    cc = vb.p(*c(FX, YF))
    sh.leader((cc[0] + RO * 0.707, cc[1] - RO * 0.707), (xb + S * k + 8, oyb + 22), "Вырез ⌀%s" % f2(2 * RO))
    m0 = vb.p(*c(CORNER, -CORNER))
    r0 = (CORNER_D / 2 + CLR) * k
    sh.leader((m0[0] - r0 * 0.707, m0[1] - r0 * 0.707), (xb + S * k - 30, oyb - 14),
              "7 вырезов ⌀%s, 1 вырез ⌀%s" % (f2(CORNER_D + 2 * CLR), f2(KEY_D + 2 * CLR)))
    sh.table(25, 98, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], hole_rows(holes), [14, 19, 17, 17, 24],
             h=6.5, title="Таблица отверстий")
    tt = ["Фольга медная 35 мкм; проводящий рисунок (земля) - на стороне 2 (вид Б), сторона 1 без меди."] + TT_COMMON[:2] + [
        "Проводящий рисунок выполнять по файлам фотошаблонов из папки 01_Gerber_Rezonit\\A_GND; размеры на чертеже - для контроля.",
        TT_COMMON[2] + " Все отверстия неметаллизированные.",
        "Отступ меди от контура платы 0,3 мм; вырезы концентричны отверстиям.",
        "Покрытие открытой меди - иммерсионное золото.",
        "Паяльную маску и маркировку не наносить.",
        "Остальные ТТ по ОСТ 4ГО.070.014."]
    tt.append("* Размер для справок.")
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "02_%s_Плата_земли" % CG)


def sheet_patch(pdf, out):
    k = 1.0
    holes = holes_of(True, False)
    cu = Wp * Lp
    sh = E.Sheet("A3", title="Плата патча", code=CP, material="Стеклотекстолит FR4, 1,5 мм",
                 scale=E.scale_str(k), mass=("%.3f" % (mass_board(cu, holes) / 1000)).replace(".", ","))
    x_left, oy = 45.0, 160.0
    v = EP.VV(sh, x_left, oy, k, S)
    board_common(sh, v, holes)
    pts = [v.p(*c(x, y)) for x, y in patch_poly()]
    EP.hatch_path(sh, [pts], [(v.p(*c(FX, YF)), PIN_HOLE / 2 * k)], EP.HATCH_CU)
    sh.poly(pts, E.LW_MAIN)
    sh.text(x_left - 3.5, oy - 3.5, "0", size=E.S35)
    v.dim((0, 0), (0, S), -12, fm(S, 0) + TOL_C, orient="v")
    v.dim((0, 0), (S, 0), -10, fm(S, 0) + TOL_C)
    E.detail_circle(sh, v.p(*c(0, 0)), max(Wp, Lp) / 2 * k + 4, "А", (x_left + S * k * 0.75, oy + S * k * 0.86))
    # выносной элемент А - патч 2:1
    kd = 2.0
    ctr = (275.0, 200.0)
    Pd = lambda x, y: (ctr[0] + kd * x, ctr[1] + kd * y)
    E.view_label(sh, ctr[0], ctr[1] + kd * Lp / 2 + 25, "А", scale=E.scale_str(kd))
    dp = [Pd(x, y) for x, y in patch_poly()]
    EP.hatch_path(sh, [dp], [(Pd(FX, YF), PIN_HOLE / 2 * kd)], EP.HATCH_CU)
    sh.poly(dp, E.LW_MAIN)
    sh.ax.add_patch(Circle(Pd(FX, YF), PIN_HOLE / 2 * kd, fc="white", ec="none", zorder=1.5))
    sh.circle(Pd(FX, YF), PIN_HOLE / 2 * kd)
    if not PA:
        sh.center(Pd(-Wp / 2 - 4, 0), Pd(Wp / 2 + 4, 0))
        sh.center(Pd(0, Lp / 2 + 4), Pd(0, -Lp / 2 - 4))
        sh.center(Pd(FX - 2.5, YF), Pd(FX + 2.5, YF))
        sh.dim(Pd(-Wp / 2, Lp / 2), Pd(Wp / 2, Lp / 2), 10, f2(Wp))
        sh.dim(Pd(Wp / 2, -Lp / 2), Pd(Wp / 2, Lp / 2), 12, f2(Lp), orient="v")
        sh.dim(Pd(-Wp / 2, 0), Pd(-Wp / 2, YF), -12, f2(-YF), orient="v")
    else:
        # повёрнутый патч: оси платы через центр, положение штыря от центра, вершины - таблицей
        R_ = (Wp + Lp) / 2 * 0.71 + 3
        sh.center(Pd(-R_, 0), Pd(R_, 0))
        sh.center(Pd(0, R_), Pd(0, -R_))
        sh.center(Pd(FX - 2.5, YF), Pd(FX + 2.5, YF))
        sh.center(Pd(FX, YF - 2.5), Pd(FX, YF + 2.5))
        sh.dim(Pd(FX, YF), Pd(0, YF), -((Lp + Wp) / 2 * 0.71 - abs(YF)) * kd - 10, f2(abs(FX)))
        sh.dim(Pd(FX, YF), Pd(FX, 0), -((Lp + Wp) / 2 * 0.71 - abs(FX)) * kd - 10, f2(abs(YF)), orient="v")
        vt = patch_poly()
        sh.table(330, 248, ["Вершина", "X, мм", "Y, мм"],
                 [[str(i + 1), EP.f2z(x), EP.f2z(y)] for i, (x, y) in enumerate(vt)], [16, 18, 18], h=6.0,
                 title="Вершины патча (от центра платы)" + (", основное исп." if len(PVARS) > 1 else ""))
        for i, (x, y) in enumerate(vt):
            px, py = Pd(x, y)
            t = sh.text(px + (4 if x > 0 else -4), py + (4 if y > 0 else -4), str(i + 1), size=E.S35)
            EP.white(t, 0.3)
    ys = oy - 24
    side_view(sh, x_left, ys, 1.0)
    sh.table(25, 98, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], hole_rows(holes), [14, 19, 17, 17, 24],
             h=6.5, title="Таблица отверстий")
    if len(PVARS) > 1:
        sh.table(128, 98, ["Обозначение", "Длина патча, мм", "Фотошаблон"],
                 [[CP + q["suf"], f2(q["Lp"]), q["name"]] for q in PVARS], [32, 26, 24], h=6.5, title="Исполнения")
    nf = [i for i, q in enumerate(holes, 1) if abs(q[2] - PIN_HOLE) < 1e-6][0]
    tt = ["Фольга медная 35 мкм; проводящий рисунок (патч) - на стороне 1, сторона 2 без меди."] + TT_COMMON[:2] + [
        "Проводящий рисунок выполнять по файлам фотошаблонов из папки 01_Gerber_Rezonit\\%s; размеры на чертеже - для контроля."
        % ("B_PATCH* (по исполнению)" if len(PVARS) > 1 else "B_PATCH"),
        TT_COMMON[2] + " Отверстие %d (под жилу соединителя) - без металлизации." % nf,
        "Покрытие открытой меди - иммерсионное золото.",
        "Паяльную маску и маркировку не наносить.",
        "Остальные ТТ по ОСТ 4ГО.070.014."]
    tt.append("* Размер для справок.")
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "03_%s_Плата_патча" % CP)


def sheet_spacer(pdf, out):
    k = 1.0
    holes = holes_of(False, False, relief=True)
    sh = E.Sheet("A3", title="Прокладка", code=CS, material="Стеклотекстолит FR4, 1,5 мм",
                 scale=E.scale_str(k), mass=("%.3f" % (mass_board(0, holes) / 1000)).replace(".", ","))
    x_left, oy = 45.0, 160.0
    v = EP.VV(sh, x_left, oy, k, S)
    board_common(sh, v, holes)
    sh.text(x_left - 3.5, oy - 3.5, "0", size=E.S35)
    v.dim((0, 0), (0, S), -12, fm(S, 0) + TOL_C, orient="v")
    v.dim((0, 0), (S, 0), -10, fm(S, 0) + TOL_C)
    side_view(sh, x_left, oy - 24, 1.0)
    sh.table(25, 98, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], hole_rows(holes), [14, 19, 17, 17, 24],
             h=6.5, title="Таблица отверстий")
    tt = ["Материал - стеклотекстолит FR4 Tg135 (Резонит) 1,5 мм; медь с обеих сторон удалить полностью.",
          "Изготавливать как плату печатную без проводящего рисунка по файлам 01_Gerber_Rezonit\\C_SPACER.",
          "Отверстие ⌀%s - разгрузочное, под припой жилы соединителя." % f2(2 * RR),
          "Координаты отверстий - от угла 0; диаметры отверстий - готовые.",
          "Остальные ТТ по ОСТ 4ГО.070.014."]
    tt.append("* Размер для справок.")
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "04_%s_Прокладка" % CS)


def draw_cell(sh, P_, k, hatch=True, lw=None):
    for ext, hl in CELL_LOCAL:
        po = [P_(KC * x, KCY * y) for x, y in ext]
        ph = [[P_(KC * x, KCY * y) for x, y in h] for h in hl]
        if hatch:
            sh.poly(po, lw or E.LW_MAIN, hatch=EP.HATCH_CU)
            for h in ph:
                sh.poly(h, lw or E.LW_MAIN, fill="white")
        else:
            sh.poly(po, lw or E.LW_THIN)
            for h in ph:
                sh.poly(h, lw or E.LW_THIN)


CELL_LOCAL = [(pg["ext"], pg["holes"]) for pg in CELL]


def sheet_meta(pdf, out):
    k = 1.0
    holes = holes_of(False, False)
    hole_area = sum(EP.poly_area([(KC * x, KCY * y) for x, y in h]) for pg in CELL for h in pg["holes"])
    cu = N * N * (SQ * SQY - hole_area)
    sh = E.Sheet("A3", title="Плата метаповерхности", code=CM, material="Стеклотекстолит FR4, 1,5 мм",
                 scale=E.scale_str(k), mass=("%.3f" % (mass_board(cu, holes) / 1000)).replace(".", ","))
    x_left, oy = 45.0, 160.0
    v = EP.VV(sh, x_left, oy, k, S)
    board_common(sh, v, holes)
    for i in range(N):
        for j in range(N):
            cx, cy = cell_center(i, j)
            draw_cell(sh, lambda x, y: v.p(*c(cx + x, cy + y)), k, hatch=False, lw=E.LW_THIN)
    sh.text(x_left - 3.5, oy - 3.5, "0", size=E.S35)
    v.dim((0, 0), (0, S), -12, fm(S, 0) + TOL_C, orient="v")
    v.dim((0, 0), (S, 0), -10, fm(S, 0) + TOL_C)
    x0c, y0c = cell_center(0, N - 1)
    x1c, _ = cell_center(1, N - 1)
    ytop = y0c + SQY / 2
    sh.dim(v.p(*c(x0c, ytop)), v.p(*c(x1c, ytop)), (oy + S * k + 6) - v.p(*c(x0c, ytop))[1], f2(PITCH))
    xr = cell_center(N - 1, 0)[0] + SQ / 2
    ya, yb_ = cell_center(N - 1, 0)[1], cell_center(N - 1, 1)[1]
    sh.dim(v.p(*c(xr, ya)), v.p(*c(xr, yb_)), (x_left + S * k + 8) - v.p(*c(xr, 0))[0], f2(PITCH), orient="v")
    # центр массива относительно центра платы (если сдвинут)
    E.detail_circle(sh, v.p(*c(*cell_center(N - 1, N - 1))), max(SQ, SQY) * 0.75, "А", (x_left + S * k + 10, oy + S * k + 4))
    # выносной элемент А - одна ячейка 5:1
    kd = 5.0
    ctr = (300.0, 190.0)
    Pd = lambda x, y: (ctr[0] + kd * x, ctr[1] + kd * y)
    E.view_label(sh, ctr[0], ctr[1] + kd * SQY / 2 + 12, "А", scale=E.scale_str(kd))
    draw_cell(sh, Pd, kd, hatch=True)
    sh.center(Pd(-SQ / 2 - 0.6, 0), Pd(SQ / 2 + 0.6, 0))      # оси выступают на 3 мм листа (не через «А (5:1)» и размеры)
    sh.center(Pd(0, SQY / 2 + 0.6), Pd(0, -SQY / 2 - 0.6))
    multi = len(VARS) > 1
    sh.dim(Pd(-SQ / 2, -SQY / 2), Pd(SQ / 2, -SQY / 2), -9, "a" if multi else f2(SQ))
    sh.dim(Pd(SQ / 2, -SQY / 2), Pd(SQ / 2, SQY / 2), 9, ("b" if CPOL else "a") if multi else f2(SQY), orient="v")
    side_view(sh, x_left, oy - 24, 1.0)
    sh.table(25, 98, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], hole_rows(holes), [14, 19, 17, 17, 24],
             h=6.5, title="Таблица отверстий")
    if multi:
        rows = []
        for vv in VARS:
            set_fs(vv["fs"])
            rows.append([CM + vv["suf"], f2(SQ), f2(1.075 * KC), f2(0.30 * KC), vv["name"]])
        set_fs(FS)
        sh.table(128, 98, ["Обозначение", "a, мм", "Щель, мм", "Перемычка, мм", "Фотошаблон"], rows, [30, 14, 17, 22, 21],
                 h=6.5, title="Исполнения")
    tt = ["Фольга медная 35 мкм; проводящий рисунок - на стороне 1, сторона 2 без меди."] + [TT_COMMON[0].replace("класс точности 3", "класс точности 4"), TT_COMMON[1]] + [
        "Проводящий рисунок выполнять по файлам фотошаблонов из папки 01_Gerber_Rezonit\\D_META* (по исполнению); размеры на чертеже - "
        "для контроля. Рисунок щелей - по фотошаблону; минимальная ширина перемычки %s мм, щели %s мм." % (
            f2(0.30 * KC), f2(1.075 * KC)),
        TT_COMMON[2],
        "%d %s расположить по сетке %d×%d с центром в точке (%s; %s) от угла 0; отклонение шага и размеров ячеек "
        "не более ±0,05 мм." % (N * N, "прямоугольников" if CPOL else "квадратов", N, N, f2(C0 + MSX), f2(C0 + MSY)),
        "Покрытие открытой меди - иммерсионное золото.",
        "Паяльную маску и маркировку не наносить.",
        "Остальные ТТ по ОСТ 4ГО.070.014."]
    tt.append("* Размер для справок.")
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "05_%s_Плата_метаповерхности" % CM)


ZB = [(TCU, TCU + T), (TCU + T, TCU + 2 * T), (2 * TCU + 2 * T, 2 * TCU + 3 * T), (2 * TCU + 3 * T, 2 * TCU + 4 * T)]


def draw_stack(sh, X, Z, xa, xb, cu_w, holes_in=(0, 1)):
    """Платы А-Г в разрезе y = YF на участке x [xa, xb]; медь - полосами толщиной cu_w (мм листа)."""
    for n, (za, zb) in enumerate(ZB):
        segs = [(xa, xb)]
        if n in holes_in:
            segs = minus(segs, [(-PIN_HOLE / 2, PIN_HOLE / 2)])
        if n == 2:
            segs = minus(segs, [(-RR, RR)])
        for a, b in segs:
            sh.poly([(X(a), Z(za)), (X(b), Z(za)), (X(b), Z(zb)), (X(a), Z(zb))], E.LW_MAIN, hatch=EP.HATCH_FR4)
    # координата u = x - FX (штырь в u = 0)
    for a, b in minus([(max(xa, -S / 2 + EDGE - FX), min(xb, S / 2 - EDGE - FX))], [(-RO, RO)]):
        sh.rect(X(a), Z(0) - cu_w, (b - a) * (X(1) - X(0)), cu_w, lw=E.LW_MAIN)
    for a, b in scan(patch_poly(), YF):
        a, b = max(a - FX, xa), min(b - FX, xb)
        if b > a:
            sh.rect(X(a), Z(ZB[1][1]), (b - a) * (X(1) - X(0)), cu_w, lw=E.LW_MAIN)
    for a, b in cells_cut(YF):
        a, b = max(a - FX, xa), min(b - FX, xb)
        if b - a > 0.05:
            sh.rect(X(a), Z(ZB[3][1]), (b - a) * (X(1) - X(0)), cu_w, lw=E.LW_MAIN)


def sma(sh, X, Z, cu_w, k):
    FL, FT, BW, BL = 12.7, 1.6, 6.35, 7.2
    sh.ax.add_patch(Rectangle((X(-FL / 2), Z(-FT) - cu_w), FL * k, FT * k, fc="white", ec="none", zorder=2.6))
    sh.rect(X(-FL / 2), Z(-FT) - cu_w, FL * k, FT * k)
    sh.rect(X(-BW / 2), Z(-FT - BL) - cu_w, BW * k, BL * k)
    sh.rect(X(-0.635), Z(-FT - BL) - cu_w, 1.27 * k, (FT + BL + ZB[1][1]) * k + cu_w)
    return FL, FT, BW, BL


def cutmark_v(sh, p, d, letter, arrow_dir):
    """Как E.cutmark (штрих 8 мм от внешнего конца p к изображению, стрелка взгляда в 2 мм от внешнего конца), но буква
    у хвоста вертикальной стрелки на 2 мм дальше: иначе буква высотой 5 мм касается хвоста (локально, gostlib не трогаем)."""
    p, d, a = np.array(p, float), np.array(d, float), np.array(arrow_dir, float)
    sh.line(tuple(p), tuple(p + d * 8), 1.0)
    q = p + d * 2.0
    sh.line(tuple(q - a * 9), tuple(q), E.LW_THIN)
    sh.arrow(tuple(q), a, L=3.5, Wd=1.3)
    sh.text(*(q - a * (12.5 + (2.0 if abs(a[1]) > abs(a[0]) else 0.0))), letter, size=E.S50)


def sheet_SB(pdf, out):
    k = 2.0
    sh = E.Sheet("A3", title="Антенна микрополосковая\nСборочный чертёж", code=ANT + "СБ", scale="1:1", mass="")
    # ---- разрез А-А (y = YF), масштаб 2:1, участок x от -S/2 до XB (дальше обрыв)
    XB = 22.0
    xc, z0 = 152.0, 210.0
    X = lambda x: xc + k * x
    Z = lambda z: z0 + k * z
    cu_w = 0.8
    XL0 = -S / 2 - FX                     # левый край плат в координате u = x - FX
    draw_stack(sh, X, Z, XL0, XB, cu_w)
    FL, FT, BW, BL = sma(sh, X, Z, cu_w, k)
    sh.line((X(XB), Z(-0.8)), (X(XB), Z(H + 0.8)), E.LW_THIN)
    sh.center((X(0), Z(-FT - BL - 3)), (X(0), Z(H + 3)))
    E.view_label(sh, X((XL0 + XB) / 2), Z(H) + 18, "А–А", scale=E.scale_str(k))
    sh.dim((X(XL0), Z(0)), (X(XL0), Z(H)), -10, f2(H, 2) + "*", orient="v")
    E.detail_circle(sh, (X(0), Z(1.5)), 11.0, "Б", (X(9), Z(H) + 11))
    R = X(XB) + 12
    EP.pos(sh, (X(XB - 6), Z(sum(ZB[0]) / 2)), (R, Z(-12)), 1)
    EP.pos(sh, (X(XB - 9), Z(sum(ZB[1]) / 2)), (R, Z(-4)), 2)
    EP.pos(sh, (X(XB - 12), Z(sum(ZB[2]) / 2)), (R, Z(H + 4)), 3)
    EP.pos(sh, (X(XB - 15), Z(sum(ZB[3]) / 2)), (R, Z(H + 12)), 4)
    EP.pos(sh, (X(-BW / 2 + 1), Z(-FT - 5.0)), (X(-16), Z(-FT - 12)), 5, left=True)
    # ---- вид сверху 1:1
    k1 = 1.0
    yc = 88.0
    xc1 = 95.0
    Xp = lambda x: xc1 + k1 * x
    Yp = lambda y: yc + k1 * y
    sh.rect(Xp(-S / 2), Yp(-S / 2), S * k1, S * k1)
    sh.center((Xp(-S / 2 - 4), Yp(0)), (Xp(S / 2 + 4), Yp(0)))
    sh.center((Xp(0), Yp(-S / 2 - 4)), (Xp(0), Yp(S / 2 + 4)))
    for i in range(N):
        for j in range(N):
            cx, cy = cell_center(i, j)
            draw_cell(sh, lambda x, y: (Xp(cx + x), Yp(cy + y)), k1, hatch=False, lw=E.LW_THIN)
    sh.poly([(Xp(x), Yp(y)) for x, y in patch_poly()], E.LW_THIN, ls=E.LS_HIDDEN)
    for x_, y_ in SCREWS:
        sh.circle((Xp(x_), Yp(y_)), 4.5 / 2 * k1)
    sh.circle((Xp(KEY[0]), Yp(KEY[1])), KEY_D / 2 * k1)
    cutmark_v(sh, (Xp(-S / 2) - 10, Yp(YF)), (1, 0), "А", (0, 1))
    cutmark_v(sh, (Xp(S / 2) + 10, Yp(YF)), (-1, 0), "А", (0, 1))
    sh.dim((Xp(-S / 2), Yp(-S / 2)), (Xp(S / 2), Yp(-S / 2)), -9, fm(S, 0) + "*")
    sh.leader((Xp(KEY[0]) + 0.6, Yp(KEY[1]) + 0.6), (Xp(S / 2) + 4, Yp(S / 2) + 8), "Ключ ⌀%s" % f2(KEY_D))
    EP.pos(sh, (Xp(CORNER) + 1.6, Yp(-CORNER) - 1.6), (Xp(S / 2) + 14, Yp(-S / 2) - 2), 6)
    EP.pos(sh, (Xp(-CORNER) - 1.6, Yp(-CORNER) - 1.6), (Xp(-S / 2) - 14, Yp(-S / 2) - 2), 7, left=True)
    # ---- выносной элемент Б (5:1): питание
    kd = 5.0
    ctr = (318.0, 152.0)
    Xd = lambda x: ctr[0] + kd * x
    Zd = lambda z: ctr[1] + kd * z
    XL, XR = -10.0, 10.0
    E.view_label(sh, ctr[0], Zd(H) + 12, "Б", scale=E.scale_str(kd))
    cw = 1.2
    draw_stack(sh, Xd, Zd, XL, XR, cw)
    sma(sh, Xd, Zd, cw, kd) if False else None
    FLd = 12.7
    sh.ax.add_patch(Rectangle((Xd(-FLd / 2), Zd(-1.6) - cw), FLd * kd, 1.6 * kd, fc="white", ec="none", zorder=2.6))
    sh.rect(Xd(-FLd / 2), Zd(-1.6) - cw, FLd * kd, 1.6 * kd)
    sh.line((Xd(-3.2), Zd(-1.6) - cw), (Xd(-3.2), Zd(-4.0) - cw))
    sh.line((Xd(3.2), Zd(-1.6) - cw), (Xd(3.2), Zd(-4.0) - cw))
    sh.rect(Xd(-0.635), Zd(-4.0) - cw, 1.27 * kd, (ZB[1][1] + 4.0) * kd + cw)
    for xx in (XL, XR):
        sh.line((Xd(xx), Zd(-0.4)), (Xd(xx), Zd(H + 0.4)), E.LW_THIN)
    sh.center((Xd(0), Zd(-5.0)), (Xd(0), Zd(H + 1.5)))
    sh.dim((Xd(XR), Zd(ZB[0][0])), (Xd(XR), Zd(ZB[0][1])), 8, f2(T, 1) + "*", orient="v")
    sh.dim((Xd(-RO), Zd(0) - cw), (Xd(RO), Zd(0) - cw), -(4.0 * kd + 9), "⌀" + f2(2 * RO))
    # ---- состав
    sh.table(246, 287, ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], [
        ["", "", "Документация", "", ""],
        ["", ANT + "СБ", "Сборочный чертёж", "", ""],
        ["", "", "Детали", "", ""],
        ["1", CG, "Плата земли", "1", ""],
        ["2", CP, "Плата патча", "1", "исполн. по паспорту" if len(PVARS) > 1 else ""],
        ["3", CS, "Прокладка", "1", ""],
        ["4", CM, "Плата метаповерхности", "1", "исполн. по паспорту" if len(VARS) > 1 else ""],
        ["", "", "Прочие изделия", "", ""],
        ["5", "", "Соединитель коаксиальный типа SMA", "1", "см. п. 1"],
        ["6", "", "Винт М2,5×12 полиамидный", "7", ""],
        ["7", "", "Гайка М2,5 полиамидная", "7", ""],
        ["", "", "Материалы", "", ""],
        ["8", "", "Припой ПОС 61 ГОСТ 21931-76", "", "по потребности"]], [10, 42, 72, 10, 30], h=6.0)
    tt = ["Соединитель поз. 5 - розетка SMA на плату, фланец 12,7×12,7 из латуни с золотым покрытием, жила ⌀1,27 длиной не менее 3,5 мм над фланцем, "
          "изолятор заподлицо с плоскостью фланца. Фланец припаять к земле платы поз. 1 припоем поз. 8, жилу пропустить "
          "через платы поз. 1 и 2 и припаять к патчу.",
          "Жилу срезать заподлицо с патчем; высота припоя над патчем - не более 1,2 мм (входит в отверстие ⌀%s прокладки поз. 3); зазор между платами после стяжки - не более 0,05 мм." % f2(2 * RR),
          "Плату поз. 1 уложить землёй вниз, платы поз. 2-4 - сверху по порядку, плату поз. 4 рисунком вверх; совместить контуры, крепёжные и ключевые отверстия ⌀%s (по оправке ⌀1,5)." % f2(KEY_D),
          "Пакет стянуть винтами поз. 6 с гайками поз. 7. Металлический крепёж не применять.",
          "* Размеры для справок. Платы поз. 1-4 одинаковой толщины."]
    sh.tnotes(EP.nb(tt), y=sh.stamp_top + 5)
    return EP.finish(sh, pdf, out, "01_%sСБ_Антенна" % ANT)


# =================================================================== наглядный лист
def simple_sheet(out, chars):
    head = "Антенна 2,45 ГГц на метаповерхности из валькнутов %s" % ANT
    foot = ("Размеры в мм. Полная КД - %s (сборочный чертёж), платы %s, %s, %s, прокладка %s (03_Чертежи). "
            "Файлы для завода - 01_Gerber_Rezonit." % (ANT + "СБ", CG, CP, CM, CS))
    sm = SI.Simple(head, 1)
    fig, ax = sm.new_sheet(1, "Из чего состоит и как собрать", foot)
    FR, FRe = SI.COLORS["FR4"]
    CU, CUe = SI.COLORS["медь"]
    mh = [(x_, y_, CORNER_D) for x_, y_ in SCREWS] + [(0, KEY[1], KEY_D)]
    # плата Г - вид сверху
    v1 = SI.View(72, 180, 0.95)
    SI.fill(ax, v1.pts([(-S / 2, -S / 2), (S / 2, -S / 2), (S / 2, S / 2), (-S / 2, S / 2)]), FR, FRe, z=2)
    for ext, hl in cells():
        SI.fill(ax, v1.pts(ext), CU, CUe, z=3, lw=0.3)
        for h in hl:
            SI.fill(ax, v1.pts(h), FR, CUe, z=4, lw=0.2)
    for x, y, d in mh:
        ax.add_patch(Circle(v1.p(x, y), d / 2 * v1.k, fc="white", ec="k", lw=0.5, zorder=5))
    SI.txt(ax, 72, 233, "Плата Г (верхняя): 16 медных квадратов с вырезанным валькнутом", fs=8.5, ha="center")
    SI.hdim(ax, v1.p(*cell_center(0, 0))[0], v1.p(*cell_center(1, 0))[0], v1.p(0, -S / 2)[1] - 6, "шаг " + fm(PITCH))
    SI.lead(ax, v1.p(cell_center(N - 1, 0)[0] + SQ / 2, cell_center(N - 1, 0)[1]), (128, 128),
            "квадрат %s, щели ~%s" % (fm(SQ), fm(1.075 * KC)), fs=7)
    # плата Б - вид сверху
    v2 = SI.View(190, 180, 0.95)
    SI.fill(ax, v2.pts([(-S / 2, -S / 2), (S / 2, -S / 2), (S / 2, S / 2), (-S / 2, S / 2)]), FR, FRe, z=2)
    SI.fill(ax, v2.pts(patch_poly()), CU, CUe, z=3)
    ax.add_patch(Circle(v2.p(FX, YF), PIN_HOLE / 2 * v2.k, fc="white", ec="k", lw=0.5, zorder=5))
    for x, y, d in mh:
        ax.add_patch(Circle(v2.p(x, y), d / 2 * v2.k, fc="white", ec="k", lw=0.5, zorder=5))
    SI.txt(ax, 190, 233, "Плата Б: патч %s × %s сверху" % (fm(Wp), fm(Lp)), fs=8.5, ha="center")
    SI.lead(ax, v2.p(FX, YF), (232, 150), "жила SMA (питание)", fs=7)
    SI.lead(ax, v2.p(0, KEY[1]), (215, 222), "ключ", fs=7)
    # разрез пакета (растянут по высоте)
    v3 = SI.View(130, 75, 1.9)
    zs = [(za, zb) for za, zb in ZB]
    for za, zb in zs:
        SI.fill(ax, v3.pts([(-S / 2, za * 2.2), (S / 2, za * 2.2), (S / 2, zb * 2.2), (-S / 2, zb * 2.2)]), FR, FRe, z=2)
    zz = lambda z: z * 2.2
    SI.fill(ax, v3.pts([(-S / 2 + EDGE, zz(-0.12)), (S / 2 - EDGE, zz(-0.12)), (S / 2 - EDGE, zz(TCU)), (-S / 2 + EDGE, zz(TCU))]),
            CU, CUe, z=3)
    zp = ZB[1][1]
    for a, b in scan(patch_poly(), YF):
        SI.fill(ax, v3.pts([(a, zz(zp)), (b, zz(zp)), (b, zz(zp + 0.12)), (a, zz(zp + 0.12))]), CU, CUe, z=3)
    for a, b in cells_cut(YF):
        SI.fill(ax, v3.pts([(a, zz(H)), (b, zz(H)), (b, zz(H + 0.12)), (a, zz(H + 0.12))]), CU, CUe, z=3, lw=0.2)
    F_ = FX
    SI.fill(ax, v3.pts([(F_ - 0.64, zz(-4)), (F_ + 0.64, zz(-4)), (F_ + 0.64, zz(zp)), (F_ - 0.64, zz(zp))]), CU, CUe, z=4)
    SI.fill(ax, v3.pts([(F_ - 6.35, zz(-0.75)), (F_ + 6.35, zz(-0.75)), (F_ + 6.35, zz(-0.12)), (F_ - 6.35, zz(-0.12))]),
            *SI.COLORS["латунь"], z=3)
    SI.fill(ax, v3.pts([(F_ - 3.2, zz(-4.2)), (F_ + 3.2, zz(-4.2)), (F_ + 3.2, zz(-0.75)), (F_ - 3.2, zz(-0.75))]),
            *SI.COLORS["латунь"], z=3)
    SI.txt(ax, 130, 113, "Разрез пакета через жилу SMA (по высоте растянуто)", fs=8.5, ha="center")
    for n, (nm, zc) in enumerate((("Г  метаповерхность", ZB[3]), ("В  прокладка", ZB[2]), ("Б  патч", ZB[1]),
                                   ("А  земля", ZB[0]))):
        SI.lead(ax, v3.p(S / 2 - 3, zz(sum(zc) / 2)), (190, 104 - 7 * n), "плата %s, FR4 1,5" % nm, fs=7)
    SI.lead(ax, v3.p(FX + 3.2, zz(-3)), (160, 48), "соединитель SMA", fs=7)
    SI.vdim(ax, v3.p(0, 0)[1], v3.p(0, zz(H))[1], v3.p(-S / 2, 0)[0] - 5, fm(H, 2))
    # правая колонка
    tx = 262
    rows = [["№", "Что", "Из чего", "Шт."], ["А", "Плата земли", "FR4 1,5, медь снизу", "1"],
            ["Б", "Плата патча", "FR4 1,5, медь сверху", "1"], ["В", "Прокладка", "FR4 1,5 без меди", "1"],
            ["Г", "Плата валькнутов", "FR4 1,5, медь сверху", "1"], ["5", "Соединитель SMA", "розетка, фланец", "1"],
            ["6", "Винт М2,5×12", "полиамид", "7"], ["7", "Гайка М2,5", "полиамид", "7"]]
    yb = SI.table(ax, tx, 268, [7, 42, 38, 9], rows, fs=7.0, aligns=["center", "left", "left", "center"])
    yb = SI.block(ax, tx, yb - 3, [
        "Фланец SMA припаять к земле платы А снизу.",
        "Жилу пропустить через платы А и Б и припаять к патчу сверху; жилу срезать; припой - не выше 1,2 мм (уйдёт в отверстие прокладки).",
        "Положить прокладку В и плату Г валькнутами вверх, совместить ключевые отверстия.",
        "Стянуть 7 полиамидными винтами М2,5 с гайками; зазоры между платами - не более 0,05 мм (щуп)."], 140, fs=7.5,
        title="Как собрать", tfs=8.5, num="1.")
    yb = SI.block(ax, tx, yb - 3, chars, 140, fs=7.5, title="Главные характеристики (расчёт)", tfs=8.5, num="-")
    SI.swatch_grid(ax, tx, yb - 4, [(CU, CUe, "медь"), (FR, FRe, "FR4"), (SI.COLORS["латунь"][0], SI.COLORS["латунь"][1],
                                                                          "соединитель")], ncol=3, colw=40)
    bad = SI.check(fig, ax, "наглядный")
    with PdfPages(out / "Наглядный_чертёж.pdf") as pdf:
        sm.save(pdf, fig, out / "Наглядный_лист1.png")
    return bad


# =================================================================== 04 характеристики
def load_res(tag):
    o = json.load(open(W / "runs" / tag / "res.json", encoding="utf-8"))
    f = np.array(o["f"])
    s = np.array(o["s11_re"]) + 1j * np.array(o["s11_im"])
    return o, f, s


def characteristics(rd):
    sys.path.insert(0, str(W))
    import ffsum
    o, f, s = load_res(FIN["tag"])
    v = (1 + abs(s)) / (1 - abs(s))
    db = 20 * np.log10(abs(s))
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
    for x in ax:
        x.axvspan(*BAND, color="0.9")
        x.grid(alpha=.3)
        x.set_xlim(float(P["fmin"]), float(P["fmax"]))
        x.set_xlabel("Частота, ГГц")
    ax[0].plot(f, np.minimum(v, 6), "k-", lw=1.8, label="номинал (ε 4,5)")
    for key, st in (("eps_lo", "--"), ("eps_hi", ":")):
        if key in FIN.get("tol", {}):
            _, f2_, s2 = load_res(FIN["tol"][key]["tag"])
            ax[0].plot(f2_, np.minimum((1 + abs(s2)) / (1 - abs(s2)), 6), "k" + st, lw=1.1, label=FIN["tol"][key]["label"])
    ax[0].axhline(2, c="gray", ls=":")
    ax[0].axhline(1.5, c="gray", ls=":")
    ax[0].set_ylim(1, 4)
    ax[0].legend(fontsize=8)
    ax[0].set(ylabel="КСВН", title="КСВН (серая полоса — рабочая %s–%s ГГц)" % (fm(BAND[0]), fm(BAND[1])))
    ax[1].plot(f, db, "k-", lw=1.8)
    ax[1].axhline(-10, c="gray", ls=":")
    ax[1].set_ylim(-35, 0)
    ax[1].set(ylabel="|S11|, дБ", title="Коэффициент отражения")
    for x in ax:
        SI.commas(x)
    plt.tight_layout()
    plt.savefig(rd / "КСВН_и_S11.png", dpi=130)
    plt.close()
    ff = ffsum.ffsum(FIN["tag"])
    ff.sort(key=lambda r: r["f"])
    fr = [r["f"] for r in ff]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
    ax[0].plot(fr, [r["g"] for r in ff], "ko-", lw=1.6, mfc="w")
    ax[0].set(xlabel="Частота, ГГц", ylabel="дБи", title="Реализованный КУ на оси (θ = 0)")
    ax[1].plot(fr, [r["rad"] for r in ff], "ko-", lw=1.6, mfc="w", label="КПД излучения")
    ax[1].plot(fr, [r["tot"] for r in ff], "ks--", lw=1.2, mfc="w", label="полный КПД (с рассогласованием)")
    ax[1].set(xlabel="Частота, ГГц", ylabel="", title="КПД", ylim=(0.5, 1.0))
    ax[1].legend(fontsize=8)
    for x in ax:
        x.axvspan(*BAND, color="0.9")
        x.grid(alpha=.3)
        SI.commas(x)
    plt.tight_layout()
    plt.savefig(rd / "КУ_и_КПД.png", dpi=130)
    plt.close()
    # нормированные ДН (декартовы, -3 дБ), основная и кросс (Людвиг-3, основная по y) в одной нормировке
    pts = np.array(o["pts"], float)
    fsel = [k for k in o["ff"].keys()]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    sty = ["-", "--", "-.", ":", (0, (5, 1, 1, 1, 1, 1)), (0, (8, 2))]
    for n, fk in enumerate(sorted(fsel, key=float)):
        d = o["ff"][fk]
        Et = np.array(d["Et_re"]) + 1j * np.array(d["Et_im"])
        Ep = np.array(d["Ep_re"]) + 1j * np.array(d["Ep_im"])
        ph = np.radians(pts[:, 1])
        Eco = Et * np.sin(ph) + Ep * np.cos(ph)
        Ecr = Et * np.cos(ph) - Ep * np.sin(ph)
        nrm = max(abs(Eco).max(), 1e-30)
        for m, (pa, pb, ttl) in enumerate(((90, 270, "Плоскость E (yz, φ = 90°)"), (0, 180, "Плоскость H (xz, φ = 0°)"))):
            a = np.where(pts[:, 1] == pa)[0][:181]
            b = np.where(pts[:, 1] == pb)[0][:181]
            ang = np.concatenate([-pts[b[::-1], 0], pts[a, 0]])
            co = 20 * np.log10(np.abs(np.concatenate([Eco[b[::-1]], Eco[a]])) / nrm + 1e-12)
            cr = 20 * np.log10(np.abs(np.concatenate([Ecr[b[::-1]], Ecr[a]])) / nrm + 1e-12)
            ax[m].plot(ang, co, color="k", ls=sty[n % len(sty)], lw=1.4, label="%s ГГц" % fm(float(fk)))
            ax[m].plot(ang, cr, color="0.55", ls=sty[n % len(sty)], lw=0.9)
            ax[m].set_title(ttl + "; серые - кросс-поляризация")
    for x in ax:
        x.axhline(-3, c="gray", ls=":", lw=1)
        x.set(xlim=(-180, 180), ylim=(-40, 1), xlabel="θ, град", ylabel="дБ (норм. к максимуму основной)")
        x.set_xticks(range(-180, 181, 30))
        x.grid(alpha=.3)
        x.legend(fontsize=8, loc="lower center")
    plt.tight_layout()
    plt.savefig(rd / "ДН_нормированные.png", dpi=130)
    plt.close()
    rows = []
    for r in ff:
        rows.append(dict(r, vswr=float(np.interp(r["f"], f, v))))
    return rows, f, v


# =================================================================== главная
def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    gd, cd, dd, rd = (OUT / n for n in ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики"))
    for d in (cd, dd, rd):
        d.mkdir(parents=True)
    make_gerber(gd)
    # CST
    tag = FIN["tag"]
    pname = "Antenna_2.45GHz_valknut_metasurface"
    src = W / "runs" / tag
    shutil.copy2(src / (tag + ".cst"), cd / (pname + ".cst"))
    shutil.copytree(src / tag, cd / pname, ignore=shutil.ignore_patterns("*.lok", "Temp", "SolCoef*", "FieldSetFile.fsf"))
    make_bas(cd / pname, cd / (pname + "_build_CST2024.bas"),
             "Antenna 2.45 GHz: narrow patch + 4x4 slot-valknut metasurface, 4 x FR4 1.5 mm (%s)" % ANT_A)
    bp = cd / (pname + "_build_CST2024.bas")
    bp.write_text(bp.read_text(encoding="ascii").replace(
        "(materials, boards, patch with U-slots, feed line, pin, port, monitors, mesh, solver settings).",
        "(materials, boards, patch, slot-valknut metasurface, coax, port, monitors, mesh, FD solver).").replace(
        "Then start the solver: Simulation -> Start (Time Domain).", "Then start the solver: Simulation -> Start (Frequency Domain)."),
        encoding="ascii")
    rows, f, v = characteristics(rd)
    inb = [r for r in rows if BAND[0] - 1e-6 <= r["f"] <= BAND[1] + 1e-6]
    sel = (f >= BAND[0]) & (f <= BAND[1])
    vmax = float(v[sel].max())
    m2 = v <= 2
    i0 = int(np.argmin(np.abs(f - 2.45)))
    a = b = i0
    while a > 0 and m2[a - 1]:
        a -= 1
    while b < len(f) - 1 and m2[b + 1]:
        b += 1
    m15 = v <= 1.5
    a1 = b1 = i0
    while a1 > 0 and m15[a1 - 1]:
        a1 -= 1
    while b1 < len(f) - 1 and m15[b1 + 1]:
        b1 += 1
    G1, G2 = min(r["g"] for r in inb), max(r["g"] for r in inb)
    E1, E2 = min(r["rad"] for r in inb), max(r["rad"] for r in inb)
    BW1 = min(min(r["bw0"], r["bw90"]) for r in inb)
    BW2 = max(max(r["bw0"], r["bw90"]) for r in inb)
    TILT = max(r["tmax"] for r in inb)
    XA, XB = max(r["x30"] for r in inb), min(r["x30"] for r in inb)
    XW = min(inb, key=lambda r: abs(r["f"] - 2.45))["x30"]
    chars = ["КСВН ≤ %s в %s–%s ГГц; КСВН ≤ 2 в %s–%s ГГц" % (fm(vmax), fm(BAND[0]), fm(BAND[1]), fm(f[a], 2), fm(f[b], 2)),
             "Поляризация линейная (вдоль патча); кросс-поляризация на оси ниже −45 дБ, в конусе ±30° %s…%s дБ" % (fm(XB, 0), fm(XA, 0)),
             "Усиление на оси %s…%s дБи, КПД излучения %s…%s" % (fm(G1, 1), fm(G2, 1), fm(E1, 2), fm(E2, 2)),
             "Ширина луча по −3 дБ %d–%d°" % (BW1, BW2), "Размер %s × %s × %s мм" % (fm(S, 0), fm(S, 0), fm(H, 2))]
    if CPOL:
        cdd = [q for q in cp_data() if BAND[0] - 1e-6 <= q[0] <= BAND[1] + 1e-6]
        chars = ["КСВН ≤ %s в %s–%s ГГц (Wi-Fi 2,4 с запасом)" % (fm(vmax), fm(BAND[0]), fm(BAND[1])),
                 "Правая круговая поляризация: коэф. эллиптичности на оси %s…%s, в конусе ±30° ≥ %s" % (
                     fm(min(q[1] for q in cdd)), fm(max(q[1] for q in cdd)), fm(min(q[2] for q in cdd))),
                 "Усиление (правая КП) на оси %s…%s дБи, КПД излучения %s…%s" % (
                     fm(min(q[3] for q in cdd), 1), fm(max(q[3] for q in cdd), 1), fm(E1, 2), fm(E2, 2)),
                 "Ширина луча по −3 дБ %d–%d°" % (BW1, BW2), "Размер %s × %s × %s мм" % (fm(S, 0), fm(S, 0), fm(H, 2))]
    FIN["_chars"] = chars
    bad = []
    with PdfPages(dd / ("Чертежи_ЕСКД_%s.pdf" % ANT)) as pdf:
        bad += sheet_SB(pdf, dd)
        bad += sheet_gnd(pdf, dd)
        bad += sheet_patch(pdf, dd)
        bad += sheet_spacer(pdf, dd)
        bad += sheet_meta(pdf, dd)
    bad_s = simple_sheet(dd, chars)
    (dd / "README.txt").write_text("\n".join([
        "Чертежи - %s" % NAME, "",
        "ЕСКД (рамка ГОСТ 2.301, А3, основная надпись ГОСТ 2.104 ф.1, шрифт ГОСТ 2.304 тип Б, масштабы по ГОСТ 2.302,",
        "штриховка ГОСТ 2.306: медь - 45°, стеклотекстолит - в клетку; платы по ГОСТ 2.417):",
        "  01_%sСБ_Антенна - сборочный чертёж (разрез через жилу, вид сверху, выносной элемент питания, состав)" % ANT,
        "  02_%s_Плата_земли - плата А (земля снизу)" % CG,
        "  03_%s_Плата_патча - плата Б (патч сверху)" % CP,
        "  04_%s_Прокладка - плата В без меди" % CS,
        "  05_%s_Плата_метаповерхности - плата Г (16 щелевых валькнутов сверху)" % CM,
        "  Чертежи_ЕСКД_%s.pdf - все листы; PNG и DXF каждого листа (мм листа)." % ANT, "",
        "Наглядный чертёж (не ГОСТ): Наглядный_чертёж.pdf, Наглядный_лист1.png.", "",
        "Источник размеров - файлы фотошаблонов 01_Gerber_Rezonit. Графы «Разраб.», «Пров.» и т.д. не заполнены;",
        "код организации МГТУ условный. Соединитель SMA и крепёж показаны упрощённо (покупные изделия).",
        "Масса плат - по плотности FR4 1,85 г/см³; масса антенны не указана (масса SMA неизвестна)."]) + "\n", encoding="utf-8")
    tbl = "\n".join("  %5.2f ГГц   КСВН %4.2f   КУ на оси %4.1f дБи   КПД излуч. %4.2f, полный %4.2f   ДН -3 дБ E/H %3d°/%3d°"
                    "   максимум θ %2d°" % (r["f"], r["vswr"], r["g"], r["rad"], r["tot"], r["bw90"], r["bw0"], r["tmax"])
                    for r in rows).replace(".", ",").replace("КПД излуч,", "КПД излуч.")
    tol_txt = FIN.get("tol_text", "  Допуски в расчёте не оценивались.")
    (OUT / "ПАСПОРТ.txt").write_text("""ПАСПОРТ
%s  -  Антенна микрополосковая 2,45 ГГц на метаповерхности из щелевых валькнутов
Папка: %s

1. Назначение
Приёмо-передающая антенна диапазона 2,4 ГГц (Wi-Fi/ISM 2400-2483,5 МГц с запасом: рабочая полоса %s-%s ГГц), линейная
поляризация, одно коаксиальное питание (SMA). Широкополосность даёт метаповерхность 4x4 из щелевых валькнутов над узким патчем.

2. Характеристики (расчёт CST, частотная область, тетраэдры, мелкая сетка; FR4 Tg135 Резонит eps %s, tg %s)
  КСВН <= %s в %s-%s ГГц; КСВН <= 2 в %s-%s ГГц (%d МГц); КСВН <= 1,5 в %s-%s ГГц.
  Усиление на оси %s...%s дБи, КПД излучения %s...%s в рабочей полосе. Ширина ДН по -3 дБ %d-%d°.
  Кросс-поляризация (Людвиг-3): на оси ниже -45 дБ; в конусе ±30° не выше %s дБ на 2,45 ГГц и %s...%s дБ в рабочей полосе
  (максимум около θ 40-55° вне главных плоскостей и в плоскости H; по-видимому, вклад вертикального штыря питания). Максимум ДН отклонён от оси не более чем на %d° (в сторону штыря питания).
%s

3. Состав (снизу вверх; все платы FR4 Tg135 1,5 мм, %s x %s мм)
  1 (А) %s плата земли - снизу сплошная медь (вырез ⌀4,1 под изолятор SMA), сверху без меди; отверстие под жилу ⌀1,5.
  2 (Б) %s плата патча - сверху патч %s (поперёк) x %s (вдоль поляризации, по y) мм; металлизированное отверстие питания
        ⌀1,5 в точке (0; %s) от центра.
  3 (В) %s прокладка - FR4 без меди, разгрузочное отверстие ⌀4 над штырём (под припой).
  4 (Г) %s плата метаповерхности - сверху %d медных квадратов %s мм (%dx%d, шаг %s мм), в каждом щелями вырезан плетёный
        валькнут (щели ~%s мм, перемычки ~%s мм); снизу без меди. Исполнения -01/-02 (квадрат 14,96/15,20 мм) -
        для компенсации зазоров между платами, выбор по п. 5.
  5 Соединитель SMA: розетка на плату, фланец 12,7 x 12,7 из латуни с золотым покрытием (нержавеющий фланец не паяется), жила ⌀1,27 (не менее 3,5 мм над фланцем), изолятор заподлицо с фланцем.
  6, 7 - 7 винтов М2,5x12 и 7 гаек М2,5 (полиамид). Общая высота пакета %s мм.

4. Сборка
  1) Фланец SMA припаять к земле платы А снизу. 2) Жилу пропустить через платы А и Б, припаять к патчу, срезать жилу заподлицо;
  припой не выше 1,2 мм (входит в разгрузочное отверстие ⌀4 прокладки). 3) Положить прокладку В и плату Г валькнутами вверх, совместив контуры и отверстия (ключ ⌀1,6 - по оправке
  ⌀1,5). 4) Стянуть полиамидными винтами М2,5 с гайками; зазоры между платами не более 0,05 мм (проверить щупом по краю).
  Металлический крепёж не применять.

5. Замечания
%s
  - Крепёжные и ключевое отверстия (±%s мм от центра) и стыки плат пакета (в модели - сплошной FR4 3,0 + 3,0 мм) в модели CST
    не учтены; медь земли в модели - до края платы (в фотошаблонах отступ 0,3 мм).
  - Валькнут имеет симметрию 3-го порядка, поэтому рисунок платы Г не симметричен относительно осей платы - собирать строго по ключу.

6. Файлы
  01_Gerber_Rezonit - фотошаблоны и сверловка (A_GND, B_PATCH, C_SPACER, D_META*), ЗАКАЗ_README.txt.
  02_CST - проект CST 2026 с результатами (S-параметры, ДН; коэффициенты решения для 3D-полей удалены ради объёма -
       поля восстанавливаются повторным запуском решателя, ~40 мин); *_build_CST2024.bas - макрос, строящий модель с нуля в CST 2024.
  03_Чертежи - ЕСКД (%sСБ, %s, %s, %s, %s) и наглядный чертёж.
  04_Характеристики - КСВН и |S11| (с разбросом eps), КУ и КПД по частоте, нормированные ДН (основная и кросс).
""" % (ANT, NAME, fm(BAND[0]), fm(BAND[1]), fm(EPS, 1), fm(TAND, 3), fm(vmax), fm(BAND[0]), fm(BAND[1]), fm(f[a], 3), fm(f[b], 3),
       round(1e3 * (f[b] - f[a])), fm(f[a1], 3), fm(f[b1], 3), fm(G1, 1), fm(G2, 1), fm(E1, 2), fm(E2, 2), BW1, BW2,
       fm(XW, 0), fm(XB, 0), fm(XA, 0), TILT, tbl,
       fm(S, 0), fm(S, 0), CG, CP, fm(Wp), fm(Lp), f2(YF), CS, CM, N * N, fm(SQ), N, N, fm(PITCH), fm(1.075 * KC),
       fm(0.30 * KC), fm(H, 2), tol_txt, fm(CORNER, 0), ANT, CG, CP, CS, CM), encoding="utf-8")
    if CPOL:
        cp_passport(rows, f, v, rd)
    print("\n".join(EP.LOG))
    print("наглядный: наездов", bad_s)
    print("->", OUT)


def cp_data():
    """Круговая поляризация по итоговому прогону: [(f, КЭ на оси, мин. КЭ в конусе 30°, КУ RHCP дБи, КПД изл, полный)]."""
    o, f, s = load_res(FIN["tag"])
    pts = np.array(o["pts"], float)
    on = int(np.where((pts[:, 0] == 0) & (pts[:, 1] == 0))[0][0])
    cone = pts[:, 0] <= 30
    out = []
    for fk in sorted(o["ff"], key=float):
        d = o["ff"][fk]
        Et = np.array(d["Et_re"]) + 1j * np.array(d["Et_im"])
        Ep = np.array(d["Ep_re"]) + 1j * np.array(d["Ep_im"])
        R, L = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
        k = (R - L) / (R + L + 1e-30)
        g_r = 10 * np.log10(d["grz"] * R[on] ** 2 / (R[on] ** 2 + L[on] ** 2))     # доля правой КП в КУ на оси
        out.append((float(fk), float(k[on]), float(k[cone].min()), float(g_r), d["rad"], d["tot"]))
    return out


def cp_passport(rows, f, v, rd):
    import subprocess
    subprocess.run([sys.executable, str(W / "plot_cp.py"), FIN["tag"], str(rd / "КСВН_и_эллиптичность.png")], cwd=str(W),
                   check=True)
    cd_ = cp_data()
    inb = [q for q in cd_ if BAND[0] - 1e-6 <= q[0] <= BAND[1] + 1e-6]
    sel = (f >= BAND[0]) & (f <= BAND[1])
    vmax = float(v[sel].max())
    m2 = v <= 2
    i0 = int(np.argmin(np.abs(f - 2.45)))
    a = b = i0
    while a > 0 and m2[a - 1]:
        a -= 1
    while b < len(f) - 1 and m2[b + 1]:
        b += 1
    bw = {round(r["f"], 3): r for r in rows}
    tbl = "\n".join("  %5.2f ГГц   КСВН %4.2f   КЭ на оси %4.2f   КЭ в конусе ±30° >= %4.2f   КУ (правая КП) %4.1f дБи"
                    "   КПД излуч. %4.2f, полный %4.2f   ДН -3 дБ %3d°/%3d°" % (
                        q[0], float(np.interp(q[0], f, v)), q[1], q[2], q[3], q[4], q[5],
                        bw[round(q[0], 3)]["bw0"], bw[round(q[0], 3)]["bw90"]) for q in cd_).replace(".", ",").replace(
        "КПД излуч,", "КПД излуч.")
    k1, k2 = min(q[1] for q in inb), max(q[1] for q in inb)
    c1 = min(q[2] for q in inb)
    g1, g2 = min(q[3] for q in inb), max(q[3] for q in inb)
    e1, e2 = min(q[4] for q in inb), max(q[4] for q in inb)
    tol_txt = FIN.get("tol_text", "  Допуски в расчёте не оценивались.")
    (OUT / "ПАСПОРТ.txt").write_text("""ПАСПОРТ
%s  -  Антенна микрополосковая 2,45 ГГц с правой круговой поляризацией на метаповерхности из щелевых валькнутов
Папка: %s

1. Назначение
Приёмо-передающая антенна Wi-Fi/ISM 2400-2483,5 МГц (рабочая полоса с запасом %s-%s ГГц), ПРАВАЯ круговая поляризация,
одно коаксиальное питание (SMA), без мостов и делителей. Круговую поляризацию создаёт анизотропная метаповерхность
(валькнуты растянуты по y) над узким патчем, повёрнутым на %g° к осям решётки: метаповерхность работает как
преобразователь линейной поляризации в круговую.

2. Характеристики (расчёт CST, частотная область, тетраэдры, мелкая сетка; FR4 Tg135 Резонит eps %s, tg %s)
  КСВН <= %s в %s-%s ГГц; КСВН <= 2 в %s-%s ГГц.
  Коэффициент эллиптичности (КЭ) на оси %s...%s в %s-%s ГГц (КЭ 0,7 = осевое отношение 3,1 дБ); в конусе ±30° по всем
  азимутам не ниже %s (худшие направления - край конуса поперёк узкого патча, со стороны штыря).
  Усиление по правой КП на оси %s...%s дБи, КПД излучения %s...%s. Поляризация правая (проверено по круговым
  компонентам CST: Spherical circular right/left).
%s

3. Состав (снизу вверх; все платы FR4 Tg135 1,5 мм, %s x %s мм)
  1 (А) %s плата земли - снизу сплошная медь (вырез ⌀4,1 под изолятор SMA), сверху без меди; отверстие под жилу ⌀1,5.
  2 (Б) %s плата патча - сверху патч %s x %s мм, повёрнутый на %g° (вершины - в чертеже); металлизированное отверстие
        питания ⌀1,5 в точке (%s; %s) от центра.
  3 (В) %s прокладка - FR4 без меди, разгрузочное отверстие ⌀4 над штырём (под припой).
  4 (Г) %s плата метаповерхности - сверху %d медных прямоугольников %s x %s мм (%dx%d, шаг %s мм), в каждом щелями
        вырезан плетёный валькнут, растянутый по y; снизу без меди.
  5 Соединитель SMA: розетка на плату, фланец 12,7 x 12,7 из латуни с золотым покрытием, жила ⌀1,27 (не менее 3,5 мм
    над фланцем), изолятор заподлицо с фланцем.
  6, 7 - 7 винтов М2,5x12 и 7 гаек М2,5 (полиамид). Общая высота пакета %s мм.

4. Сборка
  1) Фланец SMA припаять к земле платы А снизу. 2) Жилу пропустить через платы А и Б, припаять к патчу, срезать жилу
  заподлицо; припой не выше 1,2 мм (входит в разгрузочное отверстие ⌀4 прокладки). 3) Положить прокладку В и плату Г
  валькнутами вверх, совместив контуры и отверстия (ключ ⌀1,6 - по оправке ⌀1,5). 4) Стянуть 7 полиамидными винтами М2,5
  с гайками; зазоры между платами не более 0,05 мм. Металлический крепёж не применять.
  ПОВОРОТ ПЛАТЫ Б ИЛИ Г НА 90° МЕНЯЕТ НАПРАВЛЕНИЕ ВРАЩЕНИЯ (левая КП) - собирать строго по ключу.

5. Замечания
%s
  - Крепёжные и ключевое отверстия и стыки плат (в модели - сплошной FR4 3,0 + 3,0 мм) в модели CST не учтены.

6. Файлы
  01_Gerber_Rezonit - фотошаблоны и сверловка (A_GND, B_PATCH, C_SPACER, D_META*), ЗАКАЗ_README.txt.
  02_CST - проект CST 2026 с результатами (S-параметры, ДН; 3D-поля удалены ради объёма); *_build_CST2024.bas - макрос.
  03_Чертежи - ЕСКД (%sСБ, %s, %s, %s, %s) и наглядный чертёж.
  04_Характеристики - КСВН и коэффициент эллиптичности по частоте и углу, КСВН с разбросом eps, КУ и КПД, нормированные ДН.
""" % (ANT, NAME, fm(BAND[0]), fm(BAND[1]), PA, fm(EPS, 1), fm(TAND, 3), fm(vmax), fm(BAND[0]), fm(BAND[1]), fm(f[a], 3),
       fm(f[b], 3), fm(k1), fm(k2), fm(BAND[0]), fm(BAND[1]), fm(c1), fm(g1, 1), fm(g2, 1), fm(e1), fm(e2), tbl,
       fm(S, 0), fm(S, 0), CG, CP, fm(Wp), fm(Lp), PA, f2(FX), f2(YF), CS, CM, N * N, fm(SQ), fm(SQY), N, N, fm(PITCH),
       fm(H, 2), tol_txt, ANT, CG, CP, CS, CM), encoding="utf-8")
    FIN["_cp"] = dict(k1=k1, k2=k2, c1=c1, g1=g1, g2=g2)


if __name__ == "__main__":
    main()
