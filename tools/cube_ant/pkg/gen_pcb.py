# -*- coding: utf-8 -*-
"""Генератор печатных плат антенны B8 + B3 на верхней грани ящика: односторонние платы FR4 по параметрам расчёта.

    python gen_pcb.py <тег> <папка пакета>

Геометрия берётся только из runs/<тег>/metrics.json (ключ params, формат README_lib.md):
  нижняя плата Lp x Wp (центр xp, yp), FR4 t_p, медь cu на её верхней стороне (уровень h = 0 от z_top); если в params
  есть film (реальный стек, pkg\\set_film.py: в модели плата и прокладка одним слоем t_p), плата заказывается FR4
  film.t_board, прокладка film.t в README и заказе;
  платы slabs (h низа FR4 от z_top, t), медь sheets (группы g, вырезы cut, высота h первого элемента группы);
  лист меди относится к плате, у которой верх FR4 на высоте листа (медь только сверху);
  штыри pins (x, y, h1, h2, r), штырь питания feed/xf/yf/hf/r_f/g_port, место кабеля x_cab, y_cab (по умолчанию под
  штырём питания). Диаметр кабеля в модели условный (экран r_co), в изделии кабель CABLE (типа RG-316 ⌀2,5) как на
  сборочном чертеже (gen_drw.py, CAB); совпадение проверяется.
Правила изготовления: все отверстия неметаллизированные, отверстие под штырь ⌀ + 0,2 (вверх до шага сверла 0,05),
площадка паяемого отверстия не меньше ⌀ + 0,6, отступ меди от непаяемого отверстия не меньше 0,2, проводник и зазор
не меньше 0,15, кольцевое окно у колец и островков не меньше 0,3. Медь плат в файлах та же, что в модели CST.

Пишет <папка>/01_Gerber/ (папка пересоздаётся, остальное в <папка> не трогается):
  P1_GND/, P2_HAT/, P3_DISK/: *_Top.gtl (медь, Gerber RS-274X X2), *_Contour.gko (контур), *_NPTH.drl (Excellon),
  README.txt; ЗАКАЗ_README.txt; Проверка_DRC.txt (правила и сверка с параметрами); preview.png (файлы, прочитанные
  обратно). Служебное в pkg/work/<тег>/pcb/: pcb_geom.json (платы, медь, отверстия, уровни для чертежей и сборки),
  крупные рисунки слоёв, журнал.
Плата шляпы под подрезку (исполнение платы шляпы с обозначением <обозначение платы шляпы>-01 для макетной партии):
  если есть её расчёт (pkg\\trimdata.py, trim_tags: runs\\<тег>_trim, у тега частотного решателя <основа>_fd также
  runs\\<основа>_trim, с тегом пакета и словом «подрезк» в params.desc), её плата шляпы пишется в
  01_Gerber/P2_HAT_под_подрезку/ файлами P2_HAT_TRIM_Top.gtl, P2_HAT_TRIM_Contour.gko, P2_HAT_TRIM_NPTH.drl (в
  заголовках обозначение исполнения и пометка «hat board for trimming») и проверяется теми же правилами, растром и в
  KiCad. Там же README.txt (обозначение, отличие от основной платы, заказ, медь, отверстия, порядок подрезки, числа
  расчётов до и после подрезки и доля годных из файлов), Проверка_DRC.txt (с проверкой, что от основной платы шляпы
  отличаются только кольца перемычек и их окна) и Схема_подрезки.png (места и порядок выемок по файлам). Строка платы
  в ЗАКАЗ_README.txt. Ключ --yield=<json доли годных> как у сборщика (по умолчанию pkg\\trim_sources.json).
Исполнение на покупных стойках (в params сводка "_fs", pkg\\stands.py): стойки и головки винтов в slabs (ключ role) не
платы; в платах шляпы и диска неметаллизированные отверстия ⌀3,2 под винты М3 стоек (в нижней плате отверстий под стойки
нет); медь шляпы вокруг них отступает от края отверстия на stands.CLR_NPTH (у Резонита не меньше 0,2 мм): в файлах окно
⌀3,6 вместо окна ⌀3,2 модели, README платы и заказ говорят, насколько это меняет медь. Обозначения плат нового
исполнения 758755.573, 758755.574, 758754.575.
Из других генераторов: sys.path.insert(0, r"C:\\WORK\\cube_ant\\pkg"); import gen_pcb; G = gen_pcb.geometry(tag).
"""
import datetime
import json
import math
import re
import shutil
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                   # noqa: E402
from matplotlib.patches import Rectangle, Circle, Polygon as MPoly  # noqa: E402

ROOT = Path(r"C:\WORK\cube_ant")
PKG = ROOT / "pkg"
sys.path.insert(0, str(ROOT))
if str(PKG) not in sys.path:
    sys.path.insert(0, str(PKG))
import set_film as _SF                        # noqa: E402  реальный стек под нижней платой (params.film)
import trimdata as TD                         # noqa: E402  плата шляпы под подрезку, доля годных (только файлы)
import stands as ST                           # noqa: E402  исполнение на покупных стойках (params._fs)
try:
    import cubelib as _CL                     # только DEFAULT, CST не запускается
    DEF = dict(_CL.DEFAULT)
except Exception:                             # pragma: no cover
    DEF = dict(g_air=0.0, t_p=1.5, Lp=130.0, Wp=130.0, xp=0.0, yp=0.0, t_cu=0.035, eps=4.4, cu=[], sheets=[],
               slabs=[], pins=[], vstrips=[], feed="pin", xf=0.0, yf=0.0, hf=10.0, r_f=0.65, g_port=0.5, cable=0,
               x_cab=None, y_cab=None, r_co=2.5, d_h=20.0, cube=1, a_cube=140.0, board=1)

VERSION = "1.0"
RULE = dict(
    w_min=0.15,      # проводник (4 класс ГОСТ Р 53429, правило доводки)
    s_min=0.15,      # зазор между проводниками
    win_min=0.30,    # кольцевое окно между кольцом (островком) и окружающей медью
    ring_min=0.20,   # поясок паяемого отверстия (площадка ⌀ + 0,6 при отверстии ⌀ + 0,2)
    clr_hole=0.20,   # отступ меди от непаяемого неметаллизированного отверстия
    clr_pin=0.30,    # зазор штыря до меди в окне
    edge_cu=0.25,    # медь до контура платы
    hole_min=0.50,   # наименьшее неметаллизированное отверстие
    hole_gap=0.50,   # между краями отверстий
    hole_edge=1.00,  # край отверстия до контура
    board_max=100.0,  # габарит платы
    d_add=0.20,      # отверстие = ⌀ штыря + 0,2
    pad_add=0.60,    # площадка = ⌀ штыря + 0,6
    drill_step=0.05,  # шаг сверл
    cab_clr=0.30,    # кабель в отверстии грани
)
CABLE = dict(od=2.5, name="RG-316")   # кабель ввода: как CAB в gen_drw.py (сборочный чертёж); в модели экран r_co условный
TOL_Z = 0.01         # допуск совпадения уровней, мм
H_GLOB = 0.025       # шаг растра всей платы, мм
H_ROI = 0.0025       # шаг растра окрестностей мелких деталей, мм
H_ZOOM = 0.01        # шаг растра увеличенных видов, мм
ROI_MARGIN = 0.8     # запас окрестности, мм
FLASH_RMAX = 5.0     # круги меньше этого радиуса пишутся засветкой апертуры (площадки), больше регионом
ARC_TOL = 1e-4       # хорда дуги при растре и площадях, мм

ROLES = [dict(key="P1_GND", name="Плата нижняя (земля)", gen="нижней платы", reg=562, body="земля", code="758755"),
         dict(key="P2_HAT", name="Плата шляпы", gen="платы шляпы", reg=563, body="шляпа", code="758755"),
         dict(key="P3_DISK", name="Плата диска", gen="платы диска", reg=564, body="диск", code="758754")]

CU_COL = np.array([0.85, 0.52, 0.17])
FR4_COL = np.array([0.80, 0.91, 0.76])
BG_COL = np.array([0.86, 0.86, 0.89])
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})


# ====================================================================== числа и текст
def fm(v, n=3):
    """Число с десятичной запятой и n знаками."""
    v = float(v)
    if abs(v) < 0.5 * 10 ** (-n):
        v = 0.0
    return ("%.*f" % (n, v)).replace(".", ",")


def fs(v, n=3):
    """Число с запятой без лишних нулей."""
    s = ("%.*f" % (n, float(v)))
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return (s if s not in ("-0", "") else "0").replace(".", ",")


def pt(x, y, n=3):
    return "(%s; %s)" % (fm(x, n), fm(y, n))


def _comma_fmt(x, pos=None):
    return ("%g" % x).replace(".", ",")


def _wrap(s, width=116, indent="  ", cont="  "):
    """Перенос по словам; число не отрывается от единицы и от «±» (на время переноса пробел неразрывный)."""
    import textwrap
    s = re.sub(r"(?<=\d) (?=(мм|мкм|МГц|ГГц|дБ|%|шт\.)(?![А-Яа-яЁё]))", "\xa0", s).replace(" ± ", "\xa0±\xa0")
    return [x.replace("\xa0", " ") for x in textwrap.wrap(s, width=width, initial_indent=indent, subsequent_indent=cont,
                                                          break_long_words=False, break_on_hyphens=False)]


def plural(n, one, few, many):
    n = abs(int(n))
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def edt(m):
    """Расстояние (в ячейках) от каждой ячейки True до ближайшей False; без False везде бесконечность (scipy в этом
    случае считает от точки за углом массива)."""
    if m.all():
        return np.full(m.shape, np.inf)
    return ndi.distance_transform_edt(m)


# ====================================================================== параметры и примитивы
def load_params(tag):
    p = ROOT / "runs" / tag / "metrics.json"
    if not p.exists():
        raise SystemExit("нет %s (вариант не посчитан)" % p)
    m = json.load(open(p, encoding="utf-8"))
    P = dict(DEF)
    P.update(m.get("params") or {})
    return P, m


def san(s):
    s = re.sub(r"[^A-Za-z0-9_]", "_", str(s))
    return s if s and not s[0].isdigit() else "g" + s


def _clean(pts, closed=True):
    out = []
    for x, y in pts:
        p = (float(x), float(y))
        if not out or abs(p[0] - out[-1][0]) > 1e-6 or abs(p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    if closed and len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-6 and abs(out[0][1] - out[-1][1]) < 1e-6:
        out.pop()
    return out


def _seg_rect(a, b, w, ext_a, ext_b):
    """Как cubelib._seg_rect: прямоугольник отрезка ломаной path шириной w с продлением концов."""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = -dy, dx
    ax, ay = ax - dx * ext_a, ay - dy * ext_a
    bx, by = bx + dx * ext_b, by + dy * ext_b
    h = w / 2.0
    return [(ax + nx * h, ay + ny * h), (bx + nx * h, by + ny * h), (bx - nx * h, by - ny * h), (ax - nx * h, ay - ny * h)]


def shapes_of(it):
    """Примитив params -> список фигур {"k": rect|circ|poly, ...} (path раскладывается на прямоугольники звеньев)."""
    if "rect" in it:
        x1, x2, y1, y2 = [float(v) for v in it["rect"]]
        return [dict(k="rect", x1=min(x1, x2), x2=max(x1, x2), y1=min(y1, y2), y2=max(y1, y2))]
    if "circ" in it:
        c = [float(v) for v in it["circ"]]
        return [dict(k="circ", x=c[0], y=c[1], r=c[2], ri=c[3] if len(c) > 3 else 0.0)]
    if "poly" in it:
        return [dict(k="poly", pts=_clean(it["poly"]))]
    if "path" in it:
        pts = _clean(it["path"], closed=False)
        w = float(it["w"])
        out = []
        n = len(pts) - 1
        for k in range(n):
            ea, eb = (w / 2 if k > 0 else 0.0), (w / 2 if k < n - 1 else 0.0)
            out.append(dict(k="poly", pts=_seg_rect(pts[k], pts[k + 1], w, ea, eb), path=True))
        return out
    raise ValueError("примитив без rect/circ/poly/path: %s" % it)


def bbox(s):
    if s["k"] == "rect":
        return s["x1"], s["x2"], s["y1"], s["y2"]
    if s["k"] == "circ":
        return s["x"] - s["r"], s["x"] + s["r"], s["y"] - s["r"], s["y"] + s["r"]
    a = np.array(s["pts"], float)
    return a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()


def area(s):
    if s["k"] == "rect":
        return (s["x2"] - s["x1"]) * (s["y2"] - s["y1"])
    if s["k"] == "circ":
        return math.pi * (s["r"] ** 2 - s["ri"] ** 2)
    a = np.array(s["pts"], float)
    return 0.5 * abs(np.dot(a[:, 0], np.roll(a[:, 1], -1)) - np.dot(a[:, 1], np.roll(a[:, 0], -1)))


def _pip(pts, X, Y):
    """Точки внутри многоугольника (чёт-нечет), векторно по точкам."""
    a = np.asarray(pts, float)
    inside = np.zeros(np.shape(X), bool)
    n = len(a)
    for i in range(n):
        x1, y1 = a[i]
        x2, y2 = a[(i + 1) % n]
        if y1 == y2:
            continue
        c = ((y1 <= Y) & (Y < y2)) | ((y2 <= Y) & (Y < y1))
        xi = x1 + (Y - y1) * (x2 - x1) / (y2 - y1)
        inside ^= c & (X < xi)
    return inside


def in_shape(s, X, Y):
    if s["k"] == "rect":
        return (X >= s["x1"]) & (X <= s["x2"]) & (Y >= s["y1"]) & (Y <= s["y2"])
    if s["k"] == "circ":
        d2 = (X - s["x"]) ** 2 + (Y - s["y"]) ** 2
        m = d2 <= s["r"] ** 2
        if s["ri"] > 0:
            m &= d2 >= s["ri"] ** 2
        return m
    return _pip(s["pts"], X, Y)


def in_copper(groups, X, Y):
    """Семантика CST: тела группы объединяются, вырезы группы вычитаются из неё, группы объединяются."""
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    m = np.zeros(X.shape, bool)
    for g in groups:
        a = np.zeros(X.shape, bool)
        for s in g["add"]:
            a |= in_shape(s, X, Y)
        for s in g["cut"]:
            a &= ~in_shape(s, X, Y)
        m |= a
    return m


def group_of_point(groups, x, y):
    for g in groups:
        X, Y = np.array([x]), np.array([y])
        a = np.zeros(1, bool)
        for s in g["add"]:
            a |= in_shape(s, X, Y)
        for s in g["cut"]:
            a &= ~in_shape(s, X, Y)
        if a[0]:
            return g
    return None


def outline_pos(ol, x, y, r):
    """Круг (x, y, r) относительно контура платы: in (целиком внутри), out (целиком снаружи), edge."""
    if ol["k"] == "rect":
        if x - r >= ol["x1"] and x + r <= ol["x2"] and y - r >= ol["y1"] and y + r <= ol["y2"]:
            return "in"
        if x + r <= ol["x1"] or x - r >= ol["x2"] or y + r <= ol["y1"] or y - r >= ol["y2"]:
            return "out"
        return "edge"
    if ol["k"] == "circ":
        d = math.hypot(x - ol["x"], y - ol["y"])
        return "in" if d + r <= ol["r"] else "out" if d - r >= ol["r"] else "edge"
    a = np.linspace(0, 2 * np.pi, 32, endpoint=False)
    X = np.concatenate([[x], x + r * np.cos(a)])
    Y = np.concatenate([[y], y + r * np.sin(a)])
    m = _pip(ol["pts"], X, Y)
    return "in" if m.all() else "out" if not m.any() else "edge"


def drill_d(d_pin):
    """Готовое отверстие: ⌀ штыря + 0,2 вверх до шага сверла."""
    st = RULE["drill_step"]
    return round(math.ceil((d_pin + RULE["d_add"]) / st - 1e-6) * st, 3)


def size_digit(L):
    """6-я цифра кода плат 75875х по ширине (ПРАВИЛА_КД.md)."""
    for lim, dg in ((20, 1), (30, 2), (50, 3), (80, 4), (125, 5), (200, 6)):
        if L <= lim + 1e-9:
            return dg
    return 7


def fr4_series(t):
    """Материал по ряду FR4 Tg150 изготовителя, тот же, что в чертежах (gen_drw.FR4_SERIES): dict или None."""
    try:
        here = str(Path(__file__).resolve().parent)
        if here not in sys.path:
            sys.path.insert(0, here)
        import gen_drw
        return gen_drw.fr4(t)
    except Exception:                                      # noqa: BLE001
        return None


def _drw_const(name, default):
    try:
        import gen_drw
        return getattr(gen_drw, name, default)
    except Exception:                                      # noqa: BLE001
        return default


def gap_tol_txt():
    """Допуск ширины кольцевого зазора, как в чертежах (gen_drw.GAP_TOL)."""
    return "±" + fs(_drw_const("GAP_TOL", 0.03))


def cu_tol_txt():
    """Допуск диаметров колец и островка, как в чертежах (gen_drw.CU_TOL)."""
    return "±" + fs(_drw_const("CU_TOL", 0.03))


def order_thickness(t):
    """Строка заказа по толщине диэлектрика модели, одна форма для всех плат: толщина с фольгой по ряду изготовителя и
    диэлектрик с допуском (ТЕХНОЛОГИЧНОСТЬ.md, разд. 3 и 10)."""
    s = fr4_series(t)
    if s:
        txt = "FR4 Tg 150, толщина %s мм с фольгой 18 мкм (диэлектрик %s ± %s мм)" % (fs(s["total"]), fs(s["d"]),
                                                                                   fs(s["tol"]))
        if s["ml"]:
            txt += ", у Резонита в перечне материалов многослойных плат, для односторонней платы согласовать"
        return txt, True
    if abs(t - 0.71) < 0.01:
        return "FR4 Tg 170, толщина 0,746 мм с фольгой 18 мкм (диэлектрик 0,71 ± 0,05 мм)", True
    return "FR4, диэлектрик %s мм (нестандартная толщина, уточнить у завода)" % fs(t), False


# ====================================================================== геометрия плат
def film_t(P, G=None):
    """Толщина прокладки под нижней платой: params.film.t (реальный стек) или зазор g_air модели."""
    F = (G or {}).get("film") if G is not None else _SF.info(P)
    return float(F["t"]) if F and "t" in F else float(P.get("g_air", 0) or 0)


def geometry(tag, P=None):
    """Платы, медь (группы с вырезами), отверстия, штыри, уровни. Ошибки конструкции в G["errors"].
    Реальный стек (params.film, pkg\\set_film.py): нижняя плата изготавливается толщиной film.t_board (в модели она
    вместе с прокладкой одним слоем t_p), верх платы на той же высоте z_top."""
    if P is None:
        P, _ = load_params(tag)
    errs, warns = [], []
    zt = float(P["g_air"]) + float(P["t_p"])
    tcu = float(P["t_cu"])
    STI = ST.info(P)                               # исполнение на покупных стойках (params._fs) или None
    if STI and STI["problems"]:
        errs.append("исполнение на стойках не сходится с моделью: %s" % "; ".join(STI["problems"]))
    Pc, cu_win = ST.pcb_params(P) if STI else (P, None)   # медь изделия: окна под винты шире на отступ от отверстия
    boards = []
    Lp, Wp, xp, yp, tp = (float(P[k]) for k in ("Lp", "Wp", "xp", "yp", "t_p"))
    FI = _SF.info(P)
    if FI and FI.get("problems"):
        errs.append("описание плёнки params.film не сходится с моделью: %s" % "; ".join(FI["problems"]))
    elif FI:
        tp = FI["t_board"]
    if not P.get("board", 1):
        errs.append("в модели нет нижней платы (board = 0)")
    boards.append(dict(outline=dict(k="rect", x1=xp - Lp / 2, x2=xp + Lp / 2, y1=yp - Wp / 2, y2=yp + Wp / 2),
                       z0=-tp, z1=0.0, t=tp, eps=float(FI["eps_board"]) if FI and not FI.get("problems") else
                       float(P["eps"]), groups=[],
                       src="нижняя плата (Lp, Wp, film.t_board)" if FI and not FI.get("problems") else
                       "нижняя плата (Lp, Wp, t_p)"))
    for k, s in ST.board_slabs(P):                 # платы: slabs без role (стойки и головки винтов не платы)
        sh = shapes_of(s)
        if len(sh) != 1 or sh[0].get("path"):
            errs.append("плата slabs[%d]: контур должен быть одной фигурой" % k)
            continue
        h, t = float(s["h"]), float(s["t"])
        boards.append(dict(outline=sh[0], z0=h, z1=h + t, t=t, eps=float(s.get("eps", P["eps"])), groups=[],
                           src="slabs[%d]" % k))
    boards.sort(key=lambda b: b["z0"])
    for i in range(1, len(boards)):
        if boards[i]["z0"] < boards[i - 1]["z1"] - TOL_Z:
            errs.append("платы %d и %d перекрываются по высоте" % (i, i + 1))

    # медь: группы cu (уровень 0) и sheets (уровень h первого элемента группы)
    def collect(items, pref, defgroup, level_of):
        order, G = [], {}
        for it in items:
            g = pref + san(it.get("g", defgroup))
            if g not in G:
                G[g] = dict(name=g, add=[], cut=[], h=None, t=None, raw_add=[], raw_cut=[])
                order.append(g)
            key = "cut" if it.get("cut") else "add"
            G[g][key] += shapes_of(it)
            G[g]["raw_" + key].append(it)
        out = []
        for g in order:
            d = G[g]
            if not d["add"]:
                errs.append("группа меди %s состоит только из вырезов" % g)
                continue
            d["h"], d["t"] = level_of(d["raw_add"][0])
            for it in d["raw_cut"]:
                if "h" in it and abs(float(it["h"]) - d["h"]) > TOL_Z:
                    warns.append("вырез группы %s на другой высоте (%s против %s), берётся высота группы"
                                 % (g, fs(it["h"]), fs(d["h"])))
            out.append(d)
        return out

    gl = collect(P["cu"], "cu:", "gnd", lambda it: (0.0, tcu))
    gl += collect(Pc["sheets"], "sh:", "s", lambda it: (float(it.get("h", 0.0)), float(it.get("t", tcu))))
    for g in gl:
        host = [b for b in boards if abs(b["z1"] - g["h"]) <= TOL_Z]
        under = [b for b in boards if abs(b["z0"] - (g["h"] + g["t"])) <= TOL_Z]
        if host:
            host[0]["groups"].append(g)
        elif under:
            errs.append("медь %s лежит на нижней стороне платы (нужна медь только сверху)" % g["name"])
        else:
            errs.append("медь %s на высоте %s не лежит ни на одной плате" % (g["name"], fs(g["h"])))
    if P.get("vstrips"):
        errs.append("вертикальные полосы vstrips генератором плат не поддерживаются (нужны пазы)")

    # роли и обозначения плат
    regs = ST.reg(P, STI)             # номера плат исполнения (ПРАВИЛА_КД.md, семейство cube_ant)
    for i, b in enumerate(boards):
        b["idx"] = i
        x1, x2, y1, y2 = bbox(b["outline"])
        b["size"] = (x2 - x1, y2 - y1)
        b["center"] = ((x1 + x2) / 2, (y1 + y2) / 2)
        b["origin"] = (x1, y1)                         # начало координат файлов: левый нижний угол
        if len(boards) == 3:
            r = ROLES[i]
            b.update(key=r["key"], name=r["name"], gen=r["gen"], body=r["body"])
            dg = size_digit(max(b["size"]))
            code = "75875%d" % dg
            if code != r["code"]:
                warns.append("%s: по ширине %s мм код %s, а задан %s" % (r["name"], fs(max(b["size"]), 2), code, r["code"]))
            b["desig"] = "МГТУ.%s.%03d" % (code, regs[i])
        else:
            b.update(key="P%d" % (i + 1), name="Плата %d" % (i + 1), gen="платы %d" % (i + 1), body="медь",
                     desig="МГТУ.75875%d.%03d" % (size_digit(max(b["size"])), 562 + i))
        b["order"], ok = order_thickness(b["t"])
        if not ok:
            warns.append("%s: толщина диэлектрика %s мм не из ряда заказа" % (b["name"], fs(b["t"])))
        if not b["groups"]:
            warns.append("%s: на плате нет меди" % b["name"])
        b["main"] = max(b["groups"], key=lambda g: sum(area(s) for s in g["add"]))["name"] if b["groups"] else None
        b["holes"] = []

    # штыри, штырь питания, кабель
    pins = []
    for k, p in enumerate(P["pins"]):
        if str(p.get("mat", "PEC")).upper() not in ("PEC", "CU"):
            warns.append("штырь %d из материала %s" % (k, p.get("mat")))
        pins.append(dict(src="pins[%d]" % k, kind="pin", x=float(p["x"]), y=float(p["y"]), r=float(p.get("r", 0.5)),
                         h1=float(p.get("h1", 0.0)), h2=float(p["h2"])))
    feed = str(P.get("feed", "pin"))
    cab = None
    if feed in ("pin", "coax"):
        pins.append(dict(src="feed", kind="feed", x=float(P["xf"]), y=float(P["yf"]), r=float(P["r_f"]),
                         h1=tcu + float(P["g_port"]), h2=float(P["hf"])))
        xc = float(P["xf"]) if P.get("x_cab") is None else float(P["x_cab"])
        yc = float(P["yf"]) if P.get("y_cab") is None else float(P["y_cab"])
        cab = dict(src="cable", kind="cable", x=xc, y=yc, r=CABLE["od"] / 2, r_model=float(P["r_co"]))
    else:
        errs.append("питание feed = %s генератором плат не поддерживается (нужен штырь от кабеля снизу)" % feed)

    for p in pins:
        p["d"] = round(2 * p["r"], 3)
        p["boards"] = []
        ends_ok = [False, False]
        for b in boards:
            through = p["h1"] <= b["z0"] + TOL_Z and p["h2"] >= b["z1"] - TOL_Z
            on_top = abs(p["h1"] - b["z1"]) <= TOL_Z
            zover = p["h1"] < b["z1"] - TOL_Z and p["h2"] > b["z0"] + TOL_Z
            pos = outline_pos(b["outline"], p["x"], p["y"], p["r"])
            if pos == "out":
                continue
            if pos == "edge" and (through or on_top or zover or abs(p["h2"] - b["z0"]) <= TOL_Z):
                errs.append("%s в %s задевает край %s" % (p["src"], pt(p["x"], p["y"]), b["gen"]))
                continue
            if zover and not through:
                errs.append("%s в %s кончается внутри %s (h1 %s, h2 %s)" % (p["src"], pt(p["x"], p["y"]), b["gen"],
                                                                        fs(p["h1"]), fs(p["h2"])))
            if abs(p["h2"] - b["z0"]) <= TOL_Z:
                errs.append("%s в %s упирается в низ %s (пайка встык к стороне без меди)" % (p["src"], pt(p["x"], p["y"]), b["gen"]))
            if abs(p["h1"] - b["z0"]) <= TOL_Z or on_top:
                ends_ok[0] = True
            if abs(p["h2"] - b["z1"]) <= TOL_Z + tcu:
                ends_ok[1] = True
            if through or on_top:
                p["boards"].append(dict(board=b["idx"], how="насквозь" if through else "с верха платы в отверстие"))
        if p["kind"] == "feed":
            ends_ok[0] = True                      # низ штыря питания на порте над медью нижней платы
        if not all(ends_ok):
            errs.append("%s в %s: конец штыря не на плате (h1 %s, h2 %s)" % (p["src"], pt(p["x"], p["y"]), fs(p["h1"]), fs(p["h2"])))
        if not p["boards"]:
            errs.append("%s в %s не проходит ни одну плату" % (p["src"], pt(p["x"], p["y"])))

    # отверстия и контакт с медью платы
    def contact(b, x, y, r):
        """solder: медь закрывает круг штыря; free: меди нет до r + 0,1 + отступ; иначе спорно."""
        rr = np.concatenate([[0.0], np.linspace(0.05, 1.0, 20) * r])
        aa = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        R_, A_ = np.meshgrid(rr, aa)
        cov = in_copper(b["groups"], x + R_ * np.cos(A_), y + R_ * np.sin(A_)).mean()
        rz = np.linspace(r, r + RULE["d_add"] / 2 + RULE["clr_hole"], 12)
        R2, A2 = np.meshgrid(rz, aa)
        cz = in_copper(b["groups"], x + R2 * np.cos(A2), y + R2 * np.sin(A2)).mean()
        if cov > 0.999:
            return "solder"
        if cov < 1e-9 and cz < 1e-9:
            return "free"
        return "partial %.2f/%.2f" % (cov, cz)

    for p in pins:
        for pb in p["boards"]:
            b = boards[pb["board"]]
            c = contact(b, p["x"], p["y"], p["r"])
            if c.startswith("partial"):
                errs.append("%s в %s частично на меди %s: %s" % (p["src"], pt(p["x"], p["y"]), b["gen"], c))
            g = group_of_point(b["groups"], p["x"], p["y"]) if c == "solder" else None
            pb["contact"] = c
            pb["group"] = g["name"] if g else None
            b["holes"].append(dict(x=p["x"], y=p["y"], d=drill_d(p["d"]), pin_d=p["d"], kind=p["kind"], src=p["src"],
                                   solder=(c == "solder"), group=pb["group"], pin=p))
    if cab is not None:
        b = boards[0]
        c = contact(b, cab["x"], cab["y"], cab["r"])
        if c != "solder":
            errs.append("кабель в %s: над ним нет сплошной меди нижней платы (%s)" % (pt(cab["x"], cab["y"]), c))
        g = group_of_point(b["groups"], cab["x"], cab["y"])
        cab["d"] = round(2 * cab["r"], 3)
        b["holes"].append(dict(x=cab["x"], y=cab["y"], d=drill_d(cab["d"]), pin_d=cab["d"], kind="cable", src="cable",
                               solder=(c == "solder"), group=g["name"] if g else None, pin=cab))
        cab["in_face_hole"] = math.hypot(cab["x"], cab["y"]) + cab["r"] <= float(P["d_h"]) / 2 - RULE["cab_clr"] + 1e-9
    if STI and len(boards) == 3:                       # винты стоек: отверстие в верхней плате своего уровня
        for key, bi in (("hat", 1), ("disk", 2)):
            b = boards[bi]
            for k, (x, y) in enumerate(STI["levels"][key]["xy"]):
                scr = dict(src="screw_%s[%d]" % (key, k), kind="screw", x=x, y=y, r=ST.SCREW["d"] / 2,
                           d=ST.SCREW["d"], role="винт стойки")
                if outline_pos(b["outline"], x, y, ST.DRILL / 2) != "in":
                    errs.append("отверстие под винт в %s задевает край %s" % (pt(x, y), b["gen"]))
                rr_ = ST.DRILL / 2 + ST.CLR_NPTH - 1e-6
                aa = np.linspace(0, 2 * np.pi, 72, endpoint=False)
                if in_copper(b["groups"], np.r_[x, x + rr_ * np.cos(aa)], np.r_[y, y + rr_ * np.sin(aa)]).any():
                    errs.append("отверстие под винт в %s: медь %s ближе %s мм к краю" % (pt(x, y), b["gen"],
                                                                                    fs(ST.CLR_NPTH, 2)))
                b["holes"].append(dict(x=x, y=y, d=drill_d(ST.SCREW["d"]), pin_d=ST.SCREW["d"], kind="screw",
                                       src=scr["src"], solder=False, group=None, pin=scr))
                if abs(drill_d(ST.SCREW["d"]) - ST.DRILL) > 1e-9:
                    errs.append("отверстие под винт ⌀%s не по правилу ⌀ + %s" % (fs(ST.DRILL), fs(RULE["d_add"])))

    # роли штырей по паяемым контактам
    for p in pins:
        sol = [(pb["board"], pb["group"] == boards[pb["board"]]["main"]) for pb in p["boards"] if pb.get("contact") == "solder"]
        if p["kind"] == "feed":
            role = "штырь питания"
        elif sol == [(0, True), (1, True)]:
            role = "штырь шляпы"
        elif sol == [(0, True), (1, False)]:
            role = "перемычка"
        elif sol == [(1, True), (2, True)]:
            role = "штырь диска"
        else:
            role = "штырь"
        p["role"] = role
        if len(sol) < 1 or (p["kind"] == "pin" and len(sol) < 2):
            warns.append("%s (%s) в %s паяется только в %d местах" % (p["src"], role, pt(p["x"], p["y"]), len(sol)))
    if cab is not None:
        cab["role"] = "кабель"
    for b in boards:
        for h in b["holes"]:
            h["role"] = h["pin"]["role"]
        b["holes"].sort(key=lambda h: (h["d"], h["role"], -h["y"], h["x"]))
        # названия групп меди по смыслу
        for g in b["groups"]:
            if g["name"] == b["main"]:
                g["title"] = b["body"]
            else:
                roles = {h["role"] for h in b["holes"] if h["group"] == g["name"]}
                g["title"] = ("кольцо перемычки" if roles == {"перемычка"} else
                              "островок ввода" if roles == {"штырь питания"} else "медь " + g["name"].split(":")[1])
    G = dict(tag=tag, P=P, z_top=zt, t_cu=tcu, boards=boards, pins=pins, cable=cab, errors=errs, warnings=warns,
             film=FI if FI and not FI.get("problems") else None, P_cu=Pc, cu_win=cu_win, st=STI)
    return G


# ====================================================================== Gerber: построение контуров
def _seg_hit_circle(p, q, c, r):
    px, py = p
    qx, qy = q
    dx, dy = qx - px, qy - py
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((c[0] - px) * dx + (c[1] - py) * dy) / L2))
    ex, ey = px + t * dx - c[0], py + t * dy - c[1]
    return ex * ex + ey * ey <= r * r


