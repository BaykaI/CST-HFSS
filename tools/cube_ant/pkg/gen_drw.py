# -*- coding: utf-8 -*-
r"""Чертежи пакета антенны B8 + B3 на грани металлического ящика (семейство cube_ant, блок номеров 561-579).

Запуск (PYTHONIOENCODING=utf-8):
    "C:\Program Files\CST Studio Suite 2026\Python\python.exe" -B gen_drw.py <тег> <папка пакета>
Результат: <папка пакета>\03_Чертежи\
    Чертежи_ЕСКД_МГТУ.464656.561.pdf  все листы ЕСКД (eskd.py: рамка ГОСТ 2.301, надпись ГОСТ 2.104, check() = 0);
    ЕСКД_NN_<обозначение>_<лист>.png/.dxf  каждый лист отдельно (DXF в мм листа: слои CONTOUR, TEXT, HOLES);
    Плата_*_1к1.dxf, Прокладка_1к1.dxf  контур, медь и отверстия 1:1 (начало координат в центре платы);
    Наглядный_чертёж.pdf + Наглядный_лист1.png, Наглядный_лист2.png  наглядный комплект (simple.py);
    README.txt.
Вся геометрия антенны - из runs\<тег>\metrics.json (ключ params, формат C:\WORK\cube_ant\README_lib.md): листы меди
sheets/cu с группами и вырезами, платы slabs, штыри pins, питание feed/hf/r_f. Добавки производства, которых нет в
модели (отверстия под штыри, длины штырей, втулки, гнездо под жилу кабеля, кабель, прокладка), вычисляются из params по
правилам раздела «Правила производства» ниже и перечислены в README.txt как требующие проверки расчётом.
Повторный запуск на другом теге того же строения (3 платы, штыри шляпы, перемычки, штыри диска, штырь питания на
островок) даёт полный комплект без правок; при другом строении генератор останавливается с понятной ошибкой.
Параметры оформления (раздел «Правила производства»): допуски плат по классу точности (PCB_CLASS, CU_TOL, GAP_TOL,
HOLE_TOL), ряд толщин FR4 изготовителя (FR4_SERIES), материал, допуски и параллельность втулок (SL_MAT, SL_TOL,
SL_PAR), оснастка для паспорта (TOOL, tooling). Выносные элементы плат ставятся на лист 1, если помещаются в масштабе
не мельче 4:1, иначе на лист 2 формата А4; второй лист сборочного чертежа на А4, если помещается; пояснений на вторых
листах нет (ГОСТ 2.316). Номера позиций на разрезе раскладывает layout_positions (наименьшее число пересечений).
Реальный стек под нижней платой (params.film, pkg\set_film.py): если расчёт задал нижнюю плату и прокладку одним
эквивалентным слоем (merged), чертежи берут из film толщину платы t_board и прокладки t (уровни сборки те же, что в
модели), прокладка в составе, на разрезе и на своём чертеже с толщиной и ε плёнки, в ТТ сборочного чертежа прокладка
клеится или прижимается без воздушной прослойки. Без film как раньше: плата t_p, прокладка толщиной зазора g_air.
У плат с кольцевыми зазорами в ТТ запрет маски и влагозащитного лака над зазорами и в кольце 1 мм вокруг них.
Исполнение на покупных стойках (в params сводка "_fs", серия FS_, pkg\stands.py): зазоры между платами задают стойки
М3 мама-мама из полиамида (длины стоек равны зазорам модели), стойки крепятся винтами М3 сверху, втулок и калибров
зазоров нет. Обозначения нового исполнения (ST.DES_FS), позиции POS_FS (прокладка - деталь поз. 8, стойки, винты и
кабель - прочие изделия без обозначений), отверстия ⌀3,2 под винты в платах шляпы и диска (неметаллизированные, медь
шляпы отступает от них на ST.CLR_NPTH), штыри и перемычки - отрезки латунной проволоки (MAT_WIRE, диаметр по
материалу справочный), штырь питания без гнезда, жила кабеля паяется к нему сбоку внахлёст на длине FEED_LAP.
Разрез А-А в этом исполнении идёт по диагонали до угла платы шляпы и показывает обе стойки с винтами.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E                                              # noqa: E402
import simple as SP                                           # noqa: E402
import matplotlib                                             # noqa: E402
import matplotlib.pyplot as plt                               # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages           # noqa: E402
from matplotlib.patches import Circle, PathPatch, Polygon, Rectangle   # noqa: E402
from matplotlib.path import Path as MPath                     # noqa: E402

matplotlib.rcParams["hatch.linewidth"] = 0.6

RUNS = Path(r"C:\WORK\cube_ant\runs")
HERE = Path(__file__).resolve().parent
SYS_PY = str(Path.home() / "AppData" / "Local" / "Programs" / "Python" / "Python312" / "python.exe")
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import set_film as SF                                         # noqa: E402  реальный стек под нижней платой (params.film)
import trimdata as TD                                         # noqa: E402  допуски подтрава, плата под подрезку (файлы)
import stands as ST                                           # noqa: E402  исполнение на покупных стойках (params._fs)

# ============================================================================================ правила производства
T_CU = 0.018            # фольга 18 мкм на всех платах (в модели медь 0,035; зазоры между медью и FR4 берутся из модели)
PROT = 0.5              # выступание конца штыря над медью платы, на которую он паяется сверху, мм
HOLE_ADD = 0.2          # неметаллизированное отверстие под штырь: ⌀ штыря + 0,2 с округлением вверх до 0,05
PIN_D_TOL = 0.02        # допуск диаметра точёных штырей (ТЕХНОЛОГИЧНОСТЬ.md 10.2.5)
PIN_L_TOL = 0.1
# ---- платы: класс точности 4 по ГОСТ Р 53429-2009 (стандарт изготовителя). Это допуски изготовления, электрическое
# окно уже (подтрав 0,02 мм уже выводит B3 за норму, расчёты допусков в runs): годность по K_стU решают измерение и
# подрезка платы шляпы под подрезку (README и паспорт пишут это по файлам расчётов, pkg\trimdata.py).
PCB_CLASS = 4
CU_TOL = 0.03           # размеры проводящего рисунка (табл. 3, без покрытия; иммерсионное олово около 1 мкм наносится
                        # после травления и рисунок не меняет): диаметры колец, островков, окон, диска
GAP_TOL = max(0.02, CU_TOL)   # ширина кольцевых зазоров: обе кромки травятся вместе, отклонение как у рисунка,
                              # не меньше ±0,02 (точнее изготовитель не держит)
HOLE_TOL = ((1.0, 0.05), (1e9, 0.10))   # ⌀ неметаллизированных отверстий (табл. 1, класс 4): до 1,0 включ., свыше 1,0
# ряд стеклотекстолита FR4 Tg150 изготовителя (Резонит, перечни материалов на 28.11.2026): диэлектрик, допуск,
# суммарная толщина с фольгой 18 мкм с двух сторон. 0,710 и 0,764 есть только в перечне материалов многослойных плат
# (в перечне одно- и двусторонних плат толщина 0,8 только у Tg135 с допуском ±0,1), при заказе согласовать.
FR4_SERIES = ((0.200, 0.025, 0.236), (0.300, 0.038, 0.336), (0.500, 0.050, 0.536), (0.710, 0.075, 0.746),
              (0.764, 0.075, 0.800), (1.164, 0.075, 1.200))
FR4_ML_ONLY = (0.710, 0.764)
# ---- втулки-проставки
SL_OD_MIN = 4.0         # наружный ⌀ втулки-проставки
SL_OD_TOL = 0.15
SL_BORE_ADD = 0.1       # внутренний ⌀ втулки = ⌀ штыря + 0,1 (+0,1)
SL_CB_ADD = 1.4         # расточка втулки под галтель пайки у основания штыря: ⌀ штыря + 1,4
SL_CB_H = 0.8           # глубина расточки
# материал втулок: ползучесть и тепловое расширение меньше, чем у фторопласта-4 (ТЕХНОЛОГИЧНОСТЬ.md 10.2.7 допускает
# PTFE, PEEK, PPS). eps и tand на 1-2 ГГц - справочные значения, это вход для расчётной модели (втулок в ней нет).
SL_MAT = dict(name="Полиэфирэфиркетон PEEK", short="PEEK", text="полиэфирэфиркетон PEEK", gen="полиэфирэфиркетона PEEK",
              eps=3.2, tand=0.004, rho=1.31e-3, color=("#e8d9ae", "#7d6a3a"))
SL_TOL = {"sl_hat": 0.05, "sl_disk": 0.05}      # допуск длины по обычному точению пластмасс (около IT11)
SL_PAR = {"sl_hat": 0.03, "sl_disk": 0.03}      # параллельность торцов (подрезка обоих торцов с одной установки)
CAB = dict(od=2.5, diel=1.52, core=0.51, braid=1.98)  # кабель 50 Ом типа RG-316 (условно)
CAB_HOLE = 2.7          # отверстие под кабель в нижней плате (оболочка ⌀2,5 + 0,2)
CUP_D, CUP_H = 0.7, 2.5  # гнездо под жилу кабеля в нижнем торце штыря питания
FILM_HOLE_MAX = 10.0    # отверстие прокладки под кабель (не открывает торцы штырей)
# ТТ плат с кольцевыми зазорами: диэлектрик маски или лака в зазоре 0,3 мм меняет ёмкость перемычек и ввода на величину
# окна допуска (беспристрастная проверка этапа FD, замечание 6), поэтому над зазорами и в кольце MASK_KEEP вокруг них
# ни маски, ни лака. Текст общий для чертежей, README и сверки сборщика.
MASK_KEEP = 1.0
MASK_TT = ("Паяльную маску и влагозащитный лак над кольцевыми зазорами по вид%s %s и в кольце шириной " + "%s" % (
    ("%g" % MASK_KEEP).replace(".", ",")) + " мм вокруг каждого зазора (по обе стороны от его кромок) не наносить.")
# То же в ТТ сборочного чертежа и на наглядном листе 1 (беспристрастная проверка пакета 29.11, замечание 6): лакируют
# обычно собранную антенну, поэтому запрет нужен и там, а не только в ТТ плат.
SB_MASK_TT = ("Маску и влагозащитный лак над кольцевыми зазорами плат поз. %s и в кольце " + "%s" % (
    ("%g" % MASK_KEEP).replace(".", ",")) + " мм вокруг них не наносить, в том числе при лакировке собранной "
    "антенны.")                          # дописывается в пункт ТТ о мостиках припоя (место на листе 1 СБ)
# ТТ сборочного чертежа при реальном стеке (params.film): воздух под нижней платой возвращает в полосу B3 собственный
# резонанс меди земли над гранью ящика (ОТЧЁТ_FD.md, разд. 6.3). По расчёту допуска воздух 0,05 мм оставляет K_стU в
# норме, но снимает КПД на нижнем краю B3, поэтому прилегание проверяется щупом FILM_GAUGE (тоньше этого воздуха).
FILM_GAUGE = 0.03
FILM_TT = ("Прокладку поз. 10 приклеить к грани ящика и плату поз. 1 к прокладке или прижать их по всей площади. "
           "Воздушная прослойка не допускается: щуп " + "%s" % (("%g" % FILM_GAUGE).replace(".", ",")) +
           " мм по периметру платы поз. 1 под плату и под прокладку не проходит.")
FILM_TT_STOPS = ("Прокладку поз. 10 не клеить. До монтажа проверить низ платы поз. 1 после пайки на поверочной плите: "
                 "щуп 0,05 мм не проходит. Плату с прокладкой установить в рамку и прижать колпаком по МЧ. "
                 "После прижима щуп %s мм по периметру под плату и под прокладку не проходит."
                 % str(FILM_GAUGE).replace(".", ","))
FILM_BRAND = {0.025: "Kapton 100HN", 0.05: "Kapton 200HN", 0.075: "Kapton 300HN", 0.1: "Kapton 400HN",
              0.125: "Kapton 500HN"}  # полиимидная плёнка по толщине (для ТТ прокладки «типа ...»)
OUT_TOL = 0.2           # контур плат ±0,2
RHO = dict(fr4=1.85e-3, cu=8.9e-3, brass=8.5e-3, pi=1.42e-3)   # г/мм³
# ---- оснастка сборки (в паспорт): плоская опора, шаблоны вертикальности штырей, калибры зазоров между платами
TOOL = dict(plate_mat="алюминиевый сплав Д16Т", plate_t=10.0, plate_add=40.0, plate_flat=0.02, plate_hole=8.0,
            tmpl_mat="стеклотекстолит СТЭФ", tmpl_t=1.5, tmpl_add=20.0, tmpl_clear=0.05, tmpl_free=0.5,
            gauge_mat="сталь ШХ15", gauge_std="ГОСТ 14810-69")

DES = dict(ST.DES_PEEK)               # исполнение на втулках PEEK (устарело); на стойках ST.DES_FS
TITLE = {"bot": "Плата нижняя", "hat": "Плата шляпы", "disk": "Плата диска", "pin_hat": "Штырь шляпы",
         "pin_disk": "Штырь диска", "jump": "Перемычка", "feed": "Штырь питания", "sl_hat": "Втулка шляпы",
         "sl_disk": "Втулка диска", "film": "Прокладка"}
POS_PEEK = {"bot": 1, "hat": 2, "disk": 3, "pin_hat": 4, "pin_disk": 5, "jump": 6, "feed": 7, "sl_hat": 8,
            "sl_disk": 9, "film": 10, "cable": 11, "solder": 12}
# исполнение на покупных стойках: детали 1-8 (прокладка - деталь), прочие изделия 9-12, материалы 13 (ГОСТ 2.106)
POS_FS = {"bot": 1, "hat": 2, "disk": 3, "pin_hat": 4, "pin_disk": 5, "jump": 6, "feed": 7, "film": 8, "st_hat": 9,
          "st_disk": 10, "screw": 11, "cable": 12, "solder": 13}
POS = dict(POS_PEEK)                  # позиции текущего расчёта: build_geometry ставит POS_FS для исполнения на стойках
MAT_BRASS = "Латунь Л63 ГОСТ 15527-2004"
# ---- исполнение на покупных стойках: штыри и перемычки - отрезки латунной проволоки по ГОСТ 1066-90 (тянутая,
# круглая, нормальной точности, твёрдая), диаметр обеспечивает материал (на чертеже справочный); штырь питания без
# гнезда, жила кабеля паяется к его нижнему концу сбоку внахлёст на длине FEED_LAP (правило производства, в модели
# порт у основания штыря, как раньше)
MAT_WIRE = "Проволока ДКРНТ %s Л63 ГОСТ 1066-90"
FEED_LAP = 2.5
STAND_C = ("#f3ead0", "#7a6a3a")      # полиамид стоек и винтов на наглядных листах
WARN = []


def set_exec(fs):
    """Позиции состава для исполнения: на стойках (fs) или на втулках. POS - общий словарь модуля, его читают листы,
    ТТ, таблица состава и README; генератор обслуживает один расчёт за запуск."""
    POS.clear()
    POS.update(POS_FS if fs else POS_PEEK)


def pos_for(P):
    """Позиции состава для params P без построения геометрии (сборщик, паспорт)."""
    return dict(POS_FS if ST.on(P) else POS_PEEK)


def film_tt_for(P):
    """Пункт ТТ сборочного чертежа о прилегании прокладки с позициями исполнения P."""
    pos = pos_for(P)
    if ST.stops_on(P):                 # прижим колпаком с упорами: прокладка не клеится, её держит рамка
        return FILM_TT_STOPS.replace("поз. 10", "поз. %d" % pos["film"])
    return FILM_TT.replace("поз. 10", "поз. %d" % pos["film"]) if ST.on(P) else FILM_TT


def wire_mat(d):
    return MAT_WIRE % fm(d)


class GeoError(Exception):
    pass


def warn(s):
    WARN.append(s)
    print("  ВНИМАНИЕ:", s)


# ============================================================================================ форматирование
def fm(x, nd=3):
    """Число с десятичной запятой, до nd знаков, без хвостовых нулей."""
    s = ("%.*f" % (nd, float(x))).rstrip("0").rstrip(".")
    return ("0" if s in ("-0", "", "-") else s).replace(".", ",")


def kg(g):
    k = g / 1000.0
    if k <= 0:
        return ""
    nd = max(2, 1 - int(math.floor(math.log10(k))))
    return ("%.*f" % (nd, k)).rstrip("0").rstrip(".").replace(".", ",")


def r01(x):
    return round(float(x) * 10.0) / 10.0


def hole_d(d):
    return math.ceil((float(d) + HOLE_ADD) / 0.05 - 1e-6) * 0.05


def hole_tol(d):
    """Предельное отклонение ⌀ неметаллизированного отверстия по классу точности (HOLE_TOL)."""
    for lim, tol in HOLE_TOL:
        if float(d) <= lim + 1e-9:
            return tol
    return HOLE_TOL[-1][1]


def fr4(t):
    """Материал платы с диэлектриком t по ряду FR4_SERIES: dict(d, tol, total, ml) или None, если толщины в ряду нет."""
    for d, tol, tot in FR4_SERIES:
        if abs(d - float(t)) < 0.006:
            return dict(d=d, tol=tol, total=tot, ml=any(abs(d - x) < 1e-6 for x in FR4_ML_ONLY))
    return None


def fr4_text(t, short=False):
    """Одна форма записи материала для всех плат: толщина с фольгой по ряду изготовителя и диэлектрик с допуском.
    short=True - графа «Материал» основной надписи."""
    s = fr4(t)
    if s is None:
        if short:
            return "Стеклотекстолит FR4 Tg150, %s мм" % fm(t)
        return ("Основание из стеклотекстолита фольгированного FR4 Tg150 с диэлектриком %s мм и фольгой медной 18 мкм "
                "(толщины нет в ряду изготовителя, согласовать)." % fm(t))
    if short:
        return "Стеклотекстолит FR4 Tg150, %s мм" % fm(s["total"])
    return ("Основание из стеклотекстолита фольгированного с двух сторон FR4 Tg150 толщиной %s мм с фольгой медной "
            "18 мкм (диэлектрик %s±%s мм), фольга нижней стороны стравливается полностью." % (
                fm(s["total"]), fm(s["d"]), fm(s["tol"])))


def film_mat(p, short=False):
    """Материал прокладки: «Плёнка полиимидная, 0,1 мм» (графа «Материал») или «плёнка полиимидная 0,1 мм»."""
    t_ = p["t"] if p["t"] > 1e-9 else 0.1
    mat = str(p.get("mat") or SF.MAT)
    adj = "полиимидная" if mat == SF.MAT else None
    if short:
        return ("Плёнка %s, %s мм" % (adj, fm(t_))) if adj else ("Плёнка (%s), %s мм" % (mat, fm(t_)))
    return ("плёнка %s %s мм" % (adj, fm(t_))) if adj else ("плёнка (%s) %s мм" % (mat, fm(t_)))


def width_digit(w):
    for lim, dg in ((20, 1), (30, 2), (50, 3), (80, 4), (125, 5), (200, 6)):
        if w <= lim + 1e-9:
            return dg
    return 7


# ============================================================================================ геометрия из params
class Shape:
    """Примитив cubelib: rect [x1, x2, y1, y2], circ [xc, yc, r(, ri)], poly [[x, y]...], path + w."""

    def __init__(self, it):
        self.cut = bool(it.get("cut"))
        if "rect" in it:
            x1, x2, y1, y2 = map(float, it["rect"])
            self.kind = "rect"
            self.x1, self.x2, self.y1, self.y2 = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
        elif "circ" in it:
            c = list(map(float, it["circ"]))
            self.kind = "circ"
            self.xc, self.yc, self.r = c[:3]
            self.ri = c[3] if len(c) > 3 else 0.0
        elif "poly" in it:
            self.kind = "poly"
            self.pts = [tuple(map(float, p)) for p in it["poly"]]
        elif "path" in it:
            self.kind = "path"
            self.pts = [tuple(map(float, p)) for p in it["path"]]
            self.w = float(it["w"])
        else:
            raise GeoError("непонятный примитив %s" % it)

    def inside(self, x, y):
        if self.kind == "rect":
            return self.x1 - 1e-9 <= x <= self.x2 + 1e-9 and self.y1 - 1e-9 <= y <= self.y2 + 1e-9
        if self.kind == "circ":
            d = math.hypot(x - self.xc, y - self.yc)
            return self.ri - 1e-9 <= d <= self.r + 1e-9
        if self.kind == "poly":
            return MPath(self.pts + [self.pts[0]]).contains_point((x, y))
        for (ax, ay), (bx, by) in zip(self.pts[:-1], self.pts[1:]):
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy
            t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / L2))
            if math.hypot(x - ax - t * dx, y - ay - t * dy) <= self.w / 2 + 1e-9:
                return True
        return False

    def loops(self, n=180):
        """[(точки, внешний?)]: прямоугольник, окружность (и внутренняя окружность кольца), многоугольник."""
        if self.kind == "rect":
            return [([(self.x1, self.y1), (self.x2, self.y1), (self.x2, self.y2), (self.x1, self.y2)], True)]
        if self.kind == "circ":
            a = np.linspace(0, 2 * np.pi, n, endpoint=False)
            out = [([(self.xc + self.r * math.cos(t), self.yc + self.r * math.sin(t)) for t in a], True)]
            if self.ri > 0:
                out.append(([(self.xc + self.ri * math.cos(t), self.yc + self.ri * math.sin(t)) for t in a], False))
            return out
        if self.kind == "poly":
            return [(list(self.pts), True)]
        out = []
        for (ax, ay), (bx, by) in zip(self.pts[:-1], self.pts[1:]):
            L = math.hypot(bx - ax, by - ay) or 1.0
            ux, uy = (bx - ax) / L, (by - ay) / L
            nx, ny = -uy * self.w / 2, ux * self.w / 2
            ex, ey = ux * self.w / 2, uy * self.w / 2
            out.append(([(ax - ex + nx, ay - ey + ny), (ax - ex - nx, ay - ey - ny), (bx + ex - nx, by + ey - ny),
                         (bx + ex + nx, by + ey + ny)], True))
        return out

    def area(self):
        if self.kind == "rect":
            return (self.x2 - self.x1) * (self.y2 - self.y1)
        if self.kind == "circ":
            return math.pi * (self.r ** 2 - self.ri ** 2)
        return sum(abs(loop_area(L)) for L, _ in self.loops())

    def bbox(self):
        pts = [p for L, _ in self.loops() for p in L]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        return min(xs), min(ys), max(xs), max(ys)


def loop_area(L):
    return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(L, L[1:] + L[:1]))


class Group:
    """Группа меди: объединение примитивов без cut минус примитивы с cut (как в cubelib)."""

    def __init__(self, name, items, t_def=0.035):
        self.name = name
        self.h = float(items[0].get("h", 0.0))
        self.t = float(items[0].get("t", t_def))     # без своего t у листа медь модели t_cu (как в cubelib)
        sh = [Shape(it) for it in items]
        self.pos = [s for s in sh if not s.cut]
        self.neg = [s for s in sh if s.cut]
        if not self.pos:
            raise GeoError("группа меди %s без медных примитивов" % name)

    def inside(self, x, y):
        return any(s.inside(x, y) for s in self.pos) and not any(s.inside(x, y) for s in self.neg)

    def area(self):
        a = sum(s.area() for s in self.pos)
        for s in self.neg:
            bx = s.bbox()
            cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
            if any(p.inside(cx, cy) for p in self.pos):
                a -= s.area()
        return a

    def windows(self):
        """Круглые окна (вырезы) группы: [(xc, yc, r)]."""
        return [(s.xc, s.yc, s.r) for s in self.neg if s.kind == "circ" and s.ri == 0]


class Board:
    def __init__(self, key, h0, t, rect):
        self.key, self.h0, self.t = key, float(h0), float(t)
        self.h1 = self.h0 + self.t
        self.x1, self.x2, self.y1, self.y2 = rect
        self.groups, self.holes = [], []
        self.main = None

    @property
    def w(self):
        return self.x2 - self.x1

    @property
    def hgt(self):
        return self.y2 - self.y1

    @property
    def cx(self):
        return (self.x1 + self.x2) / 2

    @property
    def cy(self):
        return (self.y1 + self.y2) / 2

    def group_at(self, x, y):
        for g in self.groups:
            if g.inside(x, y):
                return g
        return None

    def s_edge(self, u):
        """Расстояние от центра модели (0, 0) до кромки платы по направлению u."""
        best = 1e9
        for comp, lo, hi in ((u[0], self.x1, self.x2), (u[1], self.y1, self.y2)):
            if abs(comp) > 1e-12:
                best = min(best, (hi if comp > 0 else lo) / comp)
        return best


class Hole:
    def __init__(self, x, y, dpin, role, solder, d=None):
        self.x, self.y, self.dpin, self.role, self.solder = x, y, dpin, role, solder
        self.d = hole_d(dpin) if d is None else d
        self.n = 0


def group_items(items, default, t_def=0.035):
    G = {}
    for it in items:
        G.setdefault(it.get("g", default), []).append(it)
    return [Group(name, L, t_def) for name, L in G.items()]


def build_geometry(m):
    P = m["params"]
    tcu_m = float(P.get("t_cu", 0.035))
    STI = ST.info(P)                      # исполнение на покупных стойках (params._fs) или None
    if STI and STI["problems"]:
        raise GeoError("исполнение на стойках не сходится с моделью: %s" % "; ".join(STI["problems"]))
    set_exec(bool(STI))
    Pc, cu_win = ST.pcb_params(P) if STI else (P, None)   # медь изделия: окна под винты шире на отступ от отверстия
    FI = SF.info(P)                       # реальный стек (params.film): в модели плата и прокладка одним слоем t_p
    if FI and FI.get("problems"):
        raise GeoError("описание плёнки params.film не сходится с моделью: %s" % "; ".join(FI["problems"]))
    if FI:                                # изготавливаются плата t_board на прокладке t, верх платы на той же высоте
        tp, gair = FI["t_board"], FI["t"]
    else:
        tp, gair = float(P["t_p"]), float(P["g_air"])
    Lp, Wp = float(P["Lp"]), float(P["Wp"])
    xp, yp = float(P.get("xp", 0.0)), float(P.get("yp", 0.0))
    if not P.get("board", 1):
        raise GeoError("в расчёте нет нижней платы (board = 0)")
    if P.get("vstrips"):
        raise GeoError("в расчёте есть вертикальные полосы vstrips: генератор их не поддерживает")
    bot = Board("bot", -tp, tp, (xp - Lp / 2, xp + Lp / 2, yp - Wp / 2, yp + Wp / 2))
    slabs = [s for _, s in ST.board_slabs(P)]     # платы: slabs без role (стойки и головки винтов не платы)
    if len(slabs) != 2:
        raise GeoError("ожидались 2 платы над нижней (шляпы и диска), в slabs %d" % len(slabs))
    bs = []
    for key, s in zip(("hat", "disk"), slabs):
        sh = Shape(s)
        if sh.kind != "rect":
            raise GeoError("плата %s не прямоугольная" % key)
        bs.append(Board(key, s["h"], s.get("t", 1.5), (sh.x1, sh.x2, sh.y1, sh.y2)))
    hat, disk = bs
    boards = [bot, hat, disk]
    for g in group_items(P.get("cu", []), "gnd"):
        g.h = 0.0
        g.t = tcu_m
        bot.groups.append(g)
    for g in group_items(Pc.get("sheets", []), "s", tcu_m):
        b = [b for b in boards if abs(b.h1 - g.h) < 0.02]
        if not b:
            raise GeoError("лист меди %s на высоте %.3f не лежит на плате" % (g.name, g.h))
        b[0].groups.append(g)
    for b in boards:
        if not b.groups:
            raise GeoError("на плате %s нет меди" % b.key)
        b.main = max(b.groups, key=lambda g: g.area())

    def b_top(h):
        for b in boards:
            if abs(b.h1 - h) < 0.02:
                return b
        return None

    def b_start(h):
        for b in boards:
            if abs(b.h1 - h) < 0.02 or abs(b.h0 - h) < 0.02:
                return b
        return None

    pins = []
    for p in P.get("pins", []):
        x, y, h1, h2 = float(p["x"]), float(p["y"]), float(p["h1"]), float(p["h2"])
        r = float(p.get("r", 0.5))
        if str(p.get("mat", "PEC")) not in ("PEC", "Cu", "Al"):
            continue
        b0, b1 = b_start(h1), b_top(h2)
        if b0 is None or b1 is None:
            raise GeoError("штырь (%.3f; %.3f) h %.3f...%.3f не начинается и не кончается на плате" % (x, y, h1, h2))
        g = b1.group_at(x, y)
        if g is None:
            raise GeoError("верх штыря (%.3f; %.3f) не попадает в медь платы %s" % (x, y, b1.key))
        if (b0.key, b1.key) == ("bot", "hat"):
            role = "pin_hat" if g is b1.main else "jump"
        elif (b0.key, b1.key) == ("hat", "disk") and g is b1.main:
            role = "pin_disk"
        else:
            raise GeoError("штырь (%.3f; %.3f) от %s до %s (группа %s): такое строение генератор не знает"
                           % (x, y, b0.key, b1.key, g.name))
        if b0.key == "bot" and bot.group_at(x, y) is None:
            raise GeoError("низ штыря (%.3f; %.3f) не на меди нижней платы" % (x, y))
        pins.append(dict(x=x, y=y, r=r, d=2 * r, role=role, b0=b0.key, b1=b1.key, group=g.name))
    feed = str(P.get("feed", "pin"))
    if feed not in ("pin", "coax"):
        raise GeoError("питание %s: генератор знает только штырь питания (pin, coax)" % feed)
    xf, yf, hf, rf = float(P["xf"]), float(P["yf"]), float(P["hf"]), float(P["r_f"])
    gport = float(P.get("g_port", 0.5))
    bf = b_top(hf)
    if bf is not disk:
        raise GeoError("штырь питания кончается не на плате диска")
    gf = disk.group_at(xf, yf)
    if gf is None or gf is disk.main:
        raise GeoError("штырь питания должен кончаться на островке платы диска")
    if bot.group_at(xf, yf) is None:
        raise GeoError("под штырём питания нет меди нижней платы")
    roles = {pp["role"] for pp in pins}
    for need in ("pin_hat", "jump", "pin_disk"):
        if need not in roles:
            raise GeoError("в расчёте нет штырей роли %s" % need)

    # ---------------------------------------------------------------------------- отверстия
    for pp in pins:
        if pp["role"] in ("pin_hat", "jump"):
            bot.holes.append(Hole(pp["x"], pp["y"], pp["d"], pp["role"], True))
            hat.holes.append(Hole(pp["x"], pp["y"], pp["d"], pp["role"], True))
        else:
            hat.holes.append(Hole(pp["x"], pp["y"], pp["d"], pp["role"], True))
            disk.holes.append(Hole(pp["x"], pp["y"], pp["d"], pp["role"], True))
    hat.holes.append(Hole(xf, yf, 2 * rf, "feed", False))
    disk.holes.append(Hole(xf, yf, 2 * rf, "feed", True))
    bot.holes.append(Hole(xf, yf, CAB["od"], "cable", True, d=CAB_HOLE))
    if STI:                               # винты стоек: отверстия в верхней плате каждого уровня, в нижней плате нет
        for key, B in (("hat", hat), ("disk", disk)):
            for (x, y) in STI["levels"][key]["xy"]:
                B.holes.append(Hole(x, y, ST.SCREW["d"], "screw", False, d=ST.DRILL))
    order = {"feed": 0, "cable": 0, "jump": 1, "pin_disk": 2, "pin_hat": 3, "screw": 4}
    for b in boards:
        b.holes.sort(key=lambda h: (order[h.role], round(math.atan2(h.y, h.x) % (2 * math.pi), 4)))
        for i, h in enumerate(b.holes, 1):
            h.n = i

    # ---------------------------------------------------------------------------- проверки меди у отверстий
    for b in boards:
        for h in b.holes:
            g0 = b.group_at(h.x, h.y)
            ring = [(h.x + (h.d / 2 + 0.15) * math.cos(a), h.y + (h.d / 2 + 0.15) * math.sin(a))
                    for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
            if h.role == "screw":         # медь не ближе ST.CLR_NPTH к краю отверстия (у платы диска меди рядом нет)
                rr_ = h.d / 2 + ST.CLR_NPTH - 0.005
                clr = [(h.x + rr_ * math.cos(a), h.y + rr_ * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 72,
                                                                                            endpoint=False)]
                if g0 is not None or any(b.group_at(*q) is not None for q in clr):
                    raise GeoError("отверстие под винт ⌀%s платы %s в (%s; %s): медь ближе %s мм к краю" % (
                        fm(h.d), b.key, fm(h.x), fm(h.y), fm(ST.CLR_NPTH)))
                continue
            if h.solder:
                if g0 is None or any(b.group_at(*q) is not g0 for q in ring):
                    raise GeoError("отверстие ⌀%s (%s) платы %s: нет медного пояска 0,15 мм под пайку"
                                   % (fm(h.d), h.role, b.key))
            else:
                clr = [(h.x + (h.dpin / 2 + 0.3) * math.cos(a), h.y + (h.dpin / 2 + 0.3) * math.sin(a))
                       for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
                if g0 is not None or any(b.group_at(*q) is not None for q in clr):
                    raise GeoError("штырь питания проходит плату %s ближе 0,3 мм к меди" % b.key)

    # ---------------------------------------------------------------------------- уровни (z от грани ящика)
    hat_cu_t = hat.main.t
    g1 = hat.h0 - tcu_m                      # от верха меди нижней платы до низа платы шляпы (как в модели)
    g2 = disk.h0 - (hat.h1 + hat_cu_t)       # от верха меди шляпы до низа платы диска
    if g1 <= 1 or g2 <= 1:
        raise GeoError("зазоры между платами меньше 1 мм")
    Z = dict(film0=0.0, film1=gair, zb0=gair, zb1=gair + tp)
    Z["zbc"] = Z["zb1"] + T_CU
    Z["zh0"] = Z["zbc"] + g1
    Z["zh1"] = Z["zh0"] + hat.t
    Z["zhc"] = Z["zh1"] + T_CU
    Z["zd0"] = Z["zhc"] + g2
    Z["zd1"] = Z["zd0"] + disk.t
    Z["zdc"] = Z["zd1"] + T_CU
    Z["feed0"] = Z["zbc"] + gport
    Z["g1"], Z["g2"], Z["gport"] = g1, g2, gport
    for b, z0 in ((bot, Z["zb0"]), (hat, Z["zh0"]), (disk, Z["zd0"])):
        b.z0, b.z1, b.zc = z0, z0 + b.t, z0 + b.t + T_CU

    # ---------------------------------------------------------------------------- детали
    parts = {}

    def uniq(role):
        L = [pp for pp in pins if pp["role"] == role]
        ds = sorted({round(pp["d"], 4) for pp in L})
        if len(ds) != 1:
            raise GeoError("у штырей %s разные диаметры %s: нужны исполнения" % (role, ds))
        return L, ds[0]

    for role, z0, ztop in (("pin_hat", Z["zb0"], Z["zhc"]), ("jump", Z["zb0"], Z["zhc"]),
                           ("pin_disk", Z["zh0"], Z["zdc"])):
        L, d = uniq(role)
        parts[role] = dict(key=role, n=len(L), d=d, L=r01(ztop + PROT - z0), z0=z0, xy=[(pp["x"], pp["y"]) for pp in L])
    parts["feed"] = dict(key="feed", n=1, d=2 * rf, z0=Z["feed0"], L=r01(Z["zdc"] + PROT - Z["feed0"]),
                         xy=[(xf, yf)], cup=None if STI else (CUP_D, CUP_H), lap=FEED_LAP if STI else None)
    if STI:                               # покупные стойки и винты (длины стоек равны зазорам модели, сверено в ST.info)
        sc = STI["screw"]
        polys = {}
        for s in P.get("slabs") or []:
            if s.get("role") in ("st_hat", "st_disk"):
                c = ST._center(s["poly"])
                polys[(s["role"], round(c[0], 4), round(c[1], 4))] = [(float(x) - c[0], float(y) - c[1])
                                                                      for x, y in s["poly"]]
        for key, lk, z0, gap in (("st_hat", "hat", Z["zbc"], g1), ("st_disk", "disk", Z["zhc"], g2)):
            lv = STI["levels"][lk]
            if abs(lv["L"] - gap) > 1e-6:
                raise GeoError("стойка %s длиной %s не равна зазору %s" % (lk, lv["L"], gap))
            parts[key] = dict(key=key, lvl=lk, n=lv["n"], L=lv["L"], s=lv["s"], R=lv["R"], z0=z0, xy=lv["xy"],
                              example=lv["example"], poly={xy: polys.get((key, round(xy[0], 4), round(xy[1], 4)))
                                                           for xy in lv["xy"]},
                              engage=lv["engage"], tip_gap=lv["tip_gap"], plate=lv["plate"],
                              head_z=(Z["zhc"] if lk == "hat" else Z["zd1"]))
        parts["screw"] = dict(key="screw", n=sc["n"], L=sc["L"], d=sc["d"], head_d=sc["head_d"], head_k=sc["head_k"],
                              std=sc["std"], xy=STI["levels"]["hat"]["xy"] + STI["levels"]["disk"]["xy"])
    sleeves = () if STI else (("sl_hat", "pin_hat", Z["zbc"], g1), ("sl_disk", "pin_disk", Z["zhc"], g2))
    for key, pk, z0, ln in sleeves:
        d = parts[pk]["d"]
        od = max(SL_OD_MIN, math.ceil((d + 2.5) * 2 - 1e-6) / 2)
        parts[key] = dict(key=key, n=parts[pk]["n"], pin=pk, bore=math.ceil((d + SL_BORE_ADD) / 0.05 - 1e-6) * 0.05, od=od,
                          cb=round(d + SL_CB_ADD, 1), cbh=SL_CB_H, L=round(ln, 2), z0=z0, xy=parts[pk]["xy"])
    # прокладка: отверстие под кабель не открывает торцы штырей в нижней плате
    dmin = min(math.hypot(h.x - xf, h.y - yf) - h.d / 2 for h in bot.holes if h.role != "cable")
    fh = min(FILM_HOLE_MAX, math.floor((dmin - 1.0) * 2 / 0.5) * 0.5)
    if fh < CAB["od"] + 1.0:
        raise GeoError("прокладке негде отверстие под кабель")
    parts["film"] = dict(key="film", n=1, rect=(bot.x1, bot.x2, bot.y1, bot.y2), hole=(xf, yf, fh), t=gair,
                         mat=(FI or {}).get("mat", SF.MAT), eps=(FI or {}).get("eps"), tand=(FI or {}).get("tand"))
    if gair <= 1e-9:
        warn("в модели нет зазора под нижней платой и нет описания плёнки params.film: прокладка поз. 10 без "
             "толщины (если плата и плёнка посчитаны одним слоем, описать стек утилитой set_film.py)")
    # массы, г
    for b in boards:
        vol = b.w * b.hgt * b.t - sum(math.pi * h.d ** 2 / 4 * b.t for h in b.holes)
        cu = sum(g.area() for g in b.groups) - sum(math.pi * h.d ** 2 / 4 for h in b.holes if b.group_at(h.x, h.y))
        b.mass = vol * RHO["fr4"] + cu * T_CU * RHO["cu"]
    for k in ("pin_hat", "jump", "pin_disk", "feed"):
        p = parts[k]
        p["mass"] = math.pi * p["d"] ** 2 / 4 * p["L"] * RHO["brass"] - (
            math.pi * CUP_D ** 2 / 4 * CUP_H * RHO["brass"] if k == "feed" and p.get("cup") else 0)
    for k in [s_[0] for s_ in sleeves]:
        p = parts[k]
        p["mass"] = math.pi / 4 * ((p["od"] ** 2 - p["bore"] ** 2) * p["L"] - (p["cb"] ** 2 - p["bore"] ** 2) * p["cbh"]) \
            * SL_MAT["rho"]
    if STI:                               # стойки (шестигранник под ключ s, резьба М3 под сверло 2,5) и винты, полиамид
        for k in ("st_hat", "st_disk"):
            p = parts[k]
            p["mass"] = (math.sqrt(3) / 2 * p["s"] ** 2 - math.pi / 4 * 2.5 ** 2) * p["L"] * ST.RHO_PA
        p = parts["screw"]
        p["mass"] = math.pi / 4 * (p["d"] ** 2 * p["L"] + p["head_d"] ** 2 * p["head_k"]) * ST.RHO_PA
    for b in boards:
        if fr4(b.t) is None:
            warn("плата %s: диэлектрика %s мм нет в ряду FR4 изготовителя" % (b.key, fm(b.t)))
    f = parts["film"]
    f["mass"] = ((f["rect"][1] - f["rect"][0]) * (f["rect"][3] - f["rect"][2]) - math.pi * fh ** 2 / 4) * gair * RHO["pi"]

    # ---------------------------------------------------------------------------- проверки посадки втулок на медь
    for key, b in [(s_[0], {"sl_hat": bot, "sl_disk": hat}[s_[0]]) for s_ in sleeves]:
        p = parts[key]
        for (x, y) in p["xy"]:
            g0 = b.group_at(x, y)
            ring = [(x + (p["od"] / 2 + 0.1) * math.cos(a), y + (p["od"] / 2 + 0.1) * math.sin(a))
                    for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)]
            if any(b.group_at(*q) is not g0 for q in ring):
                warn("втулка ⌀%s у штыря (%s; %s) опирается не на сплошную медь платы %s"
                     % (fm(p["od"]), fm(x), fm(y), b.key))
    # ---------------------------------------------------------------------------- посадка стоек на медь, место у штырей
    for key, b in ((("st_hat", bot), ("st_disk", hat)) if STI else ()):
        p = parts[key]
        for (x, y) in p["xy"]:
            poly = p["poly"].get((x, y)) or []
            g0 = b.group_at(x, y)
            if g0 is None or g0 is not b.main or any(b.group_at(x + u, y + v) is not g0 for u, v in poly):
                raise GeoError("стойка в (%s; %s) опирается не на сплошную медь платы %s" % (fm(x), fm(y), b.key))
            for h in b.holes:                 # торец стойки не на отверстиях и не на пайках штырей
                dd = math.hypot(h.x - x, h.y - y) - p["R"] - h.d / 2
                if dd < 1.0:
                    raise GeoError("стойка в (%s; %s) ближе 1 мм к отверстию %s платы %s" % (fm(x), fm(y), h.role, b.key))
            for pp in pins:                   # штыри, которые паяются сверху на эту плату (галтель у основания)
                if b.key in (pp["b0"], pp["b1"]):
                    dd = math.hypot(pp["x"] - x, pp["y"] - y) - p["R"] - pp["r"]
                    if dd < 1.0:
                        warn("стойка в (%s; %s) ближе %s мм к штырю (%s; %s): галтель пайки может зайти под торец" % (
                            fm(x), fm(y), fm(dd, 2), fm(pp["x"]), fm(pp["y"])))
    # прокладка и отверстие грани
    dh = float(P.get("d_h", 20.0))
    if math.hypot(xf, yf) + CAB["od"] / 2 > dh / 2 - 0.3:
        raise GeoError("кабель не проходит в отверстие грани ⌀%s" % fm(dh))

    # ---------------------------------------------------------------------------- обозначения
    des = {}
    for k, v in (ST.des_table(P) if STI else DES).items():
        if k in ("cap", "skirt", "collar"):
            des[k] = v
            continue
        if k in ("bot", "hat", "disk"):
            b = {"bot": bot, "hat": hat, "disk": disk}[k]
            v = v % width_digit(min(b.w, b.hgt))
        des[k] = v
    rg_ = ST.reg(P, STI)
    fixed = {"bot": "МГТУ.758755.%d" % rg_[0], "hat": "МГТУ.758755.%d" % rg_[1], "disk": "МГТУ.758754.%d" % rg_[2]}
    for k, v in fixed.items():
        if des[k] != v:
            warn("обозначение %s по ширине платы стало %s (в задании %s)" % (TITLE[k], des[k], v))
    G = dict(m=m, P=P, boards=boards, bot=bot, hat=hat, disk=disk, pins=pins, Z=Z, parts=parts, des=des,
             feed=dict(x=xf, y=yf, r=rf, d=2 * rf, kind=feed), box=dict(a=float(P.get("a_cube", 300)),
                                                                         tw=float(P.get("t_w", 2.0)), dh=dh),
             tp=tp, gair=gair, H=Z["zdc"], film=FI, tp_model=float(P["t_p"]), gair_model=float(P["g_air"]),
             tcu_model=tcu_m, st=STI, cu_win=cu_win)
    return G


def tooling(G):
    """Оснастка сборки с размерами (в паспорт): плоская опора, шаблоны вертикальности штырей, калибры зазоров.
    Размеры от плат, штырей и втулок этого расчёта и правил TOOL."""
    bot, hat = G["bot"], G["hat"]
    pa, T_ = G["parts"], TOOL
    out = dict(plate=dict(mat=T_["plate_mat"], a=bot.w + T_["plate_add"], b=bot.hgt + T_["plate_add"],
                          t=T_["plate_t"], flat=T_["plate_flat"], hole=T_["plate_hole"],
                          hx=G["feed"]["x"] - bot.cx, hy=G["feed"]["y"] - bot.cy))
    tm = []
    for B, roles in ((bot, ("pin_hat", "jump")), (hat, ("pin_disk",))):
        L = min(pa[r]["L"] for r in roles)
        h0 = L - T_["tmpl_free"] - T_["tmpl_t"]               # низ шаблона над опорой: штырь выходит над ним на tmpl_free
        tm.append(dict(board=B.key, mat=T_["tmpl_mat"], t=T_["tmpl_t"], a=B.w + T_["tmpl_add"], b=B.hgt + T_["tmpl_add"],
                       holes=[(pa[r]["d"] + T_["tmpl_clear"], pa[r]["n"], r) for r in roles], h0=round(h0, 1),
                       clear=round(h0 - (B.t + T_CU), 1)))
    gg = [dict(key=k_, gap=pa[k_]["L"], go=pa[k_]["L"] - SL_TOL[k_], nogo=pa[k_]["L"] + SL_TOL[k_])
          for k_ in ("sl_hat", "sl_disk") if k_ in pa]     # на стойках калибров нет: зазоры задают покупные стойки
    out.update(templates=tm, gauges=gg, gauge_mat=T_["gauge_mat"], gauge_std=T_["gauge_std"])
    return out


# ============================================================================================ помощники ЕСКД
class T:
    """Модель (x, y) -> лист: (ox + k·x, oy + k·y)."""

    def __init__(self, ox, oy, k):
        self.ox, self.oy, self.k = ox, oy, k

    def __call__(self, x, y):
        return (self.ox + self.k * x, self.oy + self.k * y)


def outline(sh, pts, lw=E.LW_MAIN, track=True):
    for p, q in zip(pts, pts[1:] + pts[:1]):
        sh.line(p, q, lw, track=track)


def orient(L, ccw=True):
    L = [tuple(map(float, p)) for p in L]
    return L if (loop_area(L) > 0) == ccw else L[::-1]


def copper_group(sh, tr, g, hatch="////", lw=E.LW_MAIN):
    """Медь группы штриховкой (вырезы пустые) и контуры основной линией."""
    verts, codes = [], []
    for s, sign in [(s, True) for s in g.pos] + [(s, False) for s in g.neg]:
        for L, outer in s.loops():
            L = orient(L, outer == sign)
            Pp = [tr(*p) for p in L]
            verts += Pp + [Pp[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(Pp) - 1) + [MPath.CLOSEPOLY]
    sh.ax.add_patch(PathPatch(MPath(verts, codes), fc="none", ec="k", lw=0, hatch=hatch, zorder=1))
    for s in g.pos + g.neg:
        if s.kind == "circ":
            sh.circle(tr(s.xc, s.yc), s.r * tr.k, lw)
            if s.ri > 0:
                sh.circle(tr(s.xc, s.yc), s.ri * tr.k, lw)
        else:
            for L, _ in s.loops():
                outline(sh, [tr(*p) for p in L], lw)


def hole(sh, c, r, cross=True, lw=E.LW_MAIN):
    sh.ax.add_patch(Circle(c, r, fc="white", ec="none", lw=0, zorder=1))
    sh.circle(c, r, lw)
    if cross:
        e = min(2.0, max(1.0, r * 0.6))
        sh.line((c[0] - r - e, c[1]), (c[0] + r + e, c[1]), E.LW_THIN, ls=E.LS_CENTER, track=False)
        sh.line((c[0], c[1] - r - e), (c[0], c[1] + r + e), E.LW_THIN, ls=E.LS_CENTER, track=False)


def posn(sh, tip, shelf, n, right=True, size=E.S50):
    """Номер позиции ГОСТ 2.109: выноска с точкой, полка, номер над полкой."""
    sh.line(tip, shelf, E.LW_THIN)
    sh.ax.add_patch(Circle(tip, 0.6, fc="k", ec="k", lw=0, zorder=5))
    w = E.cw(size) * len(str(n)) + 3
    x2 = shelf[0] + (w if right else -w)
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.9, str(n), va="bottom", size=size)


def note(sh, tip, shelf, s, right=True, size=E.S35, arrow=True, dot=False):
    sh.line(tip, shelf, E.LW_THIN)
    if dot:
        sh.ax.add_patch(Circle(tip, 0.45, fc="k", ec="k", lw=0, zorder=5))
    elif arrow:
        sh.arrow(tuple(tip), np.array(tip) - np.array(shelf), L=2.5, Wd=0.8)
    w = E.cw(size) * len(s) + 2
    x2 = shelf[0] + (w if right else -w)
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.8, s, va="bottom", size=size)
    return (min(shelf[0], x2), shelf[1], max(shelf[0], x2))


def hd(sh, p, q, y, s, size=E.S35, tpos=0.5, tol=None):
    hi, lo = max(p[1], q[1]), min(p[1], q[1])
    off = y - hi if y >= hi else y - lo
    sh.dim(p, q, off if abs(off) > 1e-6 else 1e-3, s, "h", tpos=tpos, size=size, tol=tol)


def vd(sh, p, q, x, s, size=E.S35, tpos=0.5, tol=None):
    hi, lo = max(p[0], q[0]), min(p[0], q[0])
    off = x - hi if x >= hi else x - lo
    sh.dim(p, q, off if abs(off) > 1e-6 else 1e-3, s, "v", tpos=tpos, size=size, tol=tol)


def axis(sh, p, q):
    sh.line(p, q, E.LW_THIN, ls=E.LS_CENTER, track=False)


def wavy_pts(p, q, amp=0.6, per=7.0):
    p, q = np.asarray(p, float), np.asarray(q, float)
    L = float(np.linalg.norm(q - p))
    n = max(6, int(L / 0.4))
    t = np.linspace(0, 1, n + 1)
    d = (q - p) / max(L, 1e-9)
    nr = np.array([-d[1], d[0]])
    return p + np.outer(t * L, d) + np.outer(amp * np.sin(2 * np.pi * t * L / per), nr)


def wavy(sh, p, q, amp=0.6, per=7.0):
    a = wavy_pts(p, q, amp, per)
    sh.ax.plot(a[:, 0], a[:, 1], color="k", lw=E.LW_THIN * E.PT, zorder=6)


def mark(sh):
    return (len(sh.ax.lines), len(sh.ax.patches), len(sh.segs))


def _clip_seg(p, q, x0, y0, x1, y1):
    (px, py), (qx, qy) = p, q
    dx, dy = qx - px, qy - py
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, px - x0), (dx, x1 - px), (-dy, py - y0), (dy, y1 - py)):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
            continue
        r = qq / pp
        if pp < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return None
    return ((px + t0 * dx, py + t0 * dy), (px + t1 * dx, py + t1 * dy))


def clip_frame(sh, m0, x0, y0, w, h, amp=0.6):
    """Граница выносного элемента волнистой линией; всё нарисованное после m0 обрезается."""
    corners = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    edges = [wavy_pts(corners[i], corners[(i + 1) % 4], amp) for i in range(4)]
    path = MPath(np.vstack(edges))
    for art in sh.ax.lines[m0[0]:] + sh.ax.patches[m0[1]:]:
        art.set_clip_path(path, sh.ax.transData)
    out = sh.segs[:m0[2]]
    for p, q in sh.segs[m0[2]:]:
        c = _clip_seg(p, q, x0 + amp, y0 + amp, x0 + w - amp, y0 + h - amp)
        if c:
            out.append(c)
    sh.segs = out
    for e in edges:
        sh.ax.plot(e[:, 0], e[:, 1], color="k", lw=E.LW_THIN * E.PT, zorder=6)


def dmark(sh, c, r, letter, pos, right=True):
    """Выносной элемент на основном изображении: тонкая окружность, выноска, буква над полкой."""
    sh.circle(c, r, E.LW_THIN, track=False)
    d = np.array(pos, float) - np.array(c, float)
    d /= max(np.linalg.norm(d), 1e-9)
    p0 = (c[0] + d[0] * r, c[1] + d[1] * r)
    sh.line(p0, pos, E.LW_THIN)
    x2 = pos[0] + (7 if right else -7)
    sh.line(pos, (x2, pos[1]), E.LW_THIN)
    sh.text((pos[0] + x2) / 2, pos[1] + 0.8, letter, va="bottom", size=E.S50)


# ---------------------------------------------------------------------------- поиск свободного места на листе
def tbox(x, y, s, size=E.S35, ha="center", va="center", pad=0.5):
    w = E.cw(size) * len(s)
    h = 3.5 * size * 1.25
    x0 = x - w / 2 if ha == "center" else (x if ha == "left" else x - w)
    y0 = y - h / 2 if va == "center" else (y if va == "bottom" else y - h)
    return (x0 - pad, y0 - pad, x0 + w + pad, y0 + h + pad)


def box_hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def seg_hits_box(sh, box, extra=()):
    for p, q in list(sh.segs) + list(extra):
        if _clip_seg(p, q, *box):
            return True
    return False


def free(sh, box, boxes, extra=(), field=None):
    if field is not None and not (field[0] <= box[0] and box[2] <= field[2] and field[1] <= box[1]
                                  and box[3] <= field[3]):
        return False
    if any(box_hit(box, b) for b in boxes):
        return False
    return not seg_hits_box(sh, box, extra)


def seg_cross_boxes(p, q, boxes):
    return any(_clip_seg(p, q, *b) for b in boxes)


# ============================================================================================ комплект листов
class Pkg:
    def __init__(self, out3, code_main):
        self.dir = out3
        self.code = code_main
        self.pdf_name = "Чертежи_ЕСКД_%s.pdf" % code_main
        self.pdf = PdfPages(out3 / self.pdf_name)
        self.sheets, self.bad, self.n = [], {}, 0

    def add(self, sh, code, title, fmt, scale, sheet_no="1", sheets="1", kind=""):
        self.n += 1
        bad = sh.check()
        stem = ("ЕСКД_%02d_%s_%s" % (self.n, code, kind)).replace(" ", "_")
        if bad:
            self.bad[stem] = bad
        for t in sh.texts:                         # штриховку под надписями прерывают (ГОСТ 2.306)
            t.set_bbox(dict(boxstyle="square,pad=0.08", fc="white", ec="none"))
            t.set_zorder(7)
        sh.to_dxf(self.dir / (stem + ".dxf"))
        sh.save(self.pdf, self.dir / (stem + ".png"), dpi=110)
        self.sheets.append((stem, code, title, fmt, scale, sheet_no, sheets))
        print("  %-62s check: %s" % (stem, "0" if not bad else "%d: %s" % (len(bad), "; ".join(bad[:8]))))
        return bad

    def close(self):
        self.pdf.close()
        return sum(len(v) for v in self.bad.values())


# ============================================================================================ листы плат
DETAIL_LETTERS = "ВГДЕЖИКЛМН"
DET_MARGIN = 0.8                             # медь вокруг окна на выносном элементе платы, мм модели
FCF_POS = ["pos", "⌀0,2(M)", "А", "Б"]
FIELD = (22.0, 8.0, 413.0, 290.0)            # поле листа A3 для поиска мест (рамка 20/5/5/5)
KEEP26 = (20.0, 276.0, 92.0, 292.0)          # графа 26 с запасом


def fcf_w(cells):
    w = 0.0
    for c in cells:
        if c in ("flat", "par", "perp", "pos", "round", "conc", "sym"):
            w += 7.0
        else:
            mm = c.endswith("(M)")
            s = c[:-3] if mm else c
            w += E.cw(E.S25) * len(s) + 3 + (4 if mm else 0)
    return w


def board_feats(B):
    """Окна в главной меди с островками и отверстиями внутри: одинаковые собираются в один выносной элемент."""
    out = []
    for (x, y, r) in B.main.windows():
        isl = None
        for g in B.groups:
            if g is B.main:
                continue
            for s in g.pos:
                if s.kind == "circ" and math.hypot(s.xc - x, s.yc - y) < 1e-3:
                    isl = s.r
        hn = [h for h in B.holes if math.hypot(h.x - x, h.y - y) < 1e-3]
        key = (round(r, 4), round(isl or 0, 4), round(hn[0].d if hn else 0, 4))
        for c in out:
            if c["key"] == key:
                c["xy"].append((x, y))
                c["holes"] += hn
                break
        else:
            out.append(dict(key=key, r=r, isl=isl, hd=hn[0].d if hn else None, xy=[(x, y)], holes=list(hn)))
    for i, c in enumerate(out):
        c["letter"] = DETAIL_LETTERS[i]
    return out


def copper_margin(B):
    """Отступ прямоугольной главной меди от кромок платы (одинаковый со всех сторон) или None."""
    s = B.main.pos[0]
    if len(B.main.pos) != 1 or s.kind != "rect":
        return None
    m = [s.x1 - B.x1, B.x2 - s.x2, s.y1 - B.y1, B.y2 - s.y2]
    return m[0] if max(m) - min(m) < 1e-6 else None


def hole_tol_text(B):
    """Предельные отклонения диаметров отверстий платы по классу точности (только те диапазоны, что есть на плате)."""
    used = []
    lo = 0.0
    for lim, tol in HOLE_TOL:
        if any(lo + 1e-9 < h.d <= lim + 1e-9 for h in B.holes):
            used.append((lo, lim, tol))
        lo = lim
    if len(used) == 1:
        return "Предельные отклонения диаметров отверстий ±%s мм." % fm(used[0][2])
    parts = []
    for lo, lim, tol in used:
        parts.append("±%s мм %s" % (fm(tol), ("до ⌀%s включительно" % fm(lim)) if lim < 1e8 else "свыше ⌀%s" % fm(lo)))
    return "Предельные отклонения диаметров отверстий %s." % ", ".join(parts)


def board_tt(G, B, feats):
    des = G["des"]
    t = ["Плата должна соответствовать ГОСТ 23752-79, класс точности %d по ГОСТ Р 53429-2009." % PCB_CLASS]
    m = fr4_text(B.t)
    hat, disk = G["hat"], G["disk"]
    if B.key in ("hat", "disk") and abs(hat.t - disk.t) < 1e-6:
        m += " Платы %s и %s изготавливать из материала одной партии." % (des["hat"], des["disk"])
    t.append(m)
    t.append("Плата односторонняя, медь только на стороне 1 (на главном виде), на стороне 2 медь удаляется полностью, "
             "отверстия без металлизации.")
    rings = [c["letter"] for c in feats if c["isl"]]
    n_loc = sum(len(c["xy"]) for c in feats if c["isl"])
    s = ("Конфигурацию проводящего рисунка и отверстия выполнять по файлам фотошаблонов и файлу сверловки, размеры на "
         "чертеже для контроля.")
    if rings:
        what = {"hat": "колец", "disk": "островка"}.get(B.key, "островков")
        s += " Ширину кольцев%s и диаметр %s по вид%s %s контролировать на каждой плате." % (
            "ого зазора" if n_loc == 1 else "ых зазоров", what, "ам" if len(rings) > 1 else "у", ", ".join(rings))
    t.append(s)
    t.append("Координаты отверстий от центра платы (пересечение баз А и Б). " + hole_tol_text(B))
    mg = copper_margin(B)
    if mg is not None:
        t.append("Медь стороны 1 (на изображениях заштрихована) сплошная%s, отступает от кромок платы на %s±%s мм." % (
            " с окнами по вид%s %s" % ("ам" if len(feats) > 1 else "у", ", ".join(c["letter"] for c in feats))
            if feats else "", fm(mg), fm(OUT_TOL)))
    else:
        t.append("Медь стороны 1 на изображениях заштрихована.")
    for c in feats:
        if len(c["xy"]) > 1:
            nums = ", ".join(str(h.n) for h in sorted(c["holes"], key=lambda h: h.n))
            t.append("Элемент %s выполнять в %d местах (у отверстий %s)." % (c["letter"], len(c["xy"]), nums))
    t.append("Открытую медь покрыть иммерсионным оловом.")
    t.append("Коробление платы не более 0,5 %.")
    t.append("Паяльную маску и маркировку не наносить.")
    if rings:                             # маска и лак в зазоре 0,3 меняют ёмкость перемычек и ввода на окно допуска
        t.append(MASK_TT % ("ам" if len(rings) > 1 else "у", ", ".join(rings)))
    t.append("* Размер для справок.")
    t.append("Остальные ТТ по ОСТ 4ГО.070.014.")
    return t


def tt_height(items, width, size=E.S25, step=5.0):
    nch = max(20, int(width / E.cw(size) * 0.97))
    n = sum(len(textwrap.wrap("%d. %s" % (i, s), nch, subsequent_indent="    ")) for i, s in enumerate(items, 1))
    return n * step


def _seg_x(p1, p2, q1, q2):
    """Отрезки p1p2 и q1q2 пересекаются во внутренней точке (касание концом не считается)."""
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(q1, q2, p1) * o(q1, q2, p2) < 0 and o(p1, p2, q1) * o(p1, p2, q2) < 0


def n_cross(sh, p, q, extra=()):
    """Сколько нарисованных линий листа (и extra) пересекает отрезок pq."""
    return sum(1 for a, b in list(sh.segs) + list(extra) if _seg_x(p, q, a, b))


def place_leader(sh, c, r, text, boxes, region, with_fcf=None, angs=None, lens=None, extra_bad=(), outward=None,
                 rank=False):
    """Выноска от кромки отверстия (центр c, радиус r на листе) к полке с надписью и рамкой допуска под полкой.
    Возвращает (tip, shelf, right) или None. Проверка: надпись и рамка не на линиях и не на надписях.
    rank: из свободных мест берётся то, где выноска пересекает меньше всего линий листа (контуры, размерные и осевые
    линии; ГОСТ 2.316: выноска по возможности не пересекает размерные линии и чужие элементы изображения) и не идёт
    параллельно штриховке меди «////», при равенстве самая короткая; к результату добавляется число пересечений."""
    if angs is None:                      # сначала наружу от центра листа-вида (направление out), затем остальные
        base = [45, 135, -45, -135, 30, 150, -30, -150, 60, 120, -60, -120, 15, 165, -15, -165, 75, 105, -75, -105]
        out = outward if outward is not None else 45.0
        angs = sorted(base, key=lambda a: abs(((a - out) + 180) % 360 - 180))
    lens = lens or [7, 10, 13, 16, 20, 25, 30, 36, 44]
    wt = E.cw(E.S35) * len(text) + 2
    wf = fcf_w(with_fcf) if with_fcf else 0.0
    best = None
    for L in lens:
        for a in angs:
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            tip = (c[0] + u[0] * r, c[1] + u[1] * r)
            P = (c[0] + u[0] * (r + L), c[1] + u[1] * (r + L))
            right = u[0] >= 0
            x0 = P[0] if right else P[0] - max(wt, wf + 1)
            x1 = x0 + max(wt, wf + 1)
            tb = (x0 - 0.5, P[1] - 0.3, x0 + wt + 0.5, P[1] + 0.8 + 3.5 * 1.25 + 0.5)
            # полка не ложится на линию и не идёт вплотную к ней (основная линия толщиной около 0,6 мм сливается с
            # полкой, у платы диска полка «4 отв. ⌀3,2» легла на контур платы); с рамкой допуска поле от полки до рамки
            bx = [tb, (x0, P[1] - (1.1 if with_fcf else 0.8), x1, P[1] + 0.3)]
            if with_fcf:
                bx.append((x0 + 0.5, P[1] - 8.1, x0 + 1 + wf + 0.5, P[1] - 1.1))
            if not all(free(sh, b, boxes, extra_bad, region) for b in bx):
                continue
            own = [b for b in boxes if not (b[0] <= tip[0] <= b[2] and b[1] <= tip[1] <= b[3])]
            if seg_cross_boxes(tip, P, own):            # выноска не проходит через надписи и рамки
                continue
            Pm = (P[0] - u[0] * 1.2, P[1] - u[1] * 1.2)  # выноска не идёт через свою надпись и рамку
            if any(_clip_seg(tip, Pm, *b) for b in bx):
                continue
            if not rank:
                return tip, P, right, x0, x1, bx
            s0 = (tip[0] + u[0] * 0.5, tip[1] + u[1] * 0.5)          # своя окружность отверстия не в счёт
            nx = n_cross(sh, s0, Pm, extra_bad) + (1 if a % 180 == 45 else 0)   # параллельно штриховке «////»
            if best is None or nx < best[0]:
                best = (nx, (tip, P, right, x0, x1, bx, nx))
                if nx == 0:
                    return best[1]
    return best[1] if best else None


