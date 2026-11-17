# -*- coding: utf-8 -*-
"""01_Gerber_Rezonit пакета Вивальди L (вариант 20): файлы фотошаблонов RS-274X (верх, низ, контур), README платы,
ЗАКАЗ_README.txt, preview.png (рисуется обратным чтением файлов); DXF 1:1 платы в 03_Чертежи (слои OUTLINE, TOP, BOTTOM).
Обратная проверка: разбор записанных Gerber независимым парсером (C:\\WORK\\prod\\viv24\\gerber_check.py), площади и
габариты против геометрии модели (geom20) -> review\\gerber_check.txt.
  python make_gerber.py   (Python 3.12 с shapely/ezdxf/matplotlib)"""
import sys
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Polygon as MPoly
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, r"C:\WORK\viv20\pkg")
sys.path.insert(0, r"C:\WORK\gostlib")
import geom20 as g                                   # noqa: E402
import libpath                                       # noqa: E402

sys.path.insert(0, r"C:\WORK\prod\viv24")
import gerber_check as gc                            # noqa: E402  (только функции разбора, файл не меняется)

NAME = "Вивальди_экспоненциальная_FR4_160x223_1.20-1.78ГГц_1.5ГГц"
PKG = libpath.pkg_dir(NAME)
BOARD = "ANT_VIV20"
REV = Path(r"C:\WORK\viv20\pkg\review")
REV.mkdir(exist_ok=True)
DG = PKG / "01_Gerber_Rezonit"
GD = DG / BOARD
GD.mkdir(parents=True, exist_ok=True)


def c(v, n=2):
    s = ("%." + str(n) + "f") % v
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace(".", ",")


TOP = g.to_board(g.top_poly())
BOT = g.to_board(g.bot_poly(fab=True))
BOT_MODEL = g.to_board(g.bot_poly(fab=False))
OUTL = [(0.0, 0.0), (g.B, 0.0), (g.B, g.LB), (0.0, g.LB)]


def gcoord(v):
    return "%d" % round(v * 1e6)


def gerber(path, func, dark=(), outline=None):
    L = ["G04 Vivaldi L-band printed antenna (variant 20), board %.3f x %.3f mm, %s*" % (g.B, g.LB, func),
         "G04 origin = lower left board corner, view from Top side, units mm*",
         "%FSLAX46Y46*%", "%MOMM*%", "%%TF.FileFunction,%s*%%" % func, "%TF.Part,Single*%", "%ADD10C,0.100000*%", "G01*"]
    if dark:
        L.append("%LPD*%")
        for poly in dark:
            L += ["G36*", "X%sY%sD02*" % (gcoord(poly[0][0]), gcoord(poly[0][1]))]
            L += ["X%sY%sD01*" % (gcoord(x), gcoord(y)) for x, y in list(poly[1:]) + [poly[0]]]
            L.append("G37*")
    if outline:
        L += ["%LPD*%", "D10*", "X%sY%sD02*" % (gcoord(outline[0][0]), gcoord(outline[0][1]))]
        L += ["X%sY%sD01*" % (gcoord(x), gcoord(y)) for x, y in outline[1:] + outline[:1]]
    L.append("M02*")
    path.write_text("\n".join(L) + "\n", encoding="ascii")


gerber(GD / (BOARD + "_Top.gtl"), "Copper,L1,Top", [TOP])
gerber(GD / (BOARD + "_Bot.gbl"), "Copper,L2,Bot", [BOT])
gerber(GD / (BOARD + "_Contour.gko"), "Profile,NP", outline=OUTL)