def _seg_hit_rect(p, q, x1, x2, y1, y2):
    """Пересечение отрезка с прямоугольником (Лианг-Барски)."""
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - x1), (dx, x2 - p[0]), (-dy, p[1] - y1), (dy, y2 - p[1])):
        if pp == 0:
            if qq < 0:
                return False
        else:
            t = qq / pp
            if pp < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


def _seg_hits(p, q, s, m):
    if s["k"] == "circ":
        return _seg_hit_circle(p, q, (s["x"], s["y"]), s["r"] + m)
    x1, x2, y1, y2 = bbox(s)
    return _seg_hit_rect(p, q, x1 - m, x2 + m, y1 - m, y2 + m)


def _inside(inner, outer, m):
    """Фигура inner целиком внутри outer с запасом m (outer: rect или circ)."""
    if inner["k"] == "circ":
        pts = [(inner["x"] + inner["r"] * math.cos(a), inner["y"] + inner["r"] * math.sin(a))
               for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
        cx, cy, rr = inner["x"], inner["y"], inner["r"]
    else:
        x1, x2, y1, y2 = bbox(inner)
        pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
        cx, cy, rr = None, None, None
    if outer["k"] == "rect":
        x1, x2, y1, y2 = bbox(inner)
        return (x1 >= outer["x1"] + m and x2 <= outer["x2"] - m and y1 >= outer["y1"] + m and y2 <= outer["y2"] - m)
    if outer["k"] == "circ" and outer["ri"] == 0:
        if cx is not None:
            return math.hypot(cx - outer["x"], cy - outer["y"]) + rr <= outer["r"] - m
        return all(math.hypot(x - outer["x"], y - outer["y"]) <= outer["r"] - m for x, y in pts)
    return False


def _disjoint(a, b, m):
    if a["k"] == "circ" and b["k"] == "circ":
        return math.hypot(a["x"] - b["x"], a["y"] - b["y"]) >= a["r"] + b["r"] + m
    ax1, ax2, ay1, ay2 = bbox(a)
    bx1, bx2, by1, by2 = bbox(b)
    return ax2 + m <= bx1 or bx2 + m <= ax1 or ay2 + m <= by1 or by2 + m <= ay1


def _entry(h, d):
    if h["k"] == "circ":
        x, y, r = h["x"], h["y"], h["r"]
        return {"down": (x, y - r), "up": (x, y + r), "left": (x - r, y), "right": (x + r, y)}[d]
    x1, x2, y1, y2 = bbox(h)
    xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
    return {"down": (xm, y1), "up": (xm, y2), "left": (x1, ym), "right": (x2, ym)}[d]


def _attach(outer, E, d):
    """Точка выхода разреза на внешний контур и её параметр s вдоль контура (rect: длина от левого нижнего угла
    против часовой, circ: угол от низа против часовой)."""
    if outer["k"] == "rect":
        X1, X2, Y1, Y2 = outer["x1"], outer["x2"], outer["y1"], outer["y2"]
        W, H = X2 - X1, Y2 - Y1
        if d == "down":
            return (E[0], Y1), E[0] - X1
        if d == "right":
            return (X2, E[1]), W + (E[1] - Y1)
        if d == "up":
            return (E[0], Y2), W + H + (X2 - E[0])
        return (X1, E[1]), 2 * W + H + (Y2 - E[1])
    xc, yc, R = outer["x"], outer["y"], outer["r"]
    if d in ("down", "up"):
        dx = E[0] - xc
        if abs(dx) >= R:
            return None, None
        dy = math.sqrt(R * R - dx * dx)
        A = (E[0], yc - dy if d == "down" else yc + dy)
    else:
        dy = E[1] - yc
        if abs(dy) >= R:
            return None, None
        dx = math.sqrt(R * R - dy * dy)
        A = (xc - dx if d == "left" else xc + dx, E[1])
    s = (math.atan2(A[1] - yc, A[0] - xc) + math.pi / 2) % (2 * math.pi)
    if s > 2 * math.pi - 1e-12:
        s = 0.0
    return A, s


def _hole_loop(h, E, d):
    """Обход выреза от точки входа E обратно в E (по часовой)."""
    if h["k"] == "circ":
        return [("A", E, (h["x"], h["y"]), True)]
    x1, x2, y1, y2 = bbox(h)
    seq = {"down": [(x1, y1), (x1, y2), (x2, y2), (x2, y1)], "up": [(x2, y2), (x2, y1), (x1, y1), (x1, y2)],
           "left": [(x1, y2), (x2, y2), (x2, y1), (x1, y1)], "right": [(x2, y1), (x1, y1), (x1, y2), (x2, y2)]}[d]
    return [("L", q) for q in seq] + [("L", E)]


def region_with_holes(outer, holes):
    """Контур региона Gerber: внешняя фигура (rect или круг) с вырезами через разрезы (cut-in). None, если нельзя."""
    if outer["k"] not in ("rect", "circ") or (outer["k"] == "circ" and outer["ri"] > 0):
        return None
    for h in holes:
        if h["k"] not in ("rect", "circ") or (h["k"] == "circ" and h["ri"] > 0) or not _inside(h, outer, 0.01):
            return None
    for i in range(len(holes)):
        for j in range(i + 1, len(holes)):
            if not _disjoint(holes[i], holes[j], 0.01):
                return None
    ev = []
    for i, h in enumerate(holes):
        ok = None
        for d in ("down", "up", "left", "right"):
            E = _entry(h, d)
            A, s = _attach(outer, E, d)
            if A is None:
                continue
            if any(_seg_hits(E, A, o, 0.005) for j, o in enumerate(holes) if j != i):
                continue
            ok = (s, A, E, d, h)
            break
        if ok is None:
            return None
        ev.append(ok)
    ev.sort(key=lambda e: e[0])
    if any(abs(ev[i][0] - ev[i + 1][0]) < 1e-6 for i in range(len(ev) - 1)):
        return None
    cmds = []
    if outer["k"] == "rect":
        X1, X2, Y1, Y2 = outer["x1"], outer["x2"], outer["y1"], outer["y2"]
        W, H = X2 - X1, Y2 - Y1
        corners = [(W, (X2, Y1)), (W + H, (X2, Y2)), (2 * W + H, (X1, Y2))]
        items = [(s, "c", q, None) for s, q in corners] + [(e[0], "h", e[1], e) for e in ev]
        items.sort(key=lambda t: (t[0], 0 if t[1] == "c" else 1))
        cmds.append(("M", (X1, Y1)))
        for s, typ, q, e in items:
            cmds.append(("L", q))
            if typ == "h":
                _, A, E, d, h = e
                cmds += [("L", E)] + _hole_loop(h, E, d) + [("L", A)]
        cmds.append(("L", (X1, Y1)))
    else:
        xc, yc, R = outer["x"], outer["y"], outer["r"]
        B = (xc, yc - R)
        cmds.append(("M", B))
        cur = 0.0
        for s, A, E, d, h in ev:
            if s > cur + 1e-9:
                cmds.append(("A", A, (xc, yc), False))
                cur = s
            cmds += [("L", E)] + _hole_loop(h, E, d) + [("L", A)]
        cmds.append(("A", B, (xc, yc), False))
    return cmds


def shape_cmds(s):
    """Контур одной фигуры без вырезов (для регионов)."""
    if s["k"] == "rect":
        return [("M", (s["x1"], s["y1"])), ("L", (s["x2"], s["y1"])), ("L", (s["x2"], s["y2"])),
                ("L", (s["x1"], s["y2"])), ("L", (s["x1"], s["y1"]))]
    if s["k"] == "circ":
        if s["ri"] > 0:
            return region_with_holes(dict(s, ri=0.0), [dict(k="circ", x=s["x"], y=s["y"], r=s["ri"], ri=0.0)])
        B = (s["x"], s["y"] - s["r"])
        return [("M", B), ("A", B, (s["x"], s["y"]), False)]
    pts = s["pts"]
    return [("M", pts[0])] + [("L", q) for q in pts[1:]] + [("L", pts[0])]


def layer_objects(groups):
    """Объекты слоя меди по группам. Основной вид: только светлые (тёмные) объекты, вырезы разрезами регионов.
    Если группа так не представляется, весь слой пишется с полярностью LPC в порядке, где вырез группы рисуется
    раньше чужой меди, которую он перекрывает. Возвращает (объекты, режим)."""
    objs = []
    simple = True
    for g in groups:
        if not g["cut"]:
            for s in g["add"]:
                if s["k"] == "circ" and s["ri"] == 0 and s["r"] <= FLASH_RMAX:
                    objs.append(dict(pol="D", kind="flash", x=s["x"], y=s["y"], d=2 * s["r"], grp=g["name"]))
                else:
                    cm = shape_cmds(s)
                    if cm is None:
                        simple = False
                        break
                    objs.append(dict(pol="D", kind="region", cmds=cm, grp=g["name"]))
        elif len(g["add"]) == 1:
            cm = region_with_holes(g["add"][0], g["cut"])
            if cm is None:
                simple = False
            else:
                objs.append(dict(pol="D", kind="region", cmds=cm, grp=g["name"]))
        else:
            simple = False
        if not simple:
            break
    if simple:
        return objs, "positive"
    # запасной режим LPC
    n = len(groups)
    before = {i: set() for i in range(n)}            # i раньше j, если вырез i задевает медь j

    def bb_overlap(a, b):
        ax1, ax2, ay1, ay2 = bbox(a)
        bx1, bx2, by1, by2 = bbox(b)
        return not (ax2 < bx1 or bx2 < ax1 or ay2 < by1 or by2 < ay1)
    for i in range(n):
        for j in range(n):
            if i != j and any(bb_overlap(c, a) for c in groups[i]["cut"] for a in groups[j]["add"]):
                before[i].add(j)
    order, left = [], set(range(n))
    while left:
        free = [i for i in sorted(left) if not any(i in before[k] for k in left if k != i)]
        if not free:
            raise ValueError("слой меди не представим и полярностью LPC (взаимные вырезы групп)")
        order += free
        left -= set(free)
    objs = []
    for i in order:
        g = groups[i]
        for pol, lst in (("D", g["add"]), ("C", g["cut"])):
            for s in lst:
                if s["k"] == "circ" and s["ri"] == 0 and s["r"] <= FLASH_RMAX:
                    objs.append(dict(pol=pol, kind="flash", x=s["x"], y=s["y"], d=2 * s["r"], grp=g["name"]))
                else:
                    objs.append(dict(pol=pol, kind="region", cmds=shape_cmds(s), grp=g["name"]))
    return objs, "lpc"


# ====================================================================== запись файлов
def _c(v):
    return "%d" % int(round(v * 1e6))


def _now():
    return datetime.datetime.now().astimezone().replace(microsecond=0)


def gerber_header(title, func, extra=()):
    L = ["G04 %s*" % title, "G04 Units mm, origin = lower left corner of the board, view from the copper side (top)*",
         "%%TF.GenerationSoftware,cube_ant,gen_pcb.py,%s*%%" % VERSION,
         "%%TF.CreationDate,%s*%%" % _now().isoformat(),
         "%TF.SameCoordinates,Original*%", "%%TF.FileFunction,%s*%%" % func]
    L += list(extra)
    L += ["%FSLAX46Y46*%", "%MOMM*%", "%LPD*%"]
    return L


def split_arc(p0, p1, c, cw, max_deg=90.0):
    """Конечные точки кусков дуги не больше max_deg (полная окружность при p0 = p1). Последняя точка ровно p1."""
    r = math.hypot(p0[0] - c[0], p0[1] - c[1])
    a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
    a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    full = abs(p0[0] - p1[0]) < 1e-9 and abs(p0[1] - p1[1]) < 1e-9
    sw = ((a0 - a1) if cw else (a1 - a0)) % (2 * math.pi)
    if full or sw < 1e-12:
        sw = 2 * math.pi
    n = max(1, int(math.ceil(math.degrees(sw) / max_deg - 1e-9)))
    sg = -1.0 if cw else 1.0
    pts = [(c[0] + r * math.cos(a0 + sg * sw * k / n), c[1] + r * math.sin(a0 + sg * sw * k / n)) for k in range(1, n)]
    return pts + [p1]


def aper_functions(b):
    """X2: функция апертуры или региона по группе меди. Кольца перемычек и островок ввода с ёмкостным кольцевым
    зазором помечаются (OtherPad с описанием), чтобы изготовитель при подготовке производства не менял их
    (компенсация травления, заливка, подрезка площадок). Остальная медь - Conductor."""
    out = {}
    main = next((g for g in b["groups"] if g["name"] == b["main"]), None)
    cuts = [s for s in (main["cut"] if main else []) if s["k"] == "circ"]
    for g in b["groups"]:
        kind = None if g["name"] == b["main"] else {"кольцо перемычки": "JumperRing",
                                                     "островок ввода": "FeedIsland"}.get(g.get("title"))
        if not kind:
            out[g["name"]] = "Conductor"
            continue
        c = next((s for s in g["add"] if s["k"] == "circ"), None)
        w = next((s for s in cuts if c and abs(s["x"] - c["x"]) < 1e-6 and abs(s["y"] - c["y"]) < 1e-6
                  and s["r"] > c["r"]), None)
        out[g["name"]] = "OtherPad,%s-CapacitorGap%s-KeepExact" % (kind, ("%.3fmm" % (w["r"] - c["r"])) if c and w else "")
    return out


def write_copper(path, title, objs, origin, funcs=None):
    ox, oy = origin
    funcs = funcs or {}
    fn = lambda o: funcs.get(o.get("grp"), "Conductor")          # noqa: E731
    aps = {}
    for o in objs:
        if o["kind"] == "flash":
            aps.setdefault((round(o["d"], 6), fn(o)), 10 + len(aps))
    extra = ["%TF.FilePolarity,Positive*%", "%TF.Part,Single*%"]
    if any(f.startswith("OtherPad") for f in funcs.values()):
        extra.insert(0, "G04 Annular gaps around jumper rings and the feed island are capacitors: keep this copper "
                        "exactly as in the file, no etch compensation change, no fill in the gaps*")
    L = gerber_header(title, "Copper,L1,Top", extra)
    for (d, f), n in aps.items():
        L += ["%%TA.AperFunction,%s*%%" % f, "%%ADD%dC,%.6f*%%" % (n, d)]
    if aps:
        L.append("%TD*%")
    L += ["G75*", "G01*"]
    pol, mode, cur_ap = "D", "G01", None

    def xy(q):
        return "X%sY%s" % (_c(q[0] - ox), _c(q[1] - oy))
    for o in objs:
        if o["pol"] != pol:
            L.append("%%LP%s*%%" % o["pol"])
            pol = o["pol"]
        if o["kind"] == "flash":
            n = aps[(round(o["d"], 6), fn(o))]
            if n != cur_ap:
                L.append("D%d*" % n)
                cur_ap = n
            L.append("%sD03*" % xy((o["x"], o["y"])))
            continue
        L.append("%%TA.AperFunction,%s*%%" % fn(o))
        L.append("G36*")
        cur = None
        for c in o["cmds"]:
            if c[0] == "M":
                L.append("%sD02*" % xy(c[1]))
                cur = c[1]
            elif c[0] == "L":
                if mode != "G01":
                    L.append("G01*")
                    mode = "G01"
                L.append("%sD01*" % xy(c[1]))
                cur = c[1]
            else:
                _, end, cen, cw = c
                g = "G02" if cw else "G03"
                if mode != g:
                    L.append(g + "*")
                    mode = g
                for q in split_arc(cur, end, cen, cw):
                    L.append("%sI%sJ%sD01*" % (xy(q), _c(cen[0] - cur[0]), _c(cen[1] - cur[1])))
                    cur = q
                cur = end
        L.append("G37*")
        L.append("%TD.AperFunction*%")
    if pol != "D":
        L.append("%LPD*%")
    L.append("M02*")
    Path(path).write_text("\n".join(L) + "\n", encoding="ascii")


def write_profile(path, title, outline, origin):
    ox, oy = origin
    L = gerber_header(title, "Profile,NP")
    L += ["%TA.AperFunction,Profile*%", "%ADD10C,0.100000*%", "%TD*%", "G75*", "G01*", "D10*"]

    def xy(q):
        return "X%sY%s" % (_c(q[0] - ox), _c(q[1] - oy))
    cm = shape_cmds(outline)
    cur = None
    for c in cm:
        if c[0] == "M":
            L.append("%sD02*" % xy(c[1]))
        elif c[0] == "L":
            L.append("%sD01*" % xy(c[1]))
        else:
            L.append("G03*")
            for q in split_arc(cur, c[1], c[2], False):
                L.append("%sI%sJ%sD01*" % (xy(q), _c(c[2][0] - cur[0]), _c(c[2][1] - cur[1])))
                cur = q
            L.append("G01*")
        cur = c[1]
    L.append("M02*")
    Path(path).write_text("\n".join(L) + "\n", encoding="ascii")


def write_drill(path, title, holes, origin):
    ox, oy = origin
    tools = sorted({h["d"] for h in holes})
    L = ["M48", "; %s" % title, "; NON-PLATED holes only, finished diameters, units mm",
         "; origin = lower left corner of the board, view from the copper side (top)",
         "; #@! TF.GenerationSoftware,cube_ant,gen_pcb.py,%s" % VERSION,
         "; #@! TF.CreationDate,%s" % _now().isoformat(),
         "; #@! TF.FileFunction,NonPlated,1,1,NPTH", "FMAT,2", "METRIC"]
    for i, d in enumerate(tools):
        L.append("; #@! TA.AperFunction,NonPlated,NPTH,ComponentDrill")
        L.append("T%dC%.3f" % (i + 1, d))
    L += ["%", "G90", "G05"]
    for i, d in enumerate(tools):
        L.append("T%d" % (i + 1))
        for h in holes:
            if h["d"] == d:
                L.append("X%.4fY%.4f" % (h["x"] - ox, h["y"] - oy))
    L += ["T0", "M30"]
    Path(path).write_text("\n".join(L) + "\n", encoding="ascii")


# ====================================================================== чтение файлов обратно
_TOK = re.compile(r"%[^%]*%|[^%*]+\*")


def parse_gerber(path, origin=(0.0, 0.0)):
    """Разбор Gerber (подмножество RS-274X: FS, MO, AD C/R, LP, G01/02/03/36/37/74/75, D01/02/03). Координаты
    возвращаются в системе модели (плюс origin). Объекты: region (contours: списки сегментов L/A), flash, draw."""
    txt = Path(path).read_text(encoding="ascii")
    ox, oy = origin
    dec, unit = 6, 1.0
    aps, cur_ap, pol, mode = {}, None, "D", "G01"
    x = y = 0.0
    objs, region, contour = [], None, None
    for tok in _TOK.findall(txt):
        tok = tok.strip()
        if not tok:
            continue
        if tok.startswith("%"):
            for cmd in tok.strip("%").split("*"):
                cmd = cmd.strip()
                if cmd.startswith("FS"):
                    m = re.match(r"FSLAX(\d)(\d)Y(\d)(\d)", cmd)
                    dec = int(m.group(2))
                elif cmd.startswith("MO"):
                    unit = 1.0 if cmd[2:4] == "MM" else 25.4
                elif cmd.startswith("AD"):
                    m = re.match(r"ADD(\d+)([A-Za-z]+),([0-9.Xx]+)", cmd)
                    vals = [float(v) * unit for v in m.group(3).lower().split("x")]
                    aps[int(m.group(1))] = (m.group(2), vals)
                elif cmd.startswith("LP"):
                    pol = cmd[2]
            continue
        w = tok[:-1].strip()
        if w.startswith("G04"):
            continue
        m = re.match(r"G0*(\d+)", w)
        if m:
            g = int(m.group(1))
            if g in (1, 2, 3):
                mode = "G%02d" % g
            elif g == 36:
                region, contour = [], None
            elif g == 37:
                if contour:
                    region.append(contour)
                objs.append(dict(kind="region", pol=pol, contours=region))
                region, contour = None, None
            elif g not in (74, 75):
                raise ValueError("%s: команда G%d не поддерживается разбором" % (path, g))
            w = w[m.end():]
            if not w:
                continue
        if w.startswith("M02"):
            break
        m = re.fullmatch(r"D(\d+)", w)
        if m and int(m.group(1)) >= 10:
            cur_ap = int(m.group(1))
            continue
        m = re.fullmatch(r"(?:X([+-]?\d+))?(?:Y([+-]?\d+))?(?:I([+-]?\d+))?(?:J([+-]?\d+))?D0*([123])", w)
        if not m:
            raise ValueError("%s: непонятная команда %r" % (path, w))

        def cv(s):
            return int(s) / 10 ** dec * unit
        nx = cv(m.group(1)) + ox if m.group(1) is not None else x
        ny = cv(m.group(2)) + oy if m.group(2) is not None else y
        ii = cv(m.group(3)) if m.group(3) is not None else 0.0
        jj = cv(m.group(4)) if m.group(4) is not None else 0.0
        d = int(m.group(5))
        if d == 2:
            if region is not None:
                if contour:
                    region.append(contour)
                contour = []
        elif d == 1:
            if mode == "G01":
                seg = ("L", (x, y), (nx, ny))
            else:
                seg = ("A", (x, y), (nx, ny), (x + ii, y + jj), mode == "G02")
            if region is not None:
                contour.append(seg)
            else:
                objs.append(dict(kind="draw", pol=pol, seg=seg, ap=aps.get(cur_ap)))
        else:
            objs.append(dict(kind="flash", pol=pol, x=nx, y=ny, ap=aps[cur_ap]))
        x, y = nx, ny
    return objs


def parse_drill(path, origin=(0.0, 0.0)):
    ox, oy = origin
    tools, cur, out, unit, plated = {}, None, [], 1.0, None
    for ln in Path(path).read_text(encoding="ascii").splitlines():
        ln = ln.strip()
        if "TF.FileFunction" in ln:
            plated = "NonPlated" not in ln
        if not ln or ln.startswith(";"):
            continue
        if ln.startswith("INCH"):
            unit = 25.4
        m = re.fullmatch(r"T(\d+)C([0-9.]+)", ln)
        if m:
            tools[int(m.group(1))] = float(m.group(2)) * unit
            continue
        m = re.fullmatch(r"T(\d+)", ln)
        if m:
            cur = int(m.group(1))
            continue
        m = re.fullmatch(r"X([+-]?[0-9.]+)Y([+-]?[0-9.]+)", ln)
        if m and cur:
            out.append(dict(x=float(m.group(1)) * unit + ox, y=float(m.group(2)) * unit + oy, d=tools[cur]))
    return out, plated


def arc_points(p0, p1, c, cw, tol=ARC_TOL, include_end=False):
    r = math.hypot(p0[0] - c[0], p0[1] - c[1])
    a0 = math.atan2(p0[1] - c[1], p0[0] - c[0])
    a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    full = abs(p0[0] - p1[0]) < 1e-9 and abs(p0[1] - p1[1]) < 1e-9
    if cw:
        sw = (a0 - a1) % (2 * math.pi)
        sw = 2 * math.pi if full or sw == 0 else sw
        sw = -sw
    else:
        sw = (a1 - a0) % (2 * math.pi)
        sw = 2 * math.pi if full or sw == 0 else sw
    dth = 2 * math.acos(max(-1.0, 1 - tol / r)) if r > tol else math.pi / 2
    n = max(4, int(math.ceil(abs(sw) / dth)))
    k = np.arange(n + 1 if include_end else n)
    a = a0 + sw * k / n
    return np.column_stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)])