def draw_leader(sh, res, text, with_fcf=None):
    tip, P, right, x0, x1, bx = res[:6]
    sh.line(tip, P, E.LW_THIN)
    sh.arrow(tuple(tip), np.array(tip) - np.array(P), L=2.5, Wd=0.8)
    xs = x0 if right else x1
    xe = x1 if right else x0
    sh.line(P, (xe, P[1]), E.LW_THIN)
    wt = E.cw(E.S35) * len(text) + 2
    sh.text(x0 + wt / 2, P[1] + 0.8, text, va="bottom")
    if with_fcf:
        wf = fcf_w(with_fcf)
        sh.ax.add_patch(Rectangle((x0 + 1, P[1] - 7.6), wf, 6.0, fc="white", ec="none", zorder=1))
        E.fcf(sh, x0 + 1, P[1] - 7.6, with_fcf)


def place_number(sh, c, r, s, boxes, region, size=E.S35, extra=()):
    for d in (2.4, 3.4, 4.6, 6.0):
        for a in (45, 135, -45, -135, 0, 90, 180, -90, 22, 68, 112, 158, -22, -68, -112, -158):
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            w = E.cw(size) * len(s)
            h = 3.5 * size
            rr = r + d + 0.5 * abs(u[0]) * w * 0.6 + 0.5 * abs(u[1]) * h * 0.6
            p = (c[0] + u[0] * rr, c[1] + u[1] * rr)
            b = tbox(p[0], p[1], s, size, pad=0.6)
            if free(sh, b, boxes, extra, region):
                return p, b
    return None, None