# ------------------------------------------------------------------ обратное чтение и сверка
rt, _ = gc.parse_gerber(GD / (BOARD + "_Top.gtl"))
rb, _ = gc.parse_gerber(GD / (BOARD + "_Bot.gbl"))
_, op = gc.parse_gerber(GD / (BOARD + "_Contour.gko"))
ol = np.array([p for p, _ in op])
rep = []
rep.append("Обратное чтение файлов фотошаблонов %s (парсер C:\\WORK\\prod\\viv24\\gerber_check.py)" % BOARD)
rep.append("Контур: X %.3f...%.3f, Y %.3f...%.3f, точек %d, замкнут: %s" % (ol[:, 0].min(), ol[:, 0].max(), ol[:, 1].min(),
           ol[:, 1].max(), len(ol), bool(np.allclose(ol[0], ol[-1]))))
res = {}
for nm, regs, ref in (("Top", rt, TOP), ("Bot", rb, BOT)):
    A = sum(gc.area(r) for p, r in regs if p == "D")
    allp = np.vstack([np.array(r) for _, r in regs])
    inside = bool((allp[:, 0] >= -1e-9).all() and (allp[:, 0] <= g.B + 1e-6).all() and (allp[:, 1] >= -1e-9).all()
                  and (allp[:, 1] <= g.LB + 1e-6).all())
    closed = all(np.allclose(r[0], r[-1]) for _, r in regs)
    dmax = max(float(np.abs(np.array(r[:-1]) - np.array(ref)).max()) for _, r in regs)
    res[nm] = A
    rep.append("%s: регионов %d, площадь меди %.3f мм2 (геометрия пакета %.3f), замкнуты: %s, внутри контура: %s, "
               "габарит X %.3f...%.3f Y %.3f...%.3f, макс. отличие вершин от геометрии %.1e мм"
               % (nm, len(regs), A, abs(g.area(ref)), closed, inside, allp[:, 0].min(), allp[:, 0].max(),
                  allp[:, 1].min(), allp[:, 1].max(), dmax))
rep.append("Нижний слой модели (без заполнения стыка линии и шлейфа) %.3f мм2, заполнение стыка +%.3f мм2"
           % (abs(g.area(BOT_MODEL)), abs(g.area(BOT)) - abs(g.area(BOT_MODEL))))