def contour_poly(segs, tol=ARC_TOL):
    pts = []
    for sg in segs:
        if sg[0] == "L":
            pts.append(np.array([sg[1]]))
        else:
            pts.append(arc_points(sg[1], sg[2], sg[3], sg[4], tol))
    return np.vstack(pts)


def signed_area(a):
    return 0.5 * (np.dot(a[:, 0], np.roll(a[:, 1], -1)) - np.dot(a[:, 1], np.roll(a[:, 0], -1)))


# ====================================================================== растр
def make_grid(x1, x2, y1, y2, h):
    nx = int(math.ceil((x2 - x1) / h))
    ny = int(math.ceil((y2 - y1) / h))
    return (x1, y1, h, nx, ny)


def grid_xy(grid):
    x0, y0, h, nx, ny = grid
    return x0 + (np.arange(nx) + 0.5) * h, y0 + (np.arange(ny) + 0.5) * h


def fill_contours(contours, grid):
    """Заливка чёт-нечет по центрам ячеек (строка j: y0 + (j + 0,5) h)."""
    x0, y0, h, nx, ny = grid
    S = np.vstack([np.hstack([c, np.roll(c, -1, axis=0)]) for c in contours])
    xa, ya, xb, yb = S.T
    k = ya != yb
    xa, ya, xb, yb = xa[k], ya[k], xb[k], yb[k]
    ylo, yhi = np.minimum(ya, yb), np.maximum(ya, yb)
    j0 = np.clip(np.ceil((ylo - y0) / h - 0.5).astype(np.int64), 0, ny)
    j1 = np.clip(np.ceil((yhi - y0) / h - 0.5).astype(np.int64), 0, ny)
    cnt = np.maximum(j1 - j0, 0)
    K = int(cnt.sum())
    if K == 0:
        return np.zeros((ny, nx), bool)
    e = np.repeat(np.arange(len(cnt)), cnt)
    first = np.repeat(np.cumsum(cnt) - cnt, cnt)
    rows = np.repeat(j0, cnt) + (np.arange(K) - first)
    yc = y0 + (rows + 0.5) * h
    xc = xa[e] + (yc - ya[e]) * (xb[e] - xa[e]) / (yb[e] - ya[e])
    o = np.lexsort((xc, rows))
    rows, xc = rows[o], xc[o]
    rank = np.arange(K) - np.searchsorted(rows, rows, side="left")
    on = rank % 2 == 0
    if on.sum() != (~on).sum():
        raise ValueError("незамкнутый контур при заливке")
    r_on = rows[on]
    c0 = np.clip(np.ceil((xc[on] - x0) / h - 0.5).astype(np.int64), 0, nx)
    c1 = np.clip(np.ceil((xc[~on] - x0) / h - 0.5).astype(np.int64), 0, nx)
    diff = np.zeros((ny, nx + 1), np.int32)
    np.add.at(diff, (r_on, c0), 1)
    np.add.at(diff, (r_on, c1), -1)
    return np.cumsum(diff, axis=1)[:, :nx] > 0


def _win(grid, x1, x2, y1, y2):
    x0, y0, h, nx, ny = grid
    i0 = max(0, int(math.floor((x1 - x0) / h - 0.5)))
    i1 = min(nx, int(math.ceil((x2 - x0) / h + 0.5)))
    j0 = max(0, int(math.floor((y1 - y0) / h - 0.5)))
    j1 = min(ny, int(math.ceil((y2 - y0) / h + 0.5)))
    return i0, i1, j0, j1


def shape_mask(s, grid):
    x0, y0, h, nx, ny = grid
    M = np.zeros((ny, nx), bool)
    x1, x2, y1, y2 = bbox(s)
    i0, i1, j0, j1 = _win(grid, x1, x2, y1, y2)
    if i1 <= i0 or j1 <= j0:
        return M
    X = x0 + (np.arange(i0, i1) + 0.5) * h
    Y = y0 + (np.arange(j0, j1) + 0.5) * h
    if s["k"] == "poly":
        sub = (x0 + i0 * h, y0 + j0 * h, h, i1 - i0, j1 - j0)
        M[j0:j1, i0:i1] = fill_contours([np.array(s["pts"], float)], sub)
        return M
    XX, YY = np.meshgrid(X, Y)
    M[j0:j1, i0:i1] = in_shape(s, XX, YY)
    return M


def raster_params(groups, grid):
    x0, y0, h, nx, ny = grid
    M = np.zeros((ny, nx), bool)
    for g in groups:
        a = np.zeros_like(M)
        for s in g["add"]:
            a |= shape_mask(s, grid)
        for s in g["cut"]:
            a &= ~shape_mask(s, grid)
        M |= a
    return M


def raster_objs(objs, grid):
    x0, y0, h, nx, ny = grid
    M = np.zeros((ny, nx), bool)
    for o in objs:
        if o["kind"] == "region":
            m = fill_contours([contour_poly(c) for c in o["contours"]], grid)
        elif o["kind"] == "flash":
            typ, v = o["ap"]
            if typ == "C":
                s = dict(k="circ", x=o["x"], y=o["y"], r=v[0] / 2, ri=v[1] / 2 if len(v) > 1 else 0.0)
            elif typ == "R":
                s = dict(k="rect", x1=o["x"] - v[0] / 2, x2=o["x"] + v[0] / 2, y1=o["y"] - v[1] / 2, y2=o["y"] + v[1] / 2)
            else:
                raise ValueError("апертура %s не поддерживается" % typ)
            m = shape_mask(s, grid)
        else:
            continue
        if o["pol"] == "D":
            M |= m
        else:
            M &= ~m
    return M


def objs_area(objs):
    """Площадь по объектам Gerber (регионы по знаковой площади контура с разрезами, засветки кругами). Только для
    слоя без LPC и без перекрытий (проверяется растром отдельно)."""
    a = 0.0
    for o in objs:
        if o["kind"] == "region":
            s = sum(signed_area(contour_poly(c, 1e-6)) for c in o["contours"])
            a += abs(s) if o["pol"] == "D" else -abs(s)
        elif o["kind"] == "flash":
            typ, v = o["ap"]
            aa = math.pi * (v[0] ** 2 - (v[1] ** 2 if len(v) > 1 else 0.0)) / 4 if typ == "C" else v[0] * v[1]
            a += aa if o["pol"] == "D" else -aa
    return a


# ====================================================================== проверки
def thin_parts(M, r, h):
    """Участки маски M, не покрываемые кругами радиуса r внутри M (уже 2r). Возвращает [(толщина, площадь, x, y)]
    в долях сетки; узкие уголки выпуклых углов отсеиваются по толщине и площади."""
    if not M.any():
        return []
    d_in = edt(M)
    core = d_in >= r / h
    if not core.any():
        res = M
    else:
        opened = edt(~core) <= r / h + 0.5
        res = M & ~opened
    if not res.any():
        return []
    lab, n = ndi.label(res)
    out = []
    dres = edt(res)
    for i in range(1, n + 1):
        sel = lab == i
        th = 2 * dres[sel].max() * h
        ar = sel.sum() * h * h
        if th > 0.04 or ar > 0.003:
            jj, ii = np.nonzero(sel)
            out.append((th, ar, ii.mean(), jj.mean()))
    return out


def merge_boxes(boxes):
    boxes = [list(b) for b in boxes]
    changed = True
    while changed:
        changed = False
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if not (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2]):
                    boxes[i] = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3])]
                    boxes.pop(j)
                    changed = True
                    break
            if changed:
                break
    return boxes


def edge_dist(outline, s):
    """Наименьшее расстояние от фигуры меди до контура платы (фигура внутри)."""
    if outline["k"] == "rect":
        X1, X2, Y1, Y2 = outline["x1"], outline["x2"], outline["y1"], outline["y2"]
        if s["k"] == "circ":
            return min(s["x"] - s["r"] - X1, X2 - s["x"] - s["r"], s["y"] - s["r"] - Y1, Y2 - s["y"] - s["r"])
        x1, x2, y1, y2 = bbox(s) if s["k"] == "rect" else bbox(s)
        if s["k"] == "poly":
            a = np.array(s["pts"])
            return float(min((a[:, 0] - X1).min(), (X2 - a[:, 0]).min(), (a[:, 1] - Y1).min(), (Y2 - a[:, 1]).min()))
        return min(x1 - X1, X2 - x2, y1 - Y1, Y2 - y2)
    if outline["k"] == "circ":
        if s["k"] == "circ":
            return outline["r"] - math.hypot(s["x"] - outline["x"], s["y"] - outline["y"]) - s["r"]
        x1, x2, y1, y2 = bbox(s)
        pts = np.array(s["pts"]) if s["k"] == "poly" else np.array([(x1, y1), (x2, y1), (x2, y2), (x1, y2)])
        return float((outline["r"] - np.hypot(pts[:, 0] - outline["x"], pts[:, 1] - outline["y"])).min())
    a = np.array(outline["pts"])
    x1, x2, y1, y2 = bbox(s)
    return float(min(x1 - a[:, 0].min(), a[:, 0].max() - x2, y1 - a[:, 1].min(), a[:, 1].max() - y2))


def hole_edge_dist(outline, h):
    r = h["d"] / 2
    if outline["k"] == "rect":
        return min(h["x"] - outline["x1"], outline["x2"] - h["x"], h["y"] - outline["y1"], outline["y2"] - h["y"]) - r
    if outline["k"] == "circ":
        return outline["r"] - math.hypot(h["x"] - outline["x"], h["y"] - outline["y"]) - r
    a = np.array(outline["pts"])
    return float(min(h["x"] - a[:, 0].min(), a[:, 0].max() - h["x"], h["y"] - a[:, 1].min(), a[:, 1].max() - h["y"])) - r