def sheet_board(pk, G, B):
    des = G["des"][B.key]
    feats = board_feats(B)
    S = max(B.w, B.hgt)
    k = E.gost_scale(200.0 / S)
    xL, yB = 40.0, 78.0
    yB += (200.0 - B.hgt * k) / 2
    xR, yT = xL + B.w * k, yB + B.hgt * k
    tr = T(xL - k * B.x1, yB - k * B.y1, k)
    sh = E.Sheet("A3", title=TITLE[B.key], code=des, material=fr4_text(B.t, short=True),
                 scale=E.scale_str(k), mass=kg(B.mass), sheet="1", sheets="1")    # «Листов» уточняется ниже
    outline(sh, [(xL, yB), (xR, yB), (xR, yT), (xL, yT)])
    for g in B.groups:
        copper_group(sh, tr, g)
    xc0, yc0 = tr(B.cx, B.cy)
    axis(sh, (xc0, yB - 5), (xc0, yT + 5))
    axis(sh, (xL - 5, yc0), (xR + 5, yc0))
    AX = [((xc0, yB - 5), (xc0, yT + 5)), ((xL - 5, yc0), (xR + 5, yc0))]      # осевые: надписи на них не ставить
    for h in B.holes:
        hole(sh, tr(h.x, h.y), h.d / 2 * k, cross=h.d * k >= 2.5)
        if h.d * k >= 2.5:
            r_, e_ = h.d / 2 * k, min(2.0, max(1.0, h.d / 2 * k * 0.6))
            c_ = tr(h.x, h.y)
            AX += [((c_[0] - r_ - e_, c_[1]), (c_[0] + r_ + e_, c_[1])), ((c_[0], c_[1] - r_ - e_), (c_[0], c_[1] + r_ + e_))]
    # ---- габариты, базы А и Б (плоскости симметрии контура)
    vd(sh, (xL, yB), (xL, yT), xL - 12, "%s±%s" % (fm(B.hgt), fm(OUT_TOL)))
    hd(sh, (xL, yB), (xR, yB), yB - 12, "%s±%s" % (fm(B.w), fm(OUT_TOL)))
    E.datum(sh, (xL - 12, yB), (0, -1), "Б", 8.0)
    E.datum(sh, (xR, yB - 12), (1, 0), "А", 8.0)
    boxes = [(xL - 15.5, yB - 11.5, xL - 8.5, yB - 4.5), (xR + 4.5, yB - 15.5, xR + 11.5, yB - 8.5), KEEP26]
    # ---- медь круглой главной группы (диск): диаметр размером над видом
    s0 = B.main.pos[0]
    ydim_top = yT
    if s0.kind == "circ":
        hd(sh, tr(s0.xc - s0.r, s0.yc), tr(s0.xc + s0.r, s0.yc), yT + 9, "⌀%s±%s" % (fm(2 * s0.r), fm(CU_TOL)))
        ydim_top = yT + 14
    # ---- вид на кромку (толщина), справа в проекционной связи
    tt_ = (B.t + T_CU) * k
    xe = xR + 22
    sh.rect(xe, yB, max(tt_, 0.8), B.hgt * k)
    hd(sh, (xe, yT), (xe + tt_, yT), yT + 6, fm(B.t + T_CU, 2) + "*")
    boxes.append((xe - 6, yT + 4, xe + 24, yT + 13))
    region = (FIELD[0], 62.0, xe - 3.0, FIELD[3])
    # ---- выносные элементы на главном виде
    for c in feats:
        (x, y) = c["xy"][0]
        cc = tr(x, y)
        rr = (c["r"] + 0.8) * k
        boxes.append((cc[0] - rr, cc[1] - rr, cc[0] + rr, cc[1] + rr))
    det_pos = []
    for c in feats:
        (x, y) = c["xy"][0]
        cc = tr(x, y)
        rr = (c["r"] + 0.8) * k
        best = None
        for L in (8, 12, 16, 22, 28):
            for a in (60, 120, 30, 150, -30, -150, -60, -120, 80, 100):
                u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
                P = (cc[0] + u[0] * (rr + L), cc[1] + u[1] * (rr + L))
                right = u[0] >= 0
                x2 = P[0] + (7 if right else -7)
                tb = (min(P[0], x2) - 0.5, P[1] - 0.3, max(P[0], x2) + 0.5, P[1] + 6.5)
                own = (cc[0] - rr, cc[1] - rr, cc[0] + rr, cc[1] + rr)
                if free(sh, tb, [b for b in boxes if b != own], AX, region) and \
                        not seg_cross_boxes((cc[0] + u[0] * rr, cc[1] + u[1] * rr), P,
                                            [b for b in boxes if b != own]):
                    best = (P, right, tb)
                    break
            if best:
                break
        if best is None:
            warn("%s: выноске выносного элемента %s нет места" % (des, c["letter"]))
            best = ((cc[0] + rr + 8, cc[1] + rr + 8), True, None)
        dmark(sh, cc, rr, c["letter"], best[0], right=best[1])
        if best[2]:
            boxes.append(best[2])
        det_pos.append(best)
    # ---- номера отверстий (сначала они: им нужно место рядом с отверстием)
    for h in B.holes:
        p, b = place_number(sh, tr(h.x, h.y), h.d / 2 * k, str(h.n), boxes, region, extra=AX)
        if p is None:                       # рядом места нет (окно, выносной элемент): номер на полке выноски
            res = place_leader(sh, tr(h.x, h.y), h.d / 2 * k, str(h.n), boxes, region, None, extra_bad=AX,
                               lens=[10, 13, 16, 20, 25, 30, 36])
            if res is None:
                warn("%s: номеру отверстия %d нет места" % (des, h.n))
                continue
            draw_leader(sh, res, str(h.n))
            boxes += res[5]
            continue
        sh.text(p[0], p[1], str(h.n))
        boxes.append(b)
    # ---- выноски групп отверстий с позиционным допуском (рамка под полкой)
    groups = {}
    for h in B.holes:
        groups.setdefault(round(h.d, 3), []).append(h)
    for d, hs in sorted(groups.items(), key=lambda t: -len(t[1])):
        text = ("%d отв. ⌀%s" % (len(hs), fm(d))) if len(hs) > 1 else "Отв. ⌀%s" % fm(d)
        res = None
        for h in hs:                        # из всех отверстий группы - выноска с наименьшим числом пересечений линий
            rad = math.hypot(h.x - B.cx, h.y - B.cy)   # листа, при равенстве самая короткая (сначала наружу)
            out = math.degrees(math.atan2(h.y - B.cy, h.x - B.cx)) if rad > 1e-6 else 45.0
            r_ = place_leader(sh, tr(h.x, h.y), h.d / 2 * k, text, boxes, region, FCF_POS, extra_bad=AX,
                              outward=out, rank=True)
            if r_ and (res is None or (r_[6], math.dist(r_[0], r_[1])) < (res[6], math.dist(res[0], res[1]) - 1e-6)):
                res = r_
        if res is None:
            warn("%s: выноске «%s» нет места" % (des, text))
            continue
        draw_leader(sh, res, text, FCF_POS)
        boxes += res[5]
    # ---- таблица отверстий и ТТ справа
    xt = max(xe + max(tt_, 0.8) + 16, 272.0)
    rows = [[str(h.n), fm(h.d), fm(h.x - B.cx), fm(h.y - B.cy)] for h in B.holes]
    widths = [14, 20, 24, 24]
    rh = 6.0 if len(rows) <= 9 else 5.5 if len(rows) <= 12 else 5.0
    tt = board_tt(G, B, feats)
    wtt = 412.0 - xt
    step_tt = 5.0
    htt = tt_height(tt, wtt)
    ytab = 281.0
    ybot = ytab - (len(rows) + 1) * rh
    if ybot < sh.stamp_top + 5 + htt + 6:          # много отверстий (винты стоек): шаг строк ТТ 4,6 > 1,7h (ГОСТ 2.304)
        step_tt = 4.6
        htt = tt_height(tt, wtt, step=step_tt)
    if ybot < sh.stamp_top + 5 + htt + 6:
        warn("%s: таблица отверстий и ТТ тесно (%.0f < %.0f)" % (des, ybot, sh.stamp_top + 5 + htt + 6))
    sh.table(xt, ytab, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм"], rows, widths, h=rh, title="Таблица отверстий")
    n_tx = len(sh.texts)
    sh.tnotes(tt, x=xt, y=sh.stamp_top + 5, width=wtt, step=step_tt)
    tt_box = texts_bbox(sh, sh.texts[n_tx:]) or (xt, sh.stamp_top + 3.0, 412.0, sh.stamp_top + 5.0 + htt)
    # ---- выносные элементы: на листе 1, если хватает места в масштабе не мельче 4:1 (кольцевой зазор на листе не
    #      меньше 1,2 мм); иначе на листе 2 формата А4 (ГОСТ 2.316: пояснений на втором листе нет, всё в ТТ листа 1)
    obst = list(boxes) + list(sh.keepout)
    obst += [(xt - 1.5, ybot - 1.5, xt + sum(widths) + 1.5, ytab + 8.0),            # таблица отверстий с заголовком
             (tt_box[0] - 1.5, tt_box[1] - 1.5, tt_box[2] + 1.5, tt_box[3] + 1.5),  # ТТ
             (xL - 18.0, yB - 17.0, xR + 13.0, ydim_top + 6.0),                      # главный вид с размерами
             (xe - 4.0, yB - 2.0, xe + max(tt_, 0.8) + 4.0, yT + 13.0)]               # вид на кромку
    kd_min = 4 if k <= 2.5 + 1e-9 else min(s for s in (5, 10, 20) if s >= 1.6 * k - 1e-9)
    spots = place_details(sh, B, feats, obst, kd_min, target=((xt + 412.0) / 2, ybot)) if feats else []
    two = bool(feats) and spots is None
    if spots:
        for c, kd, x0, y0 in spots:
            draw_detail(sh, B, c, kd, x0, y0)
    set_sheets(sh, 2 if two else 1)
    pk.add(sh, des, TITLE[B.key], "A3", E.scale_str(k), "1", "2" if two else "1", kind=TITLE[B.key].replace(" ", "_")
           + ("_лист1" if two else ""))
    G.setdefault("board_sheets", {})[B.key] = dict(n=2 if two else 1, details="лист 2 (А4)" if two else
                                                   ("лист 1" if feats else ""),
                                                   scales=[(c["letter"], kd) for c, kd, _, _ in (spots or [])])
    if two:
        G["board_sheets"][B.key]["scales"] = sheet_board_details(pk, G, B, feats)
    return feats


def texts_bbox(sh, texts):
    """Общая рамка отрисованных надписей (мм листа) или None."""
    if not texts:
        return None
    sh.fig.canvas.draw()
    r = sh.fig.canvas.get_renderer()
    inv = sh.ax.transData.inverted()
    xs, ys = [], []
    for t in texts:
        bb = t.get_window_extent(r)
        (a, b_), (c_, d_) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        xs += [a, c_]
        ys += [b_, d_]
    return (min(xs), min(ys), max(xs), max(ys))


def set_sheets(sh, n):
    """«Листов N» в основной надписи формы 1 (лист уже создан, число листов известно после раскладки)."""
    for t in sh.ax.texts:
        if t.get_text().startswith("Листов "):
            t.set_text("Листов %d" % n)


def detail_scale(R, side_max=90.0):
    for kd in (20, 10, 5, 4, 2.5, 2):
        if 2 * R * kd <= (side_max + 10 if kd == 20 else side_max):
            return kd
    return 2


def draw_detail(sh, B, c, kd, x0, y0):
    """Выносной элемент окна в меди (левый нижний угол поля изображения x0, y0). Кольцевой зазор - контролируемый
    размер с допуском GAP_TOL, диаметр кольца или островка с допуском CU_TOL, диаметр окна справочный (цепь
    размеров замыкает зазор). Окно без островка: диаметр окна с допуском, до кромки отверстия справочный."""
    (xc, yc) = c["xy"][0]
    R = c["r"] + DET_MARGIN
    side = 2 * R * kd
    tr = T(x0 + R * kd - kd * xc, y0 + R * kd - kd * yc, kd)
    m0 = mark(sh)
    for g in B.groups:
        copper_group(sh, tr, g)
    for h in B.holes:
        if abs(h.x - xc) < R + h.d and abs(h.y - yc) < R + h.d:
            hole(sh, tr(h.x, h.y), h.d / 2 * kd, cross=False)
    clip_frame(sh, m0, x0, y0, side, side)
    cx, cy = tr(xc, yc)
    axis(sh, (cx - R * kd - 3, cy), (cx + R * kd + 3, cy))
    axis(sh, (cx, y0 - 3), (cx, y0 + side + 3))
    ytop = y0 + side
    lev = 8.0
    if c["isl"]:
        hd(sh, tr(xc - c["isl"], yc), tr(xc + c["isl"], yc), ytop + lev, "⌀%s±%s" % (fm(2 * c["isl"]), fm(CU_TOL)))
        lev += 7.5
        hd(sh, tr(xc - c["r"], yc), tr(xc + c["r"], yc), ytop + lev, "⌀%s*" % fm(2 * c["r"]))
        hd(sh, tr(xc + c["isl"], yc), tr(xc + c["r"], yc), y0 - 8, "%s±%s" % (fm(c["r"] - c["isl"]), fm(GAP_TOL)))
    else:
        hd(sh, tr(xc - c["r"], yc), tr(xc + c["r"], yc), ytop + lev, "⌀%s±%s" % (fm(2 * c["r"]), fm(CU_TOL)))
        hd(sh, tr(xc + c["hd"] / 2, yc), tr(xc + c["r"], yc), y0 - 8, fm(c["r"] - c["hd"] / 2) + "*")
    E.view_label(sh, x0 + side / 2, ytop + lev + 10.5, c["letter"], E.scale_str(kd))


def detail_extent(B, c, kd):
    """Габарит выносного элемента (с размерами и обозначением) относительно (x0, y0): (dx0, dy0, dx1, dy1).
    Рисуется на пустом временном листе; учитываются отрезки после обрезки, поле изображения и тексты."""
    sh = E.Sheet("A3", title="-", code="-")
    n0, t0 = len(sh.segs), len(sh.texts)
    x0, y0 = 150.0, 110.0
    draw_detail(sh, B, c, kd, x0, y0)
    side = 2 * (c["r"] + DET_MARGIN) * kd
    xs, ys = [x0 - 3.5, x0 + side + 3.5], [y0 - 3.5, y0 + side + 3.5]
    for p, q in sh.segs[n0:]:
        xs += [p[0], q[0]]
        ys += [p[1], q[1]]
    sh.fig.canvas.draw()
    r = sh.fig.canvas.get_renderer()
    inv = sh.ax.transData.inverted()
    for t in sh.texts[t0:]:
        bb = t.get_window_extent(r)
        (a, b_), (c_, d_) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        xs += [a, c_]
        ys += [b_, d_]
    plt.close(sh.fig)
    return (min(xs) - x0, min(ys) - y0, max(xs) - x0, max(ys) - y0)


def seg_array(sh):
    return np.array([(p[0], p[1], q[0], q[1]) for p, q in sh.segs], float).reshape(-1, 4)


def box_free(box, A, obst):
    """Прямоугольник box не пересекает прямоугольники obst и отрезки A (n×4: x1 y1 x2 y2)."""
    if any(box_hit(box, b) for b in obst):
        return False
    if len(A):
        m = ((np.maximum(A[:, 0], A[:, 2]) >= box[0]) & (np.minimum(A[:, 0], A[:, 2]) <= box[2]) &
             (np.maximum(A[:, 1], A[:, 3]) >= box[1]) & (np.minimum(A[:, 1], A[:, 3]) <= box[3]))
        for x1, y1, x2, y2 in A[m]:
            if _clip_seg((x1, y1), (x2, y2), *box):
                return False
    return True


def place_details(sh, B, feats, obst, kd_min, target, field=(22.0, 7.5, 413.0, 289.5)):
    """Места выносных элементов на листе 1: [(c, kd, x0, y0)] или None, если хотя бы один не помещается.
    Масштаб наибольший из ряда, но не мельче kd_min; место - самое высокое, по горизонтали ближе к target."""
    A = seg_array(sh)
    obst = list(obst)
    out = []
    for c in sorted(feats, key=lambda c: -c["r"]):
        R = c["r"] + DET_MARGIN
        best = None
        for kd in [s for s in (20, 10, 5, 4) if s >= kd_min and 2 * R * s <= 100.0]:
            e = detail_extent(B, c, kd)
            cand = []
            for y0 in np.arange(field[3] - e[3] - 2.0, field[1] - e[1] + 2.0, -2.0):
                for x0 in np.arange(field[0] - e[0] + 2.0, field[2] - e[2] - 2.0, 2.0):
                    box = (x0 + e[0] - 2.0, y0 + e[1] - 2.0, x0 + e[2] + 2.0, y0 + e[3] + 2.0)
                    if box_free(box, A, obst):
                        cand.append((abs(x0 + (e[0] + e[2]) / 2 - target[0]), float(x0), float(y0), box))
            if cand:
                # по горизонтали ближе к target, по высоте посередине свободного места в этом столбце
                dx0 = min(q[0] for q in cand)
                col = [q for q in cand if q[0] <= dx0 + 1e-6]
                ys = sorted(q[2] for q in col)
                ym = ys[len(ys) // 2]
                _, x0, y0, box = min(col, key=lambda q: abs(q[2] - ym))
                best = (c, kd, x0, y0)
                obst.append(box)
                break
        if best is None:
            return None
        out.append(best)
    return out


def sheet_board_details(pk, G, B, feats):
    """Лист 2 формата А4 (форма 2а): только выносные элементы, столбиком, без пояснений (ТТ на листе 1)."""
    des = G["des"][B.key]
    sh = E.Sheet("A4", code=des, sheet="2", form="2a")
    fx0, fx1, ytop, ybot = 24.0, 203.0, 274.0, sh.stamp_top + 4.0
    items = []
    for c in feats:
        R = c["r"] + DET_MARGIN
        kd = detail_scale(R, side_max=110.0)
        items.append([c, kd, detail_extent(B, c, kd)])
    while sum(it[2][3] - it[2][1] + 8.0 for it in items) > ytop - ybot:      # не помещается: крупный элемент мельче
        it = max(items, key=lambda q: q[2][3] - q[2][1])
        smaller = [s for s in (20, 10, 5, 4, 2.5, 2) if s < it[1]]
        if not smaller:
            warn("%s: выносные элементы не помещаются на лист А4" % des)
            break
        it[1] = smaller[0]
        it[2] = detail_extent(B, it[0], it[1])
    h_all = sum(it[2][3] - it[2][1] for it in items) + 8.0 * (len(items) - 1)
    y = ytop - max(0.0, (ytop - ybot - h_all) / 3.0)          # остаток места делится сверху и между элементами
    gap = 8.0 + max(0.0, (ytop - ybot - h_all) / 3.0) / max(1, len(items))
    for c, kd, e in items:
        y0 = y - e[3]
        x0 = (fx0 + fx1) / 2 - (e[0] + e[2]) / 2
        draw_detail(sh, B, c, kd, x0, y0)
        y = y0 + e[1] - gap
    pk.add(sh, des, TITLE[B.key], "A4", "", "2", "2", kind=TITLE[B.key].replace(" ", "_") + "_лист2")
    return [(c["letter"], kd) for c, kd, _ in items]


# ============================================================================================ детали
def part_scale(L, D, lmax=140.0):
    for kk in (20, 10, 5, 4, 2.5, 2, 1):
        if L * kk <= lmax and D * kk <= 60:
            return kk
    return 1


def sheet_pin(pk, G, key):
    p = G["parts"][key]
    code = G["des"][key]
    L, D = p["L"], p["d"]
    k = part_scale(L, D)
    wire = bool(G.get("st"))                       # исполнение на стойках: отрезок проволоки, ⌀ по материалу справочный
    cup = p.get("cup") if key == "feed" else None
    brk = None                                     # тонкий длинный штырь - крупнее и с разрывом (ГОСТ 2.305 п. 6.4)
    if D * k < 8:
        a_ = (cup[1] + 2.5) if cup else 4.0
        for kb in (20, 10, 5):
            if kb > k and (a_ + 4.0) * kb + 14 <= 150 and D * kb <= 40 and a_ + 4.0 < L - 2:
                k, brk = kb, (a_, 4.0)
                break
    sh = E.Sheet("A4", title=TITLE[key], code=code, material=wire_mat(D) if wire else MAT_BRASS, scale=E.scale_str(k),
                 mass=kg(p["mass"]))
    cy = 200.0
    r = D * k / 2
    if brk:
        a_, b_ = brk
        gap = 14.0
        wtot = (a_ + b_) * k + gap
        x0 = 112.0 - wtot / 2
        x1 = x0 + wtot
        xa, xb = x0 + a_ * k, x1 - b_ * k
        for (u0, u1) in ((x0, xa), (xb, x1)):
            sh.line((u0, cy - r), (u1, cy - r))
            sh.line((u0, cy + r), (u1, cy + r))
        sh.line((x0, cy - r), (x0, cy + r))
        sh.line((x1, cy - r), (x1, cy + r))
        for xx in (xa, xb):
            wavy(sh, (xx, cy + r), (xx, cy - r), amp=0.5, per=5.0)
    else:
        x0, x1 = 112.0 - L * k / 2, 112.0 + L * k / 2
        sh.poly([(x0, cy - r), (x1, cy - r), (x1, cy + r), (x0, cy + r)])
    axis(sh, (x0 - 6, cy), (x1 + 6, cy))
    hd(sh, (x0, cy - r), (x1, cy - r), cy - r - 13, "%s±%s" % (fm(L, 2), fm(PIN_L_TOL)))
    tt = ["Лудить горячим способом припоем ПОС 61 ГОСТ 21931-76.", "Торцы без заусенцев."]
    if wire:
        tt = ["* Размер для справок.", "Отрезать от проволоки под прямым углом к оси, заусенцы на торцах удалить.",
              "Лудить горячим способом припоем ПОС 61 ГОСТ 21931-76."]
        vd(sh, (x0, cy - r), (x0, cy + r), x0 - 11, "⌀%s*" % fm(D))
    elif key == "feed":
        cd, ch = p["cup"]
        rr = cd * k / 2
        cone = cd / 2 / math.tan(math.radians(59)) * k
        xw = x0 + (ch + 1.5) * k
        wv = wavy_pts((xw, cy + r), (xw, cy - r), amp=0.5, per=5.0)
        poly = [(x0, cy + rr), (x0, cy + r)] + [tuple(q) for q in wv] + [(x0, cy - r), (x0, cy - rr),
                                                                       (x0 + ch * k, cy - rr), (x0 + ch * k + cone, cy),
                                                                       (x0 + ch * k, cy + rr)]
        sh.ax.add_patch(Polygon(poly, closed=True, fc="none", ec="k", hatch="////", lw=0, zorder=1))
        sh.ax.plot(wv[:, 0], wv[:, 1], color="k", lw=E.LW_THIN * E.PT, zorder=6)
        sh.poly([(x0, cy + rr), (x0 + ch * k, cy + rr), (x0 + ch * k + cone, cy), (x0 + ch * k, cy - rr), (x0, cy - rr)],
                closed=False)
        vd(sh, (x0, cy - rr), (x0, cy + rr), x0 - 9, "⌀%s" % fm(cd), tol=("+0,1", ""))
        hd(sh, (x0, cy + rr), (x0 + ch * k, cy + rr), cy + r + 9, fm(ch), tol=("+0,5", ""))
        vd(sh, (x1, cy - r), (x1, cy + r), x1 + 11, "⌀%s±%s" % (fm(D), fm(PIN_D_TOL)))
        tt.insert(0, "Гнездо под центральную жилу кабеля, при сборке гнездо внизу.")
    else:
        vd(sh, (x0, cy - r), (x0, cy + r), x0 - 11, "⌀%s±%s" % (fm(D), fm(PIN_D_TOL)))
    sh.texts = [t for t in sh.texts if t.get_text().strip()]
    E.gen_rough(sh, "Ra 3,2")
    tt.append("Остальные ТТ по ОСТ 4ГО.070.014.")
    sh.tnotes(tt, x=24, y=sh.stamp_top + 5, width=180)
    pk.add(sh, code, TITLE[key], "A4", E.scale_str(k), kind=TITLE[key].replace(" ", "_"))


def sheet_sleeve(pk, G, key):
    p = G["parts"][key]
    code = G["des"][key]
    L, od, bore, cb, cbh = p["L"], p["od"], p["bore"], p["cb"], p["cbh"]
    k = part_scale(L, od, 120.0)
    sh = E.Sheet("A4", title=TITLE[key], code=code, material=SL_MAT["name"], scale=E.scale_str(k), mass=kg(p["mass"]))
    cx, cy = 112.0, 195.0
    x0, x1 = cx - L * k / 2, cx + L * k / 2
    R, rb, rc, xc = od * k / 2, bore * k / 2, cb * k / 2, x0 + cbh * k
    for sg in (1, -1):
        pts = [(x0, cy + sg * rc), (xc, cy + sg * rc), (xc, cy + sg * rb), (x1, cy + sg * rb), (x1, cy + sg * R),
               (x0, cy + sg * R)]
        sh.poly(pts, hatch="xxxx")
    sh.line((xc, cy + rb), (xc, cy - rb), E.LW_MAIN)      # видимое ребро уступа расточки за секущей плоскостью
    axis(sh, (x0 - 6, cy), (x1 + 6, cy))
    tol = SL_TOL[key]
    hd(sh, (x0, cy - R), (x1, cy - R), cy - R - 14, "%s±%s" % (fm(L, 2), fm(tol)))
    vd(sh, (x0, cy - rc), (x0, cy + rc), x0 - 9, "⌀%s" % fm(cb), tol=("+0,1", ""))
    vd(sh, (x0, cy - R), (x0, cy + R), x0 - 19, "⌀%s±%s" % (fm(od), fm(SL_OD_TOL)))
    vd(sh, (x1, cy - rb), (x1, cy + rb), x1 + 9, "⌀%s" % fm(bore), tol=("+0,1", ""))
    hd(sh, (x0, cy + rc), (xc, cy + rc), cy + R + 9, fm(cbh), tol=("+0,2", ""))
    # параллельность торцов: база А - левый торец (на выносной линии размера длины), рамка - к правому торцу по нормали
    E.datum(sh, (x0, cy - R - 6), (-1, 0), "А", 8.0)
    yw = cy - (R + rb) / 2
    E.fcf(sh, x1 + 18, yw - 3, ["par", fm(SL_PAR[key]), "А"], tip=(x1, yw), side="left")
    sh.texts = [t for t in sh.texts if t.get_text().strip()]
    E.gen_rough(sh, "Ra 3,2")
    tt = ["Торцы без заусенцев. Расточкой втулка опирается на плату при сборке.",
          "Применение металла не допускается. Замена материала только по согласованию с разработчиком "
          "(диэлектрическая проницаемость втулки влияет на настройку антенны).", "Остальные ТТ по ОСТ 4ГО.070.014."]
    sh.tnotes(tt, x=24, y=sh.stamp_top + 5, width=180)
    pk.add(sh, code, TITLE[key], "A4", E.scale_str(k), kind=TITLE[key].replace(" ", "_"))


def sheet_film(pk, G):
    p = G["parts"]["film"]
    code = G["des"]["film"]
    x1, x2, y1, y2 = p["rect"]
    W, Hh = x2 - x1, y2 - y1
    hx, hy, hdm = p["hole"]
    k = E.gost_scale(min(150.0 / W, 150.0 / Hh, 1.0))
    t_f = p["t"] if p["t"] > 1e-9 else 0.1                  # без зазора и без params.film толщины нет (предупреждение)
    sh = E.Sheet("A4", title=TITLE["film"], code=code, material=film_mat(p, short=True),
                 scale=E.scale_str(k), mass=kg(p["mass"]))
    cx, cy = 115.0, 185.0
    tr = T(cx - k * (x1 + x2) / 2, cy - k * (y1 + y2) / 2, k)
    a, b = tr(x1, y1), tr(x2, y2)
    outline(sh, [a, (b[0], a[1]), b, (a[0], b[1])])
    c = tr(hx, hy)
    sh.circle(c, hdm / 2 * k)
    axis(sh, (c[0], a[1] - 5), (c[0], b[1] + 5))
    axis(sh, (a[0] - 5, c[1]), (b[0] + 5, c[1]))
    hd(sh, a, (b[0], a[1]), a[1] - 12, "%s±0,5" % fm(W))
    vd(sh, a, (a[0], b[1]), a[0] - 12, "%s±0,5" % fm(Hh))
    sh.diam(c, hdm / 2 * k, 45, "⌀%s±0,2" % fm(hdm))
    if abs(hx - (x1 + x2) / 2) > 1e-6 or abs(hy - (y1 + y2) / 2) > 1e-6:
        hd(sh, a, c, b[1] + 10, fm(hx - x1))
        vd(sh, (b[0], a[1]), c, b[0] + 10, fm(hy - y1))
    brand = next((v for k_, v in FILM_BRAND.items() if abs(k_ - t_f) < 1e-6), None)
    tt = ["Прокладку вырезать из плёнки полиимидной толщиной %s мм%s. Допускается лента полиимидная с клеевым слоем "
          "общей толщиной %s±0,02 мм." % (fm(t_f), (" (типа %s)" % brand) if brand else "", fm(t_f)),
          "Складки, надрывы и проколы не допускаются."]
    if p.get("eps"):                       # реальный стек (params.film): ε плёнки входит в расчёт антенны
        tt.append("Диэлектрическая проницаемость плёнки %s (в расчёте антенны). Замена материала только по "
                  "согласованию с разработчиком (ε и толщина прокладки влияют на настройку антенны)." % fm(p["eps"], 2))
    tt.append("Остальные ТТ по ОСТ 4ГО.070.014.")
    sh.tnotes(tt, x=24, y=sh.stamp_top + 5, width=180)
    pk.add(sh, code, TITLE["film"], "A4", E.scale_str(k), kind=TITLE["film"])


def sheet_parts(pk, G):
    for key in ("pin_hat", "pin_disk", "jump", "feed"):
        sheet_pin(pk, G, key)
    for key in ("sl_hat", "sl_disk"):
        if key in G["parts"]:                       # на стойках втулок нет: стойки и винты покупные, без чертежей
            sheet_sleeve(pk, G, key)
    sheet_film(pk, G)


# ============================================================================================ сборочный чертёж
def cut_rays(G):
    """Ломаный разрез: луч 1 через перемычку (и штырь диска), луч 2 через штырь шляпы. s >= 0 вдоль луча."""
    pins = G["pins"]
    j = max([pp for pp in pins if pp["role"] == "jump"], key=lambda pp: (round(pp["x"], 6), pp["y"]))
    a1 = math.atan2(j["y"], j["x"])

    def dang(a, b):
        return abs((a - b + math.pi) % (2 * math.pi) - math.pi)
    hats = [pp for pp in pins if pp["role"] == "pin_hat"]
    h = max(hats, key=lambda pp: (round(dang(math.atan2(pp["y"], pp["x"]), a1), 3), pp["y"]))
    a2 = math.atan2(h["y"], h["x"])
    rays = []
    for a in (a1, a2):
        u = (math.cos(a), math.sin(a))
        items = []
        for pp in pins:
            s = pp["x"] * u[0] + pp["y"] * u[1]
            if s > 1e-6 and abs(-pp["x"] * u[1] + pp["y"] * u[0]) < pp["r"] + 1e-6:
                items.append(dict(pp, s=s))
        for key in ("st_hat", "st_disk"):              # исполнение на стойках: стойки с винтами, ось которых на луче
            p = G["parts"].get(key)
            for (x, y) in (p or {}).get("xy", []):
                s = x * u[0] + y * u[1]
                if s > 1e-6 and abs(-x * u[1] + y * u[0]) < 1e-6:
                    hw = ST.hex_halfwidth(p["poly"][(x, y)], u)
                    items.append(dict(role=key, x=x, y=y, s=s, r=hw, hw=hw))
        rays.append(dict(a=a, u=u, items=items))
    have = {it["role"] for r in rays for it in r["items"]}
    for role in ("pin_hat", "jump", "pin_disk"):
        if role not in have:
            warn("разрез А-А не проходит через %s" % TITLE[role])
    return rays


def subtract(iv, cuts):
    out = [list(iv)]
    for (c0, c1) in cuts:
        nxt = []
        for a, b in out:
            if c1 <= a or c0 >= b:
                nxt.append([a, b])
            else:
                if c0 > a:
                    nxt.append([a, c0])
                if c1 < b:
                    nxt.append([c1, b])
        out = nxt
    return [(a, b) for a, b in out if b - a > 1e-6]


def ray_intervals(b, u, s_max, step=0.002):
    ss = np.arange(0.0, s_max + step, step)
    ins = np.array([b.group_at(s * u[0], s * u[1]) is not None for s in ss])
    out, start = [], None
    for s, v in zip(ss, ins):
        if v and start is None:
            start = s
        if not v and start is not None:
            out.append((start, s))
            start = None
    if start is not None:
        out.append((start, ss[-1]))
    return out


def pin_z(G, role):
    p = G["parts"][role]
    return p["z0"], p["z0"] + p["L"]


def draw_cut(sh, G, rays, ox, oz, k, lim, cu_t=0.5, fil=0.35, cable_bot=-7.0, track=True, regs=None):
    """Разрез по двум лучам: s > 0 - луч 1, s < 0 - луч 2 (повёрнут до совмещения). lim = (левый, правый) обрыв плат.
    Платы и прокладка - в разрезе (стеклотекстолит в клетку, втулки - редкой клеткой, прокладка зачернена), штыри не
    рассекаются (ГОСТ 2.305), медь - чёрной полосой условной толщины cu_t (мм листа), галтели - чёрными треугольниками.
    regs - список, куда пишутся области деталей на листе (ключ, (x0, y0, x1, y1), штриховка) для раскладки выносок."""
    Z = G["Z"]
    P = lambda s, z: (ox + k * s, oz + k * z)
    L = lambda p, q, w=E.LW_MAIN, ls="-": sh.line(p, q, w, ls=ls, track=track)
    fr = G["parts"]["film"]["hole"][2] / 2
    elems = {}

    def reg(key, a, b, hatch=False):
        if regs is not None:
            regs.append((key, (min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])), hatch))
    for side, ray in ((1, rays[0]), (-1, rays[1])):
        u = ray["u"]
        lm = lim[1] if side > 0 else lim[0]
        for b in G["boards"]:
            s_end = b.s_edge(u)
            s_show = min(s_end, lm)
            cut = s_end > lm + 1e-9
            hs = []
            for h in b.holes:
                s = h.x * u[0] + h.y * u[1]
                if abs(-h.x * u[1] + h.y * u[0]) < h.d / 2 and s > -h.d / 2:
                    hs.append((s - h.d / 2, s + h.d / 2))
            for (s0, s1) in subtract((0.0, s_show), hs):
                xa, xb = P(side * s0, 0)[0], P(side * s1, 0)[0]
                ya, yb = P(0, b.z0)[1], P(0, b.z1)[1]
                sh.ax.add_patch(Polygon([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], closed=True, fc="none", ec="k", lw=0,
                                        hatch="xxxx", zorder=1))
                reg(b.key, (xa, ya), (xb, yb), True)
                L((xa, ya), (xb, ya))
                L((xa, yb), (xb, yb))
                if s0 > 1e-6 or b.key == "bot":
                    L((xa, ya), (xa, yb))
                if cut and abs(s1 - s_show) < 1e-9:
                    wavy(sh, (xb, yb + 0.8), (xb, ya - 0.8), amp=0.5, per=4.0)
                else:
                    L((xb, ya), (xb, yb))
            for (s0, s1) in ray_intervals(b, u, s_show):
                for (c0, c1) in subtract((s0, s1), hs):
                    xa, xb = P(side * c0, 0)[0], P(side * c1, 0)[0]
                    yb = P(0, b.z1)[1]
                    sh.ax.add_patch(Rectangle((min(xa, xb), yb), abs(xb - xa), cu_t, fc="k", ec="none", zorder=3))
                    reg(b.key, (xa, yb), (xb, yb + cu_t))
            if b.key == "bot":                                     # прокладка (зачернена)
                for (s0, s1) in subtract((0.0, s_show), [(-fr, fr)]):
                    xa, xb = P(side * s0, 0)[0], P(side * s1, 0)[0]
                    sh.ax.add_patch(Rectangle((min(xa, xb), P(0, 0)[1]), abs(xb - xa), max(G["gair"] * k, 0.35),
                                              fc="k", ec="none", zorder=3))
                    reg("film", (xa, P(0, 0)[1]), (xb, P(0, 0)[1] + max(G["gair"] * k, 0.35)))
                elems.setdefault("film", (side * (s_show - 3.0), G["gair"] / 2))
                elems.setdefault("bot", (side * (s_show - 2.5), (b.z0 + b.z1) / 2))
            elems.setdefault(b.key, (side * (s_show - 2.5), (b.z0 + b.z1) / 2))
        # грань ящика (смежная деталь, условно): штрихпунктир с двумя точками
        dh2 = G["box"]["dh"] / 2
        tw = G["box"]["tw"]
        x_in, x_out = P(side * dh2, 0)[0], P(side * (lm + 4.0), 0)[0]
        x_out = min(max(x_out, 21.0), sh.W - 6.0)          # условная грань ящика не выходит за рамку
        reg("box", (x_in, P(0, -tw)[1]), (x_out, P(0, 0)[1]))
        for zz in (0.0, -tw):
            sh.line((x_in, P(0, zz)[1]), (x_out, P(0, zz)[1]), E.LW_THIN, ls=E.LS_PHANTOM, track=False)
        sh.line((x_in, P(0, 0)[1]), (x_in, P(0, -tw)[1]), E.LW_THIN, ls=E.LS_PHANTOM, track=False)
        elems.setdefault("box_%d" % side, ((side * (dh2 + 3.0)), -tw / 2))
        # штыри и втулки на луче
        for it in ray["items"]:
            role, s, r = it["role"], side * it["s"], it["r"]
            if role in ("st_hat", "st_disk"):              # покупная стойка в разрезе, винт не рассекается (ГОСТ 2.305)
                p, sc = G["parts"][role], G["parts"]["screw"]
                h0, h1, hw, rb = p["z0"], p["z0"] + p["L"], it["hw"], sc["d"] / 2
                for sg in (1, -1):
                    pts = [P(s + sg * rb, h0), P(s + sg * hw, h0), P(s + sg * hw, h1), P(s + sg * rb, h1)]
                    sh.ax.add_patch(Polygon(pts, closed=True, fc="white", ec="k", lw=0, hatch="xx", zorder=2))
                    sh.poly(pts, track=track)
                    reg(role, P(s + sg * rb, h0), P(s + sg * hw, h1), True)
                elems.setdefault(role, (s + (hw + rb) / 2, h0 + p["L"] * 0.5))
                zh = p["head_z"]                           # головка на меди шляпы или на FR4 платы диска
                zt_, zk = zh - sc["L"], zh + sc["head_k"]
                for (a_, b_), (c_, d_) in (((s - rb, zt_), (s + rb, zh)), ((s - sc["head_d"] / 2, zh),
                                                                         (s + sc["head_d"] / 2, zk))):
                    xa, ya = P(a_, b_)
                    xb, yb = P(c_, d_)
                    sh.ax.add_patch(Rectangle((min(xa, xb), min(ya, yb)), abs(xb - xa), abs(yb - ya), fc="white",
                                              ec="none", zorder=4))
                    reg("screw", (xa, ya), (xb, yb))
                    for p_, q_ in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
                        sh.ax.plot([p_[0], q_[0]], [p_[1], q_[1]], color="k", lw=E.LW_MAIN * E.PT, zorder=5,
                                   solid_capstyle="butt")
                        if track:
                            sh.segs.append((p_, q_))
                sh.line(P(s, h0 - 1.0), P(s, zk + 1.5), E.LW_THIN, ls=E.LS_CENTER, track=False)
                elems.setdefault("screw", (s, zh + sc["head_k"] / 2))
                continue
            z0, z1 = pin_z(G, role)
            sl = {"pin_hat": "sl_hat", "pin_disk": "sl_disk"}.get(role)
            if sl and sl in G["parts"]:
                p = G["parts"][sl]
                R, rb, rc, h0 = p["od"] / 2, p["bore"] / 2, p["cb"] / 2, p["z0"]
                h1, hc = h0 + p["L"], h0 + p["cbh"]
                for sg in (1, -1):
                    pts = [P(s + sg * rc, h0), P(s + sg * R, h0), P(s + sg * R, h1), P(s + sg * rb, h1),
                           P(s + sg * rb, hc), P(s + sg * rc, hc)]
                    sh.ax.add_patch(Polygon(pts, closed=True, fc="white", ec="k", lw=0, hatch="xx", zorder=2))
                    sh.poly(pts, track=track)
                    reg(sl, P(s + sg * rb, hc), P(s + sg * R, h1), True)
                    reg(sl, P(s + sg * rc, h0), P(s + sg * R, hc), True)
                elems.setdefault(sl, (s + R - (R - rb) / 2, h0 + p["L"] * 0.45))
            xa, xb = P(s - r, 0)[0], P(s + r, 0)[0]
            ya, yb = P(0, z0)[1], P(0, z1)[1]
            sh.ax.add_patch(Rectangle((xa, ya), xb - xa, yb - ya, fc="white", ec="none", zorder=4))
            reg(role, (xa, ya), (xb, yb))
            for p_, q_ in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
                sh.ax.plot([p_[0], q_[0]], [p_[1], q_[1]], color="k", lw=E.LW_MAIN * E.PT, zorder=5,
                           solid_capstyle="butt")
                if track:
                    sh.segs.append((p_, q_))
            for zc in ([Z["zbc"], Z["zhc"]] if role in ("pin_hat", "jump") else [Z["zhc"], Z["zdc"]]):
                for sg in (1, -1):
                    sh.ax.add_patch(Polygon([P(s + sg * r, zc), P(s + sg * (r + fil), zc), P(s + sg * r, zc + fil)],
                                            closed=True, fc="k", ec="none", zorder=5))
            zm = {"pin_hat": Z["zbc"] + 2.5, "jump": Z["zbc"] + 4.0, "pin_disk": (Z["zhc"] + Z["zd0"]) / 2}[role]
            elems.setdefault(role, (s, zm))
    # штырь питания, кабель
    pf = G["parts"]["feed"]
    rf = pf["d"] / 2
    z0, z1 = pf["z0"], pf["z0"] + pf["L"]
    xa, xb = P(-rf, 0)[0], P(rf, 0)[0]
    ya, yb = P(0, z0)[1], P(0, z1)[1]
    sh.ax.add_patch(Rectangle((xa, ya), xb - xa, yb - ya, fc="white", ec="none", zorder=4))
    reg("feed", (xa, ya), (xb, yb))
    for p_, q_ in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya))):
        sh.ax.plot([p_[0], q_[0]], [p_[1], q_[1]], color="k", lw=E.LW_MAIN * E.PT, zorder=5, solid_capstyle="butt")
        if track:
            sh.segs.append((p_, q_))
    for sg in (1, -1):
        sh.ax.add_patch(Polygon([P(sg * rf, Z["zdc"]), P(sg * (rf + fil), Z["zdc"]), P(sg * rf, Z["zdc"] + fil)],
                                closed=True, fc="k", ec="none", zorder=5))
    cup = pf.get("cup")
    if cup:
        cd, ch = cup
        for sg in (1, -1):                               # гнездо под жилу (невидимый контур)
            sh.line(P(sg * cd / 2, z0), P(sg * cd / 2, z0 + ch), E.LW_THIN, ls=E.LS_HIDDEN, track=False)
    elems["feed"] = (0.0, (Z["zhc"] + Z["zd0"]) / 2)
    co, di, br = CAB["od"] / 2, CAB["diel"] / 2, CAB["braid"] / 2
    zc0 = cable_bot
    xa, xb = P(-co, 0)[0], P(co, 0)[0]
    ya, yb = P(0, zc0)[1], P(0, Z["zbc"])[1]
    sh.ax.add_patch(Rectangle((xa, ya), xb - xa, yb - ya, fc="white", ec="none", zorder=4))
    reg("cable", (xa, ya), (xb, yb))
    L((xa, ya), (xa, yb))
    L((xb, ya), (xb, yb))
    wavy(sh, (xa - 0.8, ya), (xb + 0.8, ya), amp=0.5, per=4.0)
    if cup:
        xa2, xb2 = P(-di, 0)[0], P(di, 0)[0]
        yd = P(0, pf["z0"])[1]
        sh.ax.add_patch(Rectangle((xa2, yb), xb2 - xa2, yd - yb, fc="white", ec="none", zorder=4))
        reg("cable", (xa2, yb), (xb2, yd))
        L((xa2, yb), (xa2, yd))
        L((xb2, yb), (xb2, yd))
        L((xa2, yd), (xb2, yd))
        sh.line(P(-CAB["core"] / 2, Z["zbc"]), P(-CAB["core"] / 2, pf["z0"] + ch), E.LW_THIN, ls=E.LS_HIDDEN,
                track=False)
        sh.line(P(CAB["core"] / 2, Z["zbc"]), P(CAB["core"] / 2, pf["z0"] + ch), E.LW_THIN, ls=E.LS_HIDDEN,
                track=False)
    else:                    # без гнезда: диэлектрик заподлицо с медью, жила отогнута и паяется сбоку внахлёст (условно)
        rc_, lap = CAB["core"] / 2, pf.get("lap") or FEED_LAP
        xc_ = rf + rc_
        zj = Z["zbc"] + 0.35 * (pf["z0"] - Z["zbc"])
        for sg in (-1, 1):
            pts = [P(sg * rc_, Z["zbc"]), P(sg * rc_, zj), P(xc_ + sg * rc_, pf["z0"]), P(xc_ + sg * rc_, pf["z0"] + lap)]
            for p_, q_ in zip(pts[:-1], pts[1:]):
                L(p_, q_, E.LW_MAIN)
        L(P(xc_ - rc_, pf["z0"] + lap), P(xc_ + rc_, pf["z0"] + lap))
        reg("cable", P(-rc_, Z["zbc"]), P(xc_ + rc_, pf["z0"] + lap))
        sh.ax.add_patch(Polygon([P(xc_ + rc_, pf["z0"] + lap), P(xc_ + rc_ + fil, pf["z0"] + lap),
                                 P(xc_ + rc_, pf["z0"] + lap - fil)], closed=True, fc="k", ec="none", zorder=5))
        sh.ax.add_patch(Polygon([P(rf, pf["z0"] + lap), P(xc_ - rc_, pf["z0"] + lap), P(rf, pf["z0"] + lap + fil)],
                                closed=True, fc="k", ec="none", zorder=5))
    for sg in (1, -1):                                   # оплётка, распущенная и пропаянная на медь
        sh.ax.add_patch(Polygon([P(sg * br, Z["zbc"]), P(sg * (co + 1.1), Z["zbc"]), P(sg * br, Z["zbc"] + fil * 1.2)],
                                closed=True, fc="k", ec="none", zorder=5))
    elems["cable"] = (0.0, -tw * 0.5 - 2.0)
    axis(sh, P(0, cable_bot - 1.5), P(0, z1 + 2.0))
    return elems