(REV / "gerber_check.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
print("\n".join(rep))

# ------------------------------------------------------------------ preview.png (из прочитанных файлов)
fmt = FuncFormatter(lambda v, p=None: ("%g" % v).replace(".", ","))
fig, axs = plt.subplots(1, 2, figsize=(11, 8.2), dpi=110)
for ax, (nm, regs, col, ttl) in zip(axs, (("Top", rt, "#c8792e", "Верхний слой %s_Top.gtl\n(медь с раскрывом, щелью и резонатором)" % BOARD),
                                         ("Bot", rb, "#1f5fbf", "Нижний слой %s_Bot.gbl, вид сверху\n(полосковая линия, цепь, шлейф)" % BOARD))):
    ax.add_patch(MPoly(ol, closed=True, fc="#e3edd3", ec="k", lw=0.8))
    for p, r in regs:
        ax.add_patch(MPoly(r, closed=True, fc=col if p == "D" else "white", ec="none"))
    ax.set_aspect("equal")
    ax.set_xlim(-5, g.B + 5)
    ax.set_ylim(-5, g.LB + 5)
    ax.set_title(ttl, fontsize=10)
    ax.set_xlabel("X, мм")
    ax.set_ylabel("Y, мм")
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    ax.grid(alpha=0.25)
fig.suptitle("Плата %s, FR4 (диэлектрик 1,5 мм), %s × %s мм (рисунок построен из файлов фотошаблонов)" % (BOARD, c(g.B), c(g.LB, 3)),
             fontsize=11)
fig.tight_layout()
fig.savefig(DG / "preview.png")
fig.savefig(REV / "gerber_preview.png")
plt.close(fig)

# ------------------------------------------------------------------ DXF 1:1 (03_Чертежи)
d3 = PKG / "03_Чертежи"
d3.mkdir(exist_ok=True)
doc = ezdxf.new("R2010")
doc.header["$INSUNITS"] = 4
for lay, col in (("OUTLINE", 7), ("TOP", 30), ("BOTTOM", 5)):
    doc.layers.add(lay, color=col)
msp = doc.modelspace()
for lay, poly in (("OUTLINE", OUTL), ("TOP", TOP), ("BOTTOM", BOT)):
    msp.add_lwpolyline(poly, close=True, dxfattribs={"layer": lay})
doc.saveas(str(d3 / (BOARD + ".dxf")))

# ------------------------------------------------------------------ README платы и заказа
SLOT = g.S
T_TOT = g.H + 2 * g.TCU
MAT = ("Материал FR4 (Tg 135): толщина диэлектрика 1,5 мм, фольга 35 мкм с двух сторон (общая толщина около %s мм),\n"
       "2 слоя. Так в модели CST (eps 4,5, tg 0,022). Если у завода номинал 1,5 мм означает толщину с фольгой,\n"
       "диэлектрик будет около 1,43 мм. Влияние на K_стU расчётом не проверялось (чувствительность не считалась).\n"
       "Отверстий нет (файла сверловки нет, металлизация не нужна). БЕЗ паяльной маски, без маркировки,\n"
       "покрытие открытой меди HASL (горячее лужение) или иммерсионное золото.\n" % c(T_TOT))
README_BOARD = (
    "Плата антенны Вивальди L-диапазона (вариант 20), экспоненциальный раскрыв, 1 шт. на антенну.\n" + MAT +
    "Размер %s x %s мм, контур платы - файл %s_Contour.gko (фрезеровка).\n"
    "Координаты в мм, начало - левый нижний угол платы, вид со стороны верхнего слоя (оба слоя).\n"
    "В модели CST начало - середина нижнего торца (ось щели): X_Gerber = x + %s, Y_Gerber = y.\n\n"
    "%s_Top.gtl  - верхний слой: сплошная медь с вырезом раскрыва. Экспоненциальный раскрыв от Y = %s до\n"
    "                  верхнего торца (ширина на торце %s мм), щелевая линия шириной %s мм, круглый резонатор\n"
    "                  диаметром %s мм с центром X = %s, Y = %s.\n"
    "%s_Bot.gbl  - нижний слой: полосковая линия 50 Ом ширины %s мм от нижнего торца (X = %s),\n"
    "                  двухсекционная согласующая цепь (%s x %s и %s x %s мм), поворот со срезом 45 град,\n"
    "                  переход под щелью на высоте Y = %s и радиальный шлейф R %s мм, угол %s град.\n"
    "%s_Contour.gko - контур платы.\n\n"
    "Медь верхнего слоя выходит на все четыре кромки платы, медь линии нижнего слоя выходит на нижний торец\n"
    "(Y = 0, вход). Так построена модель CST. При заказе указать «медь до края, фрезеровка контура по меди».\n"
    "Если завод требует отступ меди от кромки, отвод 0,25 мм по боковым и верхней кромкам по оценке не влияет\n"
    "на работу антенны, но расчётом не проверялся. У нижнего торца в зоне разъёма отвод не делать.\n\n"
    "Минимальный зазор в топологии %s мм (щелевая линия верхнего слоя), минимальная ширина меди %s мм (линия).\n"
    "У верхней кромки (X около 5,86 и 154,14) кромка раскрыва подходит к краю платы под углом около 15 град:\n"
    "там острый клин без меди (вырез), медь рядом широкая (5,86 мм у края). При травлении и фрезеровке кончик\n"
    "клина скруглится или медь на острие может отслоиться, на работу антенны это почти не влияет.\n"
    "Кромки раскрыва - ломаная из %d точек экспоненты (как в модели CST), отклонение от экспоненты по нормали\n"
    "около %s мм. Резонатор - окружность, в файле многоугольник из %d сторон (отклонение менее 0,001 мм).\n\n"
    "Стык линии и радиального шлейфа заполнен медью: линия продлена от X = %s мм (конец линии в исходной\n"
    "модели, где со шлейфом её соединяла перемычка %s мм, такую не вытравить) на %s мм до пересечения с кромками\n"
    "шлейфа (добавлено %s мм2 меди, 0,4 %% площади нижнего слоя). Это официальная геометрия изделия: итоговый\n"
    "проект CST пакета построен так же (шаг истории fill stub joint), K_стU пересчитан, см. ПАСПОРТ.txt.\n"
    "Файлы совпадают с итоговой моделью CST: площадь меди нижнего слоя по файлу %s мм2, по объёму тела\n"
    "ant:Line %s мм2.\n"
    % (c(g.B), c(g.LB, 3), BOARD, c(g.B / 2, 0), BOARD, c(g.Y0, 0), c(g.WA), c(SLOT), c(2 * g.RC), c(g.B / 2, 0), c(g.YC),
       BOARD, c(g.W), c(g.XL + g.B / 2, 0), c(g.W2), c(g.L2), c(g.W1), c(g.L1), c(g.YX), c(g.RS), c(g.AST, 1),
       BOARD, c(SLOT), c(g.W), g.N_TAPER, c(g.taper_dev()[1], 2), g.N_CIRC,
       c(g.XE + g.B / 2), c(g.NECK_W, 3), c(g.D_NECK, 3), c(abs(g.area(BOT)) - abs(g.area(BOT_MODEL))),
       c(abs(g.area(BOT)), 3), c(14.936395 / g.TCU, 3)))
(GD / "README.txt").write_text(README_BOARD, encoding="utf-8")

ORDER = (
    "Антенна Вивальди L-диапазона (вариант 20), одна плата %s x %s мм.\n"
    "Файлы фотошаблонов RS-274X, мм. Одна плата (папка %s), 2 слоя, отверстий нет.\n\n"
    "Ключ заказа в Резоните: FR4 Tg135, толщина диэлектрика 1,5 мм, фольга 35 мкм с двух сторон (общая толщина\n"
    "около 1,57 мм), 2 слоя, без отверстий и металлизации,\n"
    "без маски, без маркировки, HASL или иммерсионное золото. Количество - по потребности (1 плата на антенну).\n"
    "Минимальный зазор в топологии %s мм, минимальная ширина меди %s мм (стандартный класс точности).\n\n"
    "ВАЖНО 1. Медь верхнего слоя выходит на все кромки платы, линия нижнего слоя выходит на нижний торец (вход).\n"
    "Указать при заказе «медь до края, фрезеровка контура по меди». Подробно - README.txt в папке платы.\n\n"
    "ВАЖНО 2. Паяльная маска НЕ заказывается: маска сдвигает настройку, в модели её нет.\n"
    "Защита меди - HASL или иммерсионное золото.\n\n"
    "ВАЖНО 3. Стык полосковой линии и радиального шлейфа заполнен медью (в исходной модели там была перемычка\n"
    "%s мм, её не изготовить). Итоговая модель CST пакета пересчитана с заполненным стыком: K_стU в полосе\n"
    "1312,5-1687,5 МГц не более 1,385, K_стU <= 1,7 в 1202-1781 МГц. Файлы совпадают с этой моделью.\n\n"
    "ВАЖНО 4. В модели диэлектрик 1,5 мм, eps 4,5, tg 0,022. Если фактический FR4 отличается (толщина с фольгой\n"
    "1,5 мм, eps 4,2-4,7), настройка сместится; насколько - не считалось. Первую партию сделать 2-3 платы и\n"
    "измерить K_стU.\n\n"
    "Разъём (покупной, в заказ плат не входит) - ПАСПОРТ.txt, раздел 5.\n"
    % (c(g.B), c(g.LB, 3), BOARD, c(SLOT), c(g.W), c(g.NECK_W, 3)))
(DG / "ЗАКАЗ_README.txt").write_text(ORDER, encoding="utf-8")
print("ok", DG)