class Checks:
    """Журнал проверок: (плата, правило, норма, факт, где, годно)."""

    def __init__(self):
        self.rows = []

    def add(self, board, rule, lim, val, where, ok, note=""):
        self.rows.append(dict(board=board, rule=rule, lim=lim, val=val, where=where, ok=bool(ok), note=note))
        return ok

    def bad(self):
        return [r for r in self.rows if not r["ok"]]


def check_board(G, b, objs, holes_f, outline_f, mode, CK, log):
    """Проверки одной платы по файлам (прочитанным обратно) и по параметрам. Возвращает словарь измерений."""
    key = b["key"]
    res = dict(mode=mode)
    ol = b["outline"]
    X1, X2, Y1, Y2 = bbox(ol)
    # --- габарит и контур по файлу
    xs = [p for o in outline_f for p in (o["seg"][1], o["seg"][2])]
    if xs:
        a = np.array(xs)
        fx1, fx2, fy1, fy2 = a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max()
        if ol["k"] == "circ":
            fx1, fx2, fy1, fy2 = ol["x"] - ol["r"], ol["x"] + ol["r"], ol["y"] - ol["r"], ol["y"] + ol["r"]
        dev = max(abs(fx1 - X1), abs(fx2 - X2), abs(fy1 - Y1), abs(fy2 - Y2))
    else:
        dev = float("inf")
    res["outline_dev"] = dev
    CK.add(key, "контур в файле совпадает с параметрами", "≤ 0,001", fs(dev, 4), "контур", dev <= 1e-3)
    CK.add(key, "габарит платы не больше %s x %s мм" % (fs(RULE["board_max"]), fs(RULE["board_max"])),
           "≤ %s" % fs(RULE["board_max"]), "%s x %s" % (fs(b["size"][0]), fs(b["size"][1])), "контур",
           max(b["size"]) <= RULE["board_max"] + 1e-9)
    # --- медь до контура (по параметрам, точно)
    dmin, where = 1e9, ""
    for g in b["groups"]:
        for s in g["add"]:
            d = edge_dist(ol, s)
            if d < dmin:
                dmin, where = d, g["title"]
    res["edge_cu"] = dmin
    CK.add(key, "медь до контура платы", "≥ %s" % fs(RULE["edge_cu"], 2), fm(dmin), where, dmin >= RULE["edge_cu"] - 1e-9)

    # --- вся плата растром: файл против параметров, связность
    grid = make_grid(X1, X2, Y1, Y2, H_GLOB)
    Mg = raster_objs(objs, grid)
    Mp = raster_params(b["groups"], grid)
    xor = Mg ^ Mp
    nb = int(xor.sum())
    # расхождения только на границе меди (в пределах 1,5 шага)
    core_bad = 0
    if nb:
        dist_b = np.where(Mp, edt(Mp), edt(~Mp))
        core_bad = int((xor & (dist_b > 1.5)).sum())
    res.update(xor_glob=nb, xor_core=core_bad, cells_glob=Mg.size, h_glob=H_GLOB)
    CK.add(key, "медь файла = параметры, растр %s мкм" % fs(H_GLOB * 1000, 1), "вне границы 0",
           "на границе %d, вне %d" % (nb - core_bad, core_bad), "весь слой, %d ячеек" % Mg.size, core_bad == 0)
    tc = topo_check(G, b, objs, grid)
    res["topo_glob"] = tc
    if tc is not None:
        CK.add(key, "медь файла = растр topo.py (независимо), %s мкм" % fs(H_GLOB * 1000, 1), "вне границы 0",
               "на границе %d, вне %d" % (tc[0] - tc[1], tc[1]), "весь слой", tc[1] == 0)
    lab, ncomp = ndi.label(Mg)
    x0, y0, h, nx, ny = grid
    comps = []
    for i in range(1, ncomp + 1):
        sel = lab == i
        comps.append(dict(id=i, area=float(sel.sum() * h * h), holes=[]))
    for k, hh in enumerate(b["holes"]):
        ii = int((hh["x"] - x0) / h)
        jj = int((hh["y"] - y0) / h)
        cid = int(lab[jj, ii]) if 0 <= ii < nx and 0 <= jj < ny else 0
        hh["comp"] = cid
        if cid:
            comps[cid - 1]["holes"].append(k)
        if hh["solder"] and not cid:
            CK.add(key, "паяемое отверстие на меди", "да", "нет", pt(hh["x"], hh["y"]), False)
        if not hh["solder"] and cid:
            CK.add(key, "непаяемое отверстие вне меди", "да", "нет", pt(hh["x"], hh["y"]), False)
    floating = [c for c in comps if not any(b["holes"][k]["solder"] for k in c["holes"])]
    res["components"] = comps
    CK.add(key, "нет плавающей меди (каждый кусок на штыре)", "0", str(len(floating)),
           ", ".join("%s мм²" % fs(c["area"], 1) for c in floating) or
           "%d %s меди" % (len(comps), plural(len(comps), "кусок", "куска", "кусков")), not floating)
    # площади
    a_par = sum(sum(area(s) for s in g["add"]) - sum(area(s) for s in g["cut"]) for g in b["groups"])
    exact = mode == "positive" and all(all(_inside(c, g["add"][0], 0.0) for c in g["cut"]) for g in b["groups"] if g["cut"])
    a_file = objs_area(objs) if mode == "positive" else None
    res.update(area_par=a_par if exact else None, area_file=a_file, area_rast_file=float(Mg.sum() * h * h),
               area_rast_par=float(Mp.sum() * h * h))
    drilled = sum(math.pi * hh["d"] ** 2 / 4 for hh in b["holes"] if hh["solder"])
    res["area_drilled"] = drilled
    if exact and a_file is not None:
        CK.add(key, "площадь меди в файле равна площади по параметрам", "≤ 0,001 мм²", fs(abs(a_file - a_par), 5),
               "%s мм²" % fs(a_par, 3), abs(a_file - a_par) <= 1e-3)

    # --- отверстия по файлу сверловки против штырей
    exp = sorted(b["holes"], key=lambda q: (round(q["x"], 4), round(q["y"], 4)))
    got = sorted(holes_f, key=lambda q: (round(q["x"], 4), round(q["y"], 4)))
    dpos, dd = 0.0, 0.0
    ok_n = len(exp) == len(got)
    for e in exp:
        if not got:
            break
        q = min(got, key=lambda q: math.hypot(q["x"] - e["x"], q["y"] - e["y"]))
        dpos = max(dpos, math.hypot(q["x"] - e["x"], q["y"] - e["y"]))
        dd = max(dd, abs(q["d"] - e["d"]))
    res.update(hole_pos_dev=dpos, hole_d_dev=dd)
    CK.add(key, "отверстия в файле сверловки на местах штырей", "≤ 0,0001", fs(dpos, 5),
           "%d отв. (в файле %d)" % (len(exp), len(got)), ok_n and dpos <= 1e-4 and dd <= 1e-6)
    for hh in b["holes"]:
        ok = abs(hh["d"] - drill_d(hh["pin_d"])) < 1e-9 and hh["d"] >= hh["pin_d"] + RULE["d_add"] - 1e-9
        if not ok:
            CK.add(key, "отверстие = ⌀ штыря + 0,2", fs(drill_d(hh["pin_d"])), fs(hh["d"]), pt(hh["x"], hh["y"]), False)
    if b["holes"]:
        hmn = min(b["holes"], key=lambda q: q["d"])
        CK.add(key, "наименьшее отверстие", "≥ %s" % fs(RULE["hole_min"], 2), fm(hmn["d"], 2), hmn["role"],
               hmn["d"] >= RULE["hole_min"])
    gmin, gw = 1e9, ""
    for i, p in enumerate(b["holes"]):
        for q in b["holes"][i + 1:]:
            g = math.hypot(p["x"] - q["x"], p["y"] - q["y"]) - (p["d"] + q["d"]) / 2
            if g < gmin:
                gmin, gw = g, "%s и %s" % (pt(p["x"], p["y"], 2), pt(q["x"], q["y"], 2))
    if len(b["holes"]) > 1:
        CK.add(key, "между краями отверстий", "≥ %s" % fs(RULE["hole_gap"], 2), fm(gmin, 2), gw, gmin >= RULE["hole_gap"])
    emin, ew = 1e9, ""
    for hh in b["holes"]:
        e = hole_edge_dist(ol, hh)
        if e < emin:
            emin, ew = e, pt(hh["x"], hh["y"], 2)
    if b["holes"]:
        CK.add(key, "край отверстия до контура", "≥ %s" % fs(RULE["hole_edge"], 2), fm(emin, 2), ew, emin >= RULE["hole_edge"])
    res["hole_gap_min"], res["hole_edge_min"] = gmin, emin

    # --- окрестности мелких деталей: мелкий растр
    boxes = []
    for g in b["groups"]:
        if g["name"] != b["main"]:
            boxes += [bbox(s) for s in g["add"]]
        boxes += [bbox(s) for s in g["cut"]]
    for hh in b["holes"]:
        r = hh["d"] / 2 + 0.5
        boxes.append((hh["x"] - r, hh["x"] + r, hh["y"] - r, hh["y"] + r))
    boxes = [(x1 - ROI_MARGIN, x2 + ROI_MARGIN, y1 - ROI_MARGIN, y2 + ROI_MARGIN) for x1, x2, y1, y2 in boxes]
    boxes = merge_boxes(boxes)
    rois = []
    for bx in boxes:
        x1, x2, y1, y2 = max(bx[0], X1 - 0.2), min(bx[1], X2 + 0.2), max(bx[2], Y1 - 0.2), min(bx[3], Y2 + 0.2)
        gr = make_grid(x1, x2, y1, y2, H_ROI)
        Mg_ = raster_objs(objs, gr)
        Mp_ = raster_params(b["groups"], gr)
        xr = Mg_ ^ Mp_
        xr_core = 0
        if xr.any():
            db = np.where(Mp_, edt(Mp_), edt(~Mp_))
            xr_core = int((xr & (db > 1.5)).sum())
        inb = shape_mask(ol, gr)
        roi = dict(box=(x1, x2, y1, y2), xor=int(xr.sum()), xor_core=xr_core, gaps=[], holes=[], thin_cu=[], thin_gap=[],
                   topo=topo_check(G, b, objs, gr))
        hR = gr[2]
        # куски меди и зазоры между ними
        labr, nr = ndi.label(Mg_)
        if nr > 1:
            dts = {i: ndi.distance_transform_edt(labr != i) for i in range(1, nr + 1)}
            for i in range(1, nr + 1):
                for j in range(i + 1, nr + 1):
                    dmin = float(dts[i][labr == j].min()) * hR - hR
                    jj, ii = np.unravel_index(np.argmin(np.where(labr == j, dts[i], np.inf)), labr.shape)
                    roi["gaps"].append(dict(gap=dmin, x=gr[0] + (ii + 0.5) * hR, y=gr[1] + (jj + 0.5) * hR))
        # узкие места меди и зазоров
        for th, ar, ii, jj in thin_parts(Mg_, RULE["w_min"] / 2, hR):
            roi["thin_cu"].append((th, ar, gr[0] + (ii + 0.5) * hR, gr[1] + (jj + 0.5) * hR))
        for th, ar, ii, jj in thin_parts(~Mg_ & inb, RULE["s_min"] / 2, hR):
            roi["thin_gap"].append((th, ar, gr[0] + (ii + 0.5) * hR, gr[1] + (jj + 0.5) * hR))
        # отверстия: поясок или отступ меди (если в окрестности нет фона или меди, берётся нижняя оценка по краю окна)
        din = edt(Mg_)
        dout = edt(~Mg_)
        for k, hh in enumerate(b["holes"]):
            if not (x1 + hh["d"] / 2 < hh["x"] < x2 - hh["d"] / 2 and y1 + hh["d"] / 2 < hh["y"] < y2 - hh["d"] / 2):
                continue
            ii = int((hh["x"] - gr[0]) / hR)
            jj = int((hh["y"] - gr[1]) / hR)
            border = min(hh["x"] - x1, x2 - hh["x"], hh["y"] - y1, y2 - hh["y"])
            if hh["solder"]:
                v = float(din[jj, ii])
                lb = not np.isfinite(v)
                ring = (border if lb else v * hR - hR / 2) - hh["d"] / 2
                roi["holes"].append(dict(k=k, ring=ring, lower_bound=lb))
                hh["ring"], hh["ring_lb"] = ring, lb
            else:
                v = float(dout[jj, ii])
                lb = not np.isfinite(v)
                clr = (border if lb else v * hR - hR / 2) - hh["d"] / 2
                roi["holes"].append(dict(k=k, clr=clr, pin_clr=clr + (hh["d"] - hh["pin_d"]) / 2, lower_bound=lb))
                hh["clr"], hh["clr_lb"] = clr, lb
                hh["pin_clr"] = clr + (hh["d"] - hh["pin_d"]) / 2
        rois.append(roi)
        log("   %s окрестность %s..%s x %s..%s мм: ячеек %d, расхождений с параметрами %d (вне границы %d), кусков меди %d"
            % (key, fs(x1, 2), fs(x2, 2), fs(y1, 2), fs(y2, 2), Mg_.size, roi["xor"], xr_core, nr))
    res["rois"] = rois
    # сводка по окрестностям
    xr_core_all = sum(r["xor_core"] for r in rois)
    CK.add(key, "то же у мелких деталей, растр %s мкм" % fs(H_ROI * 1000, 1), "вне границы 0",
           "на границе %d, вне %d" % (sum(r["xor"] for r in rois) - xr_core_all, xr_core_all),
           "%d %s" % (len(rois), plural(len(rois), "окрестность", "окрестности", "окрестностей")), xr_core_all == 0)
    tr = [r["topo"] for r in rois if r["topo"] is not None]
    if tr:
        CK.add(key, "то же по растру topo.py у мелких деталей", "вне границы 0",
               "на границе %d, вне %d" % (sum(t[0] - t[1] for t in tr), sum(t[1] for t in tr)),
               "%d %s" % (len(tr), plural(len(tr), "окрестность", "окрестности", "окрестностей")), sum(t[1] for t in tr) == 0)
    gaps = [g for r in rois for g in r["gaps"]]
    rg = ring_gaps(b)
    res["ring_gaps"] = rg
    if gaps:
        gm = min(gaps, key=lambda g: g["gap"])
        CK.add(key, "зазор между проводниками (растр файла)", "≥ %s" % fs(RULE["s_min"], 2), "не меньше " + fm(gm["gap"]),
               pt(gm["x"], gm["y"], 2), gm["gap"] >= RULE["s_min"] - 1e-9)
        if rg:
            ga = min(r_["gap"] for r_ in rg)
            CK.add(key, "кольцевое окно у колец и островков", "≥ %s" % fs(RULE["win_min"], 2),
                   "%s (растр %s)" % (fm(ga), fm(gm["gap"])), "%d %s" % (len(rg), plural(len(rg), "окно", "окна", "окон")),
                   ga >= RULE["win_min"] - 1e-9 and gm["gap"] >= ga - 2 * H_ROI - 1e-9)
        else:
            CK.add(key, "кольцевое окно у колец и островков", "≥ %s" % fs(RULE["win_min"], 2), "растр " + fm(gm["gap"]),
                   "%d %s" % (len(gaps), plural(len(gaps), "окно", "окна", "окон")), gm["gap"] >= RULE["win_min"] - 2 * H_ROI)
    else:
        CK.add(key, "зазор между проводниками (растр файла)", "≥ %s" % fs(RULE["s_min"], 2), "зазоров нет", "", True)
    thin_cu = [t for r in rois for t in r["thin_cu"]]
    thin_gp = [t for r in rois for t in r["thin_gap"]]
    CK.add(key, "проводник не уже %s (раскрытие кругом)" % fs(RULE["w_min"], 2), "0 мест", str(len(thin_cu)),
           "; ".join(pt(t[2], t[3], 2) for t in thin_cu[:3]) or "медь у мелких деталей", not thin_cu)
    CK.add(key, "зазор не уже %s (раскрытие кругом)" % fs(RULE["s_min"], 2), "0 мест", str(len(thin_gp)),
           "; ".join(pt(t[2], t[3], 2) for t in thin_gp[:3]) or "окна и вырезы", not thin_gp)
    sol = [hh for hh in b["holes"] if hh["solder"]]
    fre = [hh for hh in b["holes"] if not hh["solder"]]
    for hh in b["holes"]:
        hh["ring_a"] = analytic_ring(b, hh) if hh["solder"] else None
        hh["clr_a"] = analytic_clear(b, hh) if not hh["solder"] else None
    if sol:
        def rk(q):
            return q["ring_a"] if q["ring_a"] is not None else q.get("ring", -1)
        hm = min(sol, key=rk)
        val = "%s (растр %s%s)" % (fm(rk(hm)), "≥ " if hm.get("ring_lb") else "", fm(hm.get("ring", -1))) \
            if hm["ring_a"] is not None else ("≥ " if hm.get("ring_lb") else "") + fm(hm.get("ring", -1))
        CK.add(key, "поясок паяемых отверстий (площадка ⌀ + 0,6)", "≥ %s" % fs(RULE["ring_min"], 2), val,
               "%s, %s" % (hm["role"], pt(hm["x"], hm["y"], 2)),
               rk(hm) >= RULE["ring_min"] - 1e-9 and hm.get("ring", -1) >= RULE["ring_min"] - 2 * H_ROI)
        for hh in sol:
            if hh.get("ring") is None:
                CK.add(key, "поясок измерен", "да", "нет", pt(hh["x"], hh["y"]), False)
            elif hh["ring_a"] is not None and not hh.get("ring_lb") and abs(hh["ring"] - hh["ring_a"]) > 2 * H_ROI:
                CK.add(key, "поясок по растру = по параметрам", "± %s" % fs(2 * H_ROI, 4), "%s / %s" % (fm(hh["ring"]), fm(hh["ring_a"])),
                       pt(hh["x"], hh["y"]), False)
    if fre:
        def ck(q):
            return q["clr_a"] if q["clr_a"] is not None else q.get("clr", -1)
        hm = min(fre, key=ck)
        CK.add(key, "отступ меди от непаяемых отверстий", "≥ %s" % fs(RULE["clr_hole"], 2),
               "%s (растр %s%s)" % (fm(ck(hm)), "≥ " if hm.get("clr_lb") else "", fm(hm.get("clr", -1))),
               "%s, %s" % (hm["role"], pt(hm["x"], hm["y"], 2)),
               ck(hm) >= RULE["clr_hole"] - 1e-9 and hm.get("clr", -1) >= RULE["clr_hole"] - 2 * H_ROI)
        fp_ = [q for q in fre if q.get("kind") != "screw"]       # винты стоек из полиамида: это не штыри
        if fp_:
            hm = min(fp_, key=ck)
            pc = ck(hm) + (hm["d"] - hm["pin_d"]) / 2
            CK.add(key, "зазор штыря до меди в окне", "≥ %s" % fs(RULE["clr_pin"], 2), fm(pc),
                   "%s ⌀%s" % (hm["role"], fs(hm["pin_d"])), pc >= RULE["clr_pin"] - 1e-9)
    return res


# ====================================================================== аналитические размеры для README
def describe_copper(b):
    """Текст про медь платы (номиналы из параметров, от центра платы). Кольца и островки в окнах описываются
    отдельной строкой с кольцевым зазором (ring_gaps)."""
    cx, cy = b["center"]
    rg = ring_gaps(b)
    keyr = {(round(r_["x"], 6), round(r_["y"], 6), round(r_["r"], 6)) for r_ in rg}
    out = []
    for g in sorted(b["groups"], key=lambda g: -sum(area(s) for s in g["add"])):
        if not g["cut"] and all(s["k"] == "circ" and (round(s["x"], 6), round(s["y"], 6), round(s["r"], 6)) in keyr
                                for s in g["add"]):
            continue
        parts = []
        for s in g["add"]:
            if s["k"] == "rect":
                w, h = s["x2"] - s["x1"], s["y2"] - s["y1"]
                parts.append("%s %s x %s мм, центр %s" % ("квадрат" if abs(w - h) < 1e-9 else "прямоугольник", fm(w), fm(h),
                                                          pt((s["x1"] + s["x2"]) / 2 - cx, (s["y1"] + s["y2"]) / 2 - cy)))
            elif s["k"] == "circ":
                parts.append("круг ⌀%s, центр %s" % (fm(2 * s["r"]), pt(s["x"] - cx, s["y"] - cy)) +
                             (" с отверстием ⌀%s" % fm(2 * s["ri"]) if s["ri"] else ""))
            else:
                parts.append("многоугольник из %d вершин" % len(s["pts"]))
        out.append("%s: %s." % (g["title"].capitalize(), ", ".join(parts)))
        if g["cut"]:
            out.append("Окна без меди (%s %s):" % (len(g["cut"]), plural(len(g["cut"]), "окно", "окна", "окон")))
            for s in g["cut"]:
                if s["k"] == "circ":
                    what = ""
                    for r_ in rg:
                        if math.hypot(r_["x"] - s["x"], r_["y"] - s["y"]) < 1e-6 and abs(r_["rw"] - s["r"]) < 1e-9:
                            what = ", в нём %s" % r_["title"]
                    for hh in b["holes"]:
                        if not hh["solder"] and math.hypot(hh["x"] - s["x"], hh["y"] - s["y"]) < s["r"]:
                            what = ", через него без касания проходит %s" % hh["role"]
                    out.append("  круг ⌀%s, центр %s%s." % (fm(2 * s["r"]), pt(s["x"] - cx, s["y"] - cy), what))
                elif s["k"] == "rect":
                    out.append("  прямоугольник %s x %s, центр %s." % (fm(s["x2"] - s["x1"]), fm(s["y2"] - s["y1"]),
                                                                        pt((s["x1"] + s["x2"]) / 2 - cx, (s["y1"] + s["y2"]) / 2 - cy)))
                else:
                    out.append("  многоугольник из %d вершин." % len(s["pts"]))
    return out