# ---------------------------------------------------------------------------- номера позиций на разрезе СБ
W_PART = {"box": 5.0, "film": 6.0}       # вес пересечения чужой детали выноской (остальные детали 10)


def seg_len_in_rects(p, q, R):
    """Длина части отрезка pq внутри каждого прямоугольника R (m×4: x0 y0 x1 y1)."""
    if not len(R):
        return np.zeros(0)
    px, py = p
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = np.zeros(len(R)), np.ones(len(R))
    for pp, qq in ((-dx, px - R[:, 0]), (dx, R[:, 2] - px), (-dy, py - R[:, 1]), (dy, R[:, 3] - py)):
        if abs(pp) < 1e-12:
            t0 = np.where(qq < 0, 2.0, t0)
        else:
            r = qq / pp
            if pp < 0:
                t0 = np.maximum(t0, r)
            else:
                t1 = np.minimum(t1, r)
    return np.clip(t1 - t0, 0.0, None) * math.hypot(dx, dy)


def ell_cross(p, q, e):
    """Число пересечений отрезка pq с эллипсом e = (cx, cy, a, b)."""
    cx, cy, a, b = e
    x0, y0 = (p[0] - cx) / a, (p[1] - cy) / b
    dx, dy = (q[0] - cx) / a - x0, (q[1] - cy) / b - y0
    A = dx * dx + dy * dy
    Bq = 2 * (x0 * dx + y0 * dy)
    D = Bq * Bq - 4 * A * (x0 * x0 + y0 * y0 - 1)
    if A < 1e-12 or D <= 0:
        return 0
    s = math.sqrt(D)
    return sum(1 for t in ((-Bq - s) / (2 * A), (-Bq + s) / (2 * A)) if 0.0 <= t <= 1.0)


def ell_pts(e, n=72):
    cx, cy, a, b = e
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.column_stack([cx + a * np.cos(t), cy + b * np.sin(t)])


def seg_x(p1, p2, q1, q2):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(q1, q2, p1) * o(q1, q2, p2) <= 0 and o(p1, p2, q1) * o(p1, p2, q2) <= 0


def pt_seg(pt, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / L2))
    return math.hypot(pt[0] - a[0] - t * dx, pt[1] - a[1] - t * dy)


def seg_seg_dist(a, b, c, d):
    if seg_x(a, b, c, d):
        return 0.0
    return min(pt_seg(a, c, d), pt_seg(b, c, d), pt_seg(c, a, b), pt_seg(d, a, b))


def grow(b, d):
    return (b[0] - d, b[1] - d, b[2] + d, b[3] + d)


def layout_positions(sh, items, regs, ells, lines, boxes, soft, field, seed=1):
    """Номера позиций на разрезе (ГОСТ 2.109, 2.316): полки в строке над разрезом, в строке под ним и в колонке слева,
    точка выноски на своей детали. Выноска пересекает как можно меньше чужих деталей и обводов выносных элементов,
    не параллельна штриховке; выноски не пересекаются, не проходят через чужие номера и точки, полки не лежат на
    деталях, линиях и надписях.
    items [(номер, ключ детали)]; regs [(ключ, (x0, y0, x1, y1), штриховка)]; ells [(cx, cy, a, b)];
    lines [dict(kind="row", y, lo, hi) | dict(kind="col", x, lo, hi)]; boxes - занятые места; soft - отрезки без
    учёта в sh.segs (осевые, условные). -> [(номер, ключ, точка, полка, вправо)], [номера без места]"""
    keys = [r[0] for r in regs]
    R = np.array([r[1] for r in regs], float).reshape(-1, 4)
    RG = R + np.array([-1.2, -1.2, 1.2, 1.2])                  # те же детали с запасом 1,2 мм (проход вплотную)
    RX = R + np.array([-0.8, 0.0, 0.8, 0.0])                   # щель уже 1,6 мм (штырь в отверстии) не проход
    hatched = np.array([bool(r[2]) for r in regs])
    A = seg_array(sh)
    So = np.array([(p[0], p[1], q[0], q[1]) for p, q in soft], float).reshape(-1, 4)
    EP = [ell_pts(e) for e in ells]
    cands = {}
    for n, key in items:
        mine = [i for i, kk in enumerate(keys) if kk == key]
        tips = []
        for i in mine:
            x0, y0, x1, y1 = R[i]
            xs = [(x0 + x1) / 2] if x1 - x0 < 1.6 else sorted(set(list(np.arange(x0 + 0.7, x1 - 0.7 + 1e-9, 1.6)) +
                                                                  [x0 + 0.7, x1 - 0.7]))
            ys = [(y0 + y1) / 2] if y1 - y0 < 1.6 else sorted(set(list(np.arange(y0 + 0.7, y1 - 0.7 + 1e-9, 1.6)) +
                                                                  [y0 + 0.7, y1 - 0.7]))
            # соседние по горизонтали чужие детали (штырь в отверстии платы, штырь в расточке втулки): точка выноски
            # рядом с ними не ставится на их уровне, иначе непонятно, к чему относится номер
            side_ = [j for j in range(len(R)) if keys[j] != key and (R[j][2] <= x0 + 1e-6 or R[j][0] >= x1 - 1e-6)
                     and min(abs(R[j][2] - x0), abs(R[j][0] - x1)) < 2.0]
            for x in xs:
                for y in ys:
                    if any(keys[j] != key and R[j][0] < x < R[j][2] and R[j][1] < y < R[j][3] for j in range(len(R))):
                        continue
                    if any(R[j][1] - 0.5 < y < R[j][3] + 0.5 and min(abs(x - R[j][0]), abs(x - R[j][2])) < 3.0
                           for j in side_):
                        continue
                    tips.append((float(x), float(y), i, tuple(side_)))
        if len(tips) > 70:
            idx = sorted(set(np.linspace(0, len(tips) - 1, 70).round().astype(int)))
            tips = [tips[i] for i in idx]
        w = E.cw(E.S50) * len(str(n)) + 3
        L = []
        for tx, ty, i_own, side_ in tips:
            tip = (tx, ty)
            for ln in lines:
                if ln["kind"] == "row":
                    dy = abs(ln["y"] - tip[1])
                    if dy < 6.0:
                        continue
                    att_all = [(float(x), ln["y"]) for x in np.arange(max(ln["lo"], tip[0] - 1.5 * dy),
                                                                      min(ln["hi"], tip[0] + 1.5 * dy) + 1e-9, 2.0)]
                else:
                    if tip[0] - ln["x"] < 6.0:
                        continue
                    att_all = [(ln["x"], float(y)) for y in np.arange(ln["lo"], ln["hi"] + 1e-9, 2.0)]
                for att in att_all:
                    dxv, dyv = att[0] - tip[0], att[1] - tip[1]
                    ang = math.degrees(math.atan2(abs(dyv), abs(dxv)))
                    if ln["kind"] == "row":
                        if ang < 33.0:
                            continue
                        right = att[0] >= tip[0]
                    else:
                        if not 15.0 <= ang <= 70.0:
                            continue
                        right = False
                    xa, xb = (att[0], att[0] + w) if right else (att[0] - w, att[0])
                    sbox = (xa - 0.5, att[1] - 0.6, xb + 0.5, att[1] + 7.0)
                    if not (field[0] <= sbox[0] and sbox[2] <= field[2] and field[1] <= sbox[1] and sbox[3] <= field[3]):
                        continue
                    if any(box_hit(sbox, b) for b in boxes):
                        continue
                    gb = grow(sbox, 2.0)                        # полка с номером не ближе 2 мм к деталям
                    if len(R) and np.any((R[:, 0] < gb[2]) & (gb[0] < R[:, 2]) & (R[:, 1] < gb[3]) & (gb[1] < R[:, 3])):
                        continue
                    if not box_free(sbox, A, []) or (len(So) and not box_free(sbox, So, [])):
                        continue
                    if any(np.any((P_[:, 0] > sbox[0]) & (P_[:, 0] < sbox[2]) & (P_[:, 1] > sbox[1]) &
                                  (P_[:, 1] < sbox[3])) for P_ in EP):
                        continue
                    if any(_clip_seg(tip, att, *b) for b in boxes):
                        continue
                    lens = seg_len_in_rects(tip, att, R)
                    lens_x = seg_len_in_rects(tip, att, RX)
                    # участок выноски внутри своей детали не виден (деталь белая поверх линии): он не должен идти
                    # мимо соседней детали (штырь сквозь плату), иначе точка оторвана от видимой выноски
                    ll = math.hypot(dxv, dyv)
                    y_ex = ty + (lens[i_own] / ll if ll > 0 else 0.0) * dyv
                    lo_, hi_ = min(ty, y_ex), max(ty, y_ex)
                    if any(R[j][1] - 0.3 < hi_ and lo_ < R[j][3] + 0.3 and min(abs(tx - R[j][0]), abs(tx - R[j][2])) < 3.0
                           for j in side_):
                        continue
                    crossed = {keys[j] for j in np.nonzero(lens_x > 0.3)[0] if keys[j] != key}
                    sc = sum(W_PART.get(kk, 10.0) for kk in crossed)
                    near = {keys[j] for j in np.nonzero(seg_len_in_rects(tip, att, RG) > 0.05)[0]
                            if keys[j] != key and keys[j] not in crossed}
                    sc += 3.0 * len(near)                       # проходит вплотную к чужой детали
                    sc += 6.0 * sum(ell_cross(tip, att, e) for e in ells)
                    if abs(ang - 45.0) < 8.0 and np.any((lens > 0.3) & hatched):
                        sc += 8.0                           # параллельно штриховке
                    sc += 0.01 * math.hypot(dxv, dyv) + 0.02 * abs(ang - (65.0 if ln["kind"] == "row" else 40.0))
                    L.append((sc, tip, att, right, sbox))
        L.sort(key=lambda t: t[0])
        cands[n] = L[:220]
        if os.environ.get("CUBE_DRW_DEBUG"):
            print("   поз. %d (%s): точек %d, вариантов %d, лучшие %s" % (n, key, len(tips), len(L), [
                "%.1f (%.0f; %.0f)->(%.0f; %.0f)" % (c_[0], c_[1][0], c_[1][1], c_[2][0], c_[2][1]) for c_ in L[:3]]))

    def compatible(tip, att, sbox, placed):
        for _, _, _, tip2, att2, _, sbox2 in placed:
            if box_hit(grow(sbox, 3.0), sbox2):                 # полки не теснее 6 мм
                return False
            if seg_seg_dist(tip, att, tip2, att2) < 1.2:
                return False
            if _clip_seg(tip, att, *sbox2) or _clip_seg(tip2, att2, *sbox):
                return False
            if pt_seg(tip2, tip, att) < 1.6 or pt_seg(tip, tip2, att2) < 1.6:
                return False
        return True
    import random
    rng = random.Random(seed)
    hard = sorted(items, key=lambda it: -(cands[it[0]][0][0] if cands[it[0]] else 1e9))
    orders = [hard, list(items)] + [rng.sample(list(items), len(items)) for _ in range(60)]
    def crowd(tip, att, sbox, placed):
        """Мягкий штраф за тесноту: полки ближе 8 мм, выноски ближе 4 мм друг к другу."""
        pen = 0.0
        for _, _, _, tip2, att2, _, sbox2 in placed:
            if box_hit(grow(sbox, 4.0), sbox2):
                pen += 2.0
            pen += 1.5 * max(0.0, 4.0 - seg_seg_dist(tip, att, tip2, att2)) / 4.0
        return pen
    best = None
    for order in orders:
        placed, cost, miss = [], 0.0, []
        for n, key in order:
            pick, seen = None, 0
            for sc, tip, att, right, sbox in cands[n]:
                if not compatible(tip, att, sbox, placed):
                    continue
                tot = sc + crowd(tip, att, sbox, placed)
                if pick is None or tot < pick[0]:
                    pick = (tot, n, key, tip, att, right, sbox)
                seen += 1
                if seen >= 25:
                    break
            if pick is None:
                miss.append(n)
                continue
            placed.append(pick)
            cost += pick[0]
        cost += 1000.0 * len(miss)
        if best is None or cost < best[0] - 1e-9:
            best = (cost, placed, miss)
    _, placed, miss = best
    return [(n, key, tip, att, right) for _, n, key, tip, att, right, _ in sorted(placed, key=lambda t: t[1])], miss


def dmark_ell(sh, e, letter, pos, right=True):
    """Выносной элемент на разрезе (ГОСТ 2.305): тонкий овал вокруг места, выноска от овала, буква над полкой.
    Овал рисуется отрезками, чтобы попасть в DXF листа."""
    pts = ell_pts(e, 96)
    for p, q in zip(pts, np.roll(pts, -1, axis=0)):
        sh.line(tuple(p), tuple(q), E.LW_THIN, track=False)
    cx, cy, a, b = e
    d = (pos[0] - cx, pos[1] - cy)
    s = 1.0 / math.sqrt((d[0] / a) ** 2 + (d[1] / b) ** 2)
    p0 = (cx + s * d[0], cy + s * d[1])
    sh.line(p0, pos, E.LW_THIN)
    x2 = pos[0] + (7 if right else -7)
    sh.line(pos, (x2, pos[1]), E.LW_THIN)
    sh.text((pos[0] + x2) / 2, pos[1] + 0.8, letter, va="bottom", size=E.S50)
    return p0


def sb_tt(G):
    tt = _sb_tt_fs(G) if G.get("st") else _sb_tt(G)
    rb = [str(POS[B.key]) for B in G["boards"] if any(c["isl"] for c in board_feats(B))]   # платы с кольцевыми зазорами
    if rb:                                # маска и лак над зазорами меняют ёмкости: запрет и для собранной антенны
        i = next(i for i, s in enumerate(tt) if s.startswith("Мостики припоя"))
        tt[i] += " " + SB_MASK_TT % ", ".join(rb)
    if G.get("film"):                     # реальный стек: прокладка клеится или прижимается без воздуха (после установки)
        i = next(i for i, s in enumerate(tt) if s.startswith("Антенну устанавливать на грань"))
        tt.insert(i + 1, film_tt_for(G["P"]))
    return tt