def ring_gaps(b):
    """Аналитические кольцевые зазоры: малая круглая медь в круглом окне основной меди (концентрично)."""
    out = []
    main = [g for g in b["groups"] if g["name"] == b["main"]]
    if not main:
        return out
    for g in b["groups"]:
        if g["name"] == b["main"]:
            continue
        for s in g["add"]:
            if s["k"] != "circ":
                continue
            for w in main[0]["cut"]:
                if w["k"] == "circ" and math.hypot(w["x"] - s["x"], w["y"] - s["y"]) < 1e-6:
                    out.append(dict(title=g["title"], x=s["x"], y=s["y"], r=s["r"], rw=w["r"], gap=w["r"] - s["r"]))
    return out


def _d_out(s, x, y):
    """Расстояние от точки снаружи фигуры до фигуры (rect, circ без отверстия), иначе None."""
    if s["k"] == "circ" and s["ri"] == 0:
        return math.hypot(x - s["x"], y - s["y"]) - s["r"]
    if s["k"] == "rect":
        dx = max(s["x1"] - x, 0.0, x - s["x2"])
        dy = max(s["y1"] - y, 0.0, y - s["y2"])
        return math.hypot(dx, dy)
    return None


def _d_in(s, x, y):
    """Расстояние от точки внутри фигуры до её края (rect, circ без отверстия), иначе None."""
    if s["k"] == "circ" and s["ri"] == 0:
        return s["r"] - math.hypot(x - s["x"], y - s["y"])
    if s["k"] == "rect":
        return min(x - s["x1"], s["x2"] - x, y - s["y1"], s["y2"] - y)
    return None


def analytic_ring(b, hh):
    """Точный поясок паяемого отверстия по параметрам: расстояние от центра до края меди своей группы минус радиус
    отверстия (группа из одной фигуры rect/circ и вырезов rect/circ), иначе None."""
    g = next((g for g in b["groups"] if g["name"] == hh["group"]), None)
    if g is None or len(g["add"]) != 1:
        return None
    d = _d_in(g["add"][0], hh["x"], hh["y"])
    for c in g["cut"]:
        dc = _d_out(c, hh["x"], hh["y"])
        if d is None or dc is None:
            return None
        d = min(d, dc)
    return None if d is None else d - hh["d"] / 2


def analytic_clear(b, hh):
    """Точное расстояние от края непаяемого отверстия до ближайшей меди по параметрам (rect/circ), иначе None."""
    best = float("inf")
    for g in b["groups"]:
        if len(g["add"]) != 1:
            return None
        a = g["add"][0]
        inside_add = _d_in(a, hh["x"], hh["y"])
        if inside_add is None:
            return None
        if inside_add >= 0:
            # точка внутри фигуры группы: медь начинается на краю выреза, в котором точка лежит
            cand = []
            for c in g["cut"]:
                dc = _d_in(c, hh["x"], hh["y"])
                if dc is None:
                    return None
                if dc >= 0:
                    cand.append(dc)
            if not cand:
                return -1.0                         # точка на меди
            best = min(best, max(cand))
        else:
            best = min(best, _d_out(a, hh["x"], hh["y"]))
    return best - hh["d"] / 2


def topo_check(G, b, objs, grid):
    """Сверка меди файла с независимой растеризацией параметров из topo.py (та же сетка). Возвращает (число ячеек
    расхождения, из них вне границы) или None, если topo.py недоступен."""
    try:
        import topo as T
    except Exception:
        return None
    P = G.get("P_cu") or G["P"]                      # медь изделия (у исполнения на стойках окна под винты шире)
    X, Y = np.meshgrid(*grid_xy(grid))
    if b["idx"] == 0:
        Mt = T.copper(P["cu"], "gnd", None, G["t_cu"], X, Y)
    else:
        Mt = T.copper(P["sheets"], "s", b["z1"], G["t_cu"], X, Y)
    Mg = raster_objs(objs, grid)
    xr = Mg ^ Mt
    n = int(xr.sum())
    core = 0
    if n:
        db = np.where(Mt, edt(Mt), edt(~Mt))
        core = int((xr & (db > 1.5)).sum())
    return n, core


# ====================================================================== рисунки
def _overlay_params(ax, b, lw=0.8):
    for g in b["groups"]:
        for s in g["add"] + g["cut"]:
            ls = "--" if s in g["cut"] else "-"
            if s["k"] == "rect":
                ax.add_patch(Rectangle((s["x1"], s["y1"]), s["x2"] - s["x1"], s["y2"] - s["y1"], fill=False, ec="#1f4fbf",
                                       lw=lw, ls=ls))
            elif s["k"] == "circ":
                ax.add_patch(Circle((s["x"], s["y"]), s["r"], fill=False, ec="#1f4fbf", lw=lw, ls=ls))
                if s["ri"]:
                    ax.add_patch(Circle((s["x"], s["y"]), s["ri"], fill=False, ec="#1f4fbf", lw=lw, ls=ls))
            else:
                ax.add_patch(MPoly(s["pts"], closed=True, fill=False, ec="#1f4fbf", lw=lw, ls=ls))


def _img(Mcu, inb, holes_mask):
    img = np.empty(Mcu.shape + (3,), np.float32)
    img[:] = BG_COL
    img[inb] = FR4_COL
    img[Mcu & inb] = CU_COL
    img[holes_mask] = 1.0
    return img


def render_view(ax, b, objs, holes_f, box, h, title, overlay=True, ticks=True, olf=()):
    x1, x2, y1, y2 = box
    gr = make_grid(x1, x2, y1, y2, h)
    M = raster_objs(objs, gr)
    inb = shape_mask(b["outline"], gr)
    hm = np.zeros_like(M)
    for q in holes_f:
        hm |= shape_mask(dict(k="circ", x=q["x"], y=q["y"], r=q["d"] / 2, ri=0.0), gr)
    ext = [gr[0], gr[0] + gr[3] * gr[2], gr[1], gr[1] + gr[4] * gr[2]]
    ax.imshow(_img(M, inb, hm), origin="lower", extent=ext, interpolation="antialiased")
    for q in holes_f:
        if x1 - 1 < q["x"] < x2 + 1 and y1 - 1 < q["y"] < y2 + 1:
            ax.add_patch(Circle((q["x"], q["y"]), q["d"] / 2, fill=False, ec="k", lw=0.6))
    for o in olf:                                   # контур из файла *_Contour.gko
        if o["kind"] != "draw":
            continue
        sg = o["seg"]
        a = np.array([sg[1], sg[2]]) if sg[0] == "L" else arc_points(sg[1], sg[2], sg[3], sg[4], 1e-3, include_end=True)
        ax.plot(a[:, 0], a[:, 1], "k-", lw=0.8)
    if overlay:
        _overlay_params(ax, b, lw=0.6)
    ax.set_xlim(x1, x2)
    ax.set_ylim(y1, y2)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=9)
    ax.xaxis.set_major_formatter(_comma_fmt)
    ax.yaxis.set_major_formatter(_comma_fmt)
    if ticks:
        ax.set_xlabel("x, мм")
        ax.set_ylabel("y, мм")
    ax.tick_params(labelsize=7)
    return M


def zoom_boxes(b):
    """Окна увеличенных видов: центр ±11 мм и окрестности мелкой меди."""
    cx, cy = b["center"]
    boxes = [(cx - 11, cx + 11, cy - 11, cy + 11, "середина, ±11 мм")]
    for g in b["groups"]:
        if g["name"] != b["main"]:
            for s in g["add"]:
                x1, x2, y1, y2 = bbox(s)
                m = 1.0
                boxes.append((x1 - m, x2 + m, y1 - m, y2 + m, "%s в %s" % (g["title"], pt((x1 + x2) / 2, (y1 + y2) / 2, 1))))
    seen = set()
    for hh in b["holes"]:
        if hh["role"] in seen or hh["group"] != b["main"]:
            continue
        seen.add(hh["role"])
        r = hh["d"] / 2 + 1.0
        boxes.append((hh["x"] - r, hh["x"] + r, hh["y"] - r, hh["y"] + r, "%s в %s" % (hh["role"], pt(hh["x"], hh["y"], 1))))
    boxes = boxes[:6]
    x1, x2, y1, y2 = bbox(b["outline"])
    boxes.append((x1 - 0.5, x1 + 2.5, y1 - 0.5, y1 + 2.5, "левый нижний угол платы"))
    boxes.append((x2 - 2.5, x2 + 0.5, y2 - 2.5, y2 + 0.5, "правый верхний угол платы"))
    return boxes


# ====================================================================== главная функция
def build(tag, out_dir, log=print, yield_path=None):
    out_dir = Path(out_dir)
    G = geometry(tag)
    P = G["P"]
    work = PKG / "work" / tag / "pcb"
    work.mkdir(parents=True, exist_ok=True)
    gdir = out_dir / "01_Gerber"
    if gdir.exists():
        shutil.rmtree(gdir)
    gdir.mkdir(parents=True)
    for e in G["errors"]:
        log("ОШИБКА КОНСТРУКЦИИ: " + e)
    for w in G["warnings"]:
        log("предупреждение: " + w)
    boards = G["boards"]
    CK = Checks()
    files, parsed = {}, {}
    # ---------------------------------------------------------------- файлы
    for b in boards:
        d = gdir / b["key"]
        d.mkdir()
        objs, mode = layer_objects(b["groups"])
        b["mode"] = mode
        title = "Antenna B8+B3 on box face, board %s (%s), FR4 %s mm, single-sided" % (b["key"], b["desig"].replace("МГТУ", "MGTU"),
                                                                                     ("%.3f" % b["t"]).rstrip("0").rstrip("."))
        f_cu = d / ("%s_Top.gtl" % b["key"])
        f_ol = d / ("%s_Contour.gko" % b["key"])
        f_dr = d / ("%s_NPTH.drl" % b["key"])
        write_copper(f_cu, title + ", TOP copper", objs, b["origin"], funcs=aper_functions(b))
        write_profile(f_ol, title + ", board outline (milling)", b["outline"], b["origin"])
        write_drill(f_dr, title + ", drill", b["holes"], b["origin"])
        files[b["key"]] = [f_cu, f_ol, f_dr]
        log("%s: записаны %s (%s), %s, %s (%d отв.)" % (b["key"], f_cu.name, "только светлые объекты" if mode == "positive"
                                                       else "с полярностью LPC", f_ol.name, f_dr.name, len(b["holes"])))
        if mode != "positive":
            G["warnings"].append("%s: медь записана с вырезами полярностью LPC (запасной режим)" % b["key"])
    # ---------------------------------------------------------------- проверки по файлам, прочитанным обратно
    for b in boards:
        f_cu, f_ol, f_dr = files[b["key"]]
        objs = parse_gerber(f_cu, b["origin"])
        olf = parse_gerber(f_ol, b["origin"])
        hf, plated = parse_drill(f_dr, b["origin"])
        parsed[b["key"]] = (objs, olf, hf)
        CK.add(b["key"], "сверловка помечена как неметаллизированная", "NPTH", "NPTH" if plated is False else "нет",
               f_dr.name, plated is False)
        # сверка объектов с примитивами параметров
        b["res"] = check_board(G, b, objs, hf, [o for o in olf if o["kind"] == "draw"], b["mode"], CK, log)
        b["res"]["prim_dev"] = prim_deviation(b, objs)
        nf = sum(len(g["add"]) + len(g["cut"]) for g in b["groups"])
        CK.add(b["key"], "центры и размеры фигур меди файла = параметры", "≤ 0,000001", fs(b["res"]["prim_dev"], 7),
               "%d %s" % (nf, plural(nf, "фигура", "фигуры", "фигур")), b["res"]["prim_dev"] <= 1e-6)
    # ---------------------------------------------------------------- общие правила
    for e in G["errors"]:
        CK.add("все", "конструкция", "без ошибок", e, "", False)
    top_only = not any("нижней стороне" in e or "не лежит ни на одной плате" in e for e in G["errors"])
    CK.add("все", "медь только на верхней стороне плат", "да", "да" if top_only else "нет", "все листы меди", top_only)
    for p in G["pins"]:
        nsol = sum(1 for pb in p["boards"] if pb.get("contact") == "solder")
        okp = len(p["boards"]) >= 1 and nsol >= (1 if p["kind"] == "feed" else 2)
        CK.add("все", "штырь сквозь отверстия, пайки сверху", "паек ≥ %d" % (1 if p["kind"] == "feed" else 2),
               "%d отв., %d %s" % (len(p["boards"]), nsol, plural(nsol, "пайка", "пайки", "паек")),
               "%s %s" % (p["role"], pt(p["x"], p["y"], 2)), okp)
    paths = [it for it in list(P["cu"]) + list(P["sheets"]) if "path" in it]
    bad_ang = 0
    for it in paths:
        q = _clean(it["path"], closed=False)
        for k in range(1, len(q) - 1):
            a1 = math.atan2(q[k][1] - q[k - 1][1], q[k][0] - q[k - 1][0])
            a2 = math.atan2(q[k + 1][1] - q[k][1], q[k + 1][0] - q[k][0])
            da = abs((math.degrees(a2 - a1) + 180) % 360 - 180)
            if da > 45 + 1e-6:
                bad_ang += 1
    CK.add("все", "повороты дорожек не круче 45°", "0", str(bad_ang), "%d дорожек" % len(paths) if paths else "дорожек нет",
           bad_ang == 0)
    cab = G["cable"]
    if cab is not None:
        CK.add("все", "кабель проходит в отверстие грани ⌀%s с зазором" % fs(P["d_h"]), "≥ %s" % fs(RULE["cab_clr"], 2),
               fm(float(P["d_h"]) / 2 - math.hypot(cab["x"], cab["y"]) - cab["r"], 2), "кабель ⌀%s" % fs(cab["d"]),
               cab["in_face_hole"])
    # согласование с генератором чертежей (правило отверстий и кабель ввода)
    drw = PKG / "gen_drw.py"
    if drw.exists():
        t = drw.read_text(encoding="utf-8", errors="replace")
        m_add = re.search(r"^HOLE_ADD\s*=\s*([0-9.]+)", t, re.M)
        m_od = re.search(r"^CAB\s*=\s*dict\(od=([0-9.]+)", t, re.M)
        m_h = re.search(r"^CAB_HOLE\s*=\s*([0-9.]+)", t, re.M)
        if m_add:
            CK.add("все", "правило отверстий = чертежи (gen_drw.py)", "⌀ + %s" % fs(RULE["d_add"], 2),
                   "⌀ + %s" % fs(float(m_add.group(1)), 2), "HOLE_ADD", abs(float(m_add.group(1)) - RULE["d_add"]) < 1e-9)
        if m_od and m_h and cab is not None:
            hd = drill_d(cab["d"])
            ok = abs(float(m_od.group(1)) - cab["d"]) < 1e-9 and abs(float(m_h.group(1)) - hd) < 1e-9
            CK.add("все", "кабель и отверстие под него = чертежи", "⌀%s, отв. ⌀%s" % (fs(cab["d"]), fs(hd)),
                   "⌀%s, отв. ⌀%s" % (fs(float(m_od.group(1))), fs(float(m_h.group(1)))), "CAB, CAB_HOLE в gen_drw.py", ok)
    else:
        log("gen_drw.py не найден, согласование отверстий с чертежами не проверено")
    nets = dc_nets(G)
    # ---------------------------------------------------------------- геометрия для других генераторов
    gj = geom_json(G, nets)
    (work / "pcb_geom.json").write_text(json.dumps(gj, ensure_ascii=False, indent=1), encoding="utf-8")
    # ---------------------------------------------------------------- перекрёстная проверка в KiCad
    try:
        KC = kicad_check(G, work, parsed, log)
    except Exception as ex:                                  # pragma: no cover
        KC = dict(error=repr(ex))
        log("KiCad: сбой %r" % ex)
    if KC and "error" not in KC:
        for b in boards:
            r = KC.get(b["key"], {})
            errs_k = [v for v in r.get("violations", []) if v[0] == "error"]
            CK.add(b["key"], "DRC KiCad 10 (те же правила, ошибки)", "0", "%d (предупр. %d)" % (len(errs_k), len(r.get("violations", [])) - len(errs_k)),
                   "; ".join(sorted({v[1] for v in r.get("violations", [])}))[:34] or "kicad-cli pcb drc", not errs_k)
            CK.add(b["key"], "DRC KiCad: несоединённые элементы", "0", str(r.get("unconnected", -1)), "заливка зон kicad-cli",
                   r.get("unconnected", -1) == 0)
            if r.get("cmp_glob") is not None:
                CK.add(b["key"], "фотошаблон KiCad = файл пакета, 25 мкм", "дальше 0,1 мм 0",
                       "разных %d, дальше %d" % r["cmp_glob"], "весь слой", r["cmp_glob"][1] == 0)
                CK.add(b["key"], "то же у мелких деталей, 2,5 мкм", "дальше 6 мкм 0", "разных %d, дальше %d" % r["cmp_roi"],
                       "окна, кольца, отверстия", r["cmp_roi"][1] == 0)
                kh, mh, dv, ddv, npth_pth = r["drill"]
                CK.add(b["key"], "сверловка KiCad = файл пакета", "≤ 0,0001", fs(dv, 6) if np.isfinite(dv) else "нет",
                       "%d/%d отв., в PTH KiCad %d" % (kh, mh, npth_pth), kh == mh and dv <= 1e-4 and ddv <= 1e-6 and npth_pth == 0)
    elif KC and "error" in KC:
        G["warnings"].append("перекрёстная проверка в KiCad не выполнена: %s" % KC["error"][:200])
    G["kicad"] = KC
    # ---------------------------------------------------------------- плата шляпы под подрезку (если есть её расчёт)
    TR = build_trim(tag, G, gdir, parsed, log, yield_path)
    G["trim"] = TR
    if TR is not None:
        nb_ = len(TR["CK"].bad())
        CK.add("все", "плата шляпы под подрезку по тем же правилам", "нарушений 0", "проверок %d, нарушений %d" % (
            len(TR["CK"].rows), nb_), TD.TRIM_DIR, nb_ == 0)
    # ---------------------------------------------------------------- тексты
    write_texts(G, gdir, CK, nets)
    # ---------------------------------------------------------------- рисунки
    render_all(G, gdir, work, parsed, log)
    bad = CK.bad()
    log("Проверки: %d, нарушений %d" % (len(CK.rows), len(bad)))
    for r in bad:
        log("   НАРУШЕНИЕ %s: %s (норма %s, факт %s, %s)" % (r["board"], r["rule"], r["lim"], r["val"], r["where"]))
    return G, CK


# ====================================================================== плата шляпы под подрезку
def _shape_key(s, nd=6):
    if s["k"] == "rect":
        return ("rect", round(s["x1"], nd), round(s["x2"], nd), round(s["y1"], nd), round(s["y2"], nd))
    if s["k"] == "circ":
        return ("circ", round(s["x"], nd), round(s["y"], nd), round(s["r"], nd), round(s["ri"], nd))
    return ("poly",) + tuple((round(x, nd), round(y, nd)) for x, y in s["pts"])


def trim_param_diff(bm, bt, centers):
    """Плата под подрезку bt против основной платы шляпы bm по параметрам. Допустимо только: радиусы колец перемычек и
    концентричных с ними окон (центры centers) больше на одну величину, остальная медь, контур и отверстия те же.
    -> [(правило, годно, факт)], прирост радиуса."""
    def parts(b):
        ring, other = [], []
        for g in b["groups"]:
            for kind in ("add", "cut"):
                for s in g[kind]:
                    c = s["k"] == "circ" and (round(s["x"], 6), round(s["y"], 6)) in centers
                    (ring if c else other).append((g["name"], kind, _shape_key(s)))
        return sorted(ring), sorted(other)
    rm, om = parts(bm)
    rt, ot = parts(bt)
    out = [("контур как у основной платы", _shape_key(bm["outline"]) == _shape_key(bt["outline"]),
            "%s x %s мм" % (fs(bt["size"][0], 2), fs(bt["size"][1], 2)))]
    hk = lambda b: sorted((round(h["x"], 6), round(h["y"], 6), round(h["d"], 6), h["role"], bool(h["solder"]))  # noqa: E731
                          for h in b["holes"])
    out.append(("отверстия как у основной (место, ⌀, назначение, пайка)", hk(bm) == hk(bt), "%d отв." % len(bt["holes"])))
    out.append(("прочая медь как у основной (шляпа, окно штыря питания)", om == ot, "%d %s" % (
        len(ot), plural(len(ot), "фигура", "фигуры", "фигур"))))
    same_c = len(rm) == len(rt) and all(a[0] == b[0] and a[1] == b[1] and a[2][1:3] == b[2][1:3] for a, b in zip(rm, rt))
    dr = sorted({round(b[2][3] - a[2][3], 6) for a, b in zip(rm, rt)}) if same_c else []
    out.append(("кольца и их окна: центры те же, радиус больше", same_c and len(dr) == 1 and dr[0] > 0,
                "%d %s, радиус больше на %s мм" % (len(rt), plural(len(rt), "круг", "круга", "кругов"),
                                                   "/".join(fs(v, 3) for v in dr) or "-")))
    return out, (dr[0] if len(dr) == 1 else None)


def _strip_header(path):
    """Строки файла без заголовка и комментариев (G04, %TF., ;): для сравнения содержимого файлов."""
    return [ln for ln in Path(path).read_text(encoding="ascii").splitlines()
            if not (ln.startswith("G04 ") or ln.startswith("%TF.") or ln.startswith(";"))]


def board_entry(G, b):
    zt = G["z_top"]
    return dict(key=b["key"], name=b["name"], desig=b["desig"], order=b["order"], size=b["size"], center=b["center"],
                file_origin=b["origin"], t_fr4=b["t"], z_fr4_abs=[zt + b["z0"], zt + b["z1"]], outline=b["outline"],
                copper=[dict(name=g["name"], title=g["title"], add=g["add"], cut=g["cut"]) for g in b["groups"]],
                holes=[dict(x=h["x"], y=h["y"], d=h["d"], pin_d=h["pin_d"], role=h["role"], solder=h["solder"],
                            group=h["group"], ring=h.get("ring_a"), clr=h.get("clr_a"), ring_raster=h.get("ring"),
                            clr_raster=h.get("clr")) for h in b["holes"]],
                ring_gaps=ring_gaps(b),
                checks={k: v for k, v in b["res"].items() if k not in ("components", "rois")})