def _sb_tt_fs(G):
    """ТТ сборочного чертежа исполнения на покупных стойках (позиции POS_FS)."""
    a = G["box"]["a"]
    p = POS
    lap = G["parts"]["feed"].get("lap") or FEED_LAP
    return [
        "* Размеры для справок.",
        "Платы поз. %d-%d ставить медью вверх и паять припоем поз. %d только сверху, до установки следующей платы. "
        "Сначала паять штыри поз. %d, %d в плате поз. %d и кабель поз. %d со штырём поз. %d, затем штыри поз. %d в "
        "плате поз. %d. Затем к плате поз. %d привернуть винтами поз. %d стойки поз. %d (головки сверху), надеть её "
        "на штыри поз. %d, %d до упора стоек в медь платы поз. %d и паять к ней штыри. Так же плату поз. %d со "
        "стойками поз. %d надеть на штыри поз. %d, %d до упора стоек в медь платы поз. %d и паять к ней штыри." % (
            p["bot"], p["disk"], p["solder"], p["pin_hat"], p["jump"], p["bot"], p["cable"], p["feed"], p["pin_disk"],
            p["hat"], p["hat"], p["screw"], p["st_hat"], p["pin_hat"], p["jump"], p["bot"], p["disk"], p["st_disk"],
            p["pin_disk"], p["feed"], p["hat"]),
        "Штыри поз. %d, %d, %d ставить в плату перпендикулярно ей до упора торцом в плоскую опору (торец заподлицо с "
        "низом платы). Припой на нижней стороне плат и в окнах меди не допускается." % (
            p["pin_hat"], p["pin_disk"], p["jump"]),
        "Стойки поз. %d, %d опираются торцами на медь плат поз. %d, %d всей площадью торца, припой под торцами стоек "
        "не допускается. Винты поз. %d затягивать без перекоса плат." % (
            p["st_hat"], p["st_disk"], p["bot"], p["hat"], p["screw"]),
        "Кабель поз. %d пропустить снизу в отверстие платы поз. %d, торец оболочки и диэлектрика заподлицо с медью, "
        "оплётку распустить и пропаять к меди по окружности отверстия, жилу отогнуть и припаять к нижнему концу "
        "штыря поз. %d сбоку внахлёст на длине %s мм (выносной элемент Б)." % (p["cable"], p["bot"], p["feed"],
                                                                                 fm(lap)),
        "Штырь поз. %d проходит окно меди платы поз. %d без касания, паять его только к островку платы поз. %d." % (
            p["feed"], p["hat"], p["disk"]),
        "Концы штырей выступают над медью плат на величину от 0,2 до 0,8 мм.",
        "Мостики припоя между кольцами перемычек и медью платы поз. %d, между островком и медью платы поз. %d не "
        "допускаются." % (p["hat"], p["disk"]),
        "Сопротивление изоляции между центральной жилой и оплёткой кабеля поз. %d не менее 10 МОм. Медь плат поз. "
        "%d-%d, кроме островка платы поз. %d, соединена с оплёткой." % (p["cable"], p["bot"], p["disk"], p["disk"]),
        ("Коэффициент стоячей волны по напряжению антенны, установленной на эталонный ящик %s×%s×%s мм с "
         "отверстием ⌀%s, в полосах частот 880-960 и 1710-1880 МГц не более 1,5%s."
         % (fm(a), fm(a), fm(a), fm(G["box"]["dh"]),
            (" под колпаком по %sМЧ" % G["des"]["asm"]) if ST.exe(G["P"]) == "cap" else "")),
        "Антенну устанавливать на грань ящика через прокладку поз. %d, отверстие прокладки соосно отверстию ⌀%s "
        "грани. Металлический крепёж не применять." % (p["film"], fm(G["box"]["dh"])),
        "Ящик и кабель показаны условно, толщина меди и галтели припоя на разрезе показаны условно."]


def _sb_tt(G):
    P = G["P"]
    cb = G["parts"]["sl_hat"]["cb"]
    a = G["box"]["a"]
    return [
        "* Размеры для справок.",
        "Платы поз. 1-3 ставить медью вверх и паять припоем поз. 12 только сверху, до установки следующей платы. "
        "Сначала паять штыри поз. 4, 6 в плате поз. 1 и кабель поз. 11 со штырём поз. 7, затем штыри поз. 5 в плате "
        "поз. 2, затем ставить втулки поз. 8 и плату поз. 2 и паять к ней штыри поз. 4, 6, затем ставить втулки "
        "поз. 9 и плату поз. 3 и паять к ней штыри поз. 5, 7.",
        "Штыри поз. 4, 5, 6 ставить в плату перпендикулярно ей до упора торцом в плоскую опору (торец заподлицо с "
        "низом платы). Припой на нижней стороне плат и в окнах меди не допускается.",
        "Втулки поз. 8, 9 устанавливать расточкой вниз, платы поз. 2, 3 прижимать к втулкам до окончания пайки. "
        "Галтель припоя у основания штырей поз. 4, 5 не выше 0,6 мм и не шире ⌀%s мм." % fm(cb - 0.1, 2),
        "Кабель поз. 11 пропустить снизу в отверстие платы поз. 1, торец оболочки заподлицо с медью, оплётку "
        "распустить и пропаять к меди платы поз. 1 по окружности отверстия, центральную жилу впаять в гнездо "
        "штыря поз. 7. Длина открытой жилы не более 1 мм.",
        "Штырь поз. 7 проходит окно меди платы поз. 2 без касания, паять его только к островку платы поз. 3.",
        "Концы штырей выступают над медью плат на величину от 0,2 до 0,8 мм.",
        "Мостики припоя между кольцами перемычек и медью платы поз. 2, между островком и медью платы поз. 3 не "
        "допускаются.",
        "Сопротивление изоляции между центральной жилой и оплёткой кабеля поз. 11 не менее 10 МОм. Медь плат "
        "поз. 1-3, кроме островка платы поз. 3, соединена с оплёткой.",
        "Коэффициент стоячей волны по напряжению антенны, установленной на эталонный ящик %s×%s×%s мм с "
        "отверстием ⌀%s, в полосах частот 880-960 и 1710-1880 МГц не более 1,5."
        % (fm(a), fm(a), fm(a), fm(G["box"]["dh"])),
        "Антенну устанавливать на грань ящика через прокладку поз. 10, отверстие прокладки соосно отверстию ⌀%s "
        "грани. Металлический крепёж не применять." % fm(G["box"]["dh"]),
        "Ящик и кабель показаны условно, толщина меди и галтели припоя на разрезе показаны условно."]


def sheet_sb(pk, G):
    Z = G["Z"]
    des = G["des"]
    rays = cut_rays(G)
    fs_ = bool(G.get("st"))
    sr = max(it["s"] + max(it["r"], G["parts"].get({"pin_disk": "sl_disk", "pin_hat": "sl_hat"}.get(it["role"], ""),
                                                                {"od": 0})["od"] / 2) for it in rays[0]["items"]) + 4.0
    sl = max(it["s"] + max(it["r"], G["parts"].get({"pin_disk": "sl_disk", "pin_hat": "sl_hat"}.get(it["role"], ""),
                                                                {"od": 0})["od"] / 2) for it in rays[1]["items"]) + 4.0
    mass = sum(b.mass for b in G["boards"]) + sum(p["n"] * p["mass"] for kk, p in G["parts"].items())
    sh = E.Sheet("A3", title="Антенна печатная двухдиапазонная\nСборочный чертёж", code=des["asm"] + "СБ",
                 material="", scale="1:1", mass=kg(mass), sheet="1", sheets="2")
    # масштаб разреза: 4:1, а если разрез до угла платы шляпы (исполнение на стойках) не оставляет колонке ТТ 112 мм,
    # крупнейший из ряда ГОСТ 2.302, при котором оставляет
    k = 4.0
    ztop_ = Z["zdc"] + PROT
    xs_ = 0.0                             # сдвиг разреза вправо (запас слева)
    if fs_:
        ztop_ = max(ztop_, Z["zd1"] + G["parts"]["screw"]["head_k"])
        for k_ in (4.0, 2.5, 2.0):
            k = k_
            if 412.0 - (34.0 + xs_ + (sl + sr) * k_ + 25.0) >= 112.0:
                break
    ox = 34.0 + xs_ + sl * k
    oz = 271.0 - k * ztop_ - 14.0
    G["sb_scale"] = k
    regs = []
    draw_cut(sh, G, rays, ox, oz, k, (sl, sr), regs=regs)
    P = lambda s, z: (ox + k * s, oz + k * z)
    xr = P(sr, 0)[0]
    top = P(0, ztop_)[1]
    # ---- размеры по высоте (справа)
    if fs_:                               # зазоры задают покупные стойки: размеры справочные
        vd(sh, P(sr, Z["zbc"]), P(sr, Z["zh0"]), xr + 8, "%s*" % fm(G["parts"]["st_hat"]["L"], 2))
        vd(sh, P(sr, Z["zhc"]), P(sr, Z["zd0"]), xr + 8, "%s*" % fm(G["parts"]["st_disk"]["L"], 2))
    else:
        vd(sh, P(sr, Z["zbc"]), P(sr, Z["zh0"]), xr + 8, "%s±%s" % (fm(G["parts"]["sl_hat"]["L"], 2),
                                                                   fm(SL_TOL["sl_hat"])))
        vd(sh, P(sr, Z["zhc"]), P(sr, Z["zd0"]), xr + 8, "%s±%s" % (fm(G["parts"]["sl_disk"]["L"], 2),
                                                                   fm(SL_TOL["sl_disk"])))
    vd(sh, P(sr + 4.0, 0), P(sr, Z["zdc"]), xr + 19, fm(Z["zdc"], 2) + "*")
    xl = P(-sl, 0)[0]
    if fs_:                               # наибольшая высота: от грани до верха головок винтов на плате диска (слева)
        sd_ = max(it["s"] for it in rays[1]["items"] if it["role"] == "st_disk") + G["parts"]["screw"]["head_d"] / 2
        vd(sh, P(-sd_, ztop_), P(-sl, 0), xl - 3.0, fm(ztop_, 2) + "*")
    E.view_label(sh, xl + 32, top + 12, "А-А", E.scale_str(k))
    boxes = [(xl + 4, top + 6, xl + 62, top + 19)]        # обозначение разреза с запасом: номера к нему не жмутся
    # ---- выносные элементы Б, В, Г: овалы по полям их изображений на листе 2
    ells = []
    for letter, s0, s1, z0, z1 in sb_wins(G, rays):
        c = P((s0 + s1) / 2, (z0 + z1) / 2)
        ells.append((letter, (c[0], c[1], ((s1 - s0) / 2 + 0.3) * k, ((z1 - z0) / 2 + 0.3) * k)))
    # ---- номера позиций: строки над и под разрезом, колонка слева; выноски с наименьшим числом пересечений
    top_row = top + 8.0
    bot_row = P(0, -7.0)[1] - 10.0
    keys_ = ("bot", "hat", "disk", "pin_hat", "pin_disk", "jump", "feed", "film", "st_hat", "st_disk", "screw",
             "cable") if fs_ else ("bot", "hat", "disk", "pin_hat", "pin_disk", "jump", "feed", "sl_hat", "sl_disk",
                                   "film", "cable")
    items = [(POS[kk], kk) for kk in keys_]
    lines = [dict(kind="row", y=top_row, lo=xl + 1.0, hi=xr - 1.0), dict(kind="row", y=bot_row, lo=xl + 1.0, hi=xr - 1.0)]
    if not fs_:                           # на стойках слева размер наибольшей высоты: номера только в строках
        lines.append(dict(kind="col", x=xl - 1.5, lo=bot_row + 9.0, hi=top_row - 9.0))
    pf_ = G["parts"]["feed"]
    soft = [(P(0, -7.0 - 1.5), P(0, pf_["z0"] + pf_["L"] + 2.0))]          # осевая штыря питания и кабеля
    placed, miss = layout_positions(sh, items, regs, [e for _, e in ells], lines, boxes, soft,
                                    field=(21.5, 6.0, xr + 22.0, 287.0))      # правее колонка ТТ (xr + 25)
    for n in miss:
        warn("СБ: выноске поз. %d нет места без пересечений с другими выносками" % n)
    leaders = []
    for n, key, tip, att, right in placed:
        posn(sh, tip, att, n, right=right)
        w = E.cw(E.S50) * len(str(n)) + 3
        xa, xb = (att[0], att[0] + w) if right else (att[0] - w, att[0])
        boxes.append((xa - 0.5, att[1] - 0.6, xb + 0.5, att[1] + 7.0))
        leaders.append((tip, att))
    # ---- буквы выносных элементов: полка рядом с овалом, выноска не пересекает выноски позиций и детали
    R_ = np.array([r[1] for r in regs], float).reshape(-1, 4)
    zone = (xl - 12.0, bot_row - 4.0, xr + 22.0, 287.0)
    for letter, e in ells:
        cx, cy, a, b = e
        best = None
        for L in (3.0, 5.0, 8.0, 11.0, 15.0, 20.0):
            for ang in (150, 30, 120, 60, 165, 15, 135, 45, 210, -30, 105, 75, 195, -15, 240, -60, 270, 90):
                u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
                s_ = 1.0 / math.sqrt((u[0] / a) ** 2 + (u[1] / b) ** 2)
                p0 = (cx + s_ * u[0], cy + s_ * u[1])
                pos = (p0[0] + u[0] * L, p0[1] + u[1] * L)
                right = u[0] >= 0
                x2 = pos[0] + (7 if right else -7)
                tb = (min(pos[0], x2) - 0.5, pos[1] - 0.5, max(pos[0], x2) + 0.5, pos[1] + 7.2)
                if not free(sh, tb, boxes, soft, zone):
                    continue
                if len(R_) and np.any((R_[:, 0] < tb[2]) & (tb[0] < R_[:, 2]) & (R_[:, 1] < tb[3]) & (tb[1] < R_[:, 3])):
                    continue
                if any(np.any((P_[:, 0] > tb[0]) & (P_[:, 0] < tb[2]) & (P_[:, 1] > tb[1]) & (P_[:, 1] < tb[3]))
                       for P_ in [ell_pts(e2) for _, e2 in ells]):
                    continue
                if seg_cross_boxes(p0, pos, boxes) or any(seg_seg_dist(p0, pos, t_, a_) < 1.0 for t_, a_ in leaders):
                    continue
                ncr = int(np.sum(seg_len_in_rects(p0, pos, R_) > 0.3)) if len(R_) else 0
                sc = 10.0 * ncr + L
                if best is None or sc < best[0]:
                    best = (sc, pos, right, tb, p0)
            if best is not None and best[0] < 10.0:
                break
        if best is None:
            warn("СБ: букве выносного элемента %s нет места" % letter)
            best = (0.0, (cx - a - 6.0, cy + b), False, None, None)
        p0 = dmark_ell(sh, e, letter, best[1], right=best[2])
        if best[3]:
            boxes.append(best[3])
        leaders.append((p0, best[1]))
    # ---- вид сверху 1:1 (вид на плату диска), линия ломаного разреза
    kp = 1.0
    cxp, cyp = 112.0, 64.0
    tr = T(cxp, cyp, kp)
    hat, disk = G["hat"], G["disk"]
    outline(sh, [tr(hat.x1, hat.y1), tr(hat.x2, hat.y1), tr(hat.x2, hat.y2), tr(hat.x1, hat.y2)])
    outline(sh, [tr(disk.x1, disk.y1), tr(disk.x2, disk.y1), tr(disk.x2, disk.y2), tr(disk.x1, disk.y2)])
    for g in disk.groups:
        for s_ in g.pos + g.neg:
            if s_.kind == "circ":
                sh.circle(tr(s_.xc, s_.yc), s_.r * kp, E.LW_MAIN)
    for pp in G["pins"]:
        c = tr(pp["x"], pp["y"])
        if pp["role"] == "pin_disk":
            sh.circle(c, pp["r"] * kp, E.LW_MAIN)
        else:
            inside = disk.x1 < pp["x"] < disk.x2 and disk.y1 < pp["y"] < disk.y2
            sh.ax.add_patch(Circle(c, pp["r"] * kp, fc="none", ec="k", lw=E.LW_THIN * E.PT, ls=(0, (2, 1)) if inside
                                   else "-"))
    sh.circle(tr(G["feed"]["x"], G["feed"]["y"]), G["feed"]["r"] * kp, E.LW_MAIN)
    if fs_:                               # головки винтов стоек (видны сверху на платах шляпы и диска)
        hd_ = G["parts"]["screw"]["head_d"] / 2
        for (x_, y_) in G["parts"]["screw"]["xy"]:
            sh.circle(tr(x_, y_), hd_ * kp, E.LW_MAIN)
    axis(sh, (tr(0, 0)[0], tr(0, hat.y1)[1] - 5), (tr(0, 0)[0], tr(0, hat.y2)[1] + 5))
    axis(sh, (tr(hat.x1, 0)[0] - 5, tr(0, 0)[1]), (tr(hat.x2, 0)[0] + 5, tr(0, 0)[1]))
    hd(sh, tr(hat.x1, hat.y2), tr(hat.x2, hat.y2), tr(0, hat.y2)[1] + 9, fm(hat.w) + "*")
    vd(sh, tr(hat.x1, hat.y1), tr(hat.x1, hat.y2), tr(hat.x1, 0)[0] - 9, fm(hat.hgt) + "*")
    c0 = tr(0, 0)
    for ray in rays:                               # штрихи в месте перегиба
        u = ray["u"]
        sh.line(c0, (c0[0] + u[0] * 6.0, c0[1] + u[1] * 6.0), 1.0, track=False)
    u1, u2 = rays[0]["u"], rays[1]["u"]
    e1 = max(hat.s_edge(u1), disk.s_edge(u1)) + 3.0
    e2 = max(hat.s_edge(u2), disk.s_edge(u2)) + 3.0
    v1 = (-u1[1], u1[0]) if (-u1[1]) * 0 + u1[0] >= 0 else (u1[1], -u1[0])
    rot = math.pi - rays[1]["a"] + rays[0]["a"]   # поворот луча 2 до совмещения с продолжением луча 1
    v2 = (math.cos(math.atan2(v1[1], v1[0]) - rot), math.sin(math.atan2(v1[1], v1[0]) - rot))
    E.cutmark(sh, (c0[0] + u1[0] * (e1 + 8), c0[1] + u1[1] * (e1 + 8)), (-u1[0], -u1[1]), "А", v1)
    E.cutmark(sh, (c0[0] + u2[0] * (e2 + 8), c0[1] + u2[1] * (e2 + 8)), (-u2[0], -u2[1]), "А", v2)
    # ---- ТТ (от размера полной высоты на xr + 19 отступ 6 мм: колонка шире, ТТ с прилеганием прокладки и запретом лака
    # помещаются над основной надписью)
    xt = xr + 25.0
    sh.tnotes(sb_tt(G), x=xt, y=sh.stamp_top + 5, width=412.0 - xt, step=4.8)   # шаг строк 4,8 > 1,7h (ГОСТ 2.304)
    pk.add(sh, des["asm"] + "СБ", "Антенна печатная двухдиапазонная. Сборочный чертёж", "A3", "1:1", "1", "2",
           kind="Сборочный_чертёж_лист1")
    G["sb2_fmt"] = sheet_sb2(pk, G, rays)


def buy_names(G):
    """Наименования покупных изделий исполнения на стойках (таблица состава, паспорт, наглядный лист):
    {ключ: (наименование, примечание)}."""
    pa = G["parts"]
    out = {}
    for k in ("st_hat", "st_disk"):
        p = pa[k]
        out[k] = ("Стойка %s×%s %s, ПА66, под ключ %s" % (ST.STANDOFF["thread"], fm(p["L"], 2), ST.STANDOFF["kind"],
                                                       fm(p["s"], 2)), p.get("example") or "")
    sc = pa["screw"]
    out["screw"] = ("Винт %s×%s с цилиндрической головкой, ПА66" % (ST.SCREW["thread"], fm(sc["L"])), sc["std"])
    out["cable"] = ("Кабель радиочастотный 50 Ом ⌀%s (типа RG-316)" % fm(CAB["od"]), "длина по месту")
    return out


def comp_rows(G):
    d = G["des"]
    pa = G["parts"]
    rows = [["", "", "Документация", "", ""],
            ["", d["asm"] + "СБ", "Сборочный чертёж", "", ""],
            ["", "", "Детали", "", ""]]
    if G.get("st"):                       # исполнение на стойках: прокладка - деталь поз. 8, стойки и винты покупные
        for key in ("bot", "hat", "disk", "pin_hat", "pin_disk", "jump", "feed", "film"):
            n = 1 if key in ("bot", "hat", "disk") else pa[key]["n"]
            note_ = {"film": "плёнка %s мм" % fm(pa["film"]["t"] if pa["film"]["t"] > 1e-9 else 0.1)}.get(key, "")
            rows.append([str(POS[key]), d[key], TITLE[key], str(n), note_])
        bn = buy_names(G)
        rows.append(["", "", "Прочие изделия", "", ""])
        for key in ("st_hat", "st_disk", "screw", "cable"):
            rows.append([str(POS[key]), "", bn[key][0], "1" if key == "cable" else str(pa[key]["n"]), bn[key][1]])
        rows += [["", "", "Материалы", "", ""],
                 [str(POS["solder"]), "", "Припой ПОС 61 ГОСТ 21931-76", "", "по потребности"]]
        return rows
    for key in ("bot", "hat", "disk", "pin_hat", "pin_disk", "jump", "feed", "sl_hat", "sl_disk", "film"):
        n = 1 if key in ("bot", "hat", "disk") else pa[key]["n"]
        note_ = {"sl_hat": SL_MAT["short"], "sl_disk": SL_MAT["short"],
                 "film": "плёнка %s мм" % fm(pa["film"]["t"] if pa["film"]["t"] > 1e-9 else 0.1)}.get(key, "")
        rows.append([str(POS[key]), d[key], TITLE[key], str(n), note_])
    rows += [["", "", "Прочие изделия", "", ""],
             [str(POS["cable"]), "", "Кабель радиочастотный 50 Ом ⌀%s (типа RG-316)" % fm(CAB["od"]), "1",
              "длина по месту"],
             ["", "", "Материалы", "", ""],
             [str(POS["solder"]), "", "Припой ПОС 61 ГОСТ 21931-76", "", "по потребности"]]
    return rows


def sb_wins(G, rays):
    """Поля изображений выносных элементов Б (ввод кабеля), В (перемычка и кольцо), Г (штырь питания на островке):
    (буква, s0, s1, z0, z1) в мм модели вдоль разреза. По ним же овалы на листе 1."""
    Z = G["Z"]
    jx = [it["s"] for it in rays[0]["items"] if it["role"] == "jump"]
    sj = jx[0] if jx else 7.0
    pf = G["parts"]["feed"]
    zb_ = (pf["z0"] + (pf.get("lap") or FEED_LAP) + 0.8) if not pf.get("cup") else Z["zbc"] + 2.0  # видна пайка внахлёст
    return [("Б", -4.2, 4.2, -1.6, zb_), ("В", sj - 3.0, sj + 3.0, Z["zh0"] - 0.9, Z["zhc"] + 1.3),
            ("Г", -4.5, 4.5, Z["zd0"] - 0.9, Z["zdc"] + 1.3)]


def draw_sb_detail(sh, G, rays, win, x0, y0, kd=10.0):
    """Выносной элемент сборочного чертежа (те же построения, что разрез, обрезка волнистой линией)."""
    Z = G["Z"]
    letter, s0, s1, z0, z1 = win
    w, h = (s1 - s0) * kd, (z1 - z0) * kd
    ox, oz = x0 - s0 * kd, y0 - z0 * kd
    m0 = mark(sh)
    draw_cut(sh, G, rays, ox, oz, kd, (max(-s0, 0) + 2, max(s1, 0) + 2), cu_t=0.8, fil=0.3, cable_bot=z0 - 1.0,
             track=True)
    clip_frame(sh, m0, x0, y0, w, h)
    E.view_label(sh, x0 + w / 2, y0 + h + 9, letter, E.scale_str(kd))
    P = lambda s, z: (ox + kd * s, oz + kd * z)
    if letter == "Б":
        pf = G["parts"]["feed"]
        vd(sh, P(0.9, Z["zbc"]), P(0.9, pf["z0"]), x0 + w + 9, "%s±0,2" % fm(Z["gport"]))
        sh.line(P(G["feed"]["r"], pf["z0"]), (x0 + w + 9 + 1.5, P(0, pf["z0"])[1]), E.LW_THIN)


def sheet_sb2(pk, G, rays):
    """Лист 2 сборочного чертежа: таблица состава и выносные элементы Б, В, Г 10:1, без пояснений (ТТ на листе 1,
    ГОСТ 2.316). Формат А4, если всё помещается, иначе А3."""
    des = G["des"]
    kd = 10.0
    wins = sb_wins(G, rays)
    rows = comp_rows(G)
    head = ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"]
    # блоки: ширина с размером справа у Б, высота с обозначением над полем
    blocks = [(wn, (wn[2] - wn[1]) * kd + (16.0 if wn[0] == "Б" else 0.0), (wn[4] - wn[3]) * kd) for wn in wins]
    sh = E.Sheet("A4", code=des["asm"] + "СБ", sheet="2", form="2a")
    widths = [10, 38, 86, 10, 36]
    x_lo, x_hi = 24.0, 203.0
    ytab = 274.0
    ybot = ytab - (len(rows) + 1) * 7.0
    # раскладка блоков строками под таблицей
    lines_, cur, wcur = [], [], 0.0
    for b in blocks:
        need = b[1] + (10.0 if cur else 0.0)
        if cur and wcur + need > x_hi - x_lo:
            lines_.append(cur)
            cur, wcur = [], 0.0
            need = b[1]
        cur.append(b)
        wcur += need
    if cur:
        lines_.append(cur)
    h_need = sum(max(b[2] for b in ln) + 13.0 for ln in lines_) + 6.0 * len(lines_)
    if ybot - 4.0 - h_need < sh.stamp_top + 4.0:
        plt.close(sh.fig)
        sheet_sb2_a3(pk, G, rays, rows, head, wins)
        return "A3"
    sh.table(x_lo + (x_hi - x_lo - sum(widths)) / 2, ytab, head, rows, widths, h=7.0)
    spare = (ybot - 4.0 - h_need) - (sh.stamp_top + 4.0)
    y = ybot - 4.0 - spare / 3.0
    for ln in lines_:
        hl = max(b[2] for b in ln)
        wl = sum(b[1] for b in ln) + 10.0 * (len(ln) - 1)
        x = (x_lo + x_hi) / 2 - wl / 2
        y_lab = y - 2.5                                      # обозначения изображений строки на одной высоте
        for wn, bw, bh in ln:
            draw_sb_detail(sh, G, rays, wn, x, y_lab - 9.0 - bh, kd)
            x += bw + 10.0
        y -= hl + 13.0 + 6.0 + spare / 3.0 / max(1, len(lines_))
    pk.add(sh, des["asm"] + "СБ", "Антенна печатная двухдиапазонная. Сборочный чертёж", "A4", "", "2", "2",
           kind="Сборочный_чертёж_лист2")
    return "A4"


def sheet_sb2_a3(pk, G, rays, rows, head, wins):
    """Запасной лист 2 формата А3 (таблица слева, выносные элементы справа и снизу), если на А4 не помещается."""
    des = G["des"]
    sh = E.Sheet("A3", code=des["asm"] + "СБ", sheet="2", form="2a")
    sh.table(28.0, 272.0, head, rows, [12, 42, 96, 12, 34], h=7.0)
    for wn, (x0, y0) in zip(wins, ((262.0, 196.0), (262.0, 110.0), (40.0, 80.0))):
        draw_sb_detail(sh, G, rays, wn, x0, y0)
    pk.add(sh, des["asm"] + "СБ", "Антенна печатная двухдиапазонная. Сборочный чертёж", "A3", "", "2", "2",
           kind="Сборочный_чертёж_лист2")


# ============================================================================================ DXF 1:1
def dxf_board(B, path):
    """Плата 1:1, начало координат в центре платы (как в таблице отверстий): OUTLINE - контур, COPPER - наружные
    контуры меди, COPPER_CUT - окна в меди, NPTH - неметаллизированные отверстия."""
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 4
    for name, col in (("OUTLINE", 7), ("COPPER", 1), ("COPPER_CUT", 3), ("NPTH", 5)):
        doc.layers.add(name, color=col)
    msp = doc.modelspace()
    cx, cy = B.cx, B.cy
    msp.add_lwpolyline([(B.x1 - cx, B.y1 - cy), (B.x2 - cx, B.y1 - cy), (B.x2 - cx, B.y2 - cy), (B.x1 - cx, B.y2 - cy)],
                       close=True, dxfattribs={"layer": "OUTLINE"})
    for g in B.groups:
        for s, lay in [(s, "COPPER") for s in g.pos] + [(s, "COPPER_CUT") for s in g.neg]:
            if s.kind == "circ":
                msp.add_circle((s.xc - cx, s.yc - cy), s.r, dxfattribs={"layer": lay})
                if s.ri > 0:
                    msp.add_circle((s.xc - cx, s.yc - cy), s.ri, dxfattribs={"layer": "COPPER_CUT"})
            else:
                for L, _ in s.loops():
                    msp.add_lwpolyline([(x - cx, y - cy) for x, y in L], close=True, dxfattribs={"layer": lay})
    for h in B.holes:
        msp.add_circle((h.x - cx, h.y - cy), h.d / 2, dxfattribs={"layer": "NPTH"})
    doc.saveas(str(path))


def dxf_film(G, path):
    import ezdxf
    p = G["parts"]["film"]
    x1, x2, y1, y2 = p["rect"]
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 4
    doc.layers.add("OUTLINE", color=7)
    msp = doc.modelspace()
    msp.add_lwpolyline([(x1 - cx, y1 - cy), (x2 - cx, y1 - cy), (x2 - cx, y2 - cy), (x1 - cx, y2 - cy)], close=True,
                       dxfattribs={"layer": "OUTLINE"})
    hx, hy, hdm = p["hole"]
    msp.add_circle((hx - cx, hy - cy), hdm / 2, dxfattribs={"layer": "OUTLINE"})
    doc.saveas(str(path))


# ============================================================================================ наглядный комплект
C30, S30 = math.cos(math.radians(30)), 0.5
PTFE_C = SL_MAT["color"]                 # цвет втулок на наглядных листах (по материалу)
FILM_C = ("#e8a33d", "#8a5a10")


class Iso:
    def __init__(self, ox, oy, s):
        self.ox, self.oy, self.s = ox, oy, s

    def p(self, x, y, z):
        return (self.ox + (x - y) * C30 * self.s, self.oy + (-(x + y) * S30 + z) * self.s)

    def pts(self, xyz):
        return [self.p(*q) for q in xyz]


def iso_slab(ax, I, x1, x2, y1, y2, z0, z1, top, side, ec, zo, top_draw=None, holes=()):
    """Плита: видимые грани +x и +y, верх; top_draw(ax, z) рисует медь на верхней грани; holes - (x, y, r)."""
    ax.add_patch(Polygon(I.pts([(x2, y1, z0), (x2, y2, z0), (x2, y2, z1), (x2, y1, z1)]), closed=True, fc=side,
                         ec=ec, lw=0.5, zorder=zo))
    ax.add_patch(Polygon(I.pts([(x1, y2, z0), (x2, y2, z0), (x2, y2, z1), (x1, y2, z1)]), closed=True, fc=side,
                         ec=ec, lw=0.5, zorder=zo))
    ax.add_patch(Polygon(I.pts([(x1, y1, z1), (x2, y1, z1), (x2, y2, z1), (x1, y2, z1)]), closed=True, fc=top,
                         ec=ec, lw=0.6, zorder=zo))
    if top_draw:
        top_draw(ax, z1, zo)
    for (hx, hy, hr) in holes:
        a = np.linspace(0, 2 * np.pi, 40)
        ax.add_patch(Polygon(I.pts([(hx + hr * math.cos(t), hy + hr * math.sin(t), z1) for t in a]), closed=True,
                             fc="#3a3a3a", ec="none", zorder=zo))


def iso_group(ax, I, g, z, fc, ec, zo, dx=0.0, dy=0.0):
    verts, codes = [], []
    for s, sign in [(s, True) for s in g.pos] + [(s, False) for s in g.neg]:
        for L, outer in s.loops(90):
            L = orient(L, outer == sign)
            Pp = I.pts([(x + dx, y + dy, z) for x, y in L])
            verts += Pp + [Pp[0]]
            codes += [MPath.MOVETO] + [MPath.LINETO] * (len(Pp) - 1) + [MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), fc=fc, ec=ec, lw=0.4, zorder=zo))


def iso_cyl(ax, I, x, y, r, z0, z1, fc, ec, zo, top=None, bore=None):
    from scipy.spatial import ConvexHull
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    b = [I.p(x + r * math.cos(t), y + r * math.sin(t), z0) for t in a]
    t_ = [I.p(x + r * math.cos(t), y + r * math.sin(t), z1) for t in a]
    pts = np.array(b + t_)
    hull = ConvexHull(pts)
    ax.add_patch(Polygon(pts[hull.vertices], closed=True, fc=fc, ec=ec, lw=0.5, zorder=zo))
    ax.add_patch(Polygon(t_, closed=True, fc=top or fc, ec=ec, lw=0.5, zorder=zo))
    if bore:
        ax.add_patch(Polygon([I.p(x + bore * math.cos(t), y + bore * math.sin(t), z1) for t in a], closed=True,
                             fc="#4a4a4a", ec=ec, lw=0.3, zorder=zo))


def iso_prism(ax, I, x, y, rel, z0, z1, fc, ec, zo):
    """Призма с основанием-многоугольником rel (вершины относительно (x, y)): контур боковых граней и верх."""
    from scipy.spatial import ConvexHull
    b = [I.p(x + u, y + v, z0) for u, v in rel]
    t_ = [I.p(x + u, y + v, z1) for u, v in rel]
    pts = np.array(b + t_)
    hull = ConvexHull(pts)
    ax.add_patch(Polygon(pts[hull.vertices], closed=True, fc=darken(fc, 0.12), ec=ec, lw=0.5, zorder=zo))
    ax.add_patch(Polygon(t_, closed=True, fc=fc, ec=ec, lw=0.5, zorder=zo))


def lighten(c, f=0.35):
    from matplotlib.colors import to_rgb
    r, g, b = to_rgb(c)
    return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f)


def darken(c, f=0.25):
    from matplotlib.colors import to_rgb
    r, g, b = to_rgb(c)
    return (r * (1 - f), g * (1 - f), b * (1 - f))


def simple_head(G):
    return "Антенна B8 + B3 на грань ящика %s мм (%s)" % (fm(G["box"]["a"]), G["des"]["asm"])


def kd_list_txt(G):
    """Перечень КД ЕСКД для подзаголовка наглядного листа 1 по обозначениям расчёта."""
    d = G["des"]
    if not G.get("st"):
        return ("МГТУ.464656.561СБ, платы МГТУ.758755.562, .563, МГТУ.758754.564, детали МГТУ.715111.565-568, "
                "713141.569, .570, 754142.571")
    n = lambda c: c.split(".")[-1]                # noqa: E731
    pins = sorted(int(n(d[k])) for k in ("pin_hat", "pin_disk", "jump", "feed"))
    pr = ("%s-%03d" % (d["pin_hat"].rsplit(".", 1)[0] + "." + "%03d" % pins[0], pins[-1])
          if pins == list(range(pins[0], pins[0] + 4)) else ", ".join(d[k] for k in ("pin_hat", "pin_disk", "jump", "feed")))
    return "%sСБ, платы %s, .%s, %s, детали %s, %s" % (d["asm"], d["bot"], n(d["hat"]), d["disk"], pr,
                                                       d["film"].replace("МГТУ.", ""))


def simple_sheet1(S, pdf, G, png):
    fig, ax = S.new_sheet(1, "Из чего состоит и как собрать",
                          "Размеры в мм. Вид со стороны меди, ось x к перемычкам. КД ЕСКД: %s. Файлы для завода в "
                          "01_Gerber." % kd_list_txt(G))
    Z, pa = G["Z"], G["parts"]
    fs_ = bool(G.get("st"))
    bot, hat, disk = G["bot"], G["hat"], G["disk"]
    I = Iso(112.0, 128.0, 0.66)
    E1, E2 = 80.0, 62.0                             # подъём платы шляпы и платы диска над своими местами
    zbox, zfilm = -84.0, -62.0                      # прокладка и грань ящика опущены: виден кабель
    fr4, cu, br = SP.COLORS["FR4"], SP.COLORS["медь"], SP.COLORS["латунь"]
    al, cab = SP.COLORS["алюминий"], SP.COLORS["кабель"]
    ax.text(14, 268, "Разнесённый вид (зазоры увеличены, детали в своих местах)", fontsize=10, weight="bold", va="top")
    # грань ящика (кусок) с отверстием
    a2 = 62.0
    dh2 = G["box"]["dh"] / 2
    iso_slab(ax, I, -a2, a2, -a2, a2, zbox - 3, zbox, al[0], darken(al[0], 0.15), al[1], 2,
             holes=[(G["feed"]["x"], G["feed"]["y"], dh2)])
    # кабель (снизу через отверстие ящика и прокладки в нижнюю плату)
    xf, yf = G["feed"]["x"], G["feed"]["y"]
    iso_cyl(ax, I, xf, yf, CAB["od"] / 2, zbox - 3, zfilm, cab[0], cab[1], 3)
    # прокладка
    fx1, fx2, fy1, fy2 = pa["film"]["rect"]
    iso_slab(ax, I, fx1, fx2, fy1, fy2, zfilm - 0.6, zfilm, to_rgba_(FILM_C[0], 0.6), darken(FILM_C[0]),
             FILM_C[1], 4, holes=[(xf, yf, pa["film"]["hole"][2] / 2)])
    iso_cyl(ax, I, xf, yf, CAB["od"] / 2, zfilm, Z["zb1"], cab[0], cab[1], 5)
    # нижняя плата
    def cu_top(B, dz):
        def f(ax_, z, zo):
            for g in B.groups:
                iso_group(ax_, I, g, z + 0.01, cu[0], cu[1], zo)
        return f
    hol = lambda B, dz: [(h.x, h.y, h.d / 2 * 1.6) for h in B.holes if h.role != "cable"]
    iso_slab(ax, I, bot.x1, bot.x2, bot.y1, bot.y2, Z["zb1"] - 1.4, Z["zb1"], fr4[0], darken(fr4[0], 0.1), fr4[1], 6,
             top_draw=cu_top(bot, 0), holes=hol(bot, 0))
    # детали на нижней плате: по глубине (x + y по возрастанию - дальние первыми)
    items = []
    for (x, y) in pa["pin_hat"]["xy"]:
        items.append((x + y, "pin_hat", x, y))
    for (x, y) in pa["jump"]["xy"]:
        items.append((x + y, "jump", x, y))
    items.append((xf + yf, "feed", xf, yf))
    for depth, role, x, y in sorted(items):
        z0, z1 = pin_z(G, role)
        if role == "pin_hat" and fs_:
            iso_cyl(ax, I, x, y, pa[role]["d"] / 2, z0, z1, br[0], br[1], 7)
        elif role == "pin_hat":
            sl = pa["sl_hat"]
            iso_cyl(ax, I, x, y, pa[role]["d"] / 2, z0, sl["z0"] + 0.4, br[0], br[1], 7)
            iso_cyl(ax, I, x, y, sl["od"] / 2, sl["z0"], sl["z0"] + sl["L"], PTFE_C[0], PTFE_C[1], 7)
            iso_cyl(ax, I, x, y, pa[role]["d"] / 2, sl["z0"] + sl["L"], z1, br[0], br[1], 7)
        elif role == "feed":
            iso_cyl(ax, I, x, y, CAB["diel"] / 2, Z["zbc"], z0, "#f2f2f2", "#666666", 7)
            iso_cyl(ax, I, x, y, pa[role]["d"] / 2, z0, z1, br[0], darken(br[1], 0.1), 7)
        else:
            iso_cyl(ax, I, x, y, pa[role]["d"] / 2, z0, z1, br[0], br[1], 7)
        ztgt = Z["zh0"] + E1
        line(ax, [I.p(x, y, z1 + 0.5), I.p(x, y, ztgt)], color="#c0392b", lw=0.5, ls=(0, (3, 2)), z=7.5)
        if role == "feed":
            line(ax, [I.p(x, y, Z["zh1"] + E1), I.p(x, y, Z["zd0"] + E1 + E2)], color="#c0392b", lw=0.5,
                 ls=(0, (3, 2)), z=8.5)
    # стойки шляпы под платой шляпы (привёрнуты к ней, подняты вместе с ней на E1)
    def stands_iso(key, dz, zo):
        p = pa[key]
        for (x, y) in sorted(p["xy"], key=lambda q: q[0] + q[1]):
            iso_prism(ax, I, x, y, p["poly"][(x, y)], Z["zh0" if key == "st_hat" else "zd0"] + dz - p["L"],
                      Z["zh0" if key == "st_hat" else "zd0"] + dz, STAND_C[0], STAND_C[1], zo)

    def heads_iso(key, z, zo):
        sc = pa["screw"]
        for (x, y) in sorted(pa[key]["xy"], key=lambda q: q[0] + q[1]):
            iso_cyl(ax, I, x, y, sc["head_d"] / 2, z, z + sc["head_k"], STAND_C[0], STAND_C[1], zo)
    if fs_:
        stands_iso("st_hat", E1, 7.6)
    # плата шляпы (поднята на E1)
    iso_slab(ax, I, hat.x1, hat.x2, hat.y1, hat.y2, Z["zh1"] + E1 - 1.8, Z["zh1"] + E1, fr4[0], darken(fr4[0], 0.1), fr4[1],
             8, top_draw=cu_top(hat, E1), holes=hol(hat, E1))
    if fs_:
        heads_iso("st_hat", Z["zhc"] + E1, 8.5)
    its = sorted([(x + y, x, y) for (x, y) in pa["pin_disk"]["xy"]])
    for depth, x, y in its:
        z0, z1 = pin_z(G, "pin_disk")
        if fs_:
            iso_cyl(ax, I, x, y, pa["pin_disk"]["d"] / 2, Z["zh1"] + E1, z1 + E1, br[0], br[1], 9)
        else:
            sl = pa["sl_disk"]
            iso_cyl(ax, I, x, y, sl["od"] / 2, sl["z0"] + E1, sl["z0"] + sl["L"] + E1, PTFE_C[0], PTFE_C[1], 9)
            iso_cyl(ax, I, x, y, pa["pin_disk"]["d"] / 2, sl["z0"] + sl["L"] + E1, z1 + E1, br[0], br[1], 9)
        line(ax, [I.p(x, y, z1 + E1 + 0.5), I.p(x, y, Z["zd0"] + E1 + E2)], color="#c0392b", lw=0.5,
             ls=(0, (3, 2)), z=9.5)
    if fs_:
        stands_iso("st_disk", E1 + E2, 9.6)
    iso_slab(ax, I, disk.x1, disk.x2, disk.y1, disk.y2, Z["zd1"] + E1 + E2 - 1.8, Z["zd1"] + E1 + E2, fr4[0],
             darken(fr4[0], 0.1), fr4[1], 10, top_draw=cu_top(disk, E1 + E2), holes=hol(disk, E1 + E2))
    if fs_:
        heads_iso("st_disk", Z["zd1"] + E1 + E2, 10.5)
    # выноски с номерами позиций
    xpin = sorted(pa["pin_hat"]["xy"], key=lambda q: (q[0] - q[1]))[-1]
    xpd = sorted(pa["pin_disk"]["xy"], key=lambda q: (q[0] - q[1]))[-1]
    xj = sorted(pa["jump"]["xy"], key=lambda q: (q[0] - q[1]))[0]
    if fs_:
        sh_ = max(pa["st_hat"]["xy"], key=lambda q: (q[0] - q[1], q[0]))      # стойка справа на рисунке (+x, -y)
        sd_ = max(pa["st_disk"]["xy"], key=lambda q: (q[0] - q[1], q[0]))
        anchors = {
            1: I.p(bot.x2, (bot.y1 + bot.y2) / 2, (Z["zb0"] + Z["zb1"]) / 2 - 0.3),
            2: I.p(hat.x2, (hat.y1 + hat.y2) / 2 * 0.6, (Z["zh0"] + Z["zh1"]) / 2 + E1),
            3: I.p(disk.x2, (disk.y1 + disk.y2) / 2 * 0.6, (Z["zd0"] + Z["zd1"]) / 2 + E1 + E2),
            4: I.p(xpin[0], xpin[1], Z["zbc"] + 8.0),
            5: I.p(xpd[0], xpd[1], pin_z(G, "pin_disk")[1] + E1 - 0.6),
            6: I.p(xj[0], xj[1], Z["zbc"] + 7.0),
            7: I.p(xf, yf, Z["zbc"] + 16.0),
            8: I.p(fx2, (fy1 + fy2) / 2 + 20.0, zfilm - 0.3),
            9: I.p(sh_[0] + 2.0, sh_[1], Z["zh0"] + E1 - pa["st_hat"]["L"] * 0.5),
            10: I.p(sd_[0] + 2.0, sd_[1], Z["zd0"] + E1 + E2 - pa["st_disk"]["L"] * 0.5),
            11: I.p(sd_[0], sd_[1], Z["zd1"] + E1 + E2 + pa["screw"]["head_k"]),
            12: I.p(xf, yf, zfilm + 6.0),
        }
        right = [1, 2, 3, 4, 5, 8, 9, 10, 11]
        left = [6, 7, 12]
    else:
        anchors = {
            1: I.p(bot.x2, (bot.y1 + bot.y2) / 2, (Z["zb0"] + Z["zb1"]) / 2 - 0.3),
            2: I.p(hat.x2, (hat.y1 + hat.y2) / 2 * 0.6, (Z["zh0"] + Z["zh1"]) / 2 + E1),
            3: I.p(disk.x2, (disk.y1 + disk.y2) / 2 * 0.6, (Z["zd0"] + Z["zd1"]) / 2 + E1 + E2),
            4: I.p(xpin[0], xpin[1], Z["zh0"] + 0.4),
            5: I.p(xpd[0], xpd[1], pin_z(G, "pin_disk")[1] + E1 - 0.6),
            6: I.p(xj[0], xj[1], Z["zbc"] + 7.0),
            7: I.p(xf, yf, Z["zbc"] + 16.0),
            8: I.p(xpin[0] + pa["sl_hat"]["od"] / 2 * 0.7, xpin[1] - pa["sl_hat"]["od"] / 2 * 0.7, Z["zbc"] + 6.0),
            9: I.p(xpd[0] + pa["sl_disk"]["od"] / 2 * 0.7, xpd[1] - pa["sl_disk"]["od"] / 2 * 0.7, Z["zhc"] + E1 + 2.0),
            10: I.p(fx2, (fy1 + fy2) / 2 + 20.0, zfilm - 0.3),
            11: I.p(xf, yf, zfilm + 6.0),
        }
        right = [1, 2, 3, 4, 5, 8, 9, 10]
        left = [6, 7, 11]
    for col, xb in ((right, 204.0), (left, 20.0)):
        ys = sorted(col, key=lambda n: -anchors[n][1])
        cur = 258.0
        pos = {}
        for n in ys:
            y = min(anchors[n][1] + 4.0, cur)
            pos[n] = y
            cur = y - 9.0
        low = min(pos.values())
        if low < 34.0:                               # не налезать на образцы цветов
            for n in pos:
                pos[n] += 34.0 - low
        for n in col:
            SP.ball(ax, anchors[n], (xb, pos[n]), n)
    t_film = pa["film"]["t"] if pa["film"]["t"] > 1e-9 else 0.1
    SP.swatch_grid(ax, 14, 21, [(cu[0], cu[1], "медь"), (fr4[0], fr4[1], "FR4"), (br[0], br[1], "латунь"),
                                (STAND_C[0], STAND_C[1], "полиамид ПА66") if fs_ else
                                (PTFE_C[0], PTFE_C[1], SL_MAT["short"]), (FILM_C[0], FILM_C[1], "плёнка %s" % fm(t_film)),
                                (al[0], al[1], "грань ящика"), (cab[0], cab[1], "кабель")], ncol=4, colw=48.0)
    # ---- состав
    rows = [["№", "Что", "Из чего", "Сколько"]]
    fr4v = lambda B: "FR4, диэлектрик %s мм, медь 18 мкм" % fm(B.t)      # noqa: E731  один вид для всех плат
    if fs_:
        return _simple_sheet1_fs(S, pdf, G, png, fig, ax, rows, fr4v)
    rows += [["1", "Плата нижняя (земля), %s×%s, медь сверху сплошная" % (fm(bot.w), fm(bot.hgt)), fr4v(bot), "1"],
             ["2", "Плата шляпы, %s×%s, медь сверху с окнами и %d кольцами перемычек" % (
                 fm(hat.w), fm(hat.hgt), pa["jump"]["n"]), fr4v(hat), "1"],
             ["3", "Плата диска, %s×%s, медный диск ⌀%s с островком в центре"
              % (fm(disk.w, 2), fm(disk.hgt, 2), fm(2 * disk.main.pos[0].r, 2) if disk.main.pos[0].kind == "circ"
                 else "-"), fr4v(disk), "1"],
             ["4", "Штырь шляпы ⌀%s×%s" % (fm(pa["pin_hat"]["d"]), fm(pa["pin_hat"]["L"])), "латунь, лужёная",
              str(pa["pin_hat"]["n"])],
             ["5", "Штырь диска ⌀%s×%s" % (fm(pa["pin_disk"]["d"]), fm(pa["pin_disk"]["L"])), "латунь, лужёная",
              str(pa["pin_disk"]["n"])],
             ["6", "Перемычка ⌀%s×%s" % (fm(pa["jump"]["d"]), fm(pa["jump"]["L"])), "латунь, лужёная",
              str(pa["jump"]["n"])],
             ["7", "Штырь питания ⌀%s×%s с гнездом под жилу кабеля" % (fm(pa["feed"]["d"]), fm(pa["feed"]["L"])),
              "латунь, лужёная", "1"],
             ["8", "Втулка шляпы ⌀%s/⌀%s×%s" % (fm(pa["sl_hat"]["od"]), fm(pa["sl_hat"]["bore"]),
                                                 fm(pa["sl_hat"]["L"], 2)), SL_MAT["text"], str(pa["sl_hat"]["n"])],
             ["9", "Втулка диска ⌀%s/⌀%s×%s" % (fm(pa["sl_disk"]["od"]), fm(pa["sl_disk"]["bore"]),
                                                 fm(pa["sl_disk"]["L"], 2)), SL_MAT["text"], str(pa["sl_disk"]["n"])],
             ["10", "Прокладка %s×%s, отверстие ⌀%s" % (fm(fx2 - fx1), fm(fy2 - fy1), fm(pa["film"]["hole"][2])),
              film_mat(pa["film"]), "1"],
             ["11", "Кабель 50 Ом ⌀%s (RG-316), длина по месту" % fm(CAB["od"]), "покупной", "1"],
             ["12", "Припой ПОС 61", "", "по потребности"]]
    ax.text(222, 268, "Состав (номера как в сборочном чертеже МГТУ.464656.561СБ)", fontsize=10, weight="bold",
            va="top")
    yb = SP.table(ax, 222, 262, [9, 104, 48, 30], rows, fs=7.3, aligns=["center", "left", "left", "center"])
    gaps = sorted({fm(c["r"] - c["isl"]) for B in (hat, disk) for c in board_feats(B) if c["isl"]})
    steps = [
        "Каждую плату шляпы и диска проверить под микроскопом. Ширина кольцевых зазоров %s±%s мм, диаметры колец и "
        "островка по чертежам, коробление не более 0,5 %%." % (" и ".join(gaps) or "-", fm(GAP_TOL)),
        "Нижнюю плату (1) медью вверх на ровную плиту с отверстием под кабель. Штыри шляпы (4) и перемычки (6) "
        "вставить до упора в плиту, выставить вертикально по шаблону, пропаять сверху.",
        "Жилу кабеля (11) впаять в гнездо штыря питания (7). Кабель продеть снизу в центр нижней платы, оболочку "
        "заподлицо с медью, оплётку распустить и пропаять по кругу. Низ штыря питания на %s мм выше меди."
        % fm(Z["gport"]),
        "Плату шляпы (2) медью вверх на плиту, штыри диска (5) вставить до упора в плиту, по шаблону вертикально, "
        "пропаять сверху.",
        "Втулки шляпы (8) надеть на штыри шляпы расточкой вниз. Плату шляпы надеть на штыри шляпы, перемычки и штырь "
        "питания, прижать к втулкам, пропаять штыри шляпы и перемычки. Кольца не замкнуть на шляпу припоем.",
        "Втулки диска (9) надеть на штыри диска расточкой вниз. Плату диска надеть на штыри, прижать к втулкам, "
        "пропаять штыри диска и штырь питания на островок. Концы штырей выступают на 0,2...0,8 мм.",
        "Отмыть флюс. Прозвонить: жила кабеля не звонится на оплётку, шляпа, диск и кольца звонятся. Измерить "
        "$K_{\\mathrm{стU}}$ на эталонном ящике.%s" % (
            (" Лак и маску на кольцевые зазоры плат %s и на %s мм вокруг них не наносить, в том числе при лакировке." % (
                " и ".join(str(POS[B.key]) for B in G["boards"] if any(c["isl"] for c in board_feats(B))),
                fm(MASK_KEEP))) if any(c["isl"] for B in G["boards"] for c in board_feats(B)) else ""),
        "Прокладку (10) на грань ящика отверстием над отверстием ⌀%s, кабель внутрь, антенну сверху.%s "
        "Металлический крепёж не применять." % (fm(G["box"]["dh"]), (" Прокладку и плату приклеить или прижать по всей "
                                                "площади, воздуха под платой быть не должно: щуп %s мм по периметру не "
                                                "проходит." % fm(FILM_GAUGE)) if G.get("film") else "")]
    SP.block(ax, 222, yb - 5, steps, 186, fs=7.6, gap=1.2, title="Как собрать", tfs=10, num="1.")
    G["vis_steps"] = len(steps)                     # число шагов для README
    bad = SP.check(fig, ax, "наглядный 1")
    S.save(pdf, fig, png)
    return bad


def _simple_sheet1_fs(S, pdf, G, png, fig, ax, rows, fr4v):
    """Таблица состава и порядок сборки наглядного листа 1 для исполнения на покупных стойках (позиции POS_FS)."""
    Z, pa = G["Z"], G["parts"]
    bot, hat, disk = G["bot"], G["hat"], G["disk"]
    p = POS
    fx1, fx2, fy1, fy2 = pa["film"]["rect"]
    wire = "латунная проволока, лужёная"
    bn = buy_names(G)
    rows += [[str(p["bot"]), "Плата нижняя (земля), %s×%s, медь сверху сплошная" % (fm(bot.w), fm(bot.hgt)), fr4v(bot),
              "1"],
             [str(p["hat"]), "Плата шляпы, %s×%s, медь сверху с окнами, %d кольцами перемычек, 4 отв. под винты" % (
                 fm(hat.w), fm(hat.hgt), pa["jump"]["n"]), fr4v(hat), "1"],
             [str(p["disk"]), "Плата диска, %s×%s, медный диск ⌀%s с островком, 4 отв. под винты"
              % (fm(disk.w, 2), fm(disk.hgt, 2), fm(2 * disk.main.pos[0].r, 2) if disk.main.pos[0].kind == "circ"
                 else "-"), fr4v(disk), "1"],
             [str(p["pin_hat"]), "Штырь шляпы ⌀%s×%s" % (fm(pa["pin_hat"]["d"]), fm(pa["pin_hat"]["L"])), wire,
              str(pa["pin_hat"]["n"])],
             [str(p["pin_disk"]), "Штырь диска ⌀%s×%s" % (fm(pa["pin_disk"]["d"]), fm(pa["pin_disk"]["L"])), wire,
              str(pa["pin_disk"]["n"])],
             [str(p["jump"]), "Перемычка ⌀%s×%s" % (fm(pa["jump"]["d"]), fm(pa["jump"]["L"])), wire,
              str(pa["jump"]["n"])],
             [str(p["feed"]), "Штырь питания ⌀%s×%s, жила кабеля паяется сбоку" % (fm(pa["feed"]["d"]),
                                                                                  fm(pa["feed"]["L"])), wire, "1"],
             [str(p["film"]), "Прокладка %s×%s, отверстие ⌀%s" % (fm(fx2 - fx1), fm(fy2 - fy1), fm(pa["film"]["hole"][2])),
              film_mat(pa["film"]), "1"],
             [str(p["st_hat"]), bn["st_hat"][0], "покупная (%s)" % bn["st_hat"][1], str(pa["st_hat"]["n"])],
             [str(p["st_disk"]), bn["st_disk"][0], "покупная (%s)" % bn["st_disk"][1], str(pa["st_disk"]["n"])],
             [str(p["screw"]), bn["screw"][0], "покупной (%s)" % bn["screw"][1].split(" (")[0], str(pa["screw"]["n"])],
             [str(p["cable"]), "Кабель 50 Ом ⌀%s (RG-316), длина по месту" % fm(CAB["od"]), "покупной", "1"],
             [str(p["solder"]), "Припой ПОС 61", "", "по потребности"]]
    ax.text(222, 268, "Состав (номера как в сборочном чертеже %sСБ)" % G["des"]["asm"], fontsize=10, weight="bold",
            va="top")
    yb = SP.table(ax, 222, 262, [9, 104, 48, 30], rows, fs=7.3, aligns=["center", "left", "left", "center"])
    gaps = sorted({fm(c["r"] - c["isl"]) for B in (hat, disk) for c in board_feats(B) if c["isl"]})
    sc = pa["screw"]
    steps = [
        "Каждую плату шляпы и диска проверить под микроскопом. Ширина кольцевых зазоров %s±%s мм, диаметры колец и "
        "островка по чертежам, коробление не более 0,5 %%." % (" и ".join(gaps) or "-", fm(GAP_TOL)),
        "Нижнюю плату (%d) медью вверх на ровную плиту с отверстием под кабель. Штыри шляпы (%d) и перемычки (%d) "
        "вставить до упора в плиту, выставить вертикально по шаблону, пропаять сверху." % (p["bot"], p["pin_hat"],
                                                                                         p["jump"]),
        "Кабель (%d) продеть снизу в центр нижней платы, оболочку заподлицо с медью, оплётку распустить и пропаять по "
        "кругу. Жилу отогнуть к нижнему концу штыря питания (%d) и припаять сбоку внахлёст на %s мм. Низ штыря "
        "питания на %s мм выше меди." % (p["cable"], p["feed"], fm(pa["feed"].get("lap") or FEED_LAP),
                                         fm(Z["gport"])),
        "Плату шляпы (%d) медью вверх на плиту, штыри диска (%d) вставить до упора в плиту, по шаблону вертикально, "
        "пропаять сверху." % (p["hat"], p["pin_disk"]),
        "Стойки %s мм (%d) привернуть винтами М3×%s (%d) к углам платы шляпы, головки сверху. Плату шляпы надеть на "
        "штыри шляпы, перемычки и штырь питания до упора стоек в медь нижней платы, пропаять штыри шляпы и "
        "перемычки. Кольца с медью шляпы припоем не замыкать." % (fm(pa["st_hat"]["L"]), p["st_hat"], fm(sc["L"]),
                                                                  p["screw"]),
        "Стойки %s мм (%d) привернуть такими же винтами к углам платы диска (%d). Плату диска надеть на штыри диска и "
        "штырь питания до упора стоек в медь шляпы, пропаять штыри диска и штырь питания на островок. Концы штырей "
        "выступают на 0,2...0,8 мм." % (fm(pa["st_disk"]["L"]), p["st_disk"], p["disk"]),
        "Отмыть флюс. Прозвонить, жила кабеля не звонится на оплётку, шляпа, диск и кольца звонятся. Измерить "
        "$K_{\\mathrm{стU}}$ на эталонном ящике%s: не более 1,5 в обеих полосах.%s" % (
            (" под колпаком по %sМЧ (после шага 8)" % G["des"]["asm"]) if ST.exe(G["P"]) == "cap" else "",
            (" Лак и маску на кольцевые зазоры плат %s и на %s мм вокруг них не наносить, в том числе при лакировке." % (
                " и ".join(str(POS[B.key]) for B in G["boards"] if any(c["isl"] for c in board_feats(B))),
                fm(MASK_KEEP))) if any(c["isl"] for B in G["boards"] for c in board_feats(B)) else ""),
        "Прокладку (%d) на грань ящика отверстием над отверстием ⌀%s, кабель внутрь, антенну сверху.%s "
        "Металлический крепёж не применять." % (p["film"], fm(G["box"]["dh"]), (
            " Прокладку и плату приклеить или прижать по всей площади, воздуха под платой быть не должно, щуп %s мм "
            "по периметру не проходит." % fm(FILM_GAUGE)) if (G.get("film") and not ST.stops_on(G["P"])) else (
            " До монтажа на поверочной плите щуп 0,05 мм под плату не проходит. Прокладку не клеить. Прижать "
            "антенну в рамке колпаком по МЧ. После прижима щуп %s мм по периметру под плату и под прокладку "
            "не проходит." % fm(FILM_GAUGE) if G.get("film") else ""))]
    SP.block(ax, 222, yb - 5, steps, 186, fs=7.6, gap=1.2, title="Как собрать", tfs=10, num="1.")
    G["vis_steps"] = len(steps)                     # число шагов для README
    bad = SP.check(fig, ax, "наглядный 1")
    S.save(pdf, fig, png)
    return bad


def to_rgba_(c, a):
    from matplotlib.colors import to_rgba
    return to_rgba(c, a)