def build_trim(tag, G, gdir, parsed_main, log, yield_path=None):
    """Плата шляпы под подрезку в 01_Gerber/P2_HAT_под_подрезку (см. заголовок модуля). None, если её расчёта нет."""
    T = TD.trim_info(tag, yield_path)
    if T is None:
        log("плата шляпы под подрезку: расчёта нет, папка не строится")
        return None
    tt = T["tags"][1]
    Gt = geometry(tt)
    bm = next(b for b in G["boards"] if b["key"] == "P2_HAT")
    bt = next(b for b in Gt["boards"] if b["key"] == "P2_HAT")
    desig = bm["desig"] + TD.SUFFIX
    d = gdir / TD.TRIM_DIR
    d.mkdir()
    CKt = Checks()
    key = TD.TRIM_KEY
    for e in Gt["errors"]:
        CKt.add(key, "конструкция", "без ошибок", e, "", False)
    objs, mode = layer_objects(bt["groups"])
    bt["mode"] = mode
    rr = sorted({rg["r"] for rg in ring_gaps(bt) if rg["title"] == "кольцо перемычки"})
    title = ("Antenna B8+B3 on box face, board %s (%s, hat board for trimming, jumper rings D%s instead of D%s), FR4 %s "
             "mm, single-sided" % (key, desig.replace("МГТУ", "MGTU"), "/".join(("%.3f" % (2 * r)).rstrip("0").rstrip(".")
                                                                           for r in rr),
                                   "/".join(("%.3f" % (2 * rg["r"])).rstrip("0").rstrip(".") for rg in T["rn"][:1]),
                                   ("%.3f" % bt["t"]).rstrip("0").rstrip(".")))
    f_cu, f_ol, f_dr = d / ("%s_Top.gtl" % key), d / ("%s_Contour.gko" % key), d / ("%s_NPTH.drl" % key)
    write_copper(f_cu, title + ", TOP copper", objs, bt["origin"], funcs=aper_functions(bt))
    write_profile(f_ol, title + ", board outline (milling)", bt["outline"], bt["origin"])
    write_drill(f_dr, title + ", drill", bt["holes"], bt["origin"])
    log("%s: записаны %s, %s, %s (%d отв.)" % (TD.TRIM_DIR, f_cu.name, f_ol.name, f_dr.name, len(bt["holes"])))
    # проверки по файлам, прочитанным обратно, теми же правилами
    objs_f = parse_gerber(f_cu, bt["origin"])
    olf = parse_gerber(f_ol, bt["origin"])
    hf, plated = parse_drill(f_dr, bt["origin"])
    CKt.add(key, "сверловка помечена как неметаллизированная", "NPTH", "NPTH" if plated is False else "нет", f_dr.name,
            plated is False)
    bt["res"] = check_board(Gt, bt, objs_f, hf, [o for o in olf if o["kind"] == "draw"], mode, CKt, log)
    bt["res"]["prim_dev"] = prim_deviation(bt, objs_f)
    nfig = sum(len(g["add"]) + len(g["cut"]) for g in bt["groups"])
    CKt.add(key, "центры и размеры фигур меди файла = параметры", "≤ 0,000001", fs(bt["res"]["prim_dev"], 7),
            "%d %s" % (nfig, plural(nfig, "фигура", "фигуры", "фигур")), bt["res"]["prim_dev"] <= 1e-6)
    # отличие от основной платы шляпы: параметры, файлы контура и сверловки, медь растром
    centers = {(round(rg["x"], 6), round(rg["y"], 6)) for rg in ring_gaps(bt) if rg["title"] == "кольцо перемычки"}
    cmp_rows, dr = trim_param_diff(bm, bt, centers)
    for rule, ok, val in cmp_rows:
        CKt.add("отличие", rule, "да", val, "параметры расчётов", ok)
    CKt.add("отличие", "прирост радиуса колец = расчёт платы под подрезку", fs(T["dr"], 3), fs(dr, 3) if dr else "-",
            "кольца перемычек", dr is not None and abs(dr - T["dr"]) < 1e-6)
    for nm, a_, b_ in (("контура", gdir / "P2_HAT" / "P2_HAT_Contour.gko", f_ol),
                       ("сверловки", gdir / "P2_HAT" / "P2_HAT_NPTH.drl", f_dr)):
        same = _strip_header(a_) == _strip_header(b_)
        CKt.add("отличие", "файл %s как у основной платы (кроме заголовка)" % nm, "да", "да" if same else "нет",
                b_.name, same)
    x1, x2, y1, y2 = bbox(bt["outline"])
    grid = make_grid(x1, x2, y1, y2, H_GLOB)
    Mm = raster_objs(parsed_main["P2_HAT"][0], grid)
    Mt = raster_objs(objs_f, grid)
    X, Y = np.meshgrid(*grid_xy(grid))
    near = np.zeros(Mm.shape, bool)
    rwmax = max(rg["rw"] for rg in ring_gaps(bt) if rg["title"] == "кольцо перемычки")
    for cx, cy in centers:
        near |= (X - cx) ** 2 + (Y - cy) ** 2 <= (rwmax + 2 * H_GLOB) ** 2
    xr = Mm ^ Mt
    n_far = int((xr & ~near).sum())
    CKt.add("отличие", "медь файла отличается только у колец, растр %s мкм" % fs(H_GLOB * 1000, 1),
            "вне колец 0", "у колец %d, вне %d" % (int((xr & near).sum()), n_far), "%s и P2_HAT" % f_cu.name, n_far == 0)
    # KiCad: та же плата отдельно
    wt = PKG / "work" / tag / "pcb_trim"
    wt.mkdir(parents=True, exist_ok=True)
    (wt / "pcb_geom.json").write_text(json.dumps(dict(tag=tt, made=_now().isoformat(), boards=[board_entry(Gt, bt)]),
                                                 ensure_ascii=False, indent=1), encoding="utf-8")
    parsed_t = {bt["key"]: (objs_f, olf, hf)}
    try:
        KC = kicad_check(dict(boards=[bt]), wt, parsed_t, log)
    except Exception as ex:                                  # pragma: no cover
        KC = dict(error=repr(ex))
    if KC and "error" not in KC:
        r = KC.get(bt["key"], {})
        errs_k = [v for v in r.get("violations", []) if v[0] == "error"]
        CKt.add(key, "DRC KiCad 10 (те же правила, ошибки)", "0", "%d (предупр. %d)" % (
            len(errs_k), len(r.get("violations", [])) - len(errs_k)),
            "; ".join(sorted({v[1] for v in r.get("violations", [])}))[:34] or "kicad-cli pcb drc", not errs_k)
        CKt.add(key, "DRC KiCad: несоединённые элементы", "0", str(r.get("unconnected", -1)), "заливка зон kicad-cli",
                r.get("unconnected", -1) == 0)
        if r.get("cmp_glob") is not None:
            CKt.add(key, "фотошаблон KiCad = файл пакета, 25 мкм", "дальше 0,1 мм 0", "разных %d, дальше %d" % r["cmp_glob"],
                    "весь слой", r["cmp_glob"][1] == 0)
            CKt.add(key, "то же у мелких деталей, 2,5 мкм", "дальше 6 мкм 0", "разных %d, дальше %d" % r["cmp_roi"],
                    "окна, кольца, отверстия", r["cmp_roi"][1] == 0)
            kh, mh, dv, ddv, npth_pth = r["drill"]
            CKt.add(key, "сверловка KiCad = файл пакета", "≤ 0,0001", fs(dv, 6) if np.isfinite(dv) else "нет",
                    "%d/%d отв., в PTH KiCad %d" % (kh, mh, npth_pth), kh == mh and dv <= 1e-4 and ddv <= 1e-6 and npth_pth == 0)
    warns = [w for w in Gt["warnings"] if w.startswith(bt["name"] + ":")]   # остальные платы расчёта не изготавливаются
    if KC and "error" in KC:
        warns.append("перекрёстная проверка в KiCad не выполнена: %s" % KC["error"][:200])
    TR = dict(T=T, G=Gt, board=bt, CK=CKt, KC=KC, dir=d, desig=desig, files=(f_cu, f_ol, f_dr), main=bm,
              name="Плата шляпы под подрезку", warnings=warns)
    trim_figure(TR, parsed_t[bt["key"]], d / TD.FIG_NAME)
    write_trim_texts(G, TR)
    bad = CKt.bad()
    log("%s: проверок %d, нарушений %d" % (TD.TRIM_DIR, len(CKt.rows), len(bad)))
    for r in bad:
        log("   НАРУШЕНИЕ %s: %s (норма %s, факт %s, %s)" % (r["board"], r["rule"], r["lim"], r["val"], r["where"]))
    return TR


def trim_figure(TR, parsed, out):
    """Схема подрезки по файлам платы под подрезку: середина платы и оба кольца перемычек крупно с местами выемок
    в порядке подрезки (trim_sources.json, proc: notch_l, notch_d, order)."""
    from matplotlib.patches import Polygon as MPoly_, Circle as Circ_
    bt, T = TR["board"], TR["T"]
    objs, olf, hf = parsed
    pr = T.get("pr") or T["proc"]                        # proc из trim_sources.json или размер и места из расчёта с выемками
    L_N, D_N = float(pr.get("notch_l", 1.0)), float(pr.get("notch_d", 0.1))
    order = list(pr.get("order") or [0])
    rgs = [rg for rg in ring_gaps(bt) if rg["title"] == "кольцо перемычки"]
    rgs.sort(key=lambda q: -q["x"])

    def notch(cx, cy, R, ang):
        a = math.radians(ang)
        half = 0.5 * L_N / R
        s = np.linspace(a - half, a + half, 41)
        outer = [(cx + R * math.cos(t), cy + R * math.sin(t)) for t in s]
        inner = [(cx + (R - D_N) * math.cos(t), cy + (R - D_N) * math.sin(t)) for t in s[::-1]]
        return np.array(outer + inner)
    fig, axs = plt.subplots(1, 1 + len(rgs), figsize=(5.85 * (1 + len(rgs)), 7.4))
    axs = np.atleast_1d(axs)
    cx_b, cy_b = bt["center"]
    render_view(axs[0], bt, objs, hf, (cx_b - 11, cx_b + 11, cy_b - 6, cy_b + 6), H_ZOOM,
                "середина платы по файлам, кольца перемычек обведены", olf=olf)
    axs[0].annotate("центр платы,\nокно штыря питания", xy=(cx_b, cy_b - 1.75), xytext=(cx_b, cy_b - 4.6), ha="center",
                    fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.7))
    # правое кольцо (центр платы слева) в своём окне, левое зеркально
    order_ax = sorted(range(len(rgs)), key=lambda i: rgs[i]["x"])
    for k, i in enumerate(order_ax):
        rg = rgs[i]
        x, y, R, RW = rg["x"], rg["y"], rg["r"], rg["rw"]
        side = 1 if x >= cx_b else -1
        ax = axs[1 + k]
        render_view(ax, bt, objs, hf, (x - 3.1, x + 3.1, y - 3.1, y + 3.1), 0.004,
                    "%s кольцо (%s; %s), центр платы %s\nкольцо ⌀%s в окне ⌀%s, зазор %s" % (
                        "правое" if side > 0 else "левое", fs(x - cx_b, 1), fs(y - cy_b, 1),
                        "слева" if side > 0 else "справа", fs(2 * R, 2), fs(2 * RW, 2), fs(RW - R, 2)),
                    overlay=False, olf=olf)
        for n, a0 in enumerate(order, 1):
            ang = a0 if side > 0 else 180 - a0
            ax.add_patch(MPoly_(notch(x, y, R, ang), closed=True, fc="#7a1020", ec="#7a1020", lw=0.4))
            a = math.radians(ang)
            rl = RW + 0.45
            ax.text(x + rl * math.cos(a), y + rl * math.sin(a), str(n), ha="center", va="center", fontsize=11,
                    fontweight="bold", color="#7a1020", bbox=dict(boxstyle="circle,pad=0.18", fc="white", ec="#7a1020",
                                                                  lw=0.7))
        axs[0].add_patch(Circ_((x, y), RW + 0.35, fill=False, ec="#7a1020", lw=1.0, ls="--"))
    fig.suptitle("%s %s. Выемки %s мм (%s мм вдоль кромки, %s мм вглубь кольца) по наружной кромке колец перемычек, "
                 "за один шаг по одной выемке на каждом кольце,\nв порядке %s, на обоих кольцах одинаково "
                 "(зеркально относительно центра платы). Медь оранжевая, FR4 зелёный, отверстия белые, выемки "
                 "тёмно-красные. Вид сверху, мм." % (TR["name"], TR["desig"], TD.notch_txt(L_N, D_N).replace(" мм", ""),
                                                     fs(L_N, 2), fs(D_N, 2),
                                                     ("1, 2, 3 ... %d" % len(order)) if len(order) > 4 else
                                                     ", ".join(str(k) for k in range(1, len(order) + 1))),
                 fontsize=10)
    fig.tight_layout(rect=(0, 0.01, 1, 0.9))
    fig.subplots_adjust(bottom=0.1)
    fig.savefig(out, dpi=110)
    plt.close(fig)