def line(ax, pts, color="k", lw=0.6, ls="-", z=6.0):
    a = np.asarray(pts, float)
    ax.plot(a[:, 0], a[:, 1], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")


def char_rows(G):
    m = G["m"]
    rows = [["Параметр", "B8 (880-960 МГц)", "B3 (1710-1880 МГц)"]]
    K, b15 = m.get("K", {}), m.get("band15", {})
    rows.append(["$K_{\\mathrm{стU}}$ в полосе, не более", ("%.2f" % K.get("B8", 0)).replace(".", ","),
                 ("%.2f" % K.get("B3", 0)).replace(".", ",")])          # два знака, как в паспорте (1,30, не 1,3)
    band = {}
    try:                                       # полоса K_стU ≤ 1,5 с интерполяцией по s11.npz (как в паспорте)
        d = np.load(RUNS / G["tag"] / "s11.npz")
        f, Kc = np.asarray(d["f"]) * 1000.0, np.asarray(d["K"])
        for b, c in (("B8", 920.0), ("B3", 1795.0)):
            i = int(np.argmin(abs(f - c)))
            if Kc[i] > 1.5:
                continue
            j, kk = i, i
            while j > 0 and Kc[j - 1] <= 1.5:
                j -= 1
            while kk < len(f) - 1 and Kc[kk + 1] <= 1.5:
                kk += 1
            lo = f[j - 1] + (1.5 - Kc[j - 1]) * (f[j] - f[j - 1]) / (Kc[j] - Kc[j - 1]) if j > 0 else f[j]
            hi = f[kk] + (1.5 - Kc[kk]) * (f[kk + 1] - f[kk]) / (Kc[kk + 1] - Kc[kk]) if kk < len(f) - 1 else f[kk]
            band[b] = (lo, hi)
    except Exception:                          # noqa: BLE001
        band = {b: (v[0] * 1000, v[1] * 1000) for b, v in b15.items() if v}
    rows.append(["Полоса $K_{\\mathrm{стU}}$ ≤ 1,5, МГц"] + [
        ("%d...%d" % (round(band[b][0]), round(band[b][1]))) if b in band else "-" for b in ("B8", "B3")])
    ff = {k: dict(v) for k, v in m.get("ff", {}).items()}
    bands = {"B8": ("0.880", "0.920", "0.960"), "B3": ("1.710", "1.795", "1.880")}
    if ff or (RUNS / G["tag"] / "ff.npz").exists():   # без ДН (частотный решатель, fd2runs: ff_missing) ячейки ДН «-»
        try:     # неравномерность по азимуту у горизонта (угол места 0°) по ff.npz, как в паспорте (gen_doc: hor_max - hor_min)
            z = np.load(RUNS / G["tag"] / "ff.npz")
            th, fr = np.asarray(z["th"], float), np.asarray(z["freqs"], float)
            kh = int(np.argmin(np.abs(th - 90.0)))
            for f in ff:
                i = int(np.argmin(np.abs(fr - float(f))))
                if abs(fr[i] - float(f)) < 2e-3:
                    g = 10 * np.log10(np.maximum(np.asarray(z["G"][i], float)[kh], 1e-30))
                    ff[f]["hor_rip"] = float(g.max() - g.min())
        except Exception as e:                       # noqa: BLE001
            warn("неравномерность ДН у горизонта по ff.npz не посчитана: %s" % e)
    elif m.get("eff"):                                # КПД без ДН: по балансу мощности (fd2runs), как в паспорте
        ff = {k: {"tot": float(v[1])} for k, v in m["eff"].items()}

    def rng(b, key, fmt=lambda v: fm(v, 1), scale=1.0):
        vs = [ff[f][key] * scale for f in bands[b] if f in ff and key in ff[f]]
        if not vs:
            return "-"
        lo, hi = fmt(min(vs)), fmt(max(vs))
        return lo if lo == hi else "%s...%s" % (lo, hi)
    def f1(v):                                         # один знак после запятой всегда («4,0...4,4», а не «4...4,4»)
        s_ = "%.1f" % v
        return (s_.lstrip("-") if float(s_) == 0 else s_).replace(".", ",")
    rows.append(["КУ наибольший, дБи"] + [rng(b, "gmax", f1) for b in ("B8", "B3")])
    rows.append(["Неравномерность ДН по азимуту у горизонта, дБ"] + [rng(b, "hor_rip", f1) for b in ("B8", "B3")])
    rows.append(["КПД полный, %"] + [rng(b, "tot", lambda v: "%d" % round(v), 100.0) for b in ("B8", "B3")])
    rows.append(["Поляризация"] + [("вертикальная (%s %%)" % rv) if rv != "-" else "вертикальная"
                                    for rv in [rng(b, "vpol", lambda v: "%d" % round(v), 100.0) for b in ("B8", "B3")]]
                )           # неразрывный пробел: «%)» не уходит на строку; без ДН (частотный решатель) без доли
    return rows


def simple_sheet2(S, pdf, G, png):
    FI = G.get("film")
    if FI:                                 # реальный стек: в расчёте плата и прокладка одним слоем
        sub = ("Размеры в мм. Характеристики по расчёту антенны на ящике %s мм, нижняя плата %s мм и прокладка %s мм в "
               "расчёте одним слоем %s мм с ε %s (та же ёмкость, те же числа в паспорте пакета). Допуски в чертежах "
               "ЕСКД." % (fm(G["box"]["a"]), fm(FI["t_board"]), fm(FI["t"]), fm(FI["t_eq"]), fm(FI["eps_eq"], 3)))
    else:
        sub = ("Размеры в мм. Характеристики по расчёту антенны на ящике %s мм, прокладка %s мм под нижней платой в "
               "расчёте представлена воздушным зазором %s мм (те же числа в паспорте пакета). Допуски в чертежах ЕСКД."
               % (fm(G["box"]["a"]), fm(G["gair"]), fm(G["gair"])))
    fig, ax = S.new_sheet(2, "Размеры и характеристики", sub)
    Z, pa = G["Z"], G["parts"]
    bot, hat, disk = G["bot"], G["hat"], G["disk"]
    fr4, cu, br = SP.COLORS["FR4"], SP.COLORS["медь"], SP.COLORS["латунь"]
    al, cab = SP.COLORS["алюминий"], SP.COLORS["кабель"]
    # ---- разрез по оси x (цветной), 2:1
    k = 2.0
    ox, oz = 114.0, 205.0
    P = lambda x, z: (ox + k * x, oz + k * z)
    ax.text(14, 270, "Разрез по оси x (масштаб 2:1)", fontsize=10, weight="bold", va="top")
    fill(ax, [P(-53, -2), P(-G["box"]["dh"] / 2, -2), P(-G["box"]["dh"] / 2, 0), P(-53, 0)], al[0], al[1], z=2)
    fill(ax, [P(G["box"]["dh"] / 2, -2), P(53, -2), P(53, 0), P(G["box"]["dh"] / 2, 0)], al[0], al[1], z=2)
    fr = pa["film"]["hole"][2] / 2
    for sg in (1, -1):
        fill(ax, [P(sg * fr, 0), P(sg * 50, 0), P(sg * 50, Z["film1"]), P(sg * fr, Z["film1"])], FILM_C[0], FILM_C[1],
             z=3, lw=0.3)
    u = (1.0, 0.0)
    for b in G["boards"]:
        hs = [(h.x - h.d / 2, h.x + h.d / 2) for h in b.holes if abs(h.y) < h.d / 2]
        for (s0, s1) in subtract((b.x1, b.x2), hs):
            fill(ax, [P(s0, b.z0), P(s1, b.z0), P(s1, b.z1), P(s0, b.z1)], fr4[0], fr4[1], z=3, lw=0.4)
        for g in b.groups:
            ss = np.arange(b.x1, b.x2, 0.01)
            ins = [g.inside(s, 0.0) and not any(a_ <= s <= b_ for a_, b_ in hs) for s in ss]
            start = None
            for s, v in zip(list(ss) + [b.x2], ins + [False]):
                if v and start is None:
                    start = s
                if not v and start is not None:
                    fill(ax, [P(start, b.z1), P(s, b.z1), P(s, b.z1 + 0.35), P(start, b.z1 + 0.35)], cu[0], cu[1],
                         z=4, lw=0.2)
                    start = None
    for pp in G["pins"]:
        if abs(pp["y"]) > pp["r"]:
            continue
        z0, z1 = pin_z(G, pp["role"])
        if pp["role"] == "pin_disk" and "sl_disk" in pa:
            sl = pa["sl_disk"]
            for sg in (1, -1):
                fill(ax, [P(pp["x"] + sg * sl["bore"] / 2, sl["z0"]), P(pp["x"] + sg * sl["od"] / 2, sl["z0"]),
                          P(pp["x"] + sg * sl["od"] / 2, sl["z0"] + sl["L"]),
                          P(pp["x"] + sg * sl["bore"] / 2, sl["z0"] + sl["L"])], PTFE_C[0], PTFE_C[1], z=4, lw=0.4)
        fill(ax, [P(pp["x"] - pp["r"], z0), P(pp["x"] + pp["r"], z0), P(pp["x"] + pp["r"], z1),
                  P(pp["x"] - pp["r"], z1)], br[0], br[1], z=5, lw=0.4)
    pf = pa["feed"]
    fill(ax, [P(-pf["d"] / 2, pf["z0"]), P(pf["d"] / 2, pf["z0"]), P(pf["d"] / 2, pf["z0"] + pf["L"]),
              P(-pf["d"] / 2, pf["z0"] + pf["L"])], br[0], darken(br[1], 0.1), z=5, lw=0.4)
    fill(ax, [P(-CAB["od"] / 2, -9), P(CAB["od"] / 2, -9), P(CAB["od"] / 2, Z["zbc"]), P(-CAB["od"] / 2, Z["zbc"])],
         cab[0], cab[1], z=5, lw=0.4)
    txt(ax, P(-52, -1)[0], P(0, -1)[1] - 5.5, "грань ящика", fs=7.0, ha="left")
    txt(ax, P(2.5, -7)[0], P(0, -7)[1], "кабель", fs=7.0, ha="left")
    # высоты. Подпись полной высоты в две строки и посередине нижнего зазора: в одну строку по середине размера её
    # пересекали выносные линии зазоров на уровне платы шляпы (29.11.2026)
    xd = P(52, 0)[0]
    SP.vdim(ax, P(0, 0)[1], P(0, Z["zdc"])[1], xd + 6, fm(Z["zdc"], 2) + " всего\nот грани", xf=(xd - 2, xd - 2),
            fs=7.0, left=True, ty=(P(0, Z["zbc"])[1] + P(0, Z["zh0"])[1]) / 2)
    on_cut = {pp["role"] for pp in G["pins"] if abs(pp["y"]) <= pp["r"]}     # штыри на разрезе по оси x (y = 0)

    def gap_lbl(L_, role, pos):                     # втулка в подписи, только если её штырь попал в разрез
        return fm(L_, 2) + (" зазор (втулка %d)" % pos if role in on_cut else " зазор (втулки %d вне разреза)" % pos)
    if G.get("st"):                                 # исполнение на стойках: зазоры задают стойки по углам плат
        gl_ = ((Z["zbc"], Z["zh0"], "%s зазор (стойки %d вне разреза)" % (fm(pa["st_hat"]["L"], 2), POS["st_hat"])),
               (Z["zhc"], Z["zd0"], "%s зазор (стойки %d вне разреза)" % (fm(pa["st_disk"]["L"], 2), POS["st_disk"])))
    else:
        gl_ = ((Z["zbc"], Z["zh0"], gap_lbl(pa["sl_hat"]["L"], "pin_hat", POS["sl_hat"])),
               (Z["zhc"], Z["zd0"], gap_lbl(pa["sl_disk"]["L"], "pin_disk", POS["sl_disk"])))
    for (z0, z1, s) in gl_:
        SP.vdim(ax, P(0, z0)[1], P(0, z1)[1], xd + 14, "", xf=(xd - 2, xd - 2), fs=7.0, left=False,
                small=(z1 - z0) * k < 12)
        txt(ax, xd + 17, (P(0, z0)[1] + P(0, z1)[1]) / 2, s, fs=7.0, ha="left")
    SP.hdim(ax, P(-50, 0)[0], P(50, 0)[0], P(0, Z["zdc"])[1] + 14, "%s (платы 1 и 2)" % fm(bot.w), fs=7.0,
            yf=(P(0, Z["zh1"])[1], P(0, Z["zh1"])[1]))
    SP.hdim(ax, P(disk.x1, 0)[0], P(disk.x2, 0)[0], P(0, Z["zdc"])[1] + 6, "%s (плата 3)" % fm(disk.w, 2),
            fs=7.0, yf=(P(0, Z["zd1"])[1], P(0, Z["zd1"])[1]))
    # ---- платы сверху 1:1
    ax.text(14, 168, "Платы сверху (медь сверху, масштаб 1:1)", fontsize=10, weight="bold", va="top")
    xs = [15.0, 127.0, 239.0]
    for B, x0, cap in ((bot, xs[0], "1 нижняя"), (hat, xs[1], "2 шляпы"), (disk, xs[2], "3 диска")):
        y0 = 42.0
        tr = T(x0 - B.x1, y0 - B.y1, 1.0)
        fill(ax, [tr(B.x1, B.y1), tr(B.x2, B.y1), tr(B.x2, B.y2), tr(B.x1, B.y2)], fr4[0], fr4[1], z=2)
        for g in B.groups:
            verts, codes = [], []
            for s_, sign in [(s_, True) for s_ in g.pos] + [(s_, False) for s_ in g.neg]:
                for Lp, outer in s_.loops(120):
                    Lp = orient(Lp, outer == sign)
                    Pp = [tr(*q) for q in Lp]
                    verts += Pp + [Pp[0]]
                    codes += [MPath.MOVETO] + [MPath.LINETO] * (len(Pp) - 1) + [MPath.CLOSEPOLY]
            ax.add_patch(PathPatch(MPath(verts, codes), fc=cu[0], ec=cu[1], lw=0.3, zorder=3))
        for h in B.holes:
            ax.add_patch(Circle(tr(h.x, h.y), max(h.d / 2, 0.45), fc="white", ec="#333333", lw=0.3, zorder=4))
        txt(ax, x0, y0 + B.hgt + 4.0, "Плата " + cap, fs=8.0, weight="bold", ha="left")
        SP.hdim(ax, x0, x0 + B.w, y0 - 6, fm(B.w, 2), yf=(y0, y0), fs=7.0, above=False)
    # подписи главного на платах
    t_hat = [(w_[0], w_[1], w_[2]) for w_ in hat.main.windows()]
    jr = [w_ for w_ in t_hat if abs(w_[0]) > 1e-6 or abs(w_[1]) > 1e-6]
    if jr:
        x_, y_, r_ = jr[0]
        isl = [s_.r for g in hat.groups if g is not hat.main for s_ in g.pos
               if s_.kind == "circ" and math.hypot(s_.xc - x_, s_.yc - y_) < 1e-3]
        tr = T(xs[1] - hat.x1, 42.0 - hat.y1, 1.0)
        SP.lead(ax, tr(x_, y_ + 1.2), (xs[1] + 52, 42 + 82),     # выше отверстий штырей шляпы (y +24)
                "кольцо ⌀%s в окне ⌀%s\n(зазор %s), 2 шт." % (fm(2 * isl[0]) if isl else "-", fm(2 * r_),
                                                             fm(r_ - isl[0]) if isl else "-"), fs=6.8)
    s0 = disk.main.pos[0]
    if s0.kind == "circ":
        tr = T(xs[2] - disk.x1, 42.0 - disk.y1, 1.0)
        wins = disk.main.windows()
        isl = [s_.r for g in disk.groups if g is not disk.main for s_ in g.pos if s_.kind == "circ"]
        if wins and isl:                            # подпись справа от платы: выноска не идёт через размер платы
            SP.lead(ax, tr(isl[0] * 0.7, -isl[0] * 0.7), (xs[2] + disk.w + 6.0, 42.0 + disk.hgt * 0.32),
                    "островок ⌀%s в окне ⌀%s\n(зазор %s)" % (fm(2 * isl[0]), fm(2 * wins[0][2]),
                                                            fm(wins[0][2] - isl[0])), fs=6.8)
        SP.lead(ax, tr(s0.r * 0.72, s0.r * 0.72), (xs[2] + 66, 42 + disk.hgt - 2), "диск ⌀%s" % fm(2 * s0.r),
                fs=6.8)
    # ---- характеристики
    ax.text(306, 168, "Главные характеристики (расчёт)", fontsize=10, weight="bold", va="top")
    SP.table(ax, 306, 162, [52, 25, 27], char_rows(G), fs=6.8, aligns=["left", "center", "center"])
    # ---- график K_стU
    try:
        d = np.load(RUNS / G["tag"] / "s11.npz")
        f, K = np.asarray(d["f"]) * 1000.0, np.asarray(d["K"])
        axp = SP.axes_mm(fig, 300, 196, 108, 72)
        for (a_, b_) in ((880, 960), (1710, 1880)):
            axp.axvspan(a_, b_, color="#2e8b3a", alpha=0.12, lw=0)
        axp.axhline(1.5, color="#d62728", lw=0.8, ls="--")
        axp.plot(f, K, color="#1f4e9c", lw=1.2)
        axp.set_xlim(700, 2100)
        axp.set_ylim(1.0, 3.0)
        axp.set_xlabel("Частота, МГц", fontsize=7)
        axp.set_ylabel("$K_{\\mathrm{стU}}$", fontsize=8)
        axp.tick_params(labelsize=6.5)
        axp.grid(alpha=0.3, lw=0.4)
        SP.commas(axp)
        axp.set_title("$K_{\\mathrm{стU}}$ на входе антенны (расчёт), полосы закрашены", fontsize=7.5)
    except Exception as e:                         # noqa: BLE001
        warn("график K_стU: %s" % e)
    bad = SP.check(fig, ax, "наглядный 2")
    S.save(pdf, fig, png)
    return bad


def fill(ax, pts, fc, ec="k", lw=0.6, z=2.0, alpha=1.0):
    SP.fill(ax, pts, fc, ec, lw=lw, z=z, alpha=alpha)


def txt(ax, x, y, s, fs=8.0, ha="center", va="center", **kw):
    return SP.txt(ax, x, y, s, fs=fs, ha=ha, va=va, **kw)


def vis_leaders(fig, ax, name):
    """Наглядный лист: стрелка подписи (выноска) не проходит через чужие надписи (simple.check этого не видит)."""
    from matplotlib.text import Annotation, Text
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    boxes = []
    for t in ax.texts:
        if not t.get_text().strip() or not t.get_visible():
            continue
        bb = Text.get_window_extent(t, r)
        (x0, y0), (x1, y1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
        boxes.append((t, (x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3)))
    bad = 0
    for t in ax.texts:
        if isinstance(t, Annotation) and t.arrow_patch is not None and t.get_text().strip():
            p, q = tuple(t.xyann), tuple(t.xy)
            for t2, b in boxes:
                if t2 is not t and _clip_seg(p, q, *b):
                    print("  [%s] выноска «%s» проходит через «%s»" % (name, t.get_text()[:30], t2.get_text()[:30]))
                    bad += 1
    return bad


def simple_set(G, out3):
    S = SP.Simple(simple_head(G), 2)
    pdf = PdfPages(out3 / "Наглядный_чертёж.pdf")
    real_save = S.save
    nlead = [0]

    def save(pdf_, fig, png=None):                      # перед записью листа - проверка выносок
        nlead[0] += vis_leaders(fig, fig.axes[0], png.stem if png else "наглядный")
        real_save(pdf_, fig, png)
    S.save = save
    bad = simple_sheet1(S, pdf, G, out3 / "Наглядный_лист1.png")
    bad += simple_sheet2(S, pdf, G, out3 / "Наглядный_лист2.png")
    pdf.close()
    return bad + nlead[0]


# ============================================================================================ сверка с 01_Gerber
def parse_drill(path):
    """Excellon: [(x, y, d)] в мм; только координаты с десятичной точкой. None, если не файл сверловки."""
    try:
        txt_ = Path(path).read_text(encoding="utf-8", errors="ignore")
    except Exception:                                   # noqa: BLE001
        return None
    if "M48" not in txt_:
        return None
    inch = "INCH" in txt_.upper().split("%")[0]
    sc = 25.4 if inch else 1.0
    tools, cur, out = {}, None, []
    for ln in txt_.splitlines():
        ln = ln.strip()
        mt = re.match(r"^T(\d+)C([\d.]+)", ln)
        if mt:
            tools[int(mt.group(1))] = float(mt.group(2)) * sc
            continue
        mt = re.match(r"^T(\d+)$", ln)
        if mt:
            cur = int(mt.group(1))
            continue
        mc = re.match(r"^X([-+]?[\d.]+)Y([-+]?[\d.]+)", ln)
        if mc and cur in tools:
            xs, ys = mc.group(1), mc.group(2)
            if "." not in xs or "." not in ys:
                return "формат координат без десятичной точки"
            out.append((float(xs) * sc, float(ys) * sc, tools[cur]))
    return out


def gerber_check(pkg_dir, G):
    """Сверка отверстий плат с файлами сверловки в 01_Gerber (если папка уже есть). Возвращает строки отчёта."""
    gd = Path(pkg_dir) / "01_Gerber"
    if not gd.is_dir():
        return ["папки 01_Gerber при сборке чертежей не было, сверка не выполнялась"]
    files = []
    for f in gd.rglob("*"):
        if TD.TRIM_DIR in f.parts:                      # плата под подрезку: чертежа у исполнения нет, её сверяет сборщик
            continue
        if f.is_file() and f.suffix.lower() in (".drl", ".xln", ".txt", ".exc", ".drd", ".nc", ".xnc", ""):
            r = parse_drill(f)
            if r:
                files.append((f, r))
    if not files:
        return ["в 01_Gerber не найдено файлов сверловки Excellon"]
    rep = []
    for B in G["boards"]:
        mine = sorted((round(h.x - B.cx, 2), round(h.y - B.cy, 2), round(h.d, 2)) for h in B.holes)
        best = None
        for f, r in files:
            if isinstance(r, str) or len(r) != len(mine):
                continue
            cx = sum(q[0] for q in r) / len(r)
            cy = sum(q[1] for q in r) / len(r)
            mcx = sum(q[0] for q in mine) / len(mine)
            mcy = sum(q[1] for q in mine) / len(mine)
            got = sorted((round(q[0] - cx + mcx, 2), round(q[1] - cy + mcy, 2), round(q[2], 2)) for q in r)
            dpos = max(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(mine, got))
            dd = [(a[2], b[2]) for a, b in zip(mine, got) if abs(a[2] - b[2]) > 0.011]
            sc_ = (len(dd), dpos)
            if best is None or sc_ < best[0]:
                best = (sc_, f, dpos, dd)
        name = TITLE[B.key]
        if best is None:
            rep.append("%s: в 01_Gerber нет файла сверловки с %d отверстиями" % (name, len(mine)))
            continue
        _, f, dpos, dd = best
        if not dd and dpos < 0.02:
            rep.append("%s: совпадает с %s (отверстия и диаметры)" % (name, f.relative_to(gd)))
        else:
            rep.append("%s: РАСХОЖДЕНИЕ с %s: смещение до %s мм, диаметры (чертёж, файл) %s" % (
                name, f.relative_to(gd), fm(dpos, 2), ", ".join("%s/%s" % (fm(a), fm(b)) for a, b in sorted(set(dd)))))
    return rep


# ============================================================================================ README
def film_gen(F):
    """«из полиимида» по материалу прокладки params.film."""
    mat = str((F or {}).get("mat") or SF.MAT)
    return "из полиимида" if mat == SF.MAT else "из материала %s" % mat


def film_readme(G):
    """Строки README о реальном стеке под нижней платой (params.film) или []."""
    F = G.get("film")
    if not F:
        return []
    return ["  Нижняя плата и прокладка. Изготавливаются плата FR4 %s мм (ε %s, tgδ %s) и прокладка %s %s мм (ε %s, "
            "tgδ %s), в расчёте они заданы одним слоем %s мм с ε %s и tgδ %s (слои под медью земли соединены "
            "последовательно, у эквивалентного слоя та же ёмкость на единицу площади, это точно для поля, нормального "
            "к плате). Верх нижней платы и все уровни над ним на тех же высотах, что в модели." % (
                fm(F["t_board"]), fm(F["eps_board"], 2), fm(F["tand_board"], 4), film_gen(F), fm(F["t"]),
                fm(F["eps"], 2), fm(F["tand"], 4), fm(F["t_eq"]), fm(F["eps_eq"], 4), fm(F["tand_eq"], 5))]


def tol_window_txt(G, rgaps):
    """Допуск чертежа на кольцевые зазоры и кольца против электрического окна по расчётам подтрава (файлы runs),
    плата шляпы под подрезку, если её расчёт есть. Одна строка README."""
    et = TD.etch_tols(G["tag"])
    bad = [q for q in et if max(q["k8"], q["k3"]) > TD.KLIM]
    TR = TD.trim_info(G["tag"])
    s = ("  * Это допуски изготовления, а не допустимые отклонения по электрике. Допуск чертежа ±%s мм на кольцевой "
         "зазор и ±%s мм на диаметр кольца и островка (возможности изготовителя по классу точности %d) шире "
         "электрического окна" % (fm(GAP_TOL), fm(CU_TOL), PCB_CLASS))
    if bad:
        q = bad[0]
        s += (": по расчёту допусков подтрав %s мм по контуру меди (зазоры %s мм шире на %s мм) уже выводит %s за норму "
              "(K_стU до %s)%s" % (fm(q["e"]), " и ".join(rgaps) or "-", fm(2 * q["e"]),
                                   "B3" if q["k3"] >= q["k8"] else "B8", fm(max(q["k3"], q["k8"]), 2),
                                   "".join(", подтрав %s мм до %s" % (fm(r["e"]), fm(max(r["k3"], r["k8"]), 2))
                                           for r in bad[1:])))
    s += (". Поэтому годность платы по размерам не означает годности антенны по K_стU: годность %s измерение K_стU "
          "собранной антенны%s. Сужать допуск на чертеже без согласования с изготовителем бесполезно, он работает по "
          "классу %d." % ("решают" if TR else "решает",
                          (" и подрезка платы шляпы под подрезку (исполнение %s, ПАСПОРТ.txt, раздел 7)" % (
                              G["des"]["hat"] + TD.SUFFIX)) if TR else "", PCB_CLASS))
    return s


def trim_readme(G):
    """Строки README об исполнении платы шляпы под подрезку (если есть её расчёт) или []."""
    TR = TD.trim_info(G["tag"])
    if not TR:
        return []
    rt, rn = TR["rt"][0], TR["rn"][0]
    return ["", "  Исполнение платы шляпы под подрезку %s для макетной партии (кольца перемычек ⌀%s в окнах ⌀%s вместо "
                "⌀%s в окнах ⌀%s, остальное как у платы шляпы) отдельного чертежа не имеет: по чертежу платы шляпы %s "
                "меняются только диаметры колец перемычек и их окон, файлы для изготовления в 01_Gerber\\%s, порядок "
                "подрезки в ПАСПОРТ.txt (раздел 7)." % (G["des"]["hat"] + TD.SUFFIX, fm(2 * rt["r"]), fm(2 * rt["rw"]),
                                                       fm(2 * rn["r"]), fm(2 * rn["rw"]), G["des"]["hat"], TD.TRIM_DIR)]


def poly_dist(poly_abs, pt):
    """Наименьшее расстояние от точки до многоугольника (до его рёбер), мм."""
    best = 1e9
    for (x1, y1), (x2, y2) in zip(poly_abs, poly_abs[1:] + poly_abs[:1]):
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((pt[0] - x1) * dx + (pt[1] - y1) * dy) / L2))
        best = min(best, math.hypot(pt[0] - x1 - t * dx, pt[1] - y1 - t * dy))
    return best


def readme_fs(out3, G, pk, dxf_files, vis_bad, gerb):
    """README 03_Чертежи исполнения на покупных стойках (тот же порядок разделов, что у readme)."""
    des, pa, Z = G["des"], G["parts"], G["Z"]
    tt_sb = sb_tt(G)
    n_tt = lambda head: next((i for i, s in enumerate(tt_sb, 1) if s.startswith(head)), 0)    # noqa: E731
    sc, sth, std = pa["screw"], pa["st_hat"], pa["st_disk"]
    ft_ = film_tt_for(G["P"])
    docs = [(des["asm"] + "СБ", "Антенна печатная двухдиапазонная. Сборочный чертёж", "2 листа. Лист 1 (А3) ломаный "
             "разрез А-А %s через перемычку, штырь диска, штырь шляпы и стойки с винтами, вид сверху 1:1, ТТ. Лист 2 "
             "(%s) таблица состава и выносные элементы Б, В, Г 10:1, без пояснений" % (
                 E.scale_str(G.get("sb_scale", 4.0)), G.get("sb2_fmt", "A4").replace("A", "А")))]
    for B in G["boards"]:
        bs = (G.get("board_sheets") or {}).get(B.key) or dict(n=1, details="", scales=[])
        det = ""
        if bs["details"]:
            det = ", выносные элементы окон в меди (%s) на %s" % (
                ", ".join("%s %s" % (l_, E.scale_str(k_)) for l_, k_ in bs["scales"]),
                "листе 1" if bs["n"] == 1 else "листе 2 формата А4")
        docs.append((des[B.key], TITLE[B.key], "А3, %d %s, вид со стороны меди, вид на кромку, таблица отверстий, ТТ%s"
                     % (bs["n"], "листа" if bs["n"] > 1 else "лист", det)))
    for key in ("pin_hat", "pin_disk", "jump", "feed", "film"):
        docs.append((des[key], TITLE[key], "А4"))
    nb = sum(len(v) for v in pk.bad.values())
    rgaps = sorted({fm(c["r"] - c["isl"]) for B in G["boards"] for c in board_feats(B) if c["isl"]})
    cw_ = G.get("cu_win") or {}
    a_hat = ST.hat_copper_area(G["P"])
    r_d = G["disk"].main.pos[0].r if G["disk"].main.pos[0].kind == "circ" else None
    d_edge = min(poly_dist([(x + u, y + v) for u, v in std["poly"][(x, y)]], (0.0, 0.0)) for (x, y) in std["xy"]) \
        - (r_d or 0.0)
    wires = sorted({fm(pa[k]["d"]) for k in ("pin_hat", "pin_disk", "jump", "feed")}, key=lambda s: float(s.replace(",", ".")))
    L = ["Чертежи. Антенна печатная двухдиапазонная B8 + B3 на грань ящика %s" % des["asm"], "",
         "КОМПЛЕКТ ЕСКД (для изготовления)",
         "  %s  все листы в одном файле." % pk.pdf_name,
         "  ЕСКД_NN_<обозначение>_*.png и .dxf  каждый лист отдельно (PNG 110 dpi, DXF в мм листа, слои CONTOUR, TEXT, "
         "HOLES).",
         "  Оформлено по ГОСТ 2.301 (A3, A4), 2.104 (форма 1 на первом листе документа, форма 2а на последующих), "
         "2.304 (шрифт тип Б), 2.302 (масштабы), 2.303, 2.305 (ломаный разрез, выносные элементы, изображение с "
         "разрывом, винты на разрезе не рассечены, выносные элементы на разрезе отмечены овалами), 2.306, 2.307 "
         "(кольцевой зазор контролируемый, диаметр окна справочный, цепь размеров не замкнута, диаметр штырей из "
         "проволоки справочный, его обеспечивает материал), 2.308 (позиционный допуск отверстий рамкой под полкой "
         "выноски с базами А и Б по плоскостям симметрии контура платы), 2.309 (шероховатость деталей), 2.316 (ТТ без "
         "заголовка и только на первом листе документа, на вторых листах пояснений нет), 2.109 (номера позиций в "
         "строках и колонке, выноски не пересекаются, таблица состава на листе 2 сборочного чертежа вместо отдельной "
         "спецификации, покупные изделия в разделе «Прочие изделия» без обозначений), 2.417 (платы печатные, класс "
         "точности %d по ГОСТ Р 53429-2009)." % PCB_CLASS,
         "  Листы одного документа разного формата: лист 1 А3, второй лист сборочного чертежа и плат на А4, когда "
         "содержимое помещается.",
         ("  Обозначения МГТУ.ХХХХХХ.ННН условные, семейство cube_ant (блоки 561-579 и 581-599, "
         "C:\\WORK\\gostlib\\ПРАВИЛА_КД.md). " + (
             "Антенна 592 имеет платы 593-595, колпак с упорами 596 и рамку 597. Штыри 585-588 и юбка 590 общие с "
             f"исполнением 581. Монтаж {'с воротником' if ST.col_on(G['P']) else 'без воротника'}. "
             "Колпак, юбка и установка на ящик приведены в папке "
             "05_Колпак_и_установка, прокладка %s общая со всеми исполнениями. "
             if ST.kind(G["P"]) == "caps" else
             "Это исполнение под колпаком PETG с юбкой и воротником получило номера 581-591 (медь и штыри шляпы ⌀2 "
             "подстроены под колпак), колпак, юбка, воротник и установка на ящик - в папке 05_Колпак_и_установка, "
             "прокладка %s общая со всеми исполнениями. " if ST.exe(G["P"]) == "cap" else
             "Это исполнение на покупных стойках получило новые номера 572-579, прокладка %s общая с прежним "
             "исполнением на втулках (561-571, устарело). ") + "Графы «Разраб.», «Пров.», «Т.контр.», «Н.контр.», «Утв.», "
         "литера и организация не заполнены. Масса в основной надписи в кг (FR4 1,85 г/см³, латунь 8,5, полиамид "
         "%s, полиимид 1,42), масса сборки со стойками и винтами, без кабеля и припоя.") % (
             des["film"], fm(ST.RHO_PA * 1000, 2)),
         "  Знак шероховатости стоит на штырях. На платах и прокладке его нет, как на платах прошлых пакетов: "
         "стеклотекстолит, медь и плёнка по чертежу не обрабатываются, качество контура и отверстий плат задаёт "
         "ГОСТ 23752-79 (п. 1 ТТ плат). Стойки, винты и кабель покупные, чертежей на них нет.", "", "Документы"]
    for code, title, note_ in docs:
        L.append("  %s  %s (%s)" % (code, title, note_))
    L += trim_readme(G)
    L += ["", "Листы"]
    for stem, code, title, fmt, scale, sno, sns in pk.sheets:
        L.append("  %s  %s, лист %s из %s" % (stem, code, sno, sns))
    L += ["", "DXF плат и прокладки в масштабе 1:1 (мм, начало координат в центре платы, как в таблицах отверстий, вид "
              "со стороны меди)",
          "  " + ", ".join(dxf_files),
          "  Слои OUTLINE контур, COPPER наружные контуры меди, COPPER_CUT окна в меди, NPTH неметаллизированные "
          "отверстия.",
          "", "НАГЛЯДНЫЙ КОМПЛЕКТ (не ГОСТ, цветной)",
          "  Наглядный_чертёж.pdf  оба листа.",
          "  Наглядный_лист1.png  разнесённый вид с номерами позиций, состав «№, что, из чего, сколько», %d %s "
          "сборки." % (G.get("vis_steps", 0), "шагов" if G.get("vis_steps", 0) >= 5 else "шага"),
          "  Наглядный_лист2.png  разрез по оси 2:1 с высотами, платы сверху 1:1, главные характеристики и график "
          "K_стU по расчёту (metrics.json и s11.npz финального расчёта, те же числа, что в паспорте).",
          "", "ИСХОДНЫЕ ДАННЫЕ",
          "  Вся геометрия антенны (платы, медь, окна, кольца перемычек, островок, штыри, их диаметры и положения, "
          "стойки, головки винтов, высоты) взята из параметров финального расчёта (проект и макрос в 02_CST) без "
          "правок, кроме окон в меди шляпы под винты (ниже). Генератор C:\\WORK\\cube_ant\\pkg\\gen_drw.py, пересборка "
          "командой python gen_drw.py <тег> <папка пакета>. Весь пакет (платы, CST, чертежи, графики, паспорт и сверка "
          "между ними) пересобирает C:\\WORK\\cube_ant\\pkg\\make_package_cube.py <тег> <папка пакета>.",
          "  Медь %s мкм, как в модели. Зазоры от меди до следующей платы %s и %s мм, они равны длинам покупных стоек "
          "и зазорам модели, полная высота над гранью до меди диска %s мм, как в модели, до верха головок винтов на "
          "плате диска %s мм." % (fm(1000 * T_CU, 1), fm(sth["L"], 2), fm(std["L"], 2), fm(Z["zdc"], 2),
                                  fm(Z["zd1"] + sc["head_k"], 2)),
          *film_readme(G),
          "", "ПРАВИЛА ПРОИЗВОДСТВА, ПРИНЯТЫЕ ГЕНЕРАТОРОМ",
          "  * Все платы односторонние, медь сверху, отверстия без металлизации, ⌀ отверстия равен ⌀ штыря плюс 0,2 "
          "с округлением вверх до 0,05, под винты ⌀%s. Пайка только сверху на медь своей платы и до установки "
          "следующей платы." % fm(ST.DRILL),
          "  * Штыри шляпы и перемычки стоят в нижней плате, штыри диска в плате шляпы. Нижний торец заподлицо с "
          "нижней стороной платы (штырь ставится до упора в плиту). Под нижней платой металла нет, торцы закрыты "
          "прокладкой.",
          "  * Длина штыря равна пути от его нижнего торца до меди верхней платы плюс 0,5 мм (выступ под галтель), с "
          "округлением до 0,1. Штыри и перемычки это отрезки латунной проволоки (%s, ⌀%s), диаметр обеспечивает "
          "материал, на чертежах он справочный. Штырь питания одним куском от ввода кабеля до островка, без гнезда, "
          "его низ на %s мм над медью нижней платы, как порт модели." % (
              (lambda t_: t_[:1].lower() + t_[1:])(MAT_WIRE.replace("%s ", "")), ", ".join(wires), fm(Z["gport"])),
          "  * Зазоры между платами задают покупные шестигранные стойки %s %s из полиамида ПА66 под ключ %s: %s мм по "
          "углам платы шляпы в (±%s; ±%s) на меди нижней платы и %s мм по углам платы диска в (±%s; ±%s) на меди "
          "шляпы. Длины стоек равны зазорам модели, стойки и головки винтов есть в расчётной модели (полиамид ε %s, "
          "tgδ %s). Штыри держат платы на растяжение, стойки на сжатие. Калибры зазоров не нужны, кондуктор нужен "
          "только как плоская опора с отверстием под кабель и шаблоны вертикальности штырей, их размеры и материал в "
          "паспорте (раздел сборки)." % (
              ST.STANDOFF["thread"], ST.STANDOFF["kind"], fm(sth["s"], 2), fm(sth["L"], 2), fm(abs(sth["xy"][0][0])),
              fm(abs(sth["xy"][0][1])), fm(std["L"], 2), fm(abs(std["xy"][0][0])), fm(abs(std["xy"][0][1])),
              fm(G["st"]["nylon"]["eps"], 2), fm(G["st"]["nylon"]["tand"], 3)),
          "  * Стойки крепятся только сверху винтами %s×%s с цилиндрической головкой из полиамида (%s) через "
          "отверстия ⌀%s в плате шляпы и в плате диска, в нижней плате отверстий под стойки нет, под нижней платой "
          "ничего не выступает. Длина винта одна на оба уровня: винт входит в резьбу стойки на %s мм у стойки %s мм "
          "и на %s мм у стойки %s мм, конец винта не доходит до нижнего торца стойки %s мм на %s мм. %s." % (
              ST.SCREW["thread"], fm(sc["L"]), sc["std"], fm(ST.DRILL), fm(sth["engage"], 2), fm(sth["L"], 2),
              fm(std["engage"], 2), fm(std["L"], 2), fm(std["L"], 2), fm(std["tip_gap"], 2),
              (lambda t_: t_[0].upper() + t_[1:])(ST.tol_text([sth["L"], std["L"]]))),
          "  * Медь шляпы вокруг отверстий под винты отступает от края отверстия на %s мм (у Резонита отступ меди от "
          "неметаллизированного отверстия не меньше 0,2 мм): окно ⌀%s, в расчётной модели окно ⌀%s. Меди шляпы "
          "меньше на %s мм² (%s %% от %s мм²), окна в углах платы под головками винтов. Это мелочь, расчётом не "
          "проверялось." % (fm(ST.CLR_NPTH), fm(cw_.get("d_cu") or 0), fm(cw_.get("d_model") or 0),
                            fm(cw_.get("area") or 0, 1), fm(100.0 * (cw_.get("area") or 0) / a_hat, 2) if a_hat else "-",
                            fm(a_hat, 0) if a_hat else "-"),
          "  * Кабель 50 Ом ⌀%s (типа RG-316) входит снизу в отверстие ⌀%s нижней платы, оболочка и диэлектрик "
          "заподлицо с медью, оплётка распущена и пропаяна по кругу, жила отогнута к штырю питания и припаяна к нему "
          "сбоку внахлёст на длине %s мм (ТТ сборочного чертежа п. %d)." % (
              fm(CAB["od"]), fm(CAB_HOLE), fm(pa["feed"].get("lap") or FEED_LAP), n_tt("Кабель поз.")),
          ("  * Прокладка из полиимидной плёнки %s мм (ε %s) размером с нижнюю плату, отверстие ⌀%s под кабель не "
           "открывает торцы штырей. Прокладка клеится или прижимается без воздушной прослойки (ТТ сборочного чертежа "
           "п. %d)." % (fm(pa["film"]["t"]), fm(G["film"]["eps"], 2), fm(pa["film"]["hole"][2]), n_tt(ft_[:30])))
          if G.get("film") else
          ("  * Прокладка из полиимидной плёнки %s мм размером с нижнюю плату, отверстие ⌀%s под кабель не открывает "
           "торцы штырей." % (fm(pa["film"]["t"]), fm(pa["film"]["hole"][2]))),
          "  * Допуски плат по классу точности %d ГОСТ Р 53429-2009 (параметры генератора PCB_CLASS, CU_TOL, GAP_TOL, "
          "HOLE_TOL): контур ±%s, диаметры колец, островка, окон без островка и диска ±%s (табл. 3, без покрытия, "
          "иммерсионное олово около 1 мкм рисунок не меняет), ширина кольцевых зазоров %s±%s (обе кромки травятся "
          "вместе, не меньше ±0,02), диаметр окна вокруг кольца или островка справочный, отверстия %s (табл. 1), "
          "позиционный допуск отверстий ⌀0,2 (M) относительно баз А и Б. Зазоры и диаметры контролируются на каждой "
          "плате (ТТ плат)."
          % (PCB_CLASS, fm(OUT_TOL), fm(CU_TOL), " и ".join(rgaps) or "-", fm(GAP_TOL),
             ", ".join("±%s %s" % (fm(t_), ("до ⌀%s включительно" % fm(l_)) if l_ < 1e8 else "свыше")
                       for l_, t_ in HOLE_TOL)),
          tol_window_txt(G, rgaps),
          "  * Платы по ряду FR4 Tg150 изготовителя (толщина с фольгой 18 мкм и диэлектрик с допуском, одна форма записи "
          "для всех плат). Диэлектрик 0,764 мм (0,8 с фольгой) у Резонита есть в перечне материалов многослойных плат, "
          "в перечне одно- и двусторонних плат толщина 0,8 только у Tg135 с допуском ±0,1. При заказе согласовать "
          "Tg150 0,764±0,075 или принять Tg135 0,764±0,1 (толщина и ε платы влияют на ёмкости колец, это проверяется "
          "расчётом допусков).",
          "  * Маска и влагозащитный лак над кольцевыми зазорами. Диэлектрик в зазоре %s мм увеличивает ёмкость "
          "перемычек и ввода на величину порядка окна допуска, поэтому в ТТ плат шляпы и диска, в ТТ сборочного "
          "чертежа (п. %d, в том числе при лакировке собранной антенны) и на наглядном листе 1 запрещены и маска, и "
          "лак над зазорами и в кольце %s мм вокруг каждого зазора (лак для улицы наносится только вне этих колец)."
          % (" и ".join(rgaps) or "-", n_tt("Мостики припоя"), fm(MASK_KEEP)),
          *(["  * Прилегание прокладки и нижней платы проверяется щупом %s мм по периметру платы (ТТ сборочного "
             "чертежа п. %d): по расчёту воздух под прокладкой почти не меняет K_стU, но снижает КПД на нижнем краю B3, "
             "по K_стU неплотную сборку не отличить от годной (числа в паспорте)." % (fm(FILM_GAUGE), n_tt(ft_[:30]))]
            if G.get("film") else []),
          "", "ЧЕГО НЕТ В РАСЧЁТНОЙ МОДЕЛИ (до выпуска нужна проверка расчётом CST)",
          "  1. Стержни винтов в платах и стойках и отверстия ⌀%s под винты в FR4 плат шляпы и диска (в модели FR4 "
          "сплошной, головки винтов ⌀%s × %s лежат на плате). У покупного винта %s головка ⌀%s × %s наибольшая. "
          "Окна в меди шляпы под винты в модели ⌀%s, в изделии ⌀%s (выше)." % (
              fm(ST.DRILL), fm(G["st"]["levels"]["hat"]["head_d"]), fm(G["st"]["levels"]["hat"]["head_k"]),
              sc["std"], fm(sc["head_d"]), fm(sc["head_k"]), fm(cw_.get("d_model") or 0), fm(cw_.get("d_cu") or 0)),
          "  2. Ввод кабеля. В модели дискретный порт 0,5 мм на сплошной меди, в изделии отверстие ⌀%s в нижней плате, "
          "оболочка, распущенная оплётка и жила, отогнутая к штырю питания и припаянная к нему сбоку внахлёст на %s "
          "мм." % (fm(CAB_HOLE), fm(pa["feed"].get("lap") or FEED_LAP)),
          "  3. Неметаллизированные отверстия с зазором 0,1 мм вокруг штырей, выступ концов штырей до 0,8 мм над "
          "медью и галтели припоя (в модели штырь входит в медь без галтелей).",
          ("  4. Отверстие прокладки ⌀%s под кабель. В модели нижняя плата и прокладка одним сплошным слоем, отверстие "
           "лежит над отверстием ⌀%s грани, где под медью земли нет металла грани." % (
               fm(pa["film"]["hole"][2]), fm(G["box"]["dh"]))) if G.get("film") else
          "  4. Прокладка: в модели воздушный зазор той же толщины.",
          "  5. Полиамид стоек и винтов в модели при обычной влажности (ε %s, tgδ %s), сухой и влажный полиамид не "
          "считались по указанию заказчика." % (fm(G["st"]["nylon"]["eps"], 2), fm(G["st"]["nylon"]["tand"], 3)),
          "", "НЕ ПРИМЕНЕНО ИЗ ТЕХНОЛОГИЧНОСТЬ.md И ПОЧЕМУ (то же в паспорте, решение за заказчиком)",
          "  * Металлизированные отверстия и пайка на изолированные кольца сверху (10.2.1). Заменено односторонними "
          "платами без металлизации по требованию заказчика. Штыри проходят неметаллизированные отверстия и паяются "
          "сверху на медь своей платы, ёмкости перемычек и ввода сделаны кольцевыми зазорами в одном слое меди.",
          "  * Маска вокруг окон колец (10.2.8). В модели маски нет, маска в кольцевом зазоре меняет ёмкость перемычки "
          "и ввода. На чертежах плат «маску не наносить», мостики ловятся осмотром (ТТ сборочного чертежа п. %d)."
          % n_tt("Мостики припоя"),
          "  * Точёные штыри с буртиками и допуском ⌀±0,02 (10.2.5). По требованию заказчика (только типовые детали) "
          "штыри и перемычки из стандартной латунной проволоки, зазоры задают покупные стойки по углам плат.",
          "  * Стойки и втулки только из PTFE, PEEK или PPS и только у штырей (10.2.7). По требованию заказчика стойки "
          "покупные из полиамида ПА66 по углам плат, полиамид есть в расчётной модели. Стойки диска вне меди диска, "
          "до её кромки не меньше %s мм." % fm(d_edge, 1),
          "", "СВЕРКА С 01_Gerber"] + ["  " + s for s in gerb] + [
          "", "ПРОВЕРКА ЛИСТОВ",
          "  check() ЕСКД %d замечаний, наглядный комплект %d. Каждый лист отрендерен в PNG для просмотра глазами после "
          "каждой пересборки." % (nb, vis_bad)]
    if WARN:
        L += ["", "ПРЕДУПРЕЖДЕНИЯ ГЕНЕРАТОРА"] + ["  " + w for w in WARN]
    (out3 / "README.txt").write_text("\n".join(L) + "\n", encoding="utf-8")


def readme(out3, G, pk, dxf_files, vis_bad, gerb):
    if G.get("st"):
        return readme_fs(out3, G, pk, dxf_files, vis_bad, gerb)
    des, pa, Z = G["des"], G["parts"], G["Z"]
    tt_sb = sb_tt(G)
    n_tt = lambda head: next((i for i, s in enumerate(tt_sb, 1) if s.startswith(head)), 0)    # noqa: E731
    docs = [(des["asm"] + "СБ", "Антенна печатная двухдиапазонная. Сборочный чертёж", "2 листа. Лист 1 (А3) ломаный "
             "разрез А-А 4:1 через перемычку, штырь диска и штырь шляпы, вид сверху 1:1, ТТ. Лист 2 (%s) таблица "
             "состава и выносные элементы Б, В, Г 10:1, без пояснений" % G.get("sb2_fmt", "A4").replace("A", "А"))]
    for B in G["boards"]:
        bs = (G.get("board_sheets") or {}).get(B.key) or dict(n=1, details="", scales=[])
        det = ""
        if bs["details"]:
            det = ", выносные элементы окон в меди (%s) на %s" % (
                ", ".join("%s %s" % (l_, E.scale_str(k_)) for l_, k_ in bs["scales"]),
                "листе 1" if bs["n"] == 1 else "листе 2 формата А4")
        docs.append((des[B.key], TITLE[B.key], "А3, %d %s, вид со стороны меди, вид на кромку, таблица отверстий, ТТ%s"
                     % (bs["n"], "листа" if bs["n"] > 1 else "лист", det)))
    for key in ("pin_hat", "pin_disk", "jump", "feed", "sl_hat", "sl_disk", "film"):
        docs.append((des[key], TITLE[key], "А4"))
    nb = sum(len(v) for v in pk.bad.values())
    rgaps = sorted({fm(c["r"] - c["isl"]) for B in G["boards"] for c in board_feats(B) if c["isl"]})
    L = ["Чертежи. Антенна печатная двухдиапазонная B8 + B3 на грань ящика %s" % des["asm"], "",
         "КОМПЛЕКТ ЕСКД (для изготовления)",
         "  %s  все листы в одном файле." % pk.pdf_name,
         "  ЕСКД_NN_<обозначение>_*.png и .dxf  каждый лист отдельно (PNG 110 dpi, DXF в мм листа, слои CONTOUR, TEXT, "
         "HOLES).",
         "  Оформлено по ГОСТ 2.301 (A3, A4), 2.104 (форма 1 на первом листе документа, форма 2а на последующих), "
         "2.304 (шрифт тип Б), 2.302 (масштабы), 2.303, 2.305 (ломаный разрез, выносные элементы, изображение с "
         "разрывом, выносные элементы на разрезе отмечены овалами), 2.306, 2.307 (кольцевой зазор контролируемый, "
         "диаметр окна справочный, цепь размеров не замкнута), 2.308 (позиционный допуск отверстий рамкой под полкой "
         "выноски с базами А и Б по плоскостям симметрии контура платы, параллельность торцов втулок), 2.309 "
         "(шероховатость деталей), 2.316 (ТТ без заголовка и только на первом листе документа, на вторых листах "
         "пояснений нет), 2.109 (номера позиций в строках и колонке, выноски не пересекаются, таблица состава на "
         "листе 2 сборочного чертежа вместо отдельной спецификации), 2.417 (платы печатные, класс точности %d по "
         "ГОСТ Р 53429-2009)." % PCB_CLASS,
         "  Листы одного документа разного формата: лист 1 А3, второй лист сборочного чертежа и плат на А4, когда "
         "содержимое помещается.",
         "  Обозначения МГТУ.ХХХХХХ.ННН условные, блок номеров 561-579 семейства cube_ant (строка добавлена в "
         "C:\\WORK\\gostlib\\ПРАВИЛА_КД.md). Графы «Разраб.», «Пров.», «Т.контр.», «Н.контр.», «Утв.», литера и "
         "организация не заполнены. Масса в основной надписи в кг (FR4 1,85 г/см³, латунь 8,5, %s %s, "
         "полиимид 1,42), масса сборки без кабеля и припоя." % (SL_MAT["short"], fm(SL_MAT["rho"] * 1000, 2)),
         "  Знак шероховатости стоит на штырях и втулках. На платах и прокладке его нет, как на платах прошлых "
         "пакетов: стеклотекстолит, медь и плёнка по чертежу не обрабатываются, качество контура и отверстий плат "
         "задаёт ГОСТ 23752-79 (п. 1 ТТ плат).", "", "Документы"]
    for code, title, note_ in docs:
        L.append("  %s  %s (%s)" % (code, title, note_))
    L += trim_readme(G)
    L += ["", "Листы"]
    for stem, code, title, fmt, scale, sno, sns in pk.sheets:
        L.append("  %s  %s, лист %s из %s" % (stem, code, sno, sns))
    L += ["", "DXF плат и прокладки в масштабе 1:1 (мм, начало координат в центре платы, как в таблицах отверстий, вид "
              "со стороны меди)",
          "  " + ", ".join(dxf_files),
          "  Слои OUTLINE контур, COPPER наружные контуры меди, COPPER_CUT окна в меди, NPTH неметаллизированные "
          "отверстия.",
          "", "НАГЛЯДНЫЙ КОМПЛЕКТ (не ГОСТ, цветной)",
          "  Наглядный_чертёж.pdf  оба листа.",
          "  Наглядный_лист1.png  разнесённый вид с номерами позиций, состав «№, что, из чего, сколько», %d %s "
          "сборки." % (G.get("vis_steps", 0), "шагов" if G.get("vis_steps", 0) >= 5 else "шага"),
          "  Наглядный_лист2.png  разрез по оси 2:1 с высотами, платы сверху 1:1, главные характеристики и график "
          "K_стU по расчёту (metrics.json и s11.npz финального расчёта, те же числа, что в паспорте).",
          "", "ИСХОДНЫЕ ДАННЫЕ",
          "  Вся геометрия антенны (платы, медь, окна, кольца перемычек, островок, штыри, их диаметры и положения, "
          "высоты) взята из параметров финального расчёта (проект и макрос в 02_CST) без правок. Генератор "
          "C:\\WORK\\cube_ant\\pkg\\gen_drw.py, пересборка командой python gen_drw.py <тег> <папка пакета>. Весь пакет "
          "(платы, CST, чертежи, графики, паспорт и сверка между ними) пересобирает "
          "C:\\WORK\\cube_ant\\pkg\\make_package_cube.py <тег> <папка пакета>.",
          ("  Медь %s мкм, как в модели. Зазоры от меди до следующей платы взяты из модели (длины втулок равны зазорам "
           "модели), полная высота над гранью %s мм, как в модели." % (fm(1000 * T_CU, 1), fm(Z["zdc"], 2)))
          if abs(G.get("tcu_model", 0.035) - T_CU) < 1e-6 else
          ("  Медь %s мкм (в модели %s мм). Зазоры от меди до следующей платы взяты из модели (длины втулок равны "
           "зазорам модели), поэтому расстояния между медными слоями такие же, как в модели, а полная высота над "
           "гранью %s мм вместо %s мм." % (fm(1000 * T_CU, 1), fm(G.get("tcu_model", 0.035)), fm(Z["zdc"], 2),
                                           fm(G["m"].get("h_ant", Z["zdc"]), 2))),
          *film_readme(G),
          "", "ПРАВИЛА ПРОИЗВОДСТВА, ПРИНЯТЫЕ ГЕНЕРАТОРОМ",
          "  * Все платы односторонние, медь сверху, отверстия без металлизации, ⌀ отверстия равен ⌀ штыря плюс 0,2 "
          "с округлением вверх до 0,05. Пайка только сверху на медь своей платы и до установки следующей платы.",
          "  * Штыри шляпы и перемычки стоят в нижней плате, штыри диска в плате шляпы. Нижний торец заподлицо с "
          "нижней стороной платы (штырь ставится до упора в плиту). Под нижней платой металла нет, торцы закрыты "
          "прокладкой.",
          "  * Длина штыря равна пути от его нижнего торца до меди верхней платы плюс 0,5 мм (выступ под галтель), с "
          "округлением до 0,1. Штыри ⌀±0,02 (ТЕХНОЛОГИЧНОСТЬ.md 10.2.5). Штырь питания одним куском от ввода кабеля до "
          "островка, его низ на %s мм над медью нижней платы, как порт модели." % fm(Z["gport"]),
          "  * Крепление плат втулками-проставками на штырях шляпы (длина %s±%s) и на штырях диска (%s±%s), наружный "
          "⌀%s, расточка ⌀%s×%s под галтель у основания штыря. Втулка задаёт зазор, штыри держат платы на растяжение, "
          "втулки на сжатие (ТЕХНОЛОГИЧНОСТЬ.md разд. 9 п. 4 и 10.4.1). Пайки внутри зазоров нет, металла под нижней "
          "платой нет. Кондуктор нужен только как плоская опора с отверстием под кабель и шаблон вертикальности "
          "штырей, их размеры и материал в паспорте (раздел сборки)."
          % (fm(pa["sl_hat"]["L"], 2), fm(SL_TOL["sl_hat"]), fm(pa["sl_disk"]["L"], 2), fm(SL_TOL["sl_disk"]),
             fm(pa["sl_hat"]["od"]), fm(pa["sl_hat"]["cb"]), fm(pa["sl_hat"]["cbh"])),
          "  * Материал втулок %s (параметр SL_MAT генератора). Фторопласт-4 не взят, он ползёт под нагрузкой пайки и "
          "прижима и сильнее расширяется от тепла, допуск длины в сотые доли миллиметра на нём не держится. Допуск "
          "длины %s и параллельность торцов %s (SL_TOL, SL_PAR) соответствуют обычному точению пластмасс (около "
          "IT11). ε %s и tgδ %s на 1-2 ГГц справочные, это вход для расчётной модели (втулок в ней пока нет)."
          % (SL_MAT["text"], ("±%s" % fm(SL_TOL["sl_hat"])) if abs(SL_TOL["sl_hat"] - SL_TOL["sl_disk"]) < 1e-9 else
             "±%s у втулки шляпы и ±%s у втулки диска" % (fm(SL_TOL["sl_hat"]), fm(SL_TOL["sl_disk"])),
             fm(SL_PAR["sl_hat"]), fm(SL_MAT["eps"], 2), fm(SL_MAT["tand"], 4)),
          "  * Кабель 50 Ом ⌀%s (типа RG-316) входит снизу в отверстие ⌀%s нижней платы, оболочка заподлицо с медью, "
          "оплётка распущена и пропаяна по кругу, жила в гнезде ⌀%s×%s штыря питания, открытая жила до 1 мм."
          % (fm(CAB["od"]), fm(CAB_HOLE), fm(CUP_D), fm(CUP_H)),
          ("  * Прокладка из полиимидной плёнки %s мм (ε %s) размером с нижнюю плату, отверстие ⌀%s под кабель не "
           "открывает торцы штырей. Прокладка клеится или прижимается без воздушной прослойки (ТТ сборочного чертежа "
           "п. %d)." % (fm(pa["film"]["t"]), fm(G["film"]["eps"], 2), fm(pa["film"]["hole"][2]),
                        n_tt("Прокладку поз.")))
          if G.get("film") else
          ("  * Прокладка из полиимидной плёнки %s мм (в модели воздушный зазор %s мм) размером с нижнюю плату, "
           "отверстие ⌀%s под кабель не открывает торцы штырей." % (fm(pa["film"]["t"]), fm(pa["film"]["t"]),
                                                                   fm(pa["film"]["hole"][2])))
          if pa["film"]["t"] > 1e-9 else
          ("  * Прокладка из полиимидной плёнки размером с нижнюю плату (в модели под нижней платой ничего нет, "
           "толщина прокладки не задана), отверстие ⌀%s под кабель не открывает торцы штырей." % fm(
               pa["film"]["hole"][2])),
          "  * Допуски плат по классу точности %d ГОСТ Р 53429-2009 (параметры генератора PCB_CLASS, CU_TOL, GAP_TOL, "
          "HOLE_TOL): контур ±%s, диаметры колец, островка, окон без островка и диска ±%s (табл. 3, без покрытия, "
          "иммерсионное олово около 1 мкм рисунок не меняет), ширина кольцевых зазоров %s±%s (обе кромки травятся "
          "вместе, не меньше ±0,02), диаметр окна вокруг кольца или островка справочный, отверстия %s (табл. 1), "
          "позиционный допуск отверстий ⌀0,2 (M) относительно баз А и Б. Зазоры и диаметры контролируются на каждой "
          "плате (ТТ плат)."
          % (PCB_CLASS, fm(OUT_TOL), fm(CU_TOL), " и ".join(rgaps) or "-", fm(GAP_TOL),
             ", ".join("±%s %s" % (fm(t_), ("до ⌀%s включительно" % fm(l_)) if l_ < 1e8 else "свыше")
                       for l_, t_ in HOLE_TOL)),
          tol_window_txt(G, rgaps),
          "  * Платы по ряду FR4 Tg150 изготовителя (толщина с фольгой 18 мкм и диэлектрик с допуском, одна форма записи "
          "для всех плат). Диэлектрик 0,764 мм (0,8 с фольгой) у Резонита есть в перечне материалов многослойных плат, "
          "в перечне одно- и двусторонних плат толщина 0,8 только у Tg135 с допуском ±0,1. При заказе согласовать "
          "Tg150 0,764±0,075 или принять Tg135 0,764±0,1 (толщина и ε платы влияют на ёмкости колец, это проверяется "
          "расчётом допусков).",
          "  * Маска и влагозащитный лак над кольцевыми зазорами. Диэлектрик в зазоре %s мм увеличивает ёмкость "
          "перемычек и ввода на величину порядка окна допуска, поэтому в ТТ плат шляпы и диска, в ТТ сборочного "
          "чертежа (п. %d, в том числе при лакировке собранной антенны) и на наглядном листе 1 запрещены и маска, и "
          "лак над зазорами и в кольце %s мм вокруг каждого зазора (лак для улицы наносится только вне этих колец)."
          % (" и ".join(rgaps) or "-", n_tt("Мостики припоя"), fm(MASK_KEEP)),
          *(["  * Прилегание прокладки и нижней платы проверяется щупом %s мм по периметру платы (ТТ сборочного "
             "чертежа п. %d): по расчёту воздух под прокладкой почти не меняет K_стU, но снижает КПД на нижнем краю B3, "
             "по K_стU неплотную сборку не отличить от годной (числа в паспорте)." % (fm(FILM_GAUGE), n_tt("Прокладку поз."))]
            if G.get("film") else []),
          "", "ЧЕГО НЕТ В РАСЧЁТНОЙ МОДЕЛИ (до выпуска нужна проверка расчётом CST)",
          "  1. Втулки шляпы и диска (поз. 8, 9) из материала %s с ε около %s вокруг штырей шляпы и штырей диска. По "
          "ТЕХНОЛОГИЧНОСТЬ.md (оценка для прежней конструкции и фторопласта, не сверено) B8 сдвигается около -0,2 %%, "
          "B3 до -0,5 %%, у материала с большей ε сдвиг больше. Втулки диска стоят под медью диска, B3 к ним "
          "чувствительнее. Втулки внести в модель с ε материала, это открытый вопрос финалиста. Если сдвиг недопустим, "
          "есть вариант без втулок (ниже)." % (SL_MAT["text"], fm(SL_MAT["eps"], 1)),
          "  2. Ввод кабеля. В модели дискретный порт 0,5 мм на сплошной меди, в изделии отверстие ⌀%s в нижней плате, "
          "оболочка, распущенная оплётка и диэлектрик %s мм до штыря питания с гнездом под жилу." % (
              fm(CAB_HOLE), fm(Z["gport"])),
          "  3. Неметаллизированные отверстия с зазором 0,1 мм вокруг штырей, выступ концов штырей до 0,8 мм над "
          "медью и галтели припоя (в модели штырь входит в медь без галтелей).",
          ("  4. Отверстие прокладки ⌀%s под кабель. В модели нижняя плата и прокладка одним сплошным слоем, отверстие "
           "лежит над отверстием ⌀%s грани, где под медью земли нет металла грани." % (
               fm(pa["film"]["hole"][2]), fm(G["box"]["dh"])))
          if G.get("film") else
          ("  4. Плёнка %s мм вместо воздуха того же зазора (по ТЕХНОЛОГИЧНОСТЬ.md меньше 0,01 по K_стU)."
           % fm(pa["film"]["t"])) if pa["film"]["t"] > 1e-9 else
          "  4. Прокладка поз. 10: в модели под нижней платой ничего нет, плата лежит на грани.",
          "  Вариант без втулок: сборка по кондуктору с калибрами зазоров %s±0,02 и %s±0,02 в точности повторяет "
          "модель. Тогда поз. 8, 9 исключаются из состава, а п. %d ТТ сборочного чертежа меняется на кондуктор." % (
              fm(pa["sl_hat"]["L"], 2), fm(pa["sl_disk"]["L"], 2), n_tt("Втулки поз.")),
          "", "НЕ ПРИМЕНЕНО ИЗ ТЕХНОЛОГИЧНОСТЬ.md И ПОЧЕМУ (то же в паспорте, решение за заказчиком)",
          "  * Металлизированные отверстия и пайка на изолированные кольца сверху (10.2.1). Заменено односторонними "
          "платами без металлизации по требованию заказчика. Штыри проходят неметаллизированные отверстия и паяются "
          "сверху на медь своей платы, ёмкости перемычек и ввода сделаны кольцевыми зазорами в одном слое меди.",
          "  * Маска вокруг окон колец (10.2.8). В модели маски нет, маска в кольцевом зазоре меняет ёмкость перемычки "
          "и ввода. На чертежах плат «маску не наносить», мостики ловятся осмотром (ТТ сборочного чертежа п. %d)."
          % n_tt("Мостики припоя"),
          "  * Штыри с буртиками (10.2.5). Буртик под платой диска сдвигает B3 на +0,6 % (оценка) и требует второго "
          "буртика у шляпы для упора. Выбраны гладкие штыри и втулки, зазор не зависит от толщины плат.",
          "  * Втулки только вне меди диска (10.2.7). Штыри диска стоят под диском, поэтому втулки диска (поз. 9) "
          "оказываются под его медью. Их влияние на B3 надо проверить расчётом (раздел выше), при недопустимом сдвиге "
          "брать вариант без втулок по кондуктору.",
          "", "СВЕРКА С 01_Gerber"] + ["  " + s for s in gerb] + [
          "", "ПРОВЕРКА ЛИСТОВ",
          "  check() ЕСКД %d замечаний, наглядный комплект %d. Каждый лист отрендерен в PNG для просмотра глазами после "
          "каждой пересборки." % (nb, vis_bad)]
    if WARN:
        L += ["", "ПРЕДУПРЕЖДЕНИЯ ГЕНЕРАТОРА"] + ["  " + w for w in WARN]
    (out3 / "README.txt").write_text("\n".join(L) + "\n", encoding="utf-8")


# ============================================================================================ main
def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    tag, out = sys.argv[1], Path(sys.argv[2])
    mfile = RUNS / tag / "metrics.json"
    if not mfile.is_file():
        print("нет %s" % mfile)
        sys.exit(2)
    m = json.load(open(mfile, encoding="utf-8"))
    try:
        G = build_geometry(m)
    except GeoError as e:
        print("ОШИБКА ГЕОМЕТРИИ:", e)
        sys.exit(3)
    G["tag"] = tag
    out3 = out / "03_Чертежи"
    if out3.exists():
        shutil.rmtree(out3)
    out3.mkdir(parents=True)
    print("Чертежи: %s -> %s" % (tag, out3))
    pk = Pkg(out3, G["des"]["asm"])
    sheet_sb(pk, G)
    for B in G["boards"]:
        sheet_board(pk, G, B)
    sheet_parts(pk, G)
    nbad = pk.close()
    dxf_files = []
    for B in G["boards"]:
        fn = "%s_1к1.dxf" % TITLE[B.key].replace(" ", "_")
        dxf_board(B, out3 / fn)
        dxf_files.append(fn)
    dxf_film(G, out3 / "Прокладка_1к1.dxf")
    dxf_files.append("Прокладка_1к1.dxf")
    vis_bad = simple_set(G, out3)
    gerb = gerber_check(out, G)
    for s in gerb:
        print("  01_Gerber:", s)
    readme(out3, G, pk, dxf_files, vis_bad, gerb)
    print("ИТОГО: check() ЕСКД %d, наглядный %d, предупреждений %d, файлов %d" % (
        nbad, vis_bad, len(WARN), len(list(out3.iterdir()))))
    sys.exit(0 if nbad == 0 and vis_bad == 0 else 1)


if __name__ == "__main__":
    main()