def write_trim_texts(G, TR):
    """README.txt и Проверка_DRC.txt папки платы под подрезку (числа из файлов, pkg\\trimdata.py)."""
    bt, bm, T, CKt, d = TR["board"], TR["main"], TR["T"], TR["CK"], TR["dir"]
    key, desig = TD.TRIM_KEY, TR["desig"]
    cx, cy = bt["center"]
    ox, oy = bt["origin"]
    rn, rt = T["rn"][0], T["rt"][0]
    nm, tr, ct = T["nom"], T["trim"], T["cut"]
    a3, b3 = TD.BANDS[1][1], TD.BANDS[1][2]
    mask = fs(_drw_const("MASK_KEEP", 1.0), 2)
    cut_tol, gap_tol = cu_tol_txt(), gap_tol_txt()
    W = lambda s, ind="  ", cont=None: _wrap(s, indent=ind, cont=ind if cont is None else cont)  # noqa: E731

    mhz_ = TD.mhz

    def kline(lab, S, extra="", ind="    ", w=34):
        """Строка расчёта «метка  K_стU ...» с переносом значения под колонку значений."""
        mins = " и ".join(mhz_(f) for f, _ in S["mins3"])
        val = "K_стU B8 %s, B3 %s (на %s и %s МГц %s и %s%s), минимумы K_стU в B3 на %s МГц%s" % (
            TD.nf(S["k8"]), TD.nf(S["k3"]), mhz_(a3), mhz_(b3), TD.nf(S["e3"][0]), TD.nf(S["e3"][2]),
            (", наибольший %s на %s МГц" % (TD.nf(S["k3"]), mhz_(S["f3"]))) if a3 + 0.002 < S["f3"] < b3 - 0.002 else "",
            mins, extra)
        import textwrap
        vv = textwrap.wrap(val, width=116 - len(ind) - w, break_long_words=False)
        ll = textwrap.wrap(lab, width=w - 1, break_long_words=False)
        return [(ind + (ll[i] if i < len(ll) else "").ljust(w) + (vv[i] if i < len(vv) else "")).rstrip()
                for i in range(max(len(ll), len(vv)))]
    L = ["%s %s, исполнение платы шляпы %s с увеличенными кольцами перемычек, для макетной партии." % (
        TR["name"], desig, bm["desig"])]
    L += _wrap("Отличается от платы шляпы основного комплекта (папка ..\\P2_HAT) только диаметрами колец перемычек и их "
               "окон, это сверено по файлам (Проверка_DRC.txt этой папки). Контур, отверстия, материал и требования к "
               "изготовлению те же. Отдельного чертежа у исполнения нет, по чертежу платы шляпы %s меняются только "
               "диаметры колец и окон (таблица ниже)." % bm["desig"], indent="", cont="")
    L += ["", "Зачем она нужна"]
    why = ("Полоса B3 держится на ёмкостях перемычек, это кольцевые зазоры %s мм вокруг колец перемычек в меди шляпы. "
           "Подтрав меди уменьшает ёмкость и уводит B3 вверх." % fs(T["gap_nom"], 2))
    et = TD.etch_tols(T["tags"][0])
    if et:
        why += " По расчёту " + ", ".join("подтрав %s мм по контуру меди даёт K_стU в B3 до %s" % (fs(q["e"], 3), TD.nf(q["k3"]))
                                           for q in et) + "."
    if nm["band3"]:
        why += (" У основной платы запас полосы B3 по K_стU не более %s всего %d МГц снизу и %d МГц сверху." % (
            TD.nf(TD.KLIM, 1), round(1000 * (a3 - nm["band3"][0])), round(1000 * (nm["band3"][1] - b3))))
    why += (" Ёмкость кольца после изготовления можно только уменьшить, срезав медь. Поэтому у этой платы кольца больше "
            "на %s мм по радиусу%s, B3 до подрезки сдвинут вниз, и подрезкой колец по измерению K_стU его поднимают до "
            "нормы. Так же исправляется сдвиг B3 вниз от большой ε FR4 и толстых плат." % (
                fs(T["dr"], 3), (", ёмкость перемычки больше примерно на %s %% (электростатика)" % TD.ng(100 * T["cap"], 1))
                if T.get("cap") else ""))
    L += W(why)
    L.append("  Расчёт (частотный решатель CST, та же модель, что у основного комплекта, без кабеля)")
    L += kline("основная плата шляпы", nm)
    L += kline("эта плата до подрезки", tr)
    if ct:
        L += kline("эта плата после %d %s %s на каждом кольце" % (
            T["cut_n"], TD.plural(T["cut_n"], "выемки", "выемок", "выемок"), TD.notch_txt(T["cut_L"], T["cut_D"])), ct,
            ", как у основной платы")
    yp = TD.yield_phrase(T["Y"])
    if yp:
        L += W("Доля годных по расчёту допусков (суперпозиция одиночных отклонений, не измерение) %s." % yp.replace(
            "с платой шляпы под подрезку и подрезкой", "с этой платой и подрезкой"))
    L += W("Для макетной партии рекомендуется заказать платы шляпы обоих исполнений из одной партии материала и собрать "
           "часть антенн с основной платой, часть с этой.")
    L += ["", "Отличие от основной платы шляпы (медь, мм, центры колец в точках %s от центра платы)" % (
        "(±%s; %s)" % (fs(abs(rt["x"] - cx), 3), fs(rt["y"] - cy, 3)) if len(T["rt"]) == 2 and
        abs(T["rt"][0]["x"] + T["rt"][1]["x"] - 2 * cx) < 1e-6 else ", ".join(pt(q["x"] - cx, q["y"] - cy) for q in T["rt"])),
          "  %-22s %-17s %s" % ("", "основная плата", "эта плата"),
          "  %-22s %-17s %s" % ("кольцо перемычки", "⌀%s%s" % (fs(2 * rn["r"], 3), cut_tol), "⌀%s%s" % (fs(2 * rt["r"], 3), cut_tol)),
          "  %-22s %-17s %s" % ("окно кольца", "⌀%s" % fs(2 * rn["rw"], 3), "⌀%s" % fs(2 * rt["rw"], 3)),
          "  %-22s %-17s %s" % ("кольцевой зазор", "%s%s" % (fs(rn["rw"] - rn["r"], 3), gap_tol),
                                "%s%s" % (fs(rt["rw"] - rt["r"], 3), gap_tol))]
    L += _wrap("Шляпа, окно штыря питания, %d %s и контур %s x %s те же. Файлы сверловки и контура совпадают с файлами "
               "основной платы (кроме заголовка), в файле меди отличаются только кольца перемычек и их окна." % (
                   len(bt["holes"]), plural(len(bt["holes"]), "отверстие", "отверстия", "отверстий"), fs(bt["size"][0], 2),
                   fs(bt["size"][1], 2)), indent="", cont="")
    L += ["", "Заказ"]
    L += W("Материал и требования как у основной платы шляпы (..\\ЗАКАЗ_README.txt). %s, один слой меди сверху, "
           "металлизации отверстий нет, покрытие иммерсионное олово, класс точности 4 по ГОСТ Р 53429-2009, "
           "паяльная маска и маркировка не нужны. Маска, маркировка и лак над кольцевыми зазорами и в кольце %s мм вокруг "
           "них не допускаются. Размеры меди в файлах номинальные (готовые), компенсацию подтрава вводит завод, ширина "
           "кольцевых зазоров контролируется на каждой плате." % (bt["order"], mask))
    L += W("Имена файлов %s_*, в заголовке файлов обозначение исполнения %s и пометка «hat board for trimming». В "
           "заказе вместе с основной платой эту плату оформить отдельной позицией «%s %s, кольца ⌀%s»." % (
               key, desig.replace("МГТУ", "MGTU"), TR["name"], desig, fs(2 * rt["r"], 3)))
    L += W("Количество по числу антенн макетной партии, которые собираются с подрезкой. Платы шляпы обоих исполнений и "
           "платы диска брать из одной партии материала.")
    L += ["", "Файлы",
          "  %-24s медь верхнего слоя, Gerber RS-274X (X2), формат 4.6" % ("%s_Top.gtl" % key),
          "  %-24s контур платы (фрезеровка)" % ("%s_Contour.gko" % key),
          "  %-24s отверстия, все неметаллизированные, Excellon" % ("%s_NPTH.drl" % key),
          "  %-24s места и порядок выемок на кольцах перемычек (по файлам этой папки)" % TD.FIG_NAME,
          "  %-24s проверка файлов этой платы по правилам изготовления, нарушений %d" % ("Проверка_DRC.txt",
                                                                                          len(CKt.bad())),
          "Размер %s x %s мм, контур фрезеровкой по файлу %s_Contour.gko." % (fm(bt["size"][0], 2), fm(bt["size"][1], 2), key),
          "Координаты в мм. Начало координат в левом нижнем углу платы, вид со стороны меди (сверху).",
          "Центр платы в файлах X %s, Y %s." % (fm(cx - ox), fm(cy - oy)),
          "", "Медь (номинальные размеры, координаты от центра платы)"]
    L += ["  " + s for s in describe_copper(bt)]
    for rg in ring_gaps(bt):
        L.append("  %s ⌀%s в окне ⌀%s, кольцевой зазор %s мм, центр %s." % (rg["title"].capitalize(), fm(2 * rg["r"]),
                                                                             fm(2 * rg["rw"]), fm(rg["gap"]),
                                                                             pt(rg["x"] - cx, rg["y"] - cy)))
    L += ["  Медь отстоит от контура не меньше чем на %s мм." % fm(bt["res"]["edge_cu"]), "",
          "Отверстия (готовый диаметр, все неметаллизированные, сверлятся по меди)",
          "  %-8s %-24s %-28s %-22s %s" % ("⌀, мм", "назначение", "пайка", "от центра x; y, мм", "в файлах X; Y, мм")]
    for hh in bt["holes"]:
        what = "%s ⌀%s" % (hh["role"], fs(hh["pin_d"]))
        sol = "на медь сверху" if hh["solder"] else "нет, проходит в окне"
        if hh.get("kind") == "screw":                    # как в README основной платы шляпы
            what, sol = "винт М3 стойки", "нет, в окне меди"
        if hh["solder"] and hh["group"] and hh["group"] != bt["main"]:
            t_ = next(g["title"] for g in bt["groups"] if g["name"] == hh["group"])
            sol = "на %s сверху" % ("кольцо" if t_ == "кольцо перемычки" else "островок" if t_ == "островок ввода" else "медь")
        L.append("  %-8s %-24s %-28s %-22s %s" % (fm(hh["d"], 2), what, sol, "%s; %s" % (fm(hh["x"] - cx), fm(hh["y"] - cy)),
                                                 "%s; %s" % (fm(hh["x"] - ox), fm(hh["y"] - oy))))
    cnt = {}
    for hh in bt["holes"]:
        cnt[hh["d"]] = cnt.get(hh["d"], 0) + 1
    L.append("  Всего %d %s: %s" % (len(bt["holes"]), plural(len(bt["holes"]), "отверстие", "отверстия", "отверстий"),
                                    ", ".join("⌀%s %d шт." % (fm(dd, 2), n) for dd, n in sorted(cnt.items()))))
    rr_ = [hh["ring_a"] if hh.get("ring_a") is not None else hh.get("ring") for hh in bt["holes"] if hh["solder"]]
    rr_ = [v for v in rr_ if v is not None]
    rgs = ring_gaps(bt)
    L += ["", "Наименьший зазор в меди %s мм (кольцевые окна). Поясок паяемых отверстий не меньше %s мм." % (
        fm(min(r_["gap"] for r_ in rgs), 2), fm(math.floor(min(rr_) * 100 + 1e-6) / 100, 2) if rr_ else "нет"),
          "Паяемые отверстия сверлятся по меди, вокруг остаётся поясок меди, к нему сверху паяется штырь."]
    cl = [hh["clr_a"] if hh.get("clr_a") is not None else hh["clr"] for hh in bt["holes"] if not hh["solder"]]
    if cl:
        L.append(("Непаяемое отверстие лежит в окне без меди, медь отстоит от его края на %s мм." if len(cl) == 1 else
                  "Непаяемые отверстия лежат в окнах без меди, медь отстоит от их края не меньше чем на %s мм.")
                 % fm(min(cl), 2))
    L.append("Паяльная маска, маркировка и лак над кольцевыми зазорами и в кольце %s мм вокруг них не допускаются." % mask)
    L += ["", "Подрезка"]
    ref = dict(vk="ПАСПОРТ.txt, раздел 6, п. 2", sb="ПАСПОРТ.txt, раздел 5", meas="ПАСПОРТ.txt, раздел 6, п. 4",
               fix="разделу 7 паспорта", fig=TD.FIG_NAME)
    for k, s in enumerate(TD.steps(T, ref, gap_tol=_drw_const("GAP_TOL", 0.03), cu_tol=_drw_const("CU_TOL", 0.03),
                                   stands=ST.on(G["P"])), 1):     # на стойках плата диска снимается со стойками
        L += _wrap(s, indent="  %d) " % k, cont="     ")
    L += ["", "Откуда числа"]
    L += W(TD.origin_txt(T))
    (d / "README.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    # ---------------------------------------------------------------- Проверка_DRC
    today = _now().strftime("%d.%m.%Y %H:%M")
    bad = CKt.bad()
    Lr = ["Проверка платы шляпы под подрезку %s по правилам изготовления (DRC)" % desig,
          "Дата %s. Проверены файлы этой папки, прочитанные обратно, параметры расчётной модели этой платы и её отличие" % today,
          "от основной платы шляпы (папка ..\\P2_HAT). Правила те же, что у плат основного комплекта (..\\Проверка_DRC.txt).",
          "", "Итог: проверок %d, нарушений %d." % (len(CKt.rows), len(bad)), ""]
    if TR["warnings"]:
        Lr += ["Предупреждения"] + ["  " + w for w in TR["warnings"]] + [""]
    Wd = (56, 16, 34, 30)
    for grp, head in ((key, "%s %s, файлы %s_*" % (TR["name"], desig, key)),
                      ("отличие", "Отличие от основной платы шляпы %s (папка ..\\P2_HAT)" % bm["desig"])):
        rows = [r for r in CKt.rows if r["board"] == grp]
        if not rows:
            continue
        Lr.append(head)
        Lr.append("  %-*s %-*s %-*s %-*s %s" % (Wd[0], "правило", Wd[1], "норма", Wd[2], "факт", Wd[3], "где", "итог"))
        for r in rows:
            Lr.append("  %-*s %-*s %-*s %-*s %s" % (Wd[0], r["rule"], Wd[1], r["lim"], Wd[2], r["val"], Wd[3], r["where"],
                                                    "годно" if r["ok"] else "НАРУШЕНИЕ"))
        Lr.append("")
    r = bt["res"]
    Lr += ["Сверка меди с параметрами расчётной модели (площади в мм²)",
           "  %-12s %-16s %-16s %-16s %-14s %s" % ("плата", "по параметрам", "по файлу", "растр файла", "высверлено",
                                                   "откл. фигур, мм"),
           "  %-12s %-16s %-16s %-16s %-14s %s" % (key, fm(r["area_par"], 3) if r["area_par"] is not None else "нет",
                                                   fm(r["area_file"], 3) if r["area_file"] is not None else "нет",
                                                   fm(r["area_rast_file"], 2), fm(r["area_drilled"], 3), fs(r["prim_dev"], 7)),
           ""]
    KC = TR["KC"]
    Lr.append("Перекрёстная проверка в KiCad 10")
    if KC and "error" not in KC and KC.get(bt["key"], {}).get("cmp_glob") is not None:
        rk = KC[bt["key"]]
        nv = len(rk.get("violations", []))
        Lr += _wrap("Плата построена в KiCad 10 по той же геометрии, что и платы основного комплекта (..\\Проверка_DRC.txt). "
                    "DRC %d %s, несоединённых %d. Медь KiCad и пакета различается в %d ячейках 25 мкм (дальше 0,1 мм от края "
                    "меди %d) и в %d ячейках 2,5 мкм у мелких деталей (дальше 6 мкм %d). Отверстий %d, расхождение %s мм. "
                    "Мелкие различия у края меди от замены дуг ломаными в KiCad и скругления углов зон." % (
                        nv, plural(nv, "нарушение", "нарушения", "нарушений"), rk["unconnected"], rk["cmp_glob"][0],
                        rk["cmp_glob"][1], rk["cmp_roi"][0], rk["cmp_roi"][1], rk["drill"][0], fs(rk["drill"][2], 6)))
    else:
        Lr.append("  не выполнена" + (": " + KC["error"] if KC and "error" in KC else " (KiCad 10 не найден)"))
    (d / "Проверка_DRC.txt").write_text("\n".join(Lr) + "\n", encoding="utf-8")


def prim_deviation(b, objs):
    """Наибольшее отклонение центров и радиусов дуг, засветок и углов прямоугольников файла от параметров."""
    dev = 0.0
    flashes = [o for o in objs if o["kind"] == "flash"]
    arcs, lines = [], []
    for o in objs:
        if o["kind"] == "region":
            for c in o["contours"]:
                for sg in c:
                    if sg[0] == "A":
                        r = math.hypot(sg[1][0] - sg[3][0], sg[1][1] - sg[3][1])
                        arcs.append((sg[3][0], sg[3][1], r))
                    else:
                        lines += [sg[1], sg[2]]
    for g in b["groups"]:
        for s in g["add"] + g["cut"]:
            if s["k"] == "circ":
                cand = [(math.hypot(o["x"] - s["x"], o["y"] - s["y"]) + abs(o["ap"][1][0] / 2 - s["r"])) for o in flashes
                        if o["ap"][0] == "C"]
                cand += [math.hypot(x - s["x"], y - s["y"]) + abs(r - s["r"]) for x, y, r in arcs]
                dev = max(dev, min(cand) if cand else 1.0)
            elif s["k"] == "rect":
                for q in ((s["x1"], s["y1"]), (s["x2"], s["y1"]), (s["x2"], s["y2"]), (s["x1"], s["y2"])):
                    cand = [math.hypot(x - q[0], y - q[1]) for x, y in lines]
                    dev = max(dev, min(cand) if cand else 1.0)
            else:
                for q in s["pts"]:
                    cand = [math.hypot(x - q[0], y - q[1]) for x, y in lines]
                    dev = max(dev, min(cand) if cand else 1.0)
    return dev


def dc_nets(G):
    """Цепи по постоянному току: куски меди плат (компоненты растра), связанные штырями и кабелем."""
    parent = {}

    def f(a):
        while parent.setdefault(a, a) != a:
            a = parent[a]
        return a

    def u(a, b):
        parent[f(a)] = f(b)
    names = {}
    for b in G["boards"]:
        for c in b["res"]["components"]:
            node = (b["key"], c["id"])
            f(node)
            grp = None
            for k in c["holes"]:
                if b["holes"][k]["solder"]:
                    grp = b["holes"][k]["group"]
            title = next((g["title"] for g in b["groups"] if g["name"] == grp), "медь")
            names[node] = title + (" нижней платы" if b["idx"] == 0 and title == "земля" else "")
    for p in G["pins"] + ([G["cable"]] if G["cable"] else []):
        nodes = []
        for b in G["boards"]:
            for hh in b["holes"]:
                if hh["pin"] is p and hh["solder"] and hh.get("comp"):
                    nodes.append((b["key"], hh["comp"]))
        for a in nodes[1:]:
            u(nodes[0], a)
        p["nodes"] = nodes
    groups = {}
    for n in names:
        groups.setdefault(f(n), []).append(n)
    nets = []
    lbl = {"кабель": "оплётка кабеля", "штырь питания": "штырь питания (на жиле кабеля)"}
    many = {"перемычка": "перемычки", "штырь диска": "штыри диска", "штырь шляпы": "штыри шляпы", "штырь": "штыри",
            "кольцо перемычки": "кольца перемычек", "островок ввода": "островки ввода"}
    for root, ns in groups.items():
        pins = {}
        for p in G["pins"] + ([G["cable"]] if G["cable"] else []):
            if any(f(n) == root for n in p.get("nodes", [])):
                r = lbl.get(p["role"], p["role"])
                pins[r] = pins.get(r, 0) + 1
        parts = [names[n] for n in sorted(ns)]
        cnt = {}
        for s in parts:
            cnt[s] = cnt.get(s, 0) + 1
        txt = ", ".join(s if k == 1 else "%s (%d шт.)" % (many.get(s, s), k) for s, k in cnt.items())
        nets.append(dict(parts=parts, text=txt[:1].upper() + txt[1:],
                         pins=["%s (%d шт.)" % (many.get(r, r), k) if k > 1 else r for r, k in sorted(pins.items())]))
    nets.sort(key=lambda n: -len(n["parts"]))
    return nets


def write_texts(G, gdir, CK, nets):
    P = G["P"]
    boards = G["boards"]
    today = _now().strftime("%d.%m.%Y %H:%M")
    roles_txt = {"штырь шляпы": "на медь сверху", "перемычка": "на медь сверху", "штырь диска": "на медь сверху",
                 "штырь питания": "на медь сверху", "кабель": "оплётка на медь сверху", "штырь": "на медь сверху"}
    ga = [r_["gap"] for b in boards for r_ in b["res"].get("ring_gaps", [])]
    gmin_all = min(ga or [g["gap"] for b in boards for r in b["res"]["rois"] for g in r["gaps"]] or [float("nan")])
    rings = [hh["ring_a"] if hh.get("ring_a") is not None else hh.get("ring") for b in boards for hh in b["holes"]
             if hh["solder"]]
    rings = [v for v in rings if v is not None]
    # ---------------------------------------------------------------- README каждой платы
    for b in boards:
        cx, cy = b["center"]
        ox, oy = b["origin"]
        L = ["%s %s, 1 шт. на антенну." % (b["name"], b["desig"]),
             "Материал %s." % b["order"],
             "Один слой меди (сверху), фольга 18 мкм, металлизации отверстий нет. Покрытие иммерсионное олово.",
             "Паяльная маска и маркировка не нужны. Класс точности 4 по ГОСТ Р 53429-2009.",
             "Размер %s x %s мм, контур фрезеровкой по файлу %s_Contour.gko." % (fm(b["size"][0], 2), fm(b["size"][1], 2), b["key"]),
             "Координаты в мм. Начало координат в левом нижнем углу платы, вид со стороны меди (сверху).",
             "Центр платы в файлах X %s, Y %s." % (fm(cx - ox), fm(cy - oy)),
             "",
             "Файлы",
             "  %-22s медь верхнего слоя, Gerber RS-274X (X2), формат 4.6" % ("%s_Top.gtl" % b["key"]),
             "  %-22s контур платы (фрезеровка)" % ("%s_Contour.gko" % b["key"]),
             "  %-22s отверстия, все неметаллизированные, Excellon" % ("%s_NPTH.drl" % b["key"]),
             "",
             "Медь (номинальные размеры, координаты от центра платы)"]
        L += ["  " + s for s in describe_copper(b)]
        for rg in ring_gaps(b):
            L.append("  %s ⌀%s в окне ⌀%s, кольцевой зазор %s мм, центр %s." % (rg["title"].capitalize(), fm(2 * rg["r"]),
                                                                                 fm(2 * rg["rw"]), fm(rg["gap"]),
                                                                                 pt(rg["x"] - cx, rg["y"] - cy)))
        L += ["  Медь отстоит от контура не меньше чем на %s мм." % fm(b["res"]["edge_cu"]), "",
              "Отверстия (готовый диаметр, все неметаллизированные, сверлятся по меди)",
              "  %-8s %-24s %-28s %-22s %s" % ("⌀, мм", "назначение", "пайка", "от центра x; y, мм", "в файлах X; Y, мм")]
        for hh in b["holes"]:
            what = "%s ⌀%s" % (hh["role"], fs(hh["pin_d"])) if hh["role"] != "кабель" else \
                "кабель ⌀%s (%s)" % (fs(hh["pin_d"]), CABLE["name"])
            sol = roles_txt.get(hh["role"], "на медь сверху") if hh["solder"] else "нет, проходит в окне"
            if hh.get("kind") == "screw":
                what = "винт М3 стойки"
                inwin = any(any(in_shape(s, np.array([hh["x"]]), np.array([hh["y"]]))[0] for s in g["add"])
                            for g in b["groups"])
                sol = "нет, в окне меди" if inwin else "нет, меди рядом нет"
            if hh["solder"] and hh["group"] and hh["group"] != b["main"]:
                t = next(g["title"] for g in b["groups"] if g["name"] == hh["group"])
                sol = "на %s сверху" % ("кольцо" if t == "кольцо перемычки" else "островок" if t == "островок ввода" else "медь")
            L.append("  %-8s %-24s %-28s %-22s %s" % (fm(hh["d"], 2), what, sol, "%s; %s" % (fm(hh["x"] - cx), fm(hh["y"] - cy)),
                                                     "%s; %s" % (fm(hh["x"] - ox), fm(hh["y"] - oy))))
        cnt = {}
        for hh in b["holes"]:
            cnt[hh["d"]] = cnt.get(hh["d"], 0) + 1
        L.append("  Всего %d %s: %s" % (len(b["holes"]), plural(len(b["holes"]), "отверстие", "отверстия", "отверстий"),
                                        ", ".join("⌀%s %d шт." % (fm(d, 2), n) for d, n in sorted(cnt.items()))))
        rg = ring_gaps(b)
        rr = [hh["ring_a"] if hh.get("ring_a") is not None else hh.get("ring") for hh in b["holes"] if hh["solder"]]
        rr = [v for v in rr if v is not None]
        L.append("")
        if rg:
            L.append("Наименьший зазор в меди %s мм (кольцевые окна). Поясок паяемых отверстий не меньше %s мм."
                     % (fm(min(r_["gap"] for r_ in rg), 2), fm(math.floor(min(rr) * 100 + 1e-6) / 100, 2) if rr else "нет"))
        elif rr:
            L.append("Зазоров в меди нет, паяемые отверстия в сплошной меди (до края меди не меньше %s мм)."
                     % fm(math.floor(min(rr) * 100 + 1e-6) / 100, 2))
        L.append("Паяемые отверстия сверлятся по меди, вокруг остаётся поясок меди, к нему сверху паяется штырь.")
        # непаяемые отверстия в окнах меди (отверстия под винты вне меди описаны ниже отдельным абзацем)
        ns_ = [hh for hh in b["holes"] if not hh["solder"] and not (
            hh.get("kind") == "screw" and not any(any(in_shape(s, np.array([hh["x"]]), np.array([hh["y"]]))[0]
                                                      for s in g["add"]) for g in b["groups"]))]
        if ns_:
            cl = [hh["clr_a"] if hh.get("clr_a") is not None else hh["clr"] for hh in ns_]
            L.append(("Непаяемое отверстие лежит в окне без меди, медь отстоит от его края на %s мм." if len(ns_) == 1
                      else "Непаяемые отверстия лежат в окнах без меди, медь отстоит от их края не меньше чем на %s мм.")
                     % fm(min(cl), 2))
        scr = [hh for hh in b["holes"] if hh.get("kind") == "screw"]
        if scr:                                        # исполнение на стойках: отверстия под винты М3 стоек
            cw_ = G.get("cu_win") or {}
            ah = ST.hat_copper_area(P)
            inwin = any(hh_["clr_a"] is not None and hh_["clr_a"] < 1.0 for hh_ in scr)
            L += [""] + _wrap(
                "Отверстия ⌀%s под винты М3 покупных стоек (%d шт.) неметаллизированные, не паяются. %s" % (
                    fs(ST.DRILL, 2), len(scr),
                    ("Медь шляпы отступает от их края на %s мм (у Резонита отступ меди от неметаллизированного "
                     "отверстия не меньше 0,2 мм): окно в меди ⌀%s, в расчётной модели окно ⌀%s. Меди шляпы меньше на "
                     "%s мм² (%s %% от %s мм²), окна в углах платы под головками винтов. Это мелочь, расчётом не "
                     "проверялось." % (fs(ST.CLR_NPTH, 2), fs(cw_.get("d_cu") or 0, 3), fs(cw_.get("d_model") or 0, 3),
                                       fs(cw_.get("area") or 0, 1),
                                       fs(100.0 * (cw_.get("area") or 0) / ah, 2) if ah else "-",
                                       fs(ah, 0) if ah else "-"))
                    if inwin else "Меди рядом с ними нет."), indent="", cont="")
        if b["idx"] == 0:
            L.append("Нижняя сторона платы ложится на грань ящика через прокладку из полиимидной плёнки %s мм, на ней "
                     "не должно быть" % fs(film_t(P, G), 2))
            L.append("меди, маркировки, припоя и выступающих концов штырей.")
            if G.get("film"):
                L.append("Плата приклеивается к прокладке или прижимается к ней без воздушной прослойки (сборочный "
                         "чертёж), в расчёте")
                L.append("плата и прокладка одним слоем %s мм (02_CST)." % fs(G["film"]["t_eq"], 2))
        elif ring_gaps(b):
            L.append("Паяльная маска, маркировка и лак над кольцевыми зазорами и в кольце %s мм вокруг них не "
                     "допускаются." % fs(_drw_const("MASK_KEEP", 1.0), 2))
        TR = G.get("trim")
        if TR and b["key"] == TR["main"]["key"]:
            rt = TR["T"]["rt"][0]
            L += ["", "Исполнение платы шляпы под подрезку %s (кольца перемычек ⌀%s в окнах ⌀%s, для макетной партии) "
                      "лежит в папке ..\\%s." % (TR["desig"], fs(2 * rt["r"], 3), fs(2 * rt["rw"], 3), TD.TRIM_DIR)]
        (gdir / b["key"] / "README.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    # ---------------------------------------------------------------- ЗАКАЗ_README
    L = ["Антенна B8 (880-960 МГц) + B3 (1710-1880 МГц) для верхней грани металлического ящика.",
         "Три односторонние печатные платы FR4, медь только на верхней стороне, все отверстия без металлизации.",
         "Файлы фотошаблонов Gerber RS-274X (X2, формат 4.6, мм), файлы сверловки Excellon (мм).",
         "Начало координат каждой платы в левом нижнем углу, вид со стороны меди (сверху).",
         "",
         "Состав заказа на одну антенну (каждая плата в своей папке)"]
    TR = G.get("trim")
    for b in boards:
        s_ = fr4_series(b["t"])
        L.append("  %-12s %-25s %-19s %s x %s мм, %s, 1 шт." % (b["key"], b["name"], b["desig"], fm(b["size"][0], 2),
                                                              fm(b["size"][1], 2), ("FR4 %s мм с фольгой" % fs(s_["total"]))
                                                              if s_ else "FR4, диэлектрик %s мм" % fs(b["t"])))
    if TR:
        bt = TR["board"]
        s_ = fr4_series(bt["t"])
        L += ["Для макетной партии дополнительно (папка %s, ставится вместо %s у антенн, собираемых с подрезкой)" % (
            TD.TRIM_DIR, TR["main"]["key"]),
              "  %-12s %-25s %-19s %s x %s мм, %s, по числу таких антенн" % (
                  TD.TRIM_KEY, TR["name"], TR["desig"], fm(bt["size"][0], 2), fm(bt["size"][1], 2),
                  ("FR4 %s мм с фольгой" % fs(s_["total"])) if s_ else "FR4, диэлектрик %s мм" % fs(bt["t"]))]
    L += ["",
          "Параметры заказа для всех плат"]
    for b in boards:
        L.append("  %s: %s." % (b["key"], b["order"]))
    L += ["  Фольга 18 мкм, один слой меди сверху, гальваническая металлизация не нужна.",
          "  Все платы заказа из одной партии материала.",
          "  Класс точности 4 по ГОСТ Р 53429-2009 (проводник и зазор от 0,15 мм).",
          "  Покрытие иммерсионное олово (не горячее лужение).",
          "  Паяльная маска и маркировка не нужны.",
          "  Все отверстия неметаллизированные (файлы *_NPTH.drl), сверлятся по меди.",
          *(["  Отверстия ⌀%s под винты стоек (%s) не паяются, медь вокруг них отступает от края отверстия на %s мм." % (
              fs(ST.DRILL, 2), ", ".join(b["key"] for b in boards if any(h.get("kind") == "screw" for h in b["holes"])),
              fs(ST.CLR_NPTH, 2))] if G.get("st") else []),
          "  Контур фрезеровкой по файлам *_Contour.gko.",
          "  Коробление (плоскостность) не более 0,5 %.",
          "",
          "Размеры меди в файлах номинальные (готовые), компенсацию подтрава вводит завод.",
          "Кольцевые зазоры %s мм вокруг колец перемычек (плата шляпы) и вокруг островка ввода (плата диска) задают" % fm(round(gmin_all, 2), 2),
          "ёмкости настройки антенны. Допуск ширины зазора %s мм, диаметров колец и островка %s мм (класс 4, по" % (
              gap_tol_txt(), cu_tol_txt()),
          "чертежам плат), ширина зазоров контролируется на каждой плате, перемычки меди в них недопустимы. В файлах",
          "фотошаблонов кольца и островок помечены атрибутом X2 (AperFunction OtherPad ... KeepExact). Маска,",
          "маркировка и лак над кольцевыми зазорами и в кольце %s мм вокруг них не допускаются (меняют ёмкости)." % (
              fs(_drw_const("MASK_KEEP", 1.0), 2)),
          "Наименьший зазор в меди %s мм, наименьший поясок паяемого отверстия %s мм, отверстия ⌀%s-%s мм."
          % (fm(round(gmin_all, 2), 2), fm(math.floor(min(rings) * 100 + 1e-6) / 100, 2) if rings else "нет",
             fm(min(hh["d"] for b in boards for hh in b["holes"]), 1), fm(max(hh["d"] for b in boards for hh in b["holes"]), 1)),
          "Толщина диэлектрика плат шляпы и диска и ε FR4 влияют на настройку, их фактические значения партии нужны",
          "для входного контроля (допуски в ПАСПОРТ.txt).",
          "Нижняя плата ставится на грань ящика через прокладку из полиимидной плёнки %s мм (отдельная деталь по" % fs(film_t(P, G), 2),
          "сборочному чертежу, в заказ плат не входит), поэтому на её нижней стороне не должно быть меди и маркировки.",
          "",
          "Проверка файлов по правилам и сверка с расчётной моделью: Проверка_DRC.txt. Вид плат по файлам: preview.png."]
    if TR:
        rt, rn = TR["T"]["rt"][0], TR["T"]["rn"][0]
        L += [""] + _wrap("%s %s в папке %s: исполнение платы шляпы для подрезки по измерению K_стU, кольца перемычек "
                          "⌀%s в окнах ⌀%s вместо ⌀%s в окнах ⌀%s, остальное как у %s. Заказывать отдельной позицией с "
                          "пометкой «плата шляпы под подрезку», файлы %s_* (в их заголовке обозначение исполнения). "
                          "Подробности и порядок подрезки в его README.txt, проверка по правилам в его Проверка_DRC.txt "
                          "(%s)." % (TR["name"], TR["desig"], TD.TRIM_DIR, fs(2 * rt["r"], 3), fs(2 * rt["rw"], 3),
                                     fs(2 * rn["r"], 3), fs(2 * rn["rw"], 3), TR["main"]["key"], TD.TRIM_KEY,
                                     "нарушений нет" if not TR["CK"].bad() else "нарушений %d" % len(TR["CK"].bad())),
                          indent="", cont="")
    (gdir / "ЗАКАЗ_README.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    # ---------------------------------------------------------------- Проверка_DRC
    bad = CK.bad()
    L = ["Проверка печатных плат антенны B8 + B3 на грани ящика (DRC)",
         "Дата %s. Проверены файлы этой папки, прочитанные обратно, и параметры расчётной модели." % today,
         "",
         "Итог: проверок %d, нарушений %d." % (len(CK.rows), len(bad)), ""]
    if G["warnings"]:
        L.append("Предупреждения")
        L += ["  " + w for w in G["warnings"]]
        L.append("")
    L += ["Правила",
          "  проводник не уже %s мм и зазор не уже %s мм (4 класс ГОСТ Р 53429, фольга 18 мкм);" % (fs(RULE["w_min"], 2), fs(RULE["s_min"], 2)),
          "  кольцевое окно у колец перемычек и островка ввода не уже %s мм;" % fs(RULE["win_min"], 2),
          "  отверстие под штырь ⌀ + %s мм (вверх до шага сверла %s мм), все отверстия неметаллизированные;" % (fs(RULE["d_add"], 2), fs(RULE["drill_step"], 2)),
          "  поясок паяемого отверстия не уже %s мм (площадка не меньше ⌀ штыря + %s мм);" % (fs(RULE["ring_min"], 2), fs(RULE["pad_add"], 2)),
          "  медь отстоит от непаяемого отверстия не меньше чем на %s мм, от штыря в окне не меньше чем на %s мм;" % (fs(RULE["clr_hole"], 2), fs(RULE["clr_pin"], 2)),
          "  медь до контура не меньше %s мм, отверстие не меньше ⌀%s мм, между краями отверстий не меньше %s мм," % (fs(RULE["edge_cu"], 2), fs(RULE["hole_min"], 2), fs(RULE["hole_gap"], 2)),
          "  край отверстия до контура не меньше %s мм, плата не больше %s x %s мм;" % (fs(RULE["hole_edge"], 2), fs(RULE["board_max"]), fs(RULE["board_max"])),
          "  медь только сверху, штыри только сквозь отверстия с пайкой сверху, нет плавающей меди, повороты дорожек не круче 45°.",
          "Медь в окрестностях мелких деталей проверена растром %s мкм (раскрытие кругом диаметром нормы для ширины" % fs(H_ROI * 1000, 1),
          "проводника и зазора, расстояния до соседней меди), вся плата растром %s мкм (совпадение с параметрами, куски меди)." % fs(H_GLOB * 1000, 1),
          ""]
    W = (50, 16, 30, 34)
    for b in boards + [None]:
        key = b["key"] if b else "все"
        rows = [r for r in CK.rows if r["board"] == key]
        if not rows:
            continue
        L.append("%s %s, папка %s" % (b["name"], b["desig"], b["key"]) if b else "Сборка в целом")
        L.append("  %-*s %-*s %-*s %-*s %s" % (W[0], "правило", W[1], "норма", W[2], "факт", W[3], "где", "итог"))
        for r in rows:
            L.append("  %-*s %-*s %-*s %-*s %s" % (W[0], r["rule"], W[1], r["lim"], W[2], r["val"], W[3], r["where"],
                                                   "годно" if r["ok"] else "НАРУШЕНИЕ"))
        L.append("")
    # сверка с моделью
    L.append("Сверка меди с параметрами расчётной модели (площади в мм²)")
    L.append("  %-9s %-16s %-16s %-16s %-14s %s" % ("плата", "по параметрам", "по файлу", "растр файла", "высверлено",
                                                    "откл. фигур, мм"))
    for b in boards:
        r = b["res"]
        L.append("  %-9s %-16s %-16s %-16s %-14s %s" % (b["key"], fm(r["area_par"], 3) if r["area_par"] is not None else "нет",
                                                        fm(r["area_file"], 3) if r["area_file"] is not None else "нет",
                                                        fm(r["area_rast_file"], 2), fm(r["area_drilled"], 3), fs(r["prim_dev"], 7)))
    L.append("  По параметрам: точная площадь фигур меди из расчёта. По файлу: площадь объектов Gerber, прочитанных обратно.")
    L.append("  Высверлено: медь, снятая паяемыми отверстиями (в модели штыри входят в медь без отверстий, отличие")
    L.append("  в пределах объёма припоя).")
    L.append("")
    KC = G.get("kicad")
    L.append("Перекрёстная проверка в KiCad 10")
    if KC and "error" not in KC:
        L += ["  Те же платы построены в KiCad 10 (pcbnew) по той же геометрии: медь зонами с вырезами, кольца и островок",
              "  площадками своих цепей, все отверстия неметаллизированными площадками. Зоны залиты kicad-cli, DRC с правилами",
              "  выше (зазор 0,15, окно между цепями %s, медь до края %s, отступ меди от отверстия %s, между отверстиями %s,"
              % (fs(RULE["win_min"], 2), fs(RULE["edge_cu"], 2), fs(RULE["clr_hole"], 2), fs(RULE["hole_gap"], 2)),
              "  проводник %s). Поясок неметаллизированных площадок KiCad не проверяет, он проверен выше." % fs(RULE["w_min"], 2),
              "  Фотошаблоны и сверловка, выгруженные KiCad, сравнены с файлами пакета растром."]
        for b in boards:
            r = KC.get(b["key"], {})
            if r.get("cmp_glob") is None:
                L.append("  %s: выгрузки KiCad нет." % b["key"])
                continue
            nv = len(r.get("violations", []))
            L += _wrap("%s: DRC %d %s, несоединённых %d. Медь KiCad и пакета различается в %d ячейках 25 мкм (дальше 0,1 мм "
                       "от края меди %d) и в %d ячейках 2,5 мкм у мелких деталей (дальше 6 мкм %d). Отверстий %d, расхождение %s мм."
                       % (b["key"], nv, plural(nv, "нарушение", "нарушения", "нарушений"), r["unconnected"], r["cmp_glob"][0],
                          r["cmp_glob"][1], r["cmp_roi"][0], r["cmp_roi"][1], r["drill"][0], fs(r["drill"][2], 6)))
        L.append("  Мелкие различия у края меди от замены дуг ломаными в KiCad и скругления углов зон радиусом 0,075 мм.")
    else:
        L.append("  не выполнена" + (": " + KC["error"] if KC and "error" in KC else " (KiCad 10 не найден)"))
    L.append("")
    L.append("Электрические цепи по постоянному току (прозвонка собранной антенны)")
    for i, n in enumerate(nets):
        L += _wrap("Цепь %d. %s. Связывают их %s." % (i + 1, n["text"], ", ".join(n["pins"])) if len(n["parts"]) > 1 else
                   "Цепь %d. %s, к нему паяется %s." % (i + 1, n["text"], ", ".join(n["pins"]) or "ничего"))
    L.append("  Штырь питания разомкнут с землёй по постоянному току, кольца перемычек замкнуты на землю.")
    (gdir / "Проверка_DRC.txt").write_text("\n".join(L) + "\n", encoding="utf-8")


def render_all(G, gdir, work, parsed, log):
    boards = G["boards"]
    # preview: верхний ряд платы целиком, нижний середина ±11 мм (как topo)
    fig, axs = plt.subplots(2, len(boards), figsize=(5.6 * len(boards), 11.0))
    axs = np.atleast_2d(axs)
    for i, b in enumerate(boards):
        objs, olf, hf = parsed[b["key"]]
        x1, x2, y1, y2 = bbox(b["outline"])
        m = 3.0
        render_view(axs[0, i], b, objs, hf, (x1 - m, x2 + m, y1 - m, y2 + m), H_GLOB * 2,
                    "%s %s\n%s, %s x %s мм" % (b["key"], b["desig"], b["name"].lower(), fs(b["size"][0], 2), fs(b["size"][1], 2)),
                    olf=olf)
        cx, cy = b["center"]
        render_view(axs[1, i], b, objs, hf, (cx - 11, cx + 11, cy - 11, cy + 11), H_ZOOM, "середина, ±11 мм", olf=olf)
    fig.suptitle("Файлы Gerber и сверловки, прочитанные обратно. Медь оранжевая, FR4 зелёный, отверстия белые, контур чёрный.\n"
                 "Синие линии: контуры меди по параметрам расчёта (сплошные медь, пунктир окна). Вид сверху, координаты модели.",
                 fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(gdir / "preview.png", dpi=110)
    plt.close(fig)
    # подробные листы для проверки глазами
    for b in boards:
        objs, olf, hf = parsed[b["key"]]
        zb = zoom_boxes(b)
        n = 1 + len(zb)
        cols = 3
        rows = int(math.ceil(n / cols))
        fig, axs = plt.subplots(rows, cols, figsize=(6.0 * cols, 5.8 * rows))
        axs = np.atleast_1d(axs).ravel()
        x1, x2, y1, y2 = bbox(b["outline"])
        render_view(axs[0], b, objs, hf, (x1 - 2, x2 + 2, y1 - 2, y2 + 2), H_GLOB * 2, "%s целиком" % b["key"], olf=olf)
        for k, (a1, a2, c1, c2, t) in enumerate(zb):
            h = max(0.002, min(H_ZOOM, (a2 - a1) / 1500))
            render_view(axs[k + 1], b, objs, hf, (a1, a2, c1, c2), h, t, olf=olf)
        for ax in axs[n:]:
            ax.axis("off")
        fig.suptitle("%s %s: медь и отверстия по файлам, синие линии по параметрам" % (b["name"], b["desig"]), fontsize=11)
        fig.tight_layout(rect=(0, 0, 1, 0.96))
        fig.savefig(work / ("%s_слой.png" % b["key"]), dpi=100)
        plt.close(fig)
        log("рисунок %s" % (work / ("%s_слой.png" % b["key"])))


# ====================================================================== перекрёстная проверка в KiCad
KICAD_BIN = Path(r"C:\Program Files\KiCad\10.0\bin")


def _kicad_pro(path):
    d = {"meta": {"filename": path.name, "version": 3}, "board": {"design_settings": {
        "rules": {"min_clearance": RULE["s_min"], "min_connection": RULE["w_min"], "min_track_width": RULE["w_min"],
                  "min_copper_edge_clearance": RULE["edge_cu"], "min_hole_clearance": RULE["clr_hole"],
                  "min_hole_to_hole": RULE["hole_gap"], "min_through_hole_diameter": RULE["hole_min"],
                  "min_via_annular_width": RULE["ring_min"], "min_via_diameter": 0.6, "min_silk_clearance": 0.0},
        "rule_severities": {"missing_courtyard": "ignore", "lib_footprint_issues": "ignore", "lib_footprint_mismatch": "ignore",
                            "footprint_type_mismatch": "ignore", "footprint_symbol_mismatch": "ignore",
                            "missing_footprint": "ignore", "extra_footprint": "ignore", "net_conflict": "ignore",
                            "silk_edge_clearance": "ignore", "silk_overlap": "ignore", "silk_over_copper": "ignore",
                            "npth_inside_courtyard": "ignore", "pth_inside_courtyard": "ignore",
                            "isolated_copper": "error", "copper_sliver": "error", "starved_thermal": "error",
                            "copper_edge_clearance": "error", "clearance": "error", "hole_clearance": "error",
                            "annular_width": "error", "hole_to_hole": "error", "drill_out_of_range": "error",
                            "unconnected_items": "error", "connection_width": "error"}}},
        "net_settings": {"classes": [{"name": "Default", "clearance": RULE["s_min"], "track_width": 0.25,
                                      "via_diameter": 0.6, "via_drill": 0.3}]}, "sheets": []}
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")


def _kicad_dru(path):
    path.write_text('(version 1)\n'
                    '(rule "okno_kolec"\n  (constraint clearance (min %smm)))\n'
                    '(rule "poyasok"\n  (constraint annular_width (min %smm)))\n'
                    % (("%.3f" % RULE["win_min"]), ("%.3f" % RULE["ring_min"])), encoding="ascii")


def kicad_check(G, work, parsed, log):
    """Платы в KiCad по pcb_geom.json, DRC kicad-cli, сравнение фотошаблонов и сверловки KiCad с файлами пакета."""
    import os
    import subprocess
    py, cli = KICAD_BIN / "python.exe", KICAD_BIN / "kicad-cli.exe"
    if not (py.exists() and cli.exists()):
        log("KiCad 10 не найден, перекрёстная проверка пропущена")
        return None
    kd = work / "kicad"
    if kd.exists():
        shutil.rmtree(kd)
    kd.mkdir(parents=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([str(py), "-I", str(PKG / "kicad_xcheck.py"), str(work / "pcb_geom.json"), str(kd)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    log("KiCad: " + (r.stdout.strip().replace("\n", "; ") or r.stderr.strip()[-300:]))
    if r.returncode != 0:
        return dict(error="построение плат в KiCad: " + r.stderr.strip()[-300:])
    out = {}
    for b in G["boards"]:
        key = b["key"]
        pcb = kd / ("%s.kicad_pcb" % key)
        _kicad_pro(kd / ("%s.kicad_pro" % key))
        _kicad_dru(kd / ("%s.kicad_dru" % key))
        drc = kd / ("%s_drc.json" % key)
        rr = subprocess.run([str(cli), "pcb", "drc", "--refill-zones", "--save-board", "--severity-all", "--format", "json",
                             "-o", str(drc), str(pcb)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        gd = kd / key
        gd.mkdir()
        subprocess.run([str(cli), "pcb", "export", "gerbers", "--layers", "F.Cu,Edge.Cuts", "-o", str(gd) + "\\", str(pcb)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
        subprocess.run([str(cli), "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
                        "--excellon-units", "mm", "-o", str(gd) + "\\", str(pcb)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
        res = dict(drc_ok=drc.exists())
        if drc.exists():
            d = json.load(open(drc, encoding="utf-8"))
            v = d.get("violations", [])
            res["violations"] = [(x["severity"], x["type"], x["description"]) for x in v]
            res["unconnected"] = len(d.get("unconnected_items", []))
        else:
            res["violations"], res["unconnected"] = [("error", "drc", rr.stdout[-200:] + rr.stderr[-200:])], -1
        fcu = list(gd.glob("*F_Cu.gtl"))
        npth = list(gd.glob("*NPTH.drl"))
        pth = list(gd.glob("*-PTH.drl"))
        if not fcu:
            res["cmp"] = None
            out[key] = res
            continue
        ko = parse_gerber(fcu[0], (0.0, 0.0))
        mine = parsed[key][0]
        x1, x2, y1, y2 = bbox(b["outline"])
        gr = make_grid(x1, x2, y1, y2, H_GLOB)
        A, B = raster_objs(mine, gr), raster_objs(ko, gr)
        xr = A ^ B
        far = 0
        if xr.any():
            db = np.where(A, edt(A), edt(~A))
            far = int((xr & (db > 0.1 / H_GLOB)).sum())
        res["cmp_glob"] = (int(xr.sum()), far)
        fine_n, fine_far = 0, 0
        for roi in b["res"]["rois"]:
            bx1, bx2, by1, by2 = roi["box"]
            g2 = make_grid(bx1, bx2, by1, by2, H_ROI)
            A2, B2 = raster_objs(mine, g2), raster_objs(ko, g2)
            x2_ = A2 ^ B2
            if x2_.any():
                db2 = np.where(A2, edt(A2), edt(~A2))
                fine_far += int((x2_ & (db2 > 0.006 / H_ROI)).sum())
                fine_n += int(x2_.sum())
        res["cmp_roi"] = (fine_n, fine_far)
        kh = []
        for f in npth:
            kh += parse_drill(f)[0]
        mh = parsed[key][2]
        dev, ddev = 0.0, 0.0
        for e in mh:
            q = min(kh, key=lambda q: math.hypot(q["x"] - e["x"], q["y"] - e["y"])) if kh else None
            if q is None:
                dev = float("inf")
                break
            dev = max(dev, math.hypot(q["x"] - e["x"], q["y"] - e["y"]))
            ddev = max(ddev, abs(q["d"] - e["d"]))
        res["drill"] = (len(kh), len(mh), dev, ddev, sum(len(parse_drill(f)[0]) for f in pth))
        log("KiCad %s: DRC %d нарушений, %d несоединённых; фотошаблон KiCad против пакета: %d ячеек разницы (дальше 0,1 мм %d), "
            "у мелких деталей %d (дальше 6 мкм %d); сверловка %d/%d отв., сдвиг %s"
            % (key, len(res["violations"]), res["unconnected"], res["cmp_glob"][0], far, fine_n, fine_far, len(kh), len(mh),
               fs(dev, 6)))
        out[key] = res
    return out


def geom_json(G, nets):
    P = G["P"]
    zt = G["z_top"]
    out = dict(tag=G["tag"], made=_now().isoformat(), z_top=zt, t_cu_model=G["t_cu"], g_air=float(P["g_air"]),
               film={k: v for k, v in (G.get("film") or {}).items() if k != "problems"} or None,
               note="x, y от центра грани ящика (модель); z от грани ящика; file_origin: начало координат файлов платы "
                    "(левый нижний угол) в координатах модели", boards=[], pins=[], nets=nets, errors=G["errors"],
               warnings=G["warnings"])
    for b in G["boards"]:
        out["boards"].append(board_entry(G, b))
    for p in G["pins"]:
        bs = [G["boards"][pb["board"]] for pb in p["boards"]]
        z_lo = zt + (min(b["z0"] for b in bs) if bs else p["h1"])
        z_hi = zt + max(b["z1"] for b in bs) if bs else zt + p["h2"]
        out["pins"].append(dict(role=p["role"], x=p["x"], y=p["y"], d=p["d"], h1=p["h1"], h2=p["h2"],
                                z_model_abs=[zt + p["h1"], zt + p["h2"]],
                                z_through_abs=[z_lo if p["kind"] != "feed" else zt + p["h1"], z_hi],
                                boards=[dict(key=G["boards"][pb["board"]]["key"], how=pb["how"], contact=pb.get("contact"),
                                             group=pb.get("group")) for pb in p["boards"]]))
    if G["cable"]:
        c = G["cable"]
        out["cable"] = dict(x=c["x"], y=c["y"], d=c["d"], name=CABLE["name"], hole=drill_d(c["d"]),
                            r_co_model=c["r_model"], in_face_hole=c["in_face_hole"])
    return out


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    tag_, out_ = sys.argv[1], sys.argv[2]
    yp_ = next((a.split("=", 1)[1] for a in sys.argv[3:] if a.startswith("--yield=")), None)
    lines = []

    def _log(s):
        print(s, flush=True)
        lines.append(s)
    G_, CK_ = build(tag_, out_, _log, yield_path=yp_)
    (PKG / "work" / tag_ / "pcb" / "журнал.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    sys.exit(1 if (CK_.bad() or G_["errors"]) else 0)
