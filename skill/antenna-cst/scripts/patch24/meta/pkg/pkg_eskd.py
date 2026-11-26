# -*- coding: utf-8 -*-
r"""Чертежи ЕСКД набора плат метаповерхностей к изготовленному патчу МГТУ.464656.281 (лабораторная работа,
семейство ms_lab, номера 541-559 по C:\WORK\gostlib\ПРАВИЛА_КД.md).

  pkg_eskd.py <kit.json> <папка вывода> [--dpi 110] [--report отчёт.json] [--log журнал.txt] [--final | --draft]

kit.json: {"items": [{"key": "МП-1", "title": "широкополосная", "tag": "c4_c3_t08", "designation": "МГТУ.758754.541",
                      "execution": "", "params": {...}}, ...], "assembly": "МГТУ.464656.544 (необяз.)"}
Первая плата набора задаёт основное исполнение (execution пустое), остальные исполнения -01, -02...
params как в runs/<tag>/metrics.json (полный словарь или только МП); полный набор как в mslib.run_ms:
PL.DEFAULT + BASE + MS_DEFAULT + params, параметры патча всегда из final_air.json.

МП из двух или трёх плат (params["low"] нижняя плата, params["top2"] третья плата над основной, mslib.sub_params): у
каждой платы своё обозначение (designation_low, designation_top у основной, designation_top2) и свой чертёж, папки
фотошаблонов 01_Gerber_Rezonit\<ключ>_нижняя, <ключ>_верхняя, у трёх плат ещё <ключ>_средняя (основная плата). На
сборочном чертеже все платы, ярус втулок под каждой платой и один крепёж через все платы. Имена плат по месту в пакете
(pkg_mpdata.board_names): нижняя, средняя, верхняя.

Геометрия колец только из mslib.ring_polys (как в ms_gerber.py), отверстия и ключ как в ms_gerber.py: 4 отв. ⌀2,7 в
(±23,5; ±23,5), ключ ⌀1,6 в (0; 23,5), если медь не ближе 1,5 мм к его оси. Рисунку колец без симметрии поворота на
90° и без ключа нужна метка ориентации краской на стороне 1 (find_mark ищет место); симметричному рисунку метка и
пункт ТТ об ориентации не нужны. Поддержаны ccut, cscale (в том числе больше 1), hcut, cm, amy/pmy, любой rot.
Фотошаблоны в ТТ: папка 01_Gerber_Rezonit\<ключ МП> (у двухслойной <ключ>_нижняя, <ключ>_верхняя; решение 6, поле
gerber_dir не используется).
Крепление МП (решение 1) берётся из pkg_mpdata.mount_info, как в паспорте и наглядном листе: гладкие полиамидные
втулки ⌀5/⌀2,7 ярусами (под плату или нижнюю плату, между платами) на угловые отверстия платы патча над стойками
М2,5×5 (вместо верхних винтов антенны), на стойку один полиамидный винт М2,5 через платы МП, втулки и плату патча или,
если винта нужной длины нет в продаже, шпилька М2,5 из полиамидного резьбового прутка с гайкой сверху. Крепёж по
правилу mount["rule"]; укорачиваемый винт с допуском ±0,1 мм (pkg_mpdata.TRIM_TOL), шпилька ±0,5 мм и 4 оборота в
стойку; в ТТ ввинчивание 1,5...2,3 мм (нижний винт антенны занимает в стойке 5 мм нижние 2,5 мм). Ярус меньше 0,5 мм
без втулок. Номера позиций и наименования таблицы состава из pkg_mpdata.parts_list (одни с паспортом и наглядным
листом).

Листы (A3, ГОСТ 2.104 ф.1/2а через C:\WORK\gostlib\eskd.py):
  01 <сборка>СБ «Антенна с метаповерхностью. Сборочный чертёж». Лист 1: основное исполнение (вид спереди, вид сверху,
     у МП из нескольких плат ещё виды А (и Б) на платы под верхней с надписью «Поз. ... не показаны»), таблица состава
     с количеством на каждое исполнение (ГОСТ 2.113, детали по возрастанию обозначений), таблица исполнений (платы,
     втулки, винты, h1, h2, h, H*), ТТ. Листы 2... (форма 2а): остальные исполнения. Если таблица состава, таблица
     исполнений и ТТ на лист 1 не помещаются (много позиций), таблицы выносятся на отдельный последний лист СБ (форма
     2а), на листе 1 остаются виды и ТТ. Переменные размеры на видах буквами h1, h2 (зазоры между платой патча и
     платами под верхней, снизу вверх), h (зазор под верхней или единственной платой), их обеспечивают подбором втулок
     (пункт ТТ), и справочный H* (габаритная высота от торца соединителя SMA до головок винтов), значения в таблице
     исполнений. ТТ одной колонкой над основной надписью (шаг строк по месту, не меньше 4,4 мм).
  02... чертёж каждой платы МП (у двухслойной МП две, по возрастанию обозначений): контур с допуском, толщина
     справочно, 4 отв. и ключ с позиционным допуском рамкой и базами А, Б, рисунок колец целиком (медь штрихуется,
     выноски не параллельны штриховке и не проходят у вершин контура), выносной элемент В, шаги (регулярная решётка)
     или таблица колец, таблица отверстий, ТТ. Знака шероховатости нет (как у плат патча 758754.281/.282 и всех плат
     пакетов, обоснование в README.txt).
Выход в папку вывода: <NN>_<обозначение>_<имя>.dxf и .png каждого листа, Чертежи_ЕСКД_<сборка>.pdf и README.txt без
служебных сведений. Служебный отчёт JSON (--report) и журнал (--log) пишутся только вне папки вывода.
Ошибки (код выхода 2): нарушение HOLE_KEEP, check_geom, нет места под ключ и метку, обозначение (формат, 6-я цифра
по ширине, у двухслойной МП нет обозначений плат), толщина FR4 не из ряда изготовителя, исполнения, ms_shape = 1,
ms_side = -1, ошибки mount_info, номер отверстия без места, наезды (check() или точная проверка не пусты). Точная
проверка: линии через надписи (у наклонных надписей по их повёрнутой рамке), надписи между собой, выноски вдоль
штриховки, пересечения выносок, выноски ближе 0,5 мм к вершинам контура платы и колец, полки ближе 1,5 мм к контуру
платы, выноски через контуры колец на видах сверху СБ. При ошибках набора листы не пишутся (так и с --final, его
передаёт сборщик пакета); с --draft пишутся для просмотра пробного набора, код выхода всё равно 2.
Для других частей: prep_item(it) (boards[] по платам: use_key, mark, mark_side, sym, des, gdir...; у элемента те же
поля верхней платы, mt, tiers, Ls), prep_board, board_list, find_mark, rings_info, corner_holes, pattern_symmetry.
Python: "C:\Program Files\CST Studio Suite 2026\Python\python.exe", PYTHONIOENCODING=utf-8. CST не нужен."""
import argparse
import datetime
import itertools
import json
import math
import re
import sys
import textwrap
from pathlib import Path

import numpy as np
import matplotlib
from matplotlib.patches import Circle, PathPatch, Polygon
from matplotlib.path import Path as MPath
from matplotlib.backends.backend_pdf import PdfPages

sys.dont_write_bytecode = True               # не оставлять __pycache__ в папках генераторов
HERE = Path(__file__).resolve().parent
sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402

for _p in (r"C:\WORK\patch24\meta", str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import mslib  # noqa: E402

matplotlib.rcParams["hatch.linewidth"] = 0.35

ASSEMBLY = "МГТУ.464656.544"
PATCH_DES = "МГТУ.464656.281"
GERBER_ROOT = "01_Gerber_Rezonit"
BASE = mslib.BASE
T_A = float(BASE["hb"])                       # плата земли (FR4), мм
GAP = float(BASE["ga"])                       # стойки патча М2,5x5
H_P = float(BASE["h"])                        # верх платы патча над низом платы земли
T_B = H_P - T_A - GAP                         # плата патча
S_P = float(BASE["S"])                        # платы патча 55 x 55
XF = float(BASE["xf"])                        # ось соединителя SMA
CORNER, CORNER_D, KEY, KEY_D, KEY_KEEP = 23.5, 2.7, (0.0, 23.5), 1.6, 1.5      # как ms_gerber.py
ST_W, HEAD_D, HEAD_H = 5.0, 4.5, 1.7          # стойка (шестигранник 5), головка винта М2,5 (как в СБ патча)
NUT_S, NUT_H, STUD_D = 5.0, 2.0, 2.5          # гайка М2,5 (размер под ключ, высота), шпилька М2,5
BUSH_D, BUSH_DI = 5.0, 2.7                    # втулка гладкая полиамидная (решение 1)
FL, FT, BW, BL = 12.7, 1.6, 6.35, 7.2         # соединитель SMA: фланец, корпус (упрощённо, как в СБ патча)
E_BOT = 2.5                                   # нижний винт антенны М2,5x4 через плату земли 1,5 мм входит в стойку
TRIM_TOL = 0.1                                # допуск укорачиваемого винта ±, мм (как pkg_mpdata.TRIM_TOL)
ENGAGE_RANGE = (1.5, 2.3)                     # ввинчивание в стойку, мм (если pkg_mpdata не загрузится)
STACK_DY = 8.5                                # шаг полок позиций крепёжной группы (гайка над шпилькой), мм листа
TM_STD = (0.5, 0.8, 1.0, 1.2, 1.5, 2.0)       # толщины FR4 изготовителя, мм (иная толщина: ошибка)
ROLE_RU = {"low": "нижняя", "top": "верхняя", "top2": "верхняя", "single": ""}   # старое: имена по board_names()
NAME_SETS = {1: [""], 2: ["нижняя", "верхняя"], 3: ["нижняя", "средняя", "верхняя"]}   # как pkg_mpdata.NAME_SETS
NAME_ACC = {"нижняя": "нижнюю", "средняя": "среднюю", "верхняя": "верхнюю"}
NAME_GEN = {"нижняя": "нижней", "средняя": "средней", "верхняя": "верхней"}
DES_KEY = {"low": "designation_low", "top": "designation_top", "top2": "designation_top2"}
N_PLAT = {2: "две платы", 3: "три платы"}
N_PLAT_GEN = {2: "двух плат", 3: "трёх плат"}
SPEC_Y = 283.0                                # верх таблицы состава на листе (над ней название), мм листа
VERT_MIN = 0.5                                # выноска не ближе к вершине контура платы или кольца, мм листа
VERT_PICK = 1.0                               # то же при выборе места выноски (с запасом)
SHELF_EDGE = 1.5                              # полка выноски не ближе к контуру платы, мм листа
RHO_FR4, RHO_CU, T_CU = 1.85e-3, 8.9e-3, 0.035
HATCH_CU = "////"
TOL_CONTOUR = "±0,2"
POS_TOL = "⌀0,2(M)"                           # плавающий крепёж: 2,7 - 2,5 = 0,2
FCF = ["pos", POS_TOL, "А", "Б"]
MARK_A = 3.5                                  # метка ориентации: равносторонний треугольник со стороной 3,5 мм
X_MAX = 412.0                                 # правая граница поля чертежа (рамка 415)
SB_TOP = 274.0                                # верх видов СБ (графа 26 до y 278 у левого края)
ANG_HATCH = 20.0                              # выноска через штриховку не ближе 20° к линиям штриховки
H35, H50 = 4.6, 6.6                           # высота рамки надписи шрифтом 3,5 и 5, мм листа
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


# =============================================================================================== общее
def f2(v, nd=2):
    s = ("%.*f" % (nd, round(float(v), nd) + 0.0)).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s.replace(".", ",")


def nb(items):
    """Неразрывные пробелы в ТТ (число и единица, поз. N, отв. N, исп. N, знак диаметра)."""
    out = []
    for s in items:
        s = s.replace(" × ", "\u00a0×\u00a0")
        s = re.sub(r"(\d) (мм|мкм|шт\.)", "\\1\u00a0\\2", s)
        s = re.sub(r"(поз\.|отв\.|⌀|п\.|исп\.|сторон[аеыу]|плат поз\.) (-?\d|осн)", "\\1\u00a0\\2", s)
        s = re.sub(r"(\d), (\d)", "\\1,\u00a0\\2", s)
        s = re.sub(r"\(([-\d,]+); ([-\d,]+)\)", "(\\1;\u00a0\\2)", s)
        out.append(s)
    return out


def full_params(p):
    P = dict(mslib.PL.DEFAULT)
    P.update(BASE)
    P.update(mslib.MS_DEFAULT)
    P.update({k: v for k, v in (p or {}).items() if v is not None})
    for k in mslib.PATCH_KEYS:                 # патч изготовлен: его параметры всегда из final_air.json
        P[k] = BASE[k]
    return P


def patch_poly():
    L, c, hd = float(BASE["Lx"]), float(BASE["c"]), int(BASE["hand"])
    pts = [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2),
           (-L / 2, L / 2 - c)]
    return [(x, hd * y) for x, y in pts]


def corner_holes():
    """Порядок нумерации как на платах патча: 1 (-,-), 2 (+,-), 3 (-,+), 4 (+,+)."""
    return [(-CORNER, -CORNER), (CORNER, -CORNER), (-CORNER, CORNER), (CORNER, CORNER)]


def area(pts):
    p = np.array(pts, float)
    return 0.5 * (np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)))


def ccw(pts):
    pts = [tuple(map(float, q)) for q in pts]
    return pts if area(pts) > 0 else pts[::-1]


def pip(p, poly):
    return mslib._pip(p, poly)


def dseg(p, poly):
    return mslib._dseg(p, poly)


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def unit(a, b):
    d = np.array(b, float) - np.array(a, float)
    return d / max(np.linalg.norm(d), 1e-9)


def towards(c, pos, r):
    u = unit(c, pos)
    return (float(c[0] + u[0] * r), float(c[1] + u[1] * r))


def width_digit(S):
    return 1 if S <= 20 else 2 if S <= 30 else 3 if S <= 50 else 4 if S <= 80 else 5 if S <= 125 else \
        6 if S <= 200 else 7


def pick_scale(size, limit, cands=(5, 4, 2.5, 2, 1, 0.5)):
    for k in cands:
        if size * k <= limit + 1e-9:
            return k
    return cands[-1]


def exec_name(ex):
    return "осн." if not ex else ex


def exs_text(ds, prep=False):
    """Исполнения словами (ТТ без сокращений): «основное исполнение», «исполнения -01, -02», в предложном падеже
    «основном исполнении и исполнении -01»."""
    names = [d["ex"] for d in ds]
    others = [x for x in names if x]
    a = ("основном исполнении" if prep else "основное исполнение") if "" in names else ""
    if not others:
        b = ""
    elif len(others) == 1:
        b = ("исполнении %s" if prep else "исполнение %s") % others[0]
    else:
        b = ("исполнениях %s" if prep else "исполнения %s") % ", ".join(others)
    return " и ".join(x for x in (a, b) if x)


_MPD = None


def mpd():
    """pkg_mpdata (крепление mount_info, решение 1): один источник для паспорта, наглядного листа и чертежей."""
    global _MPD
    if _MPD is None:
        import pkg_mpdata                      # noqa: PLC0415
        _MPD = pkg_mpdata
    return _MPD


# =============================================================================================== данные платы МП
def rings_info(P):
    """Кольца mslib.ring_polys с индексами решётки и масштабом (как в ring_polys: ccut/cscale)."""
    N = int(P["Nm"])
    am, amy, pm, pmy = mslib._dims(P)
    cm = float(P.get("cm") or 0.0)
    ccut, cscale = int(P.get("ccut") or 0), float(P.get("cscale") or 0.0)
    out = []
    for nm, o, i, c in mslib.ring_polys(P):
        ii, jj = [int(v) for v in nm[1:].split("_")]
        sc = 1.0
        if ccut > 0 and ((N - 1 - ii) + jj < ccut or ii + (N - 1 - jj) < ccut):
            sc = cscale
        out.append(dict(name=nm, i=ii, j=jj, outer=[(float(x), float(y)) for x, y in o],
                        inner=[(float(x), float(y)) for x, y in i] if i else None, c=(float(c[0]), float(c[1])),
                        sc=sc, a=am * sc, b=amy * sc, cut=cm * sc))
    out.sort(key=lambda r: (-round(r["c"][1], 3), round(r["c"][0], 3)))      # по строкам сверху вниз, слева направо
    for n, r in enumerate(out, 1):
        r["n"] = n
    return out


def _pkey(poly, nd=3):
    return tuple(sorted((round(x + 0.0, nd) + 0.0, round(y + 0.0, nd) + 0.0) for x, y in poly))


def pattern_symmetry(rings):
    """Симметрия рисунка колец (rings_info): c4 - поворот на 90°, c2 - на 180°, mirror - есть ось отражения."""
    def S(tf):
        return sorted((_pkey([tf(*q) for q in r["outer"]]), _pkey([tf(*q) for q in r["inner"]]) if r["inner"] else ())
                      for r in rings)
    k0 = S(lambda x, y: (x, y))
    return dict(c4=S(lambda x, y: (-y, x)) == k0, c2=S(lambda x, y: (-x, -y)) == k0,
                mirror=any(S(tf) == k0 for tf in (lambda x, y: (-x, y), lambda x, y: (x, -y), lambda x, y: (y, x),
                                                   lambda x, y: (-y, -x))))


def find_mark(rings, Sm, holes):
    """Место метки ориентации (треугольник MARK_A) на стороне 1: не ближе 1 мм к меди, 1,5 мм к кромке,
    в стороне от головок винтов; чем ближе к верхней кромке (к ключу антенны) и к оси y, тем лучше.
    Возвращает ((x, y), 1) или (None, 0): метка не нужна (рисунок симметричен при повороте на 90°) или на стороне 1
    нет места (тогда это ошибка сборки, решение 5)."""
    if not rings or pattern_symmetry(rings)["c4"]:
        return None, 0
    W, Hh = MARK_A, MARK_A * math.sqrt(3) / 2
    polys = [r["outer"] for r in rings]
    inners = [r["inner"] for r in rings]
    lim = Sm / 2 - 1.5
    y0, x0 = math.floor((lim - Hh / 2) * 2) / 2, math.floor((lim - W / 2) * 2) / 2     # сетка 0,5 мм
    ys = np.arange(y0, -lim, -0.5)
    xs = sorted(np.arange(-x0, x0 + 1e-9, 0.5), key=lambda v: (abs(v), v))
    for y in ys:
        for x in xs:
            box = [(x - W / 2, y - Hh / 2), (x + W / 2, y - Hh / 2), (x + W / 2, y + Hh / 2), (x - W / 2, y + Hh / 2)]
            if any(math.hypot(x - hx, y - hy) < HEAD_D / 2 + 1.0 + W / 2 for hx, hy in holes):
                continue
            ok = True
            for poly, inner in zip(polys, inners):
                bx = bbox(poly)
                if bx[0] > x + W / 2 + 1.0 or bx[2] < x - W / 2 - 1.0 or bx[1] > y + Hh / 2 + 1.0 or \
                        bx[3] < y - Hh / 2 - 1.0:
                    continue
                if inner and all(pip(p, inner) for p in box) and min(dseg(p, inner) for p in box) >= 1.0 and \
                        min(dseg(v, box) for v in inner) >= 1.0:
                    continue                  # целиком в окне кольца, медь не ближе 1 мм
                if any(pip(p, poly) for p in box) or any(pip(v, box) for v in poly) or \
                        min(min(dseg(p, poly) for p in box), min(dseg(v, box) for v in poly)) < 1.0:
                    ok = False
                    break
            if ok:
                return (float(round(x, 2)), float(round(y, 2))), 1
    return None, 0


def tier_spans(t):
    """Втулки одного яруса на одну стойку снизу вверх: (длина в сборе, стандартная длина заготовки)."""
    if not t.get("spacer"):
        return []
    out = [(float(L), float(L)) for L in t.get("pieces") or []]
    if t.get("cut"):
        out.append((float(t["cut"]["to"]), float(t["cut"]["blank"])))
    return out


def mt_tiers(mt):
    """Ярусы втулок крепления снизу вверх (pkg_mpdata.mount_info: tiers; старый вид: один ярус pieces/cut)."""
    if mt.get("tiers"):
        return list(mt["tiers"])
    return [dict(n=1, role="single", gap=None, spacer=bool(mt.get("spacer")), pieces=list(mt.get("pieces") or []),
                 cut=mt.get("cut"))]


def bush_spans(mt):
    """Все втулки одной стойки снизу вверх по всем ярусам: (длина в сборе, стандартная длина заготовки)."""
    return [s for t in mt_tiers(mt) for s in tier_spans(t)]


def board_list(P):
    """Платы МП снизу вверх: [(role, параметры одной платы без вложенных low и top2)], role low | top | top2 | single
    (как pkg_mpdata.board_params: нижняя плата по params["low"], третья над основной по params["top2"])."""
    Q, T = mslib.sub_params(P, "low"), mslib.sub_params(P, "top2")
    top = {k: v for k, v in P.items() if k not in ("low", "top2")}
    if not Q and not T:
        return [("single", top)]
    return ([("low", Q)] if Q else []) + [("top", top)] + ([("top2", T)] if T else [])


def board_names(n):
    """Имена плат снизу вверх по их числу (как pkg_mpdata.board_names): «», нижняя и верхняя, нижняя, средняя, верхняя."""
    return list(NAME_SETS[n]) if n in NAME_SETS else ["%d-я снизу" % (i + 1) for i in range(n)]


def check_des(des, Sm, what=""):
    """Ошибки обозначения платы: вид МГТУ.ХХХХХХ.ХХХ, 6-я цифра кода 75875х по ширине платы (ПРАВИЛА_КД §1)."""
    m = re.match(r"^МГТУ\.(\d{6})\.(\d{3})$", des or "")
    if not m:
        return ["обозначение%s «%s» не вида МГТУ.ХХХХХХ.ХХХ" % (what, des or "")]
    if m.group(1).startswith("75875") and int(m.group(1)[-1]) != width_digit(Sm):
        return ["обозначение%s %s: 6-я цифра %s, а по ширине платы %s мм должна быть %d (ПРАВИЛА_КД §1)" % (
            what, des, m.group(1)[-1], f2(Sm), width_digit(Sm))]
    return []


def prep_board(Pb, role, key, title, ex, des, two, name=None):
    """Одна плата МП (параметры без вложенных low и top2): кольца, ключ, метка, симметрия, масса и ошибки этой платы.
    gm платы от меди патча (как в модели), h (зазор над платой патча на чертеже) задаёт prep_item по ярусам.
    name - имя платы по месту в пакете (board_names), без него по роли."""
    name = ROLE_RU.get(role, "") if name is None else name
    pre = ("%s плата: " % name) if two else ""
    err, warn = [], []
    g = mslib.check_geom(Pb)
    if g:
        err.append(pre + "геометрия МП: " + g)
    hc = mslib.hole_clearance(Pb)
    if hc < mslib.HOLE_KEEP - 1e-9:
        err.append(pre + "медь колец в %s мм от оси стойки при норме не меньше %s мм (HOLE_KEEP): плата не "
                   "изготавливается" % (f2(hc), f2(mslib.HOLE_KEEP)))
    kc = mslib.hole_clearance(Pb, holes=[KEY])
    use_key = kc >= KEY_KEEP
    key_xy, key_shift, keyplace = KEY, 0.0, None
    try:                                      # место ключа из единого источника: штатное или смещённое вдоль кромки
        keyplace = mpd().key_place(Pb)
        use_key, key_xy, key_shift = bool(keyplace["use"]), tuple(keyplace["xy"]), float(keyplace["shift"])
    except Exception as ex_:                  # noqa: BLE001
        warn.append(pre + "pkg_mpdata.key_place не работает (%s: %s), ключ только на штатном месте" % (
            type(ex_).__name__, ex_))
    rings = rings_info(Pb)
    if not rings:
        err.append(pre + "нет ни одного кольца")
    sym = pattern_symmetry(rings) if rings else dict(c4=True, c2=True, mirror=True)
    oriented = not sym["c4"]                  # ориентация рисунка относительно ключа антенны важна
    Sm, tm, gm = float(Pb["Sm"]), float(Pb["tm"]), float(Pb["gm"])
    mark, mark_side = None, 0
    if oriented and not use_key:
        mark, mark_side = find_mark(rings, Sm, corner_holes())
        if mark is None:
            err.append(pre + "нет места ни под ключ ⌀1,6 (медь в %s мм от точки (0; 23,5)), ни под метку ориентации "
                       "на стороне 1" % f2(kc))
    err += check_des(des, Sm, (" %s платы" % name) if two else "")
    if int(Pb.get("ms_shape") or 0) != 0:
        err.append(pre + "ms_shape = 1 (круглые кольца), а ring_polys и ms_gerber.py дают квадратные")
    if int(Pb.get("ms_side") or 1) < 0:
        err.append(pre + "ms_side = -1 (кольца снизу), чертежи рассчитаны на кольца на стороне 1")
    if abs(float(Pb.get("eps_m", 4.5)) - 4.5) > 0.05 or abs(float(Pb.get("tand_m", 0.022)) - 0.022) > 0.003:
        warn.append(pre + "eps_m %s, tand_m %s отличаются от FR4 Tg135 (4,5 и 0,022), на чертеже материал FR4, "
                    "уточнить" % (f2(Pb.get("eps_m", 4.5)), f2(Pb.get("tand_m", 0.022), 3)))
    if not any(abs(tm - t) < 1e-6 for t in TM_STD):
        err.append(pre + "толщина платы %s мм не из ряда изготовителя (%s мм)" % (
            f2(tm, 3), ", ".join(f2(t) for t in TM_STD)))
    rot = float(Pb.get("rot") or 0.0) % 360.0
    rot90 = abs(rot / 90 - round(rot / 90)) < 1e-9
    N = int(Pb["Nm"])
    regular = rot90 and len(rings) == N * N and all(abs(r["sc"] - 1) < 1e-12 for r in rings)
    holes = corner_holes() + ([key_xy] if use_key else [])
    cu = sum(abs(area(r["outer"])) - (abs(area(r["inner"])) if r["inner"] else 0.0) for r in rings)
    vol = Sm * Sm * tm - sum(math.pi * d * d / 4 * tm for d in [CORNER_D] * 4 + ([KEY_D] if use_key else []))
    mass = vol * RHO_FR4 + cu * T_CU * RHO_CU
    gdir = ("%s_%s" % (key, name)) if name else key
    return dict(P=Pb, role=role, name=name, key=key, label=("%s %s" % (key, name)).strip(), title=title, ex=ex,
                des=des, gdir=gdir, Sm=Sm, tm=tm, gm_model=gm, rings=rings, use_key=use_key, key_xy=key_xy,
                key_shift=key_shift, keyplace=keyplace, kc=kc, hc=hc, sym=sym,
                oriented=oriented, holes=holes, regular=regular, rot=rot, rot90=rot90, mark=mark,
                mark_side=mark_side, mass=mass, err=err, warn=warn)


def mount_fallback(P, boards, ex):
    """Крепление, если pkg_mpdata.mount_info не работает: ярусы по зазорам плат, винт не подобран (ошибка)."""
    tiers, prev = [], 0.0
    for b in boards:
        gap = round(b["gm_model"] - prev, 3)
        tiers.append(dict(n=len(tiers) + 1, role=b["role"], gap=gap, spacer=gap >= 0.5, pieces=[], cut=None))
        prev = b["gm_model"] + b["tm"]
    return dict(n_boards=len(boards), tiers=tiers, spacer=any(t["spacer"] for t in tiers), pieces=[], cut=None,
                stack=None, screw_L=None, screw_calc=None, engage=None, trim_to=None, engage_range=list(ENGAGE_RANGE),
                rule="", errors=["крепление не рассчитано: pkg_mpdata.mount_info (%s: %s)" % (type(ex).__name__, ex)],
                warnings=[])


def prep_item(it, n_items=None):
    """МП набора: платы boards[] снизу вверх (prep_board), крепление по ярусам (pkg_mpdata.mount_info), высоты
    плат на сборочном чертеже, винт. Поля верхней (единственной) платы повторены у элемента для старых вызовов."""
    P = full_params(it.get("params"))
    err, warn = [], []
    key = str(it.get("key") or "МП")
    title, ex = str(it.get("title", "")), str(it.get("execution") or "")
    bl = board_list(P)
    two = len(bl) > 1
    names = board_names(len(bl))
    if two:
        dess = [str(it.get(DES_KEY[role]) or "") for role, _ in bl]
        miss = [DES_KEY[role] for (role, _), d_ in zip(bl, dess) if not d_]
        if miss:
            err.append("у МП из %s нет обозначений плат: %s" % (N_PLAT_GEN.get(len(bl), "нескольких плат"),
                                                                 ", ".join(miss)))
        elif len(set(dess)) != len(dess):
            err.append("у плат одной МП повторяется обозначение: %s" % ", ".join(dess))
    else:
        dess = [str(it.get("designation", ""))]
    boards = [prep_board(Pb, role, key, title, ex, d_, two, nm) for (role, Pb), d_, nm in zip(bl, dess, names)]
    for b in boards:
        err += b["err"]
        warn += b["warn"]
    if two:
        g2 = mslib.check_geom(P)              # все платы и зазоры между ними
        if g2 and not any(e.endswith(g2) for e in err):
            err.append("МП из %s: %s" % (N_PLAT_GEN.get(len(bl), "нескольких плат"), g2))
    if not key.strip() or re.search(r'[\\/:*?"<>|]', key):
        err.append("ключ «%s» не годится для имени папки фотошаблонов" % key)
    gd = it.get("gerber_dir")
    if gd and str(gd) != key:
        warn.append("gerber_dir «%s» не используется: папка фотошаблонов по ключу (%s\\%s)" % (gd, GERBER_ROOT,
                                                                                           boards[-1]["gdir"]))
    try:
        mt = dict(mpd().mount_info(P))
    except Exception as ex_:                  # noqa: BLE001
        mt = mount_fallback(P, boards, ex_)
    err += ["крепление: " + e for e in mt.pop("errors", [])]
    warn += ["крепление: " + w for w in mt.pop("warnings", [])]
    tiers = mt_tiers(mt)
    if len(tiers) != len(boards):
        err.append("крепление: ярусов втулок %d, а плат %d" % (len(tiers), len(boards)))
        tiers = (tiers + [dict(spacer=False, pieces=[], cut=None, gap=0.0)] * len(boards))[:len(boards)]
    # высоты плат на чертеже: от верха платы патча (H_P) по ярусам; ярус без втулок - плата лежит на нижней
    z = H_P
    for b, t in zip(boards, tiers):
        b["tier"] = t
        z0 = z + (float(t.get("gap") if t.get("gap") is not None else b["gm_model"]) if t.get("spacer") else 0.0)
        b["z0"], b["z1"] = z0, z0 + b["tm"]
        b["h"] = z0 - H_P                     # зазор между платой патча и этой платой (h1* у нижней, h* у верхней)
        z = b["z1"]
    if boards[0]["h"] < 0.05:                 # перемычка патча в центре выступает над медью (провод ⌀1,0 с пайкой)
        warn.append("%sплата лежит прямо на плате патча, а перемычка в центре патча выступает над медью примерно на "
                    "0,75 мм с пайкой: в центре зазор будет не 0, как в расчёте" % (
                        "нижняя " if two else ""))
    stand = bool(mt.get("spacer"))
    stack = mt.get("stack")
    if stack is None:
        stack = T_B + sum(float(t.get("gap") or 0.0) for t in tiers if t.get("spacer")) + sum(b["tm"] for b in boards)
    stack = float(stack)
    er = mt.get("engage_range") or list(ENGAGE_RANGE)
    mt["engage_range"] = [float(er[0]), float(er[1])]
    L = mt.get("screw_L")
    tr = mt.get("trim_to")
    stud = mt.get("fastener") == "stud"
    ttol = float(getattr(mpd(), "TRIM_TOL", TRIM_TOL)) if L is not None else TRIM_TOL
    if stud:
        Ls_, st_ = float(mt["stud_L"]), float(mt.get("stud_tol") or 0.5)
        mt["len_range"] = (round(Ls_ - st_, 2), round(Ls_ + st_, 2))
        mt["eng_range"] = tuple(mt.get("engage_lim") or er)
    elif L is not None:
        nom = float(tr) if tr else float(L)
        lo, hi = (nom - ttol, nom + ttol) if tr else (nom, nom)
        mt["len_range"] = (round(lo, 2), round(hi, 2))
        mt["eng_range"] = (round(lo - stack, 2), round(hi - stack, 2))
        if mt["eng_range"][0] < er[0] - 1e-6 or mt["eng_range"][1] > er[1] + 1e-6:
            warn.append("крепление: ввинчивание винта %s...%s мм выходит за %s...%s мм" % (
                f2(mt["eng_range"][0]), f2(mt["eng_range"][1]), f2(er[0], 1), f2(er[1], 1)))
    elif not stud:
        err.append("крепление: винт не подобран")
    top = boards[-1]
    zTop = top["z1"] + float(mt.get("top_h") or HEAD_H)
    d = dict(it=it, P=P, key=key, title=title, des=str(it.get("designation", "")) or boards[0]["des"], ex=ex,
             boards=boards, two=two, nb=len(boards), mt=mt, tiers=tiers, stack=stack, stand=stand, Ls=L, stud=stud,
             Lstud=(float(mt["stud_L"]) if stud else None), err=err, warn=warn,
             H=zTop + FT + BL, mass=sum(b["mass"] for b in boards), hc=min(b["hc"] for b in boards))
    for k_ in ("use_key", "key_xy", "key_shift", "keyplace", "kc", "mark", "mark_side", "rings", "sym", "oriented", "regular", "rot", "rot90", "holes",
               "gdir", "tm", "gm_model"):
        d[k_] = top[k_]                       # старые поля: верхняя (единственная) плата
    d["Sm"] = max(b["Sm"] for b in boards)
    d["gm"] = top["h"]
    return d


# =============================================================================================== примитивы листа
def new_sheet(*a, **kw):
    """Лист eskd с учётом для точной проверки: штриховка меди, выноски, размеры, полки выносок, вершины контуров
    платы и колец (выноска не проходит у вершины), кромки плат (полка не у кромки), контуры колец на видах СБ."""
    sh = E.Sheet(*a, **kw)
    sh._hatch, sh._lead, sh._dims, sh._shelf, sh._verts, sh._edges, sh._ringsegs = [], [], [], [], [], [], []
    sh._axes = []
    center0 = sh.center

    def center(p, q):                         # осевые запоминаются: надписи и полки выносок их не касаются
        center0(p, q)
        sh._axes.append(((float(p[0]), float(p[1])), (float(q[0]), float(q[1]))))
    sh.center = center
    return sh


def reg_contour(sh, pts, edges=False, ring=False):
    """Запомнить вершины контура (и при edges - кромки платы, при ring - отрезки контура кольца), мм листа."""
    pts = [(float(x), float(y)) for x, y in pts]
    sh._verts += pts
    segs = list(zip(pts, pts[1:] + pts[:1]))
    if edges:
        sh._edges += segs
    if ring:
        sh._ringsegs += segs


def seg_seg_dist(p, q, a, b):
    """Расстояние между отрезками pq и ab."""
    if seg_x(p, q, a, b):
        return 0.0
    return min(pt_seg(p, a, b), pt_seg(q, a, b), pt_seg(a, p, q), pt_seg(b, p, q))


def near_vertex(sh, tip, pos, lim):
    """Вершина контура (sh._verts) ближе lim к отрезку выноски tip-pos (кроме вершин у самого кончика выноски)."""
    for v in sh._verts:
        if math.hypot(v[0] - tip[0], v[1] - tip[1]) < 0.3:
            continue
        if pt_seg(v, tip, pos) < lim:
            return v
    return None


def shelf_near_edge(sh, p, q, lim=SHELF_EDGE):
    """Полка p-q ближе lim к кромке платы (sh._edges)."""
    return any(seg_seg_dist(p, q, a, b) < lim for a, b in sh._edges)


def white(t, pad=0.3):
    t.set_bbox(dict(fc="white", ec="none", pad=pad))
    t.set_zorder(5)
    return t


def lead(sh, tip, pos, s, ha="left", arrow=True, dot=False, size=E.S35):
    """Линия-выноска с полкой (eskd), выноска и полка запоминаются для проверок."""
    sh.leader(tip, pos, s, ha=ha, size=size, arrow=arrow, dot=dot)
    sh._lead.append(((float(tip[0]), float(tip[1])), (float(pos[0]), float(pos[1]))))
    w = E.cw(size) * len(s) + 2
    sh._shelf.append(((float(pos[0]), float(pos[1])), (float(pos[0] + (w if ha == "left" else -w)), float(pos[1]))))


def dimw(sh, *a, **kw):
    """Размер (eskd), его линии запоминаются: выноски их не пересекают. Наклонное размерное число привязывается в
    своей системе координат (низ строки на 1,8 мм от размерной линии), а не по описанному прямоугольнику повёрнутого
    текста: иначе у размера под 45° число сползает к контуру детали."""
    n0, t0 = len(sh.segs), len(sh.ax.texts)
    sh.dim(*a, **kw)
    sh._dims += sh.segs[n0:]
    for t in sh.ax.texts[t0:]:
        r = t.get_rotation() % 90.0
        if min(r, 90.0 - r) > 1e-6:
            t.set_rotation_mode("anchor")


def hatch_ring(sh, outer, inner, hatch=None):
    """Штриховка меди. ГОСТ 2.306: линии штриховки не параллельны контуру - у колец, повёрнутых около 45°,
    вместо 45° вертикальные. Область и угол штриховки запоминаются для проверки выносок."""
    if hatch is None:
        e = outer[1][0] - outer[0][0], outer[1][1] - outer[0][1]
        ang = math.degrees(math.atan2(e[1], e[0])) % 90.0
        hatch = "||||" if abs(ang - 45.0) < 12.0 else HATCH_CU
    verts, codes = [], []
    o = ccw(outer)
    verts += o + [o[0]]
    codes += [MPath.MOVETO] + [MPath.LINETO] * (len(o) - 1) + [MPath.CLOSEPOLY]
    if inner:
        i_ = ccw(inner)[::-1]
        verts += i_ + [i_[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(i_) - 1) + [MPath.CLOSEPOLY]
    sh.ax.add_patch(PathPatch(MPath(verts, codes), fc="none", ec="k", hatch=hatch, lw=0, zorder=1))
    sh._hatch.append(([tuple(map(float, q)) for q in outer], [tuple(map(float, q)) for q in inner] if inner else None,
                      90.0 if hatch.startswith("|") else 45.0))


def hole(sh, c, r, cross=True, hidden=False):
    if not hidden:
        sh.ax.add_patch(Circle(c, r, fc="white", ec="none", zorder=1.6))
    sh.circle(c, r, E.LW_THIN if hidden else E.LW_MAIN, ls=E.LS_HIDDEN if hidden else "-", track=not hidden)
    sh.ax.patches[-1].set_zorder(2)
    if cross:
        e = r + 1.5
        sh.line((c[0] - e, c[1]), (c[0] + e, c[1]), E.LW_THIN)
        sh.line((c[0], c[1] - e), (c[0], c[1] + e), E.LW_THIN)


def pos_num(sh, tip, shelf, n, left=False, arrow=False):
    """Номер позиции ГОСТ 2.109: точка (у тонкой детали стрелка к контуру), линия-выноска, полка 7 мм, шрифт 5."""
    if arrow:
        sh.arrow(tuple(tip), np.array(tip, float) - np.array(shelf, float), L=2.5, Wd=0.8)
    else:
        sh.ax.add_patch(Circle(tip, 0.55, fc="k", ec="k", zorder=4))
    sh.line(tip, shelf, E.LW_THIN)
    x2 = shelf[0] - 7.0 if left else shelf[0] + 7.0
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.9, str(n), va="bottom", size=E.S50)
    sh._lead.append(((float(tip[0]), float(tip[1])), (float(shelf[0]), float(shelf[1]))))
    sh._shelf.append(((float(shelf[0]), float(shelf[1])), (float(x2), float(shelf[1]))))


def pos_stack(sh, tip, shelf, nums):
    """Общая выноска группы крепёжных деталей одного места крепления (ГОСТ 2.109): номера позиций столбиком, верхний
    первым в списке; выноска к нижней полке, полки по 7 мм через STACK_DY."""
    sh.ax.add_patch(Circle(tip, 0.55, fc="k", ec="k", zorder=4))
    sh.line(tip, shelf, E.LW_THIN)
    sh._lead.append(((float(tip[0]), float(tip[1])), (float(shelf[0]), float(shelf[1]))))
    top = (shelf[0], shelf[1] + STACK_DY * (len(nums) - 1))
    if len(nums) > 1:
        sh.line(shelf, top, E.LW_THIN)
        sh._lead.append(((float(shelf[0]), float(shelf[1])), (float(top[0]), float(top[1]))))
    for i, n in enumerate(reversed(nums)):            # снизу вверх: последний номер на нижней полке
        y = shelf[1] + STACK_DY * i
        sh.line((shelf[0], y), (shelf[0] + 10.0, y), E.LW_THIN)
        sh.text(shelf[0] + 5.5, y + 0.9, str(n), va="bottom", size=E.S50)
        sh._shelf.append(((float(shelf[0]), float(y)), (float(shelf[0] + 10.0), float(y))))


def mark_tri_pts(c, k):
    a, h = MARK_A * k, MARK_A * math.sqrt(3) / 2 * k
    return [(c[0] - a / 2, c[1] - h / 2), (c[0] + a / 2, c[1] - h / 2), (c[0], c[1] + h / 2)]


def seg_x(p, q, a, b):
    """Пересекаются ли отрезки pq и ab (без касаний концами)."""
    def orient(o, s, t):
        return (s[0] - o[0]) * (t[1] - o[1]) - (s[1] - o[1]) * (t[0] - o[0])
    if max(p[0], q[0]) < min(a[0], b[0]) or max(a[0], b[0]) < min(p[0], q[0]) or \
            max(p[1], q[1]) < min(a[1], b[1]) or max(a[1], b[1]) < min(p[1], q[1]):
        return False
    d1, d2, d3, d4 = orient(a, b, p), orient(a, b, q), orient(p, q, a), orient(p, q, b)
    return d1 * d2 < -1e-9 and d3 * d4 < -1e-9


def seg_param(p, q, a, b):
    """Параметр t на pq точки пересечения с отрезком ab или None."""
    d1 = (q[0] - p[0], q[1] - p[1])
    d2 = (b[0] - a[0], b[1] - a[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12:
        return None
    w = (a[0] - p[0], a[1] - p[1])
    t = (w[0] * d2[1] - w[1] * d2[0]) / den
    u = (w[0] * d1[1] - w[1] * d1[0]) / den
    if -1e-9 <= t <= 1 + 1e-9 and -1e-9 <= u <= 1 + 1e-9:
        return min(max(t, 0.0), 1.0)
    return None


def seg_in_ring(p, q, outer, inner=None):
    """Длина части отрезка pq на меди кольца (внутри outer, вне inner), мм листа."""
    ts = [0.0, 1.0]
    for poly in [outer] + ([inner] if inner else []):
        for i in range(len(poly)):
            t = seg_param(p, q, poly[i], poly[(i + 1) % len(poly)])
            if t is not None:
                ts.append(t)
    ts = sorted(set(ts))
    Ls = math.hypot(q[0] - p[0], q[1] - p[1])
    tot = 0.0
    for t0, t1 in zip(ts[:-1], ts[1:]):
        tm = (t0 + t1) / 2
        m = (p[0] + (q[0] - p[0]) * tm, p[1] + (q[1] - p[1]) * tm)
        if pip(m, outer) and not (inner and pip(m, inner)):
            tot += (t1 - t0) * Ls
    return tot


def hatch_bad(sh, p, q, min_ang=ANG_HATCH, min_len=0.3):
    """Участки выноски pq на заштрихованной меди, где выноска ближе min_ang к линиям штриховки (ГОСТ 2.316)."""
    ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])) % 180.0
    bad = []
    for o, i, ah in getattr(sh, "_hatch", []):
        bx = bbox(o)
        if max(p[0], q[0]) < bx[0] or min(p[0], q[0]) > bx[2] or max(p[1], q[1]) < bx[1] or min(p[1], q[1]) > bx[3]:
            continue
        dl = abs(ang - ah) % 180.0
        dl = min(dl, 180.0 - dl)
        if dl < min_ang:
            Lc = seg_in_ring(p, q, o, i)
            if Lc > min_len:
                bad.append((dl, Lc, ((bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2)))
    return bad


def box_circle(b, c, r, pad=0.6):
    """Проходит ли окружность (c, r) через прямоугольник b (с запасом pad)."""
    x0, y0, x1, y1 = b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad
    nx, ny = min(max(c[0], x0), x1), min(max(c[1], y0), y1)
    near = math.hypot(nx - c[0], ny - c[1])
    far = max(math.hypot(x - c[0], y - c[1]) for x in (x0, x1) for y in (y0, y1))
    return near <= r <= far


def mark_tri(sh, c, k, hidden=False):
    """Метка ориентации: треугольник со стороной MARK_A, вершина к +y (к ключу антенны)."""
    pts = mark_tri_pts(c, k)
    if hidden:
        sh.poly(pts, E.LW_THIN, ls=E.LS_HIDDEN)
    else:
        sh.ax.add_patch(Polygon(pts, closed=True, fc="k", ec="k", lw=0.3, zorder=3))
        sh.poly(pts, E.LW_THIN)
    return pts


def text_box(x, y, s, size, ha="center", va="center"):
    w, h = E.cw(size) * len(s), 3.5 * size
    x0 = x - w / 2 if ha == "center" else (x if ha == "left" else x - w)
    y0 = y - h / 2 if va == "center" else (y if va == "bottom" else y - h)
    return (x0, y0, x0 + w, y0 + h)


def pt_seg(p, a, b):
    """Расстояние от точки p до отрезка ab."""
    ax, ay, bx_, by_ = a[0], a[1], b[0], b[1]
    dx, dy = bx_ - ax, by_ - ay
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / max(dx * dx + dy * dy, 1e-12)))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def seg_box(p, q, box):
    """Точно: проходит ли отрезок pq через внутренность прямоугольника box (отсечение Лианга и Барски)."""
    x0, y0, x1, y1 = box
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if abs(pp) < 1e-12:
            if qq <= 0:
                return False
        else:
            r = qq / pp
            if pp < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 >= t1:
                return False
    return True


def box_free(sh, box, copper=(), pad=0.4, extra=()):
    """Свободно ли место: ни одна отслеживаемая линия листа не проходит через box, box не на меди."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    for p, q in list(sh.segs) + list(extra):
        if max(p[0], q[0]) < x0 or min(p[0], q[0]) > x1 or max(p[1], q[1]) < y0 or min(p[1], q[1]) > y1:
            continue
        if seg_box(p, q, (x0, y0, x1, y1)):
            return False
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), ((x0 + x1) / 2, (y0 + y1) / 2)]
    for o, i in copper:
        for p in pts:
            if pip(p, o) and not (i and pip(p, i)):
                return False
    return True


def text_boxes(sh):
    """Рамки всех надписей листа, мм листа (по отрисовке)."""
    sh.fig.canvas.draw()
    rnd, inv = sh.fig.canvas.get_renderer(), sh.ax.transData.inverted()
    out = []
    for t_ in sh.ax.texts:
        if not t_.get_text().strip():
            continue
        bb = t_.get_window_extent(rnd)
        (x0, y0), (x1, y1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        out.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
    return out


def boxes_hit(a, b, pad=0.5):
    return a[0] < b[2] + pad and b[0] < a[2] + pad and a[1] < b[3] + pad and b[1] < a[3] + pad


def in_field(sh, b):
    """Прямоугольник внутри поля чертежа: не на рамке, графе 26 и основной надписи."""
    return (b[0] >= 22.0 and b[2] <= X_MAX and b[1] >= 8.0 and b[3] <= 289.0 and not (b[0] < 92.0 and b[3] > 276.0)
            and not (b[2] > sh.x0 - 1.0 and b[1] < sh.stamp_top + 1.0))


def fcf_width(cells):
    w = 0.0
    for c in cells:
        if c in ("flat", "par", "perp", "pos", "round", "conc", "sym"):
            w += 7.0
        else:
            m = c.endswith("(M)")
            s = c[:-3] if m else c
            w += E.cw(E.S25) * len(s) + 3 + (4 if m else 0)
    return w


FCF_W = fcf_width(FCF)


def shelf_boxes(pos, s, with_fcf=False, ha="left", size=E.S35):
    """Полка с надписью (и рамка допуска под полкой) выноски с полкой в точке pos, мм листа."""
    w = E.cw(size) * len(s) + 2.0
    x0 = pos[0] if ha == "left" else pos[0] - w
    out = [(x0, pos[1] - 0.3, x0 + w, pos[1] + 0.8 + (H35 if size <= 1.0 + 1e-9 else H50))]
    if with_fcf:
        fx = pos[0] + 3.0
        out.append((fx, pos[1] - 7.6, fx + FCF_W, pos[1] - 1.6))
    return out


def choose_leader(sh, c, r, cands, boxes_of, occ):
    """Первая по порядку (при наименьшем числе пересечений с линиями) полка выноски от окружности (c, r):
    выноска не параллельна штриховке меди, не пересекает другие выноски и размеры, надписи на свободном месте."""
    best = None
    for n, pos in enumerate(cands):
        tip = towards(c, pos, r) if r > 0 else (float(c[0]), float(c[1]))
        if hatch_bad(sh, tip, pos):
            continue
        if any(seg_x(tip, pos, a, b) for a, b in sh._lead + sh._dims):
            continue
        if near_vertex(sh, tip, pos, VERT_PICK):
            continue                          # не через вершину контура платы или кольца
        bxs = boxes_of(pos)
        if shelf_near_edge(sh, (bxs[0][0], pos[1]), (bxs[0][2], pos[1])):
            continue                          # полка не у кромки платы
        if not all(in_field(sh, b) for b in bxs) or not all(box_free(sh, b, pad=0.3) for b in bxs):
            continue
        if any(boxes_hit(b, o) for b in bxs for o in occ):
            continue
        if any(seg_box(tip, pos, o) for o in list(occ) + bxs[1:]):
            continue
        ncross = sum(1 for a, b in sh.segs if seg_x(tip, pos, a, b))
        sc = (ncross, n)
        if best is None or sc < best[0]:
            best = (sc, tip, pos)
    return None if best is None else (best[1], best[2])


class Packer:
    """Раскладка таблиц и выносного элемента по свободным областям листа (строками сверху вниз)."""

    def __init__(self, x0, x1, y_top, y_bot, gap=7.0):
        self.x0, self.x1, self.y_top, self.y_bot, self.gap = x0, x1, y_top, y_bot, gap
        self.cx, self.cy, self.rh = x0, y_top, 0.0

    def place(self, w, h):
        if w > self.x1 - self.x0 + 1e-6:
            return None
        if self.cx + w > self.x1 + 1e-6:
            self.cy -= self.rh + self.gap
            self.cx, self.rh = self.x0, 0.0
        if self.cy - h < self.y_bot - 1e-6:
            return None
        p = (self.cx, self.cy)
        self.cx += w + self.gap
        self.rh = max(self.rh, h)
        return p


def tt_lines(items, width, size=E.S25, start=1):
    """Строки ТТ с переносом по ширине; переносов по дефису нет (МП-1, -01 не разрываются); start - номер первого
    пункта (продолжение ТТ во второй колонке)."""
    nch = max(20, int(width / E.cw(size) * 0.97))
    out = []
    for i, s in enumerate(items, start):
        out += textwrap.wrap("%d. %s" % (i, s), nch, subsequent_indent="    ", break_on_hyphens=False)
    return out


def tt_split(items, w1, w2, cap1, cap2):
    """Разбивка ТТ по пунктам на колонку над основной надписью (ширина w1, cap1 строк) и колонку слева (w2, cap2):
    число пунктов первой колонки или None, если не помещается. Сначала всё в первую колонку."""
    n = len(items)
    for m in range(n, 0, -1):
        if len(tt_lines(items[:m], w1)) > cap1:
            continue
        if m == n or len(tt_lines(items[m:], w2, start=m + 1)) <= cap2:
            return m
        return None
    return None


def tnotes(sh, items, x=None, y=None, width=180.0, size=E.S25, step=5.0):
    """ТТ ГОСТ 2.316 без заголовка над основной надписью (как eskd.Sheet.tnotes, без переноса по дефису)."""
    if x is None:
        x = sh.x0 + 4
    y = sh.stamp_top + 5 if y is None else y
    lines = tt_lines(items, width, size)
    yy = y + step * (len(lines) - 1)
    for s in lines:
        sh.text(x, yy, s, ha="left", size=size)
        yy -= step
    return y + step * len(lines)


# =============================================================================================== чертёж платы МП
def ring_sizes(r, rot90, rot):
    """Наружные размеры кольца по осям листа (для поворота кратного 90°)."""
    if rot90 and int(round(rot / 90)) % 2 == 1:
        return r["b"], r["a"]
    return r["a"], r["b"]


def ring_frame(d):
    """Местные оси колец на листе: u - вдоль стороны am, v - вдоль amy (поворот rot против часовой стрелки)."""
    th = math.radians(d["rot"])
    return np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])


def adim(sh, p, q, n_out, dist, s, tpos=0.5, avoid=None):
    """Размер между p и q (мм листа) с размерной линией на расстоянии dist в сторону n_out: для осевых направлений
    h/v (eskd), иначе параллельно pq. avoid - точка пересечения осевых (x, y): у наклонного размера число ставится
    там, где оно не ложится на осевые (перебор tpos)."""
    p, q, n = np.array(p, float), np.array(q, float), np.array(n_out, float)
    if avoid is not None and abs(n[0]) <= 0.999 and abs(n[1]) <= 0.999 and s:
        dd0 = (q - p) / np.linalg.norm(q - p)
        nr0 = np.array([-dd0[1], dd0[0]])
        sg0 = 1 if np.dot(nr0, n) > 0 else -1
        rt = E.cw(E.S35) * len(s) / 2 + 1.5
        # число между точками, по которым Sheet.check() проверяет линию (9 точек), иначе описанный прямоугольник
        # наклонного числа захватывает точку своей же размерной линии
        for tp in (0.3125, 0.6875, 0.1875, 0.8125, 0.4375, 0.5625):
            cs_ = [p + tp * (q - p) + nr0 * sg0 * (dist + h_) for h_ in (-3.6, 3.6)]    # число по любую сторону
            if all(abs(c_[0] - avoid[0]) >= rt and abs(c_[1] - avoid[1]) >= rt for c_ in cs_):
                tpos = tp
                break
    if abs(n[1]) > 0.999:
        dimw(sh, tuple(p), tuple(q), np.sign(n[1]) * dist, s, orient="h", tpos=tpos)
    elif abs(n[0]) > 0.999:
        dimw(sh, tuple(p), tuple(q), np.sign(n[0]) * dist, s, orient="v", tpos=tpos)
    else:
        dd = (q - p) / np.linalg.norm(q - p)
        nrm = np.array([-dd[1], dd[0]])
        sg = 1 if np.dot(nrm, n) > 0 else -1
        if np.linalg.norm(q - p) > 8 or not s:
            dimw(sh, tuple(p), tuple(q), dist * sg, s, orient="a", tpos=tpos)
        else:                                 # короткий наклонный размер: число на горизонтальной полке за стрелкой
            dimw(sh, tuple(p), tuple(q), dist * sg, "", orient="a", tpos=tpos)
            end = q + nrm * dist * sg + dd * 5.0
            w_ = E.cw(E.S35) * len(s) + 2
            sx = 1 if dd[0] >= 0 else -1
            sh.line(tuple(end), (end[0] + sx * w_, end[1]), E.LW_THIN)
            sh.text(end[0] + sx * w_ / 2, end[1] + 0.8, s, va="bottom")


def cut_geom(d, r, kd):
    """Срез угла (+u,-v) кольца r на выносном элементе масштаба kd, мм листа от центра кольца: размер катета на 8 мм
    в сторону +u, от его середины выноска наружу (6 вдоль +u, 12 вдоль -v) к полке «c×45°», под полкой «2 угла»."""
    u, v = ring_frame(d)
    a, b, c = r["a"], r["b"], r["cut"]
    C = kd * (a / 2 * u - b / 2 * v)                  # вершина продолженных кромок
    Q = kd * (a / 2 * u + (-b / 2 + c) * v)           # конец среза на кромке вдоль v
    mid = (C + Q) / 2 + u * 8.0
    dvec = 6.0 * u - 12.0 * v
    shelf = mid + dvec
    sgn = 1 if dvec[0] >= -1e-9 else -1
    s = f2(c) + "×45°"
    w = E.cw(E.S35) * len(s) + 2.0
    dv = (Q - C) / max(np.linalg.norm(Q - C), 1e-9)
    pts = [C + u * 9.5, Q + u * 9.5, C + u * 8.0 - dv * 8.5, Q + u * 8.0 + dv * 8.5, mid, shelf]
    for dx in (0.0, sgn * w):
        for dy in (0.8 + H35, -0.8 - H35):
            pts.append(shelf + np.array([dx, dy]))
    return dict(mid=mid, shelf=shelf, sgn=sgn, w=w, s=s, pts=pts)


def detail_layout(d, r, kd):
    """Место под выносной элемент (кольцо r, масштаб kd): поля по сторонам листа от размеров в местных осях.
    Размеры: a - со стороны -v, b - со стороны -u, ширина полоски - у угла (+u,+v) со стороны +v,
    срез угла (+u,-v) - катетом со стороны +u и полкой «c×45°» (поля по геометрии cut_geom)."""
    u, v = ring_frame(d)
    a, b = r["a"], r["b"]
    bw = (abs(a * u[0]) + abs(b * v[0])) * kd
    bh = (abs(a * u[1]) + abs(b * v[1])) * kd
    m = {"l": 4.0, "r": 4.0, "t": 4.0, "b": 4.0}

    def add(n, val):
        if n[0] > 0.3:
            m["r"] = max(m["r"], val)
        if n[0] < -0.3:
            m["l"] = max(m["l"], val)
        if n[1] > 0.3:
            m["t"] = max(m["t"], val)
        if n[1] < -0.3:
            m["b"] = max(m["b"], val)
    add(-v, 15.0)
    add(-u, 15.0)
    add(v, 13.0)
    if r["inner"]:
        add(u, 4.0 + 16.0 * abs(u[0]))       # число ширины полоски на полке вдоль +u
    has_cut = r["cut"] > 1e-9
    s_cut = (f2(r["cut"]) + "×45°") if has_cut else ""
    if has_cut:
        pts = cut_geom(d, r, kd)["pts"]
        m["r"] = max(m["r"], max(p[0] for p in pts) - bw / 2 + 2.0)
        m["l"] = max(m["l"], -min(p[0] for p in pts) - bw / 2 + 2.0)
        m["t"] = max(m["t"], max(p[1] for p in pts) - bh / 2 + 2.0)
        m["b"] = max(m["b"], -min(p[1] for p in pts) - bh / 2 + 2.0)
    if not d["rot90"]:                       # наклонные размеры: запас под надпись изображения
        for kk_ in m:
            m[kk_] += 6.0
    w_blk = max(m["l"] + bw + m["r"], 40.0)
    h_blk = 9 + m["t"] + bh + m["b"]
    return dict(bw=bw, bh=bh, m=m, s_cut=s_cut, w=w_blk, h=h_blk)


def draw_detail(sh, x0, y_top, d, r, kd, letter, L):
    """Выносной элемент: кольцо r в масштабе kd. (x0, y_top) - левый верхний угол места L (detail_layout)."""
    u, v = ring_frame(d)
    a, b, c, w = r["a"], r["b"], r["cut"], float(d["P"]["wm"])
    cx = x0 + L["m"]["l"] + L["bw"] / 2 + (L["w"] - (L["m"]["l"] + L["bw"] + L["m"]["r"])) / 2
    cy = y_top - 9 - L["m"]["t"] - L["bh"] / 2
    E.view_label(sh, cx, y_top - 3.5, letter, E.scale_str(kd))
    S = lambda s, t: (cx + kd * (s * u[0] + t * v[0]), cy + kd * (s * u[1] + t * v[1]))
    o = [(cx + kd * (x - r["c"][0]), cy + kd * (y - r["c"][1])) for x, y in r["outer"]]
    i = [(cx + kd * (x - r["c"][0]), cy + kd * (y - r["c"][1])) for x, y in r["inner"]] if r["inner"] else None
    hatch_ring(sh, o, i)
    sh.poly(o)
    if i:
        sh.poly(i)
    sh.center(S(-a / 2 - 3 / kd, 0), S(a / 2 + 3 / kd, 0))
    sh.center(S(0, -b / 2 - 3 / kd), S(0, b / 2 + 3 / kd))
    ring_dims(sh, d, r, kd, (cx, cy))
    return (cx, cy)


def ring_dims(sh, d, r, kd, ctr, axes=None):
    """Размеры кольца r (наружные, ширина полоски, срез угла) в масштабе kd с центром кольца в точке ctr листа: на
    выносном элементе или, если увеличить нельзя (кольцо крупное), прямо на главном виде (axes - точка пересечения
    осевых платы, числа наклонных размеров не на осевых)."""
    u, v = ring_frame(d)
    a, b, c, w = r["a"], r["b"], r["cut"], float(d["P"]["wm"])
    cx, cy = ctr
    S = lambda s, t: (cx + kd * (s * u[0] + t * v[0]), cy + kd * (s * u[1] + t * v[1]))
    i = r["inner"]
    # наружные размеры: выносные линии от кромок; у срезанного угла при повороте, кратном 90°, - от конца соседней
    # кромки через вершину продолженных кромок, иначе от этой вершины
    ca = c if d["rot90"] else 0.0
    dist = 9.0 if (axes is None or d["rot90"]) else 13.0     # на главном виде наклонное число дальше от кольца
    adim(sh, S(-a / 2, -b / 2), S(a / 2, -b / 2 + ca), -v, dist, f2(a), tpos=0.3, avoid=axes)
    adim(sh, S(-a / 2, -b / 2), S(-a / 2 + ca, b / 2), -u, dist, f2(b), tpos=0.3, avoid=axes)
    # ширина полоски у угла (+u,+v)
    if i:
        adim(sh, S(a / 2 - w, b / 2 - w), S(a / 2, b / 2 - w), v, w * kd + 7, f2(w))
    # срез угла (+u,-v): катет вдоль v со стороны +u, «c×45°» на полке, «2 угла» под полкой (замечание §7 п. 4)
    if c > 1e-9:
        p, q = np.array(S(a / 2 - ca, -b / 2)), np.array(S(a / 2, -b / 2 + c))
        adim(sh, tuple(p), tuple(q), u, 8, "")
        g = cut_geom(d, r, kd)
        mid = (cx + g["mid"][0], cy + g["mid"][1])
        shelf = (cx + g["shelf"][0], cy + g["shelf"][1])
        lead(sh, mid, shelf, g["s"], ha="left" if g["sgn"] > 0 else "right", arrow=False)
        sh.text(shelf[0] + g["sgn"] * g["w"] / 2, shelf[1] - 0.8, "2 угла", va="top")
    return (cx, cy)


def board_sheet(pdf, out_dir, stem, d, dpi, report):
    P, Sm, t = d["P"], d["Sm"], d["tm"]
    k = pick_scale(Sm, 170.0, (5, 4, 2.5, 2, 1, 0.5))
    sh = new_sheet("A3", title="Плата метаповерхности\n" + d.get("label", d["key"]), code=d["des"],
                   material="Стеклотекстолит FR4 Tg135, %s мм" % f2(t), scale=E.scale_str(k),
                   mass=("%.3f" % (d["mass"] / 1000)).replace(".", ","))
    Bs = Sm * k
    xL, yT = 52.0, 262.0
    xR, yB = xL + Bs, yT - Bs
    xc, yc = xL + Bs / 2, yT - Bs / 2
    V = lambda x, y: (xc + k * x, yc + k * y)
    rings = d["rings"]
    # ---------------------------------------------------------------- главный вид (сторона 1)
    sh.rect(xL, yB, Bs, Bs)
    reg_contour(sh, [(xL, yB), (xR, yB), (xR, yT), (xL, yT)], edges=True)
    copper = []
    for r in rings:
        o = [V(*q) for q in r["outer"]]
        i = [V(*q) for q in r["inner"]] if r["inner"] else None
        hatch_ring(sh, o, i)
        sh.poly(o)
        reg_contour(sh, o)
        if i:
            sh.poly(i)
            reg_contour(sh, i)
        copper.append((o, i))
    axes = [((xc, yB - 4), (xc, yT + 4)), ((xL - 4, yc), (xR + 4, yc))]     # осевые (в sh.segs их нет)
    for a_, b_ in axes:
        sh.center(a_, b_)
    hl = [(x, y, CORNER_D) for x, y in corner_holes()] + (
        [(d["key_xy"][0], d["key_xy"][1], KEY_D)] if d["use_key"] else [])
    for x, y, dd in hl:
        hole(sh, V(x, y), dd / 2 * k)
    mark_poly = mark_tri(sh, V(*d["mark"]), k) if d["mark"] is not None else None
    # ---------------------------------------------------------------- размеры главного вида
    dimw(sh, (xL, yB), (xL, yT), -14, f2(Sm) + TOL_CONTOUR, orient="v")
    E.datum(sh, (xL - 14, yB), (0, -1), "Б", 8.0)
    lvl = 0
    right_ext = xR + 4.0                     # правая граница пояснений главного вида (для ТТ)
    if d["regular"] and len(rings) > 1:
        ys_ = sorted(set(round(r["c"][1], 6) for r in rings))
        xs_ = sorted(set(round(r["c"][0], 6) for r in rings))
        row = sorted([r for r in rings if abs(r["c"][1] - ys_[0]) < 1e-6], key=lambda r: r["c"][0])
        col = sorted([r for r in rings if abs(r["c"][0] - xs_[-1]) < 1e-6], key=lambda r: r["c"][1])
        if len(row) > 1:
            pts = [V(bbox(r["outer"])[0], bbox(r["outer"])[1]) for r in row]
            px = row[1]["c"][0] - row[0]["c"][0]
            dimw(sh, pts[0], pts[1], (yB - 8) - min(pts[0][1], pts[1][1]), f2(px))
            lvl = 1
            if len(row) > 2:
                dimw(sh, pts[0], pts[-1], (yB - 16) - min(pts[0][1], pts[-1][1]),
                     "%d×%s=%s" % (len(row) - 1, f2(px), f2(px * (len(row) - 1))))
                lvl = 2
        if len(col) > 1:
            pts = [V(bbox(r["outer"])[2], bbox(r["outer"])[1]) for r in col]
            py = col[1]["c"][1] - col[0]["c"][1]
            dimw(sh, pts[0], pts[1], (xR + 9) - max(pts[0][0], pts[1][0]), f2(py), orient="v")
            right_ext = max(right_ext, xR + 10.5)
            if len(col) > 2:
                dimw(sh, pts[0], pts[-1], (xR + 18) - max(pts[0][0], pts[-1][0]),
                     "%d×%s=%s" % (len(col) - 1, f2(py), f2(py * (len(col) - 1))), orient="v")
                right_ext = max(right_ext, xR + 19.5)
    # ---------------------------------------------------------------- кольцо для выносного элемента; если увеличить
    # его нельзя (крупное кольцо, крупнее масштаба листа ничего не помещается), размеры кольца на главном виде
    full = [r for r in rings if abs(r["sc"] - 1) < 1e-12] or rings
    pref = sorted(full, key=lambda r: (-round(r["c"][1] - r["c"][0], 3), round(r["c"][0], 3)))   # левые верхние
    bx0 = bbox(pref[0]["outer"])
    blk_c = [(V(x, y), dd / 2 * k + 1.0) for x, y, dd in hl]

    def det_free(r):                          # окружность выносного элемента вокруг кольца без отверстий и метки
        c_ = np.array(V(*r["c"]))
        rr_ = max(math.hypot(px - r["c"][0], py - r["c"][1]) for px, py in r["outer"]) * k + max(0.8 * k, 2.0)
        if any(np.linalg.norm(c_ - np.array(hc_)) < rr_ + rh_ for hc_, rh_ in blk_c):
            return False
        return mark_poly is None or min(np.linalg.norm(c_ - np.array(q)) for q in mark_poly) >= rr_ + 0.8
    # размеры на главном виде, если увеличить кольцо нельзя или у каждого кольца внутри окружности отверстие
    main_dims = not any(max(bx0[2] - bx0[0], bx0[3] - bx0[1]) * kk <= 62 and kk > k for kk in (10, 5, 4, 2.5, 2)) \
        or not any(det_free(r) for r in pref)
    if main_dims:
        ring_dims(sh, d, pref[0], k, V(*pref[0]["c"]), axes=(xc, yc))
    # ---------------------------------------------------------------- вид на торец (толщина), до выносок и номеров
    ys_top = yB - (12 if lvl == 0 else 16 if lvl == 1 else 24)
    tk = max(t * k, 0.8)
    ys_bot = ys_top - tk
    sh.rect(xL, ys_bot, Bs, tk)
    dimw(sh, (xL, ys_bot), (xR, ys_bot), -9, f2(Sm) + TOL_CONTOUR)
    E.datum(sh, (xL, ys_bot - 9), (-1, 0), "А", 8.0)
    dimw(sh, (xR, ys_bot), (xR, ys_top), 8, f2(t) + "*", orient="v")
    right_ext = max(right_ext, xR + 9.5)
    # ---------------------------------------------------------------- выноски над платой
    occ = text_boxes(sh)                      # занятые надписями места (мм листа): размеры, базы, затем выноски
    s4 = "4 отв. ⌀2,7"
    c4 = V(CORNER, CORNER)
    cands = [(xR + dx, yT + dy) for dy in (9.0, 13.0, 6.0, 17.0, 21.0, 25.0)
             for dx in (6.0, 2.0, 10.0, -2.0, 14.0, -6.0, 18.0, 26.0, -14.0, 34.0, -22.0, 42.0, -30.0, -38.0)]
    ch = choose_leader(sh, c4, CORNER_D / 2 * k, cands, lambda p: shelf_boxes(p, s4, True), occ)
    if ch is None:
        report["errors"].append("%s: выноске «4 отв.» нет места (не параллельно штриховке, без пересечений)" % stem)
        ch = (towards(c4, (xR + 6.0, yT + 9.0), CORNER_D / 2 * k), (xR + 6.0, yT + 9.0))
    tip, p4 = ch
    lead(sh, tip, p4, s4)
    E.fcf(sh, p4[0] + 3.0, p4[1] - 7.6, FCF)
    occ += shelf_boxes(p4, s4, True)
    right_used = p4[0] + 3.0 + FCF_W
    if d["use_key"]:
        ck = V(*d["key_xy"])
        sk = "Отв. ⌀1,6"
        cands = [(ck[0] + dx, yT + dy) for dy in (21.0, 17.0, 25.0, 13.0, 29.0)
                 for dx in (14.0, 10.0, 18.0, 6.0, 22.0, 26.0, -14.0, -22.0)]
        ch = choose_leader(sh, ck, KEY_D / 2 * k, cands, lambda p: shelf_boxes(p, sk, True), occ)
        if ch is None:
            report["errors"].append("%s: выноске ключевого отверстия нет места" % stem)
            ch = (towards(ck, (ck[0] + 14.0, yT + 21.0), KEY_D / 2 * k), (ck[0] + 14.0, yT + 21.0))
        tip, pk = ch
        lead(sh, tip, pk, sk)
        E.fcf(sh, pk[0] + 3.0, pk[1] - 7.6, FCF)
        occ += shelf_boxes(pk, sk, True)
        right_used = max(right_used, pk[0] + 3.0 + FCF_W)
    elif mark_poly is not None:
        cm_ = (sum(q[0] for q in mark_poly) / 3, sum(q[1] for q in mark_poly) / 3)
        sm = "Метка ориентации"
        cands = [(cm_[0] + dx, yT + dy) for dy in (16.0, 12.0, 20.0, 24.0, 8.0, 28.0)
                 for dx in (12.0, 8.0, 16.0, 4.0, 20.0, 24.0, -40.0, -50.0)]
        ch = choose_leader(sh, cm_, 0.0, cands, lambda p: shelf_boxes(p, sm), occ)
        if ch is None:
            report["errors"].append("%s: выноске метки ориентации нет места" % stem)
            ch = (cm_, (cm_[0] + 12.0, yT + 16.0))
        tip, pm_ = ch
        lead(sh, tip, pm_, sm, arrow=False, dot=True)
        occ += shelf_boxes(pm_, sm)
        right_used = max(right_used, pm_[0] + E.cw(E.S35) * len(sm) + 2.0)
    # ---------------------------------------------------------------- номера отверстий и колец
    wins = [o for o, _ in copper]             # кольцо целиком: медь и окно

    def num_ok(bx):
        if not in_field(sh, bx) or not box_free(sh, bx, copper=copper, extra=axes):
            return False
        pts = [(bx[0], bx[1]), (bx[2], bx[1]), (bx[2], bx[3]), (bx[0], bx[3]), ((bx[0] + bx[2]) / 2,
                                                                                 (bx[1] + bx[3]) / 2)]
        if any(pip(p, o) for o in wins for p in pts):
            return False                      # не в окне кольца: номер не путается с кольцом
        return not any(boxes_hit(bx, b, 0.6) for b in occ)

    for n, (x, y, dd) in enumerate(hl, 1):
        c = V(x, y)
        rh = dd / 2 * k
        s = str(n)
        if n <= 4:
            sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
            dirs = [(sx, sy), (sx, -sy), (-sx, sy), (-sx, -sy), (sx, 0), (0, -sy), (-sx, 0), (0, sy)]
        elif d.get("key_shift"):                # смещённый ключ: номер со стороны смещения, не между ключом и осью
            sx = 1 if d["key_shift"] > 0 else -1
            dirs = [(sx, 0), (sx, -1), (0, -1), (-sx, -1), (-sx, 0)]
        else:
            dirs = [(-1, 0), (-1, -1), (1, -1), (1, 0), (0, -1)]
        placed = None
        for rk in (rh + 3.4, rh + 5.6, rh + 8.0):
            for dx, dy in dirs:
                u = unit((0, 0), (dx, dy))
                p = (c[0] + u[0] * rk, c[1] + u[1] * rk)
                if num_ok(text_box(p[0], p[1], s, E.S35)):
                    placed = p
                    break
            if placed:
                break
        if placed:
            occ.append(text_box(placed[0], placed[1], s, E.S35))
            white(sh.text(placed[0], placed[1], s, size=E.S35))
            continue
        # рядом места нет (окна колец): номер на полке выноски за поле колец, выноска со стрелкой от отверстия;
        # направления не вдоль осевых отверстия (0°, 90°...) и не через вершины колец и платы
        best = None
        b0 = math.degrees(math.atan2(y, x)) if n <= 4 else 90.0
        angs = [b0 + s_ * dd for dd in (30.0, 40.0, 20.0, 55.0, 70.0, 0.0, 85.0, 110.0, 135.0, 160.0)
                for s_ in ((-1, 1) if dd else (1,))]
        angs = [a % 360.0 for a in angs if min(abs((a % 90.0)), 90.0 - (a % 90.0)) >= 10.0]
        verts = [q for o_, i_ in copper for q in o_ + (i_ or [])] + [(xL, yB), (xR, yB), (xR, yT), (xL, yT)]
        for di, ang in enumerate(angs):
            u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
            tip = (c[0] + u[0] * rh, c[1] + u[1] * rh)
            for Ll in np.arange(4.0, 46.0, 1.0):
                pos = (c[0] + u[0] * (rh + Ll), c[1] + u[1] * (rh + Ll))
                ha = "left" if u[0] >= 0 else "right"
                bx = shelf_boxes(pos, s, False, ha)[0]
                if not num_ok(bx) or hatch_bad(sh, tip, pos):
                    continue
                if shelf_near_edge(sh, (bx[0], pos[1]), (bx[2], pos[1])) or near_vertex(sh, tip, pos, VERT_MIN):
                    continue                  # полка не ближе 1,5 мм к кромке платы, выноска не через вершину
                if any(seg_x(tip, pos, a_, b_) for a_, b_ in sh._lead + sh._dims) or \
                        any(seg_box(tip, pos, o_) for o_ in occ):
                    continue
                ncr = sum(1 for a_, b_ in sh.segs if seg_x(tip, pos, a_, b_))
                nv = sum(1 for q in verts if pt_seg(q, tip, pos) < 1.0)
                sc = (ncr + 2 * nv, Ll, di)
                if best is None or sc < best[0]:
                    best = (sc, tip, pos, ha, bx)
                break
        if best:
            _, tip, pos, ha, bx = best
            lead(sh, tip, pos, s, ha=ha)
            occ.append(bx)
        else:
            report["errors"].append("%s: номеру отверстия %s нет места" % (stem, s))
            white(sh.text(c[0] + rh + 3.4, c[1], s, size=E.S35))
    table_rings = not d["regular"]
    uu, vv = ring_frame(d)
    if table_rings:                                  # кольца: К1...Кn в окне кольца (точки в местных осях кольца)
        for r, (o, i) in zip(rings, copper):
            s = "К%d" % r["n"]
            cx_, cy_ = V(*r["c"])
            cands_ = [(cx_, cy_)]
            if i:
                ai, bi_ = (r["a"] - 2 * float(P["wm"])) * k, (r["b"] - 2 * float(P["wm"])) * k
                cands_ = []
                for fs, ft in ((-0.24, 0.24), (0.24, 0.24), (-0.24, -0.24), (0.24, -0.24), (-0.3, 0), (0, 0.3),
                               (0.3, 0), (0, -0.3)):
                    cands_.append((cx_ + fs * ai * uu[0] + ft * bi_ * vv[0], cy_ + fs * ai * uu[1] + ft * bi_ * vv[1]))
                cands_.sort(key=lambda q: (-round(q[1] - cy_, 3), round(q[0] - cx_, 3)))   # сначала левый верхний
                cands_.append((cx_, cy_))
            for px, py in cands_:
                bx_ = text_box(px, py, s, E.S35)
                if box_free(sh, bx_, extra=axes) and not any(boxes_hit(bx_, b, 0.6) for b in occ):
                    break
            else:
                px, py = cands_[0]
                report["errors"].append("%s: обозначению %s нет места" % (stem, s))
            occ.append(text_box(px, py, s, E.S35))
            white(sh.text(px, py, s, size=E.S35))
    # ---- выносной элемент В: кольцо полного размера; окружность без отверстий, ключа, метки и надписей внутри;
    #      направление и длина выноски - чтобы буква на полке стояла на свободном месте, а выноска пересекала
    #      как можно меньше линий и не шла вдоль штриховки
    segs = list(sh.segs)
    segs_all = segs + [((ln.get_xdata()[0], ln.get_ydata()[0]), (ln.get_xdata()[-1], ln.get_ydata()[-1]))
                       for ln in sh.ax.lines]                       # вместе с осевыми, рамками допусков, базами
    sh.fig.canvas.draw()
    rnd, inv = sh.fig.canvas.get_renderer(), sh.ax.transData.inverted()
    txt_boxes = []
    for t_ in sh.ax.texts:
        bb = t_.get_window_extent(rnd)
        (bx0, by0), (bx1, by1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
        txt_boxes.append((min(bx0, bx1), min(by0, by1), max(bx0, bx1), max(by0, by1)))
    for p_ in sh.ax.patches:                                       # треугольники баз и прочие закрашенные знаки
        if isinstance(p_, Polygon):
            xy = p_.get_xy()
            txt_boxes.append((xy[:, 0].min(), xy[:, 1].min(), xy[:, 0].max(), xy[:, 1].max()))

    class _Seg:
        segs = segs_all

    def n_cross(p, q):
        return sum(1 for a_, b_ in segs_all if seg_x(p, q, a_, b_))

    board_edges = [((xL, yB), (xR, yB)), ((xR, yB), (xR, yT)), ((xR, yT), (xL, yT)), ((xL, yT), (xL, yB))]

    def n_cross_board(p, q):                  # выход выноски за контур платы не штрафуется
        return sum(1 for a_, b_ in board_edges if seg_x(p, q, a_, b_))

    best = None
    for pri, r in enumerate([] if main_dims else pref):
        c = np.array(V(*r["c"]))
        rr = max(math.hypot(px - r["c"][0], py - r["c"][1]) for px, py in r["outer"]) * k + max(0.8 * k, 2.0)
        if any(np.linalg.norm(c - np.array(hc_)) < rr + rh for hc_, rh in blk_c):
            continue
        if mark_poly is not None and min(np.linalg.norm(c - np.array(q)) for q in mark_poly) < rr + 0.8:
            continue
        if any(box_circle(b, c, rr) for b in occ + txt_boxes):
            continue
        for di, (dx, dy) in enumerate(((0, 1), (-1, 1), (1, 1), (-1, 0), (1, 0), (-1, -1), (1, -1), (0, -1))):
            u_ = np.array([dx, dy], float) / math.hypot(dx, dy)
            p0 = c + u_ * rr
            for Ll in (5.0, 9.0, 14.0, 20.0, 28.0, 38.0):
                e = p0 + u_ * Ll
                sg = -1 if dx < 0 or (dx == 0 and dy > 0) else 1
                e2 = e + np.array([sg * 7.0, 0])
                lb = (min(e[0], e2[0]) + 1.2, e[1] + 0.6, max(e[0], e2[0]) - 1.2, e[1] + 0.6 + 5.0)
                if lb[0] < 22 or lb[2] > X_MAX or lb[1] < 8 or lb[3] > 288 or \
                        (lb[0] < 92 and lb[3] > 276) or lb[2] > xR + 40 or lb[1] < ys_bot - 6:
                    continue                  # рамка, графа 26, места таблиц и ТТ
                if not box_free(_Seg, lb, copper=copper) or any(boxes_hit(lb, b, 0.5) for b in occ + txt_boxes):
                    continue
                shelf_box = (min(e[0], e2[0]), e[1] - 0.3, max(e[0], e2[0]), e[1] + 0.3)
                if not box_free(_Seg, shelf_box) or any(boxes_hit(shelf_box, b, 0.0) for b in txt_boxes):
                    continue
                if hatch_bad(sh, tuple(p0), tuple(e)) or \
                        any(seg_x(tuple(p0), tuple(e), a_, b_) for a_, b_ in sh._lead + sh._dims):
                    continue                  # не вдоль штриховки, не через выноски и размеры
                if near_vertex(sh, tuple(p0), tuple(e), VERT_PICK) or shelf_near_edge(sh, tuple(e), tuple(e2)):
                    continue                  # не через вершины контуров, полка не у кромки платы
                pts_l = [p0 + (e - p0) * s_ for s_ in np.linspace(0, 1, 30)]
                if any(b[0] - 0.4 < px < b[2] + 0.4 and b[1] - 0.4 < py < b[3] + 0.4 for px, py in pts_l
                       for b in txt_boxes):
                    continue                  # выноска не проходит через надписи
                if sum(1 for q_ in pts_l[3:] if min(pt_seg(q_, a_, b_) for a_, b_ in segs_all) < 0.7) >= 4:
                    continue                  # выноска не идёт вдоль осевой или другой линии
                if box_circle(lb, c, rr, pad=1.0) or any(
                        abs(np.linalg.norm(e + (e2 - e) * s_ - c) - rr) < 1.0 for s_ in np.linspace(0, 1, 15)):
                    continue                  # буква и полка не на своей окружности
                inside = int(xL < (lb[0] + lb[2]) / 2 < xR and yB < (lb[1] + lb[3]) / 2 < yT)
                tight = int(not box_free(_Seg, lb, pad=3.5) or any(boxes_hit(lb, b, 3.0) for b in txt_boxes))
                sc_ = (n_cross(tuple(p0), tuple(e)) - n_cross_board(tuple(p0), tuple(e)), tight, inside, pri, di, Ll)
                if best is None or sc_ < best[0]:
                    best = (sc_, r, c, rr, p0, e, e2)
    if best is None and not main_dims:
        report["errors"].append("%s: окружности выносного элемента нет места" % stem)
        r = pref[0]
        c = np.array(V(*r["c"]))
        rr = max(math.hypot(px - r["c"][0], py - r["c"][1]) for px, py in r["outer"]) * k + max(0.8 * k, 2.0)
        p0 = c + np.array([0, rr])
        e = np.array([c[0], max(p0[1], yT) + 7.0])
        best = (None, r, c, rr, p0, e, e + np.array([-7.0, 0]))
    if main_dims:
        rdet = pref[0]                         # размеры кольца уже на главном виде, выносного элемента нет
    else:
        _, rdet, cdet, rr, p0, e, e2 = best
        sh.circle(tuple(cdet), rr, E.LW_THIN)
        sh.line(tuple(p0), tuple(e), E.LW_THIN)
        sh.line(tuple(e), tuple(e2), E.LW_THIN)
        sh._lead.append(((float(p0[0]), float(p0[1])), (float(e[0]), float(e[1]))))
        sh._shelf.append(((float(e[0]), float(e[1])), (float(e2[0]), float(e2[1]))))
        sh.text((e[0] + e2[0]) / 2, e[1] + 0.8, "В", va="bottom", size=E.S50)
    # ---------------------------------------------------------------- ТТ
    tt = board_tt(d, table_rings)
    x_tt = max(sh.x0 + 4, right_ext + 8.0)
    w_tt = X_MAX - x_tt
    nlines = len(tt_lines(nb(tt), w_tt))
    tt_top = sh.stamp_top + 5 + 5.0 * nlines
    # ---------------------------------------------------------------- места под выносной элемент и таблицы
    rows_h = [[str(n), f2(dd), f2(x), f2(y)] for n, (x, y, dd) in enumerate(hl, 1)]
    wh = [14, 19, 17, 17]
    has_cut = any(r["cut"] > 1e-9 for r in rings)
    cols_r = ["Кольцо", "X, мм", "Y, мм", "Размер, мм"] + (["Срез, мм"] if has_cut else [])
    wr = [13, 16, 16, 22] + ([16] if has_cut else [])
    rows_r = [["К%d" % r["n"], f2(r["c"][0]), f2(r["c"][1]),
               "%s×%s" % tuple(f2(v_) for v_ in (ring_sizes(r, True, d["rot"]) if d["rot90"] else (r["a"], r["b"])))] +
              ([f2(r["cut"])] if has_cut else []) for r in rings] if table_rings else []
    bxd = bbox(rdet["outer"])
    big = max(bxd[2] - bxd[0], bxd[3] - bxd[1])            # габарит кольца на листе (с учётом поворота)
    kds = [kk for kk in (10, 5, 4, 2.5, 2) if big * kk <= 62 and kk > k] or [k]
    regions = lambda: (Packer(max(right_used + 6.0, xR + 46.0, 246.0), X_MAX, 286.0, tt_top + 4.0),
                       Packer(24.0, sh.x0 - 6.0, ys_bot - 9 - 6.0, 8.0))
    lay = None
    for hh in (6.0, 5.5, 5.0):
        for kd in kds[:3]:
            for hole_first in ("bl", "r"):
                R_r, R_bl = regions()
                Ld = None if main_dims else detail_layout(d, rdet, kd)
                pd = None if main_dims else R_r.place(Ld["w"], Ld["h"])
                if pd is None and not main_dims:
                    continue
                th = (len(rows_h) + 1) * hh + 7
                order = (R_bl, R_r) if hole_first == "bl" else (R_r, R_bl)
                ph = order[0].place(sum(wh), th) or order[1].place(sum(wh), th)
                if ph is None:
                    continue
                pr, parts = [], []
                if rows_r:
                    for nsplit in (1, 2, 3, 4):
                        m_ = math.ceil(len(rows_r) / nsplit)
                        parts = [rows_r[j * m_:(j + 1) * m_] for j in range(nsplit)]
                        saved = [(R.cx, R.cy, R.rh) for R in (R_bl, R_r)]
                        pr = []
                        for p in parts:
                            hp = (len(p) + 1) * hh + 7
                            q = R_bl.place(sum(wr), hp) or R_r.place(sum(wr), hp)
                            if q is None:
                                pr = None
                                break
                            pr.append(q)
                        if pr is not None:
                            break
                        for R, s_ in zip((R_bl, R_r), saved):
                            R.cx, R.cy, R.rh = s_
                    if pr is None:
                        continue
                lay = dict(hh=hh, kd=kd, Ld=Ld, pd=pd, ph=ph, pr=pr, parts=parts)
                break
            if lay:
                break
        if lay:
            break
    if lay is None:
        report["errors"].append("%s: выносной элемент и таблицы не помещаются на A3" % stem)
        kd = kds[0]
        Ld = None if main_dims else detail_layout(d, rdet, kd)
        lay = dict(hh=6.0, kd=kd, Ld=Ld, pd=None if main_dims else (250.0, 286.0), ph=(24.0, 60.0),
                   pr=[(24.0 + 75 * j, 60.0) for j in range(1 if rows_r else 0)], parts=[rows_r] if rows_r else [])
    if not main_dims:
        draw_detail(sh, lay["pd"][0], lay["pd"][1], d, rdet, lay["kd"], "В", lay["Ld"])
    hh = lay["hh"]
    sh.table(lay["ph"][0], lay["ph"][1] - 7, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм"], rows_h, wh, h=hh,
             title="Таблица отверстий")
    for j, (p, q) in enumerate(zip(lay["parts"], lay["pr"])):
        sh.table(q[0], q[1] - 7, cols_r, p, wr, h=hh,
                 title="Таблица колец" + ((" (продолжение)" if j else "") if len(lay["parts"]) > 1 else ""))
    tnotes(sh, nb(tt), x=x_tt, y=sh.stamp_top + 5, width=w_tt)
    return finish(sh, pdf, out_dir, stem, dpi, report)


def board_tt(d, table_rings):
    one = len(d["rings"]) == 1
    t = ["Плата должна соответствовать ГОСТ 23752-79, класс точности 4 по ГОСТ Р 53429-2009 (предельные "
         "отклонения размеров отверстий и проводящего рисунка).",
         "Плата односторонняя: фольга медная 35 мкм только на стороне 1, сторона 2 без меди, отверстия без "
         "металлизации.",
         "Проводящий рисунок выполнять по файлам фотошаблонов из папки %s\\%s, размеры на чертеже для контроля."
         % (GERBER_ROOT, d["gdir"]),
         "Координаты отверстий%s от центра платы (пересечение баз А и Б), вид со стороны 1." %
         ((" и центра кольца" if one else " и центров колец") if table_rings else "")]
    if not table_rings:
        t.append("Центр кольца совпадает с центром платы." if one else
                 "Центр решётки колец совпадает с центром платы.")
    if not d["rot90"]:
        t.append("Стороны %s повёрнуты на %s° против часовой стрелки относительно кромок платы (вид со стороны 1)."
                 % ("кольца" if one else "колец", f2(d["rot"], 1)))
    n_mark = 0
    if d["oriented"] and d["use_key"]:
        t.append("%s ориентировать относительно ключевого отверстия 5 по виду со стороны 1, без зеркального "
                 "отражения." % ("Кольцо" if one else "Рисунок колец"))
        if d.get("key_shift"):
            t.append("Ключевое отверстие 5 смещено от оси платы на %s мм (на оси проходит проводящий рисунок), "
                     "положение отверстия не изменять." % f2(abs(d["key_shift"])))
    elif d["oriented"] and d["mark"] is not None:
        t.append("Метку ориентации (равносторонний треугольник со стороной %s мм, вершиной к верхней на виде кромке) "
                 "нанести маркировочной краской на стороне 1 с центром в точке (%s; %s) от центра платы на готовую "
                 "плату после её получения от изготовителя печатных плат. %s ориентировать относительно метки по "
                 "виду со стороны 1, без зеркального отражения."
                 % (f2(MARK_A), f2(d["mark"][0]), f2(d["mark"][1]), "Кольцо" if one else "Рисунок колец"))
        n_mark = len(t)
    elif not d["sym"]["mirror"]:
        t.append("%s выполнять без зеркального отражения по виду со стороны 1." % ("Кольцо" if one else
                                                                                 "Рисунок колец"))
    t.append("Покрытие открытой меди горячее лужение бессвинцовым припоем, допускается замена на иммерсионное "
             "золото.")
    t.append("Паяльную маску и маркировку при изготовлении платы не наносить, метку по п. %d наносят на готовую "
             "плату." % n_mark if n_mark else "Паяльную маску и маркировку не наносить.")
    t.append("* Размер для справок.")
    t.append("Остальные ТТ по ОСТ 4ГО.070.014.")
    return t


# =============================================================================================== сборочный чертёж
L_DIM = 16.0                                 # размерная линия H слева от кромки, мм листа
R_DIM = 8.0                                  # размерная линия h (первая) справа от кромки
R_STEP = 8.0                                 # шаг размерных линий h1, h справа
ROW_DY = 8.0                                 # полки верхнего ряда позиций над головками винтов
COL_DX = 3.0                                 # начало полок левого столбца позиций от кромки
GAP_V = 8.0                                  # между низом вида спереди и верхом надписей вида сверху, мм листа
GAP_H = 12.0                                 # между видом сверху и видом на нижнюю плату, мм листа
LAB_A = 17.0                                 # надписи над видом на нижнюю плату («А», «Поз. ... не показаны»)
TOP_UP = 22.0                                # место над платой на виде сверху под полки выносок ключа и метки
TOP_DY = (6.0, 9.0, 12.0, 15.0)              # полки выносок вида сверху над кромкой платы, мм листа
KEY_LAB_W = E.cw(E.S35) * len("Ключ антенны поз. 1") + 2.0   # полка выноски ключа антенны, мм листа
KEY_SH_W = E.cw(E.S35) * len("Ключ ⌀1,6") + 2.0   # полка выноски смещённого ключа на виде на плату под верхней
VIEW_LETTERS = "АБВГДЕЖИКЛМНПРСТУФ"          # ГОСТ 2.316: без Ё, З, Й, О, Х, Ъ, Ы, Ь


def z_levels(d):
    top = d["boards"][-1]
    return dict(zA1=T_A, zB0=T_A + GAP, zB1=H_P, zM0=top["z0"], zM1=top["z1"],
                zTop=top["z1"] + float(d["mt"].get("top_h") or HEAD_H), zSMA=-FT - BL)


def h_dims(d, letters):
    """Размеры зазоров справа снизу вверх: [(плата, надпись)]; h1, h2 у плат под верхней (снизу вверх), h у верхней
    или единственной; у платы, лежащей прямо на плате патча, размера нет. Размеры не справочные: их обеспечивают
    подбором втулок или стоек с отклонением по посчитанным отклонениям высоты платы (pkg_mpdata.height_tols, пункт ТТ;
    высота накопительная, отклонения втулок и плат под платой складываются)."""
    out = []
    for i, b in enumerate(d["boards"]):
        if b["h"] < 0.05:
            continue
        lab = "h" if b is d["boards"][-1] else "h%d" % (i + 1)
        out.append((b, lab if letters else f2(b["h"])))
    return out


def front_extent(d, k):
    z = z_levels(d)
    half = max(max(b["Sm"] for b in d["boards"]), S_P) / 2 * k
    nh = len(h_dims(d, True))
    left = half + L_DIM + 6.5
    right = max(half + (R_DIM + R_STEP * (nh - 1) + 2.0 if nh else 3.0),
                k * CORNER + 6.0 + (10.0 if d.get("stud") else 7.0) + 1.5, k * 12.0 + 3.0 + 7.0 + 1.5)
    up = k * z["zTop"] + ROW_DY + 7.5 + (STACK_DY if d.get("stud") else 0.0)
    down = k * (FT + BL) + 3.5
    return dict(left=left, right=right, up=up, down=down)


def top_extent(b, k, main=True):
    """Габариты вида сверху от центра платы, мм листа. Главный вид: место под полки выносок ключа и метки над платой
    и размеры справа и снизу; вид на нижнюю плату: надписи «А» и «Поз. ... не показаны» над платой."""
    half = b["Sm"] / 2 * k
    if not main:
        right = half + 6.0 + ((KEY_SH_W + 2.0) if b.get("key_shift") and b["use_key"] else 0.0)
        return dict(left=half + 6.0, right=right, up=half + 6.0 + LAB_A, down=half + 6.0)
    if b["mark"] is not None and not b["use_key"]:    # выноска ключа антенны может уйти вправо, размер платы влево
        return dict(left=half + 19.0, right=half + 4.0 + KEY_LAB_W, up=half + TOP_UP, down=half + 14.0)
    need = b["use_key"]
    return dict(left=half + (12.0 if need else 6.0), right=half + 26.0, up=half + (TOP_UP if need else 6.0),
                down=half + 14.0)


def exec_top_extent(d, k):
    """Виды сверху исполнения: главный (верхняя или единственная плата) и у двухслойной МП вид на нижнюю плату справа:
    (левая часть, правая часть, верх, низ) от центра главного вида, мм листа."""
    te = top_extent(d["boards"][-1], k)
    if not d["two"]:
        return te["left"], te["right"], te["up"], te["down"]
    te2 = top_extent(d["boards"][0], k, main=False)
    return te["left"], te["right"] + GAP_H + te2["left"] + te2["right"], max(te["up"], te2["up"]), \
        max(te["down"], te2["down"])


GAP_V2 = 4.0                                 # между видами на платы под верхней в колонке, мм листа


def exec_layout(d, k):
    """Раскладка изображений исполнения: вид спереди, под ним главный вид сверху (верхняя или единственная плата),
    виды на платы под верхней (сверху вниз: А, Б): первый справа от главного вида сверху, второй над первым, справа от
    вида спереди. -> fe (габариты вида спереди), te, left, right (от оси вида спереди), gapv (между видом спереди и
    видами сверху), tu, td (верх и низ видов сверху от центра главного), views [(номер платы, dx, dy от центра
    главного вида сверху)], col (полуширины колонки дополнительных видов)."""
    fe = front_extent(d, k)
    te = top_extent(d["boards"][-1], k)
    L = dict(fe=fe, te=te, left=max(fe["left"], te["left"]), right=max(fe["right"], te["right"]), gapv=GAP_V,
             tu=te["up"], td=te["down"], views=[], col=None)
    idx = list(range(len(d["boards"]) - 1))[::-1]                 # платы под верхней, сверху вниз
    if not idx:
        return L
    te2 = [top_extent(d["boards"][i], k, main=False) for i in idx]
    cl, cr = max(t["left"] for t in te2), max(t["right"] for t in te2)
    x2 = (te["right"] if len(idx) == 1 else max(te["right"], fe["right"])) + GAP_H + cl
    y = 0.0
    for n, (i, t) in enumerate(zip(idx, te2)):
        if n:
            y += te2[n - 1]["up"] + GAP_V2 + t["down"]
        L["views"].append((i, x2, y))
    L["tu"], L["td"] = max(te["up"], te2[0]["up"]), max(te["down"], te2[0]["down"])
    need = y + te2[-1]["up"]                                       # верх колонки над центром главного вида сверху
    have = L["tu"] + GAP_V + fe["down"] + fe["up"]
    if len(idx) > 1 and need > have:
        L["gapv"] = GAP_V + (need - have)
    L["right"] = max(L["right"], x2 + cr)
    L["col"] = (cl, cr)
    return L


def view_arrow(sh, x, y_tip, letter, L=10.0):
    """Направление взгляда ГОСТ 2.305 (сверху вниз): стрелка к изображению, буква слева от стрелки."""
    sh.line((x, y_tip + L), (x, y_tip), E.LW_THIN)
    sh.arrow((x, y_tip), (0.0, -1.0), L=3.5, Wd=1.3)
    sh.text(x - 4.0, y_tip + L - 2.0, letter, size=E.S50)


def draw_front(sh, d, k, xc, zb, pos, letters, label=None, label_y=None):
    """Вид спереди (наблюдатель со стороны -y). zb - ордината листа для z = 0 (низ платы земли).
    pos: {'patch', 'boards': [поз. снизу вверх], 'screw', 'bush': {длина заготовки: поз.}} -> номер позиции.
    Платы МП и ярусы втулок по d['boards'] (z0, z1, tier). Размеры: H* (габарит от торца соединителя до головок
    винтов) слева, h1* и h* (зазоры) справа; позиции: верхняя (единственная) плата и винт верхним рядом, втулки по
    ярусам, платы под верхней и антенна столбцом слева между видом и размером H. У МП из нескольких плат над видом
    стрелки взгляда на виды сверху плат под верхней (d['vletters'])."""
    z = z_levels(d)
    X = lambda x: xc + k * x
    Z = lambda zz: zb + k * zz
    R = lambda x0, z0, x1, z1: sh.rect(X(x0), Z(z0), k * (x1 - x0), k * (z1 - z0))
    R(-S_P / 2, 0, S_P / 2, z["zA1"])
    R(-S_P / 2, z["zB0"], S_P / 2, z["zB1"])
    for b in d["boards"]:
        R(-b["Sm"] / 2, b["z0"], b["Sm"] / 2, b["z1"])
    for sx in (-1, 1):
        x = sx * CORNER
        R(x - ST_W / 2, z["zA1"], x + ST_W / 2, z["zB0"])                 # стойка антенны
        zlo = z["zB1"]
        for b in d["boards"]:                                             # ярусы втулок (стыки - линиями)
            sp = tier_spans(b["tier"])
            if sp and b["z0"] - zlo > 1e-6:
                R(x - BUSH_D / 2, zlo, x + BUSH_D / 2, b["z0"])
                zz = zlo
                for Lz, _ in sp[:-1]:
                    zz += Lz
                    sh.line((X(x - BUSH_D / 2), Z(zz)), (X(x + BUSH_D / 2), Z(zz)))
            zlo = b["z1"]
        if d.get("stud"):                                                 # гайка и конец шпильки над ней
            R(x - NUT_S / 2, z["zM1"], x + NUT_S / 2, z["zM1"] + NUT_H)
            R(x - STUD_D / 2, z["zM1"] + NUT_H, x + STUD_D / 2, z["zTop"])
        else:
            R(x - HEAD_D / 2, z["zM1"], x + HEAD_D / 2, z["zTop"])        # головка винта
        R(x - HEAD_D / 2, -HEAD_H, x + HEAD_D / 2, 0)                     # головка нижнего винта антенны
    R(XF - FL / 2, -FT, XF + FL / 2, 0)
    R(XF - BW / 2, -FT - BL, XF + BW / 2, -FT)
    for dz in (1.5, 3.0, 4.5, 6.0):
        sh.line((X(XF - BW / 2), Z(-FT - dz)), (X(XF + BW / 2), Z(-FT - dz)), E.LW_THIN, track=False)
    sh.center((X(0), Z(z["zSMA"] - 3)), (X(0), Z(z["zTop"] + 3)))
    sh.center((X(XF), Z(z["zSMA"] - 3)), (X(XF), Z(-FT + 3)))
    for sx in (-1, 1):
        sh.center((X(sx * CORNER), Z(-HEAD_H - 2)), (X(sx * CORNER), Z(z["zTop"] + 2)))
    if label:
        E.view_label(sh, X(0), label_y if label_y is not None else Z(z["zTop"]) + 16 + 12, label)
    half = max(max(b["Sm"] for b in d["boards"]), S_P) / 2
    # ---- H*: от торца соединителя до верха головок винтов, слева
    pb = (X(XF - BW / 2), Z(z["zSMA"]))
    pt = (X(-CORNER - HEAD_D / 2), Z(z["zTop"]))
    xH = X(-half) - L_DIM
    dimw(sh, pb, pt, xH - min(pb[0], pt[0]), "H*" if letters else f2(z["zTop"] - z["zSMA"], 1) + "*", orient="v")
    # ---- h1*, h*: зазоры между платой патча и платами МП, справа
    for i, (b, s) in enumerate(h_dims(d, letters)):
        pM = (X(b["Sm"] / 2), Z(b["z0"]))
        pB = (X(S_P / 2), Z(z["zB1"]))
        xh = X(half) + R_DIM + R_STEP * i
        dimw(sh, pM, pB, xh - max(pM[0], pB[0]), s, orient="v")
    # ---- стрелки взгляда на платы под верхней (виды сверху без верхних деталей)
    vls = list(d.get("vletters") or ([d["vletter"]] if d.get("vletter") else []))
    if len(vls) == 1:
        view_arrow(sh, X(-12.0), Z(z["zM1"]) + 1.5, vls[0])
    else:
        for i_, lt_ in enumerate(vls):
            view_arrow(sh, xc - 7.0 - 9.0 * i_, Z(z["zM1"]) + 1.5, lt_)
    # ---- позиции: верхний ряд (верхняя или единственная плата, винт)
    yr = Z(z["zTop"]) + ROW_DY
    bp = pos.get("boards") or []
    top = d["boards"][-1]
    if bp:
        xa = X(12.0)
        thin = top["tm"] * k < 2.0
        tip = (xa, Z(top["z1"])) if thin else (xa, Z(top["z0"] + top["tm"] / 2))
        pos_num(sh, tip, (xa + 3.0, yr), bp[-1], arrow=thin)
    if pos.get("stud"):                     # крепёжная группа: общая выноска, номера столбиком (гайка над шпилькой)
        tip = (X(CORNER + NUT_S * 0.2), Z(z["zM1"] + NUT_H * 0.5))
        pos_stack(sh, tip, (X(CORNER) + 6.0, yr), [pos["nut"], pos["stud"]])
    elif pos.get("screw"):
        tip = (X(CORNER + HEAD_D * 0.2), Z(z["zM1"] + HEAD_H * 0.5))
        pos_num(sh, tip, (X(CORNER) + 6.0, yr), pos["screw"])
    # ---- позиции: левый столбец (втулки по ярусам, нижняя плата, антенна) сверху вниз по высоте точки
    xs = X(-half) - COL_DX
    y_hi = Z(z["zTop"]) - 1.0 - 0.9 - H50          # надпись над полкой ниже выносной линии H
    y_lo = Z(z["zSMA"]) + 1.0
    col = []
    if pos.get("bush"):
        seen = []
        zlo = z["zB1"]
        for b in d["boards"]:
            sp = tier_spans(b["tier"])
            zz = zlo
            for Lz, Lb in sp:
                if Lb not in seen and Lb in pos["bush"]:
                    seen.append(Lb)
                    col.append(((X(-CORNER - BUSH_D / 4), Z(zz + Lz / 2)), pos["bush"][Lb], False))
                zz += Lz
            zlo = b["z1"]
    for b, n in zip(d["boards"][:-1], bp[:-1]):    # нижняя плата: у кромки, левее втулок
        thin = b["tm"] * k < 2.0
        xb = X(-b["Sm"] / 2 + 1.2)
        col.append(((xb, Z(b["z1"])) if thin else (xb, Z(b["z0"] + b["tm"] / 2)), n, thin))
    if pos.get("patch"):
        col.append(((X(-S_P / 2 + 1.2), Z(T_A / 2)), pos["patch"], False))
    col.sort(key=lambda q: -q[0][1])
    ys = shelf_heights([q[0][1] + (2.0 if q[2] else 0.0) for q in col], H50 + 2.0, y_lo, y_hi)
    for (tip, n, thin), y_ in zip(col, ys):
        pos_num(sh, tip, (xs, y_), n, left=True, arrow=thin)


def shelf_heights(targets, gap, lo, hi):
    """Высоты полок столбца позиций сверху вниз: как можно ближе к своим точкам (targets по убыванию), полки не
    теснее gap, в пределах [lo, hi]. Изотоническая подгонка: u_i = y_i + i·gap не возрастает."""
    blocks = []
    for i, t in enumerate(targets):
        blocks.append([t + i * gap, 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] < blocks[-1][0] / blocks[-1][1]:
            s, c = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += c
    u = [s / c for s, c in blocks for _ in range(c)]
    y = [ui - i * gap for i, ui in enumerate(u)]
    if y and y[0] > hi:
        y[0] = hi
        for i in range(1, len(y)):
            y[i] = min(y[i], y[i - 1] - gap)
    if y and y[-1] < lo:
        y[-1] = lo
        for i in range(len(y) - 2, -1, -1):
            y[i] = max(y[i], y[i + 1] + gap)
    return y


def top_leader(sh, c, r, s, cands, occ, box_lim=None, own=()):
    """Выноска с полкой на виде сверху СБ: перебор полок cands [(pos, ha)]. Жёстко: наклонная (12...78°), не через
    другие выноски и размеры, не ближе VERT_PICK к вершинам контуров платы, колец и метки (кроме своих own), надпись
    на свободном месте и в пределах box_lim. Лучше всего: без пересечения контуров колец и метки, с наименьшим числом
    пересечённых линий, короче. Возвращает (оценка, кончик, полка, ha, рамка надписи) или None."""
    best = None
    extra = [v for v in getattr(sh, "_obst_v", []) if v not in own]
    for n, (pos, ha) in enumerate(cands):
        tip = towards(c, pos, r) if r > 0 else (float(c[0]), float(c[1]))
        ang = math.degrees(math.atan2(abs(pos[1] - tip[1]), abs(pos[0] - tip[0])))
        if not 12.0 <= ang <= 78.0:
            continue                          # наклонная выноска: не вдоль осевых и кромок
        if any(seg_x(tip, pos, a, b) for a, b in sh._lead + sh._dims):
            continue
        if near_vertex(sh, tip, pos, VERT_PICK) or any(pt_seg(v, tip, pos) < VERT_PICK for v in extra):
            continue
        bx = shelf_boxes(pos, s, ha=ha)[0]
        if box_lim and (bx[0] < box_lim[0] or bx[2] > box_lim[2] or bx[1] < box_lim[1] or bx[3] > box_lim[3]):
            continue
        if not in_field(sh, bx) or not box_free(sh, bx, pad=0.3):
            continue
        if any(boxes_hit(bx, o) for o in occ) or any(seg_box(tip, pos, o) for o in occ):
            continue
        if shelf_near_edge(sh, (bx[0], pos[1]), (bx[2], pos[1])):
            continue
        bxp = (bx[0] - 1.0, bx[1] - 1.0, bx[2] + 1.0, bx[3] + 0.5)
        if any(seg_box(a, b, bxp) for a, b in sh._axes):
            continue                          # полка и надпись не на осевой
        nring = sum(1 for a, b in sh._ringsegs + getattr(sh, "_obst", []) if seg_x(tip, pos, a, b))
        ncr = sum(1 for a, b in sh.segs if seg_x(tip, pos, a, b))
        sc = (nring, ncr, round(math.hypot(pos[0] - tip[0], pos[1] - tip[1]) / 4.0), n)
        if best is None or sc < best[0]:
            best = (sc, tip, pos, ha, bx)
    return best


def draw_top(sh, b, k, xc, yc, main=True, report=None, where="", stud=False):
    """Вид сверху на плату b: контур, кольца, ключ (или метка), патч и его плата - невидимые (штрихи). Главный вид:
    головки винтов (у шпилек гайки и концы шпилек), выноски ключа и метки по свободному полю (не через кольца),
    размеры платы. Вид на нижнюю плату (main=False): отверстия без крепежа, без выносок и размеров."""
    Sm = b["Sm"]
    X = lambda x: xc + k * x
    Y = lambda y: yc + k * y
    pts = [(X(-Sm / 2), Y(-Sm / 2)), (X(Sm / 2), Y(-Sm / 2)), (X(Sm / 2), Y(Sm / 2)), (X(-Sm / 2), Y(Sm / 2))]
    sh.poly(pts)
    reg_contour(sh, pts, edges=True)
    # невидимые контуры платы патча и патча: под медью колец и вплотную к контуру кольца штриховая линия не рисуется
    # (рядом со сплошной линией кольца она читалась как двойной контур кольца), pkg_mpdata.hidden_pieces
    cut = [([(float(x), float(y)) for x, y in r["outer"]],
            [(float(x), float(y)) for x, y in r["inner"]] if r["inner"] else None) for r in b["rings"]]
    hid = []
    if Sm > S_P + 1e-6:
        hid.append([(-S_P / 2, -S_P / 2), (S_P / 2, -S_P / 2), (S_P / 2, S_P / 2), (-S_P / 2, S_P / 2)])
    hid.append([(float(x), float(y)) for x, y in patch_poly()])
    for q in hid:
        for a, b_ in zip(q, q[1:] + q[:1]):
            for p1, p2 in mpd().hidden_pieces(a, b_, cut):
                sh.line((X(p1[0]), Y(p1[1])), (X(p2[0]), Y(p2[1])), E.LW_THIN, ls=E.LS_HIDDEN)
    for r in b["rings"]:
        o = [(X(x), Y(y)) for x, y in r["outer"]]
        sh.poly(o)
        reg_contour(sh, o, ring=True)
        if r["inner"]:
            i_ = [(X(x), Y(y)) for x, y in r["inner"]]
            sh.poly(i_)
            reg_contour(sh, i_, ring=True)
    for x, y in corner_holes():
        if main and stud:                     # гайка (шестигранник, размер под ключ NUT_S) и конец шпильки
            rr = NUT_S / math.sqrt(3) * k
            hexa = [(X(x) + rr * math.cos(math.radians(a)), Y(y) + rr * math.sin(math.radians(a)))
                    for a in range(0, 360, 60)]
            sh.poly(hexa)
            sh.circle((X(x), Y(y)), STUD_D / 2 * k)
        elif main:
            sh.circle((X(x), Y(y)), HEAD_D / 2 * k)
        else:
            hole(sh, (X(x), Y(y)), CORNER_D / 2 * k, cross=False)
    sh.center((X(-Sm / 2 - 4), Y(0)), (X(Sm / 2 + 4), Y(0)))
    sh.center((X(0), Y(-Sm / 2 - 4)), (X(0), Y(Sm / 2 + 4)))
    ck = (X(b["key_xy"][0]), Y(b["key_xy"][1])) if b["use_key"] else (X(KEY[0]), Y(KEY[1]))
    mark_c = None
    if b["use_key"]:
        hole(sh, ck, KEY_D / 2 * k, cross=False)
    elif b["mark"] is not None:              # ключа на плате МП нет: метка ориентации, ключ антенны невидимый
        if main:                             # на главном виде ключ антенны с выноской; на виде на плату под верхней
            hole(sh, ck, KEY_D / 2 * k, cross=False, hidden=True)   # его закрывает медь колец, он не показывается
        tri = mark_tri(sh, (X(b["mark"][0]), Y(b["mark"][1])), k)
        sh._obst = getattr(sh, "_obst", []) + list(zip(tri, tri[1:] + tri[:1]))
        sh._obst_v = getattr(sh, "_obst_v", []) + [tuple(map(float, q)) for q in tri]
        mark_c = (sum(q[0] for q in tri) / 3, sum(q[1] for q in tri) / 3)
    if not main:
        if b["use_key"] and b.get("key_shift"):   # смещённый ключ: выноска вправо за кромку платы по свободному полю
            s_ = "Ключ ⌀1,6"
            cands = [((X(Sm / 2) + dxr, Y(ym)), "left") for ym in np.arange(Sm / 2 - 2.0, -Sm / 2 + 2.0, -1.5)
                     for dxr in (4.0, 6.0)]
            res = top_leader(sh, ck, KEY_D / 2 * k, s_, cands, text_boxes(sh))
            if res is None:
                if report is not None:
                    report["errors"].append("СБ%s: выноске смещённого ключа нет места на виде на плату" % where)
            else:
                lead(sh, res[1], res[2], s_, ha=res[3], arrow=True)
        return
    te = top_extent(b, k)
    lim = (xc - te["left"], yc - te["down"], xc + te["right"], yc + te["up"])
    cands = []
    for dy in TOP_DY:
        for dx in np.arange(-te["left"], te["right"] + 0.1, 3.0):
            for ha in ("left", "right"):
                cands.append(((xc + dx, Y(Sm / 2) + dy), ha))
    cands.sort(key=lambda q: (abs(q[0][1] - Y(Sm / 2) - 9.0) + 0.15 * abs(q[0][0] - xc)))
    if mark_c is not None:                   # полки справа за кромкой платы (выноска вправо по свободному полю)
        for ym in np.arange(Sm / 2 - 2.0, -Sm / 2 + 2.0, -1.5):
            for dxr in (4.0, 7.0, 10.0):
                cands.append(((X(Sm / 2) + dxr, Y(ym)), "left"))
    occ = text_boxes(sh)
    todo = []
    if b["use_key"]:
        todo.append((ck, KEY_D / 2 * k, "Ключ ⌀1,6", dict(arrow=True), ()))
    elif mark_c is not None:
        todo.append((mark_c, 0.0, "Метка ориентации", dict(arrow=False, dot=True), tuple(sh._obst_v[-3:])))
        todo.append((ck, KEY_D / 2 * k, "Ключ антенны поз. 1", dict(arrow=True), ()))
    # порядок размещения выносок: перебор (у двух выносок вторая не должна упереться в первую), лучший по сумме
    best_plan = None
    for order in itertools.permutations(range(len(todo))):
        n_lead, plan, tot, occ_ = len(sh._lead), [], [0, 0, 0], list(occ)
        for i in order:
            c, r, s, kw, own = todo[i]
            res = top_leader(sh, c, r, s, cands, occ_, box_lim=lim, own=own)
            if res is None:
                plan = None
                break
            sc, tip, pos, ha, bx = res
            tot = [tot[0] + sc[0], tot[1] + sc[1], tot[2] + sc[2]]
            plan.append((i, tip, pos, ha, bx))
            sh._lead.append((tip, pos))          # временно: следующая выноска её не пересекает
            occ_.append(bx)
        del sh._lead[n_lead:]
        if plan is not None and (best_plan is None or tot < best_plan[0]):
            best_plan = (tot, plan)
    if best_plan is None:
        if report is not None:
            report["errors"].append("СБ%s: выноскам ключа и метки нет места на виде сверху" % where)
        best_plan = (None, [(i, towards(c, (c[0] + 10, Y(Sm / 2) + 10 + 8 * i), r) if r else c,
                             (c[0] + 10, Y(Sm / 2) + 10 + 8 * i), "left", None)
                            for i, (c, r, s, kw, own) in enumerate(todo)])
    right_used = False
    corridor = (X(Sm / 2) + 0.5, Y(-Sm / 2) - 2.0, X(Sm / 2) + 17.0, Y(Sm / 2) + 2.0)
    for i, tip, pos, ha, bx in best_plan[1]:
        c, r, s, kw, own = todo[i]
        lead(sh, tip, pos, s, ha=ha, **kw)
        bx = bx or shelf_boxes(pos, s, ha=ha)[0]
        right_used |= boxes_hit(bx, corridor, 0.0) or seg_box(tip, pos, corridor)
    dimw(sh, (X(-Sm / 2), Y(-Sm / 2)), (X(Sm / 2), Y(-Sm / 2)), -9, f2(Sm) + "*", tpos=0.3)
    if right_used:                           # справа выноска ключа: размер платы слева
        dimw(sh, (X(-Sm / 2), Y(-Sm / 2)), (X(-Sm / 2), Y(Sm / 2)), -12, f2(Sm) + "*", orient="v", tpos=0.3)
    else:
        dimw(sh, (X(Sm / 2), Y(-Sm / 2)), (X(Sm / 2), Y(Sm / 2)), 12, f2(Sm) + "*", orient="v", tpos=0.3)


def hidden_pos(d, bi=0):
    """Позиции над платой номер bi (с нуля, снизу) у МП из нескольких плат (платы выше, втулки ярусов выше, крепёж):
    на виде на эту плату они не показаны."""
    ps = [b["pos"] for b in d["boards"][bi + 1:]]
    for b in d["boards"][bi + 1:]:
        ps += [d["pos_bush"][Lb] for _, Lb in tier_spans(b["tier"]) if Lb in d.get("pos_bush", {})]
    for k_ in ("pos_screw", "pos_nut", "pos_stud"):
        if d.get(k_):
            ps.append(d[k_])
    return sorted(set(ps))


def draw_exec_top(sh, d, k, xc, yc, ksheet, report, where="", lay=None):
    """Виды сверху исполнения: главный (центр xc, yc) и у МП из нескольких плат виды на платы под верхней (раскладка
    exec_layout) с надписями «А», «Б» (масштаб, если не как у листа) и «Поз. ... не показаны». Возвращает нижнюю
    границу видов, мм листа."""
    top = d["boards"][-1]
    draw_top(sh, top, k, xc, yc, True, report, where, stud=bool(d.get("stud")))
    lay = lay or exec_layout(d, k)
    vls = list(d.get("vletters") or ([d["vletter"]] if d.get("vletter") else []))
    for (bi, dx, dy), letter in zip(lay["views"], vls):
        b = d["boards"][bi]
        xc2, yc2 = xc + dx, yc + dy
        draw_top(sh, b, k, xc2, yc2, False, report, where)
        ytop = yc2 + b["Sm"] / 2 * k
        E.view_label(sh, xc2, ytop + LAB_A - 3.0, letter, None if abs(k - ksheet) < 1e-9 else E.scale_str(k))
        hp = hidden_pos(d, bi)
        s = ("Поз. %s не показана" if len(hp) == 1 else "Поз. %s не показаны") % ", ".join(str(p) for p in hp)
        wmax = sum(lay["col"]) - 2.0 if lay.get("col") else 1e9
        sz = E.S35 if E.cw(E.S35) * len(s) <= wmax else max(E.S25, min(E.S35, wmax / (E.cw(1.0) * len(s))))
        sh.text(xc2, ytop + 8.0, s, size=sz)
    return yc - lay["td"]


def build_spec(asm, D):
    """Таблица состава (ГОСТ 2.106/2.113): количество на каждое исполнение; позиции и наименования из
    pkg_mpdata.parts_list (одни с паспортом и наглядным листом): антенна, платы по возрастанию обозначений, прочие
    изделия (винт, втулка, гайка, шпилька) по длине. Позиции записываются в платы (b['pos']) и исполнения (pos_screw,
    pos_nut, pos_stud, pos_bush)."""
    n = len(D)
    ents = [dict(key=d["key"], title=d["title"], mount=d["mt"],
                 boards=[dict(des=b["des"], role=b["role"], name=b["name"]) for b in d["boards"]]) for d in D]
    parts = mpd().parts_list(ents, PATCH_DES)
    rows = [dict(section="Документация"), dict(pos="", des=asm + "СБ", name="Сборочный чертёж", q=[""] * n),
            dict(section="Сборочные единицы")]
    sect = {"board": "Детали", "stud": "Детали", "screw": "Прочие изделия", "bush": "Прочие изделия",
            "nut": "Прочие изделия"}             # шпильки из прутка: детали без чертежа (БЧ), как в pkg_mpdata
    cur = None
    for r in parts:
        s_ = (r.get("section") if r["kind"] != "asm" else None) or sect.get(r["kind"])
        if s_ and s_ != cur:
            rows.append(dict(section=s_))
            cur = s_
        q = ["1"] * n if r["kind"] == "asm" else [str(v) if v else "" for v in r["q"]]
        row = dict(pos=str(r["pos"]), des=r["des"], name=r["name"], q=q)
        if r.get("no_drawing"):
            row["bch"] = True                 # деталь без чертежа: «БЧ» в примечании, данные в наименовании и ТТ
        users = [j for j in range(n) if r["q"][j]]
        if r["kind"] == "board":
            D[r["j"]]["boards"][r["bi"]]["pos"] = r["pos"]
        elif r["kind"] in ("screw", "nut", "stud"):
            for j in users:
                D[j]["pos_" + r["kind"]] = r["pos"]
            if r["kind"] != "nut":
                row["note_key"] = (r["kind"], r["L"])
        elif r["kind"] == "bush":
            for j in users:
                D[j].setdefault("pos_bush", {})[r["L"]] = r["pos"]
            row["note_key"] = ("bush", r["L"])
        rows.append(row)
    for d in D:
        d["pos_board"] = d["boards"][-1]["pos"]
    return rows


def spec_table(sh, x, y, rows, D, h=6.5, total=164.0, title="Таблица состава"):
    """Таблица состава на поле СБ: поз., обозначение, наименование, количество на исполнение, примечание.
    Над таблицей её название (title)."""
    n = len(D)
    wpos, wdes, wq, wnote = 8.0, 34.0, 9.0, 15.0
    if title:
        sh.text(x + total / 2, y + 4, title, size=E.S35)
    wname = total - wpos - wdes - wnote - wq * n
    widths = [wpos, wdes, wname] + [wq] * n + [wnote]
    xs = [x]
    for w in widths:
        xs.append(xs[-1] + w)
    hh = 2 * h if n > 1 else h
    Ht = hh + len(rows) * h
    sh.rect(x, y - Ht, total, Ht, E.LW_MAIN, track=False)
    sh.line((x, y - hh), (x + total, y - hh), E.LW_MAIN, track=False)
    for i in range(1, len(rows)):
        sh.line((x, y - hh - i * h), (x + total, y - hh - i * h), E.LW_THIN, track=False)
    for j in range(1, len(widths)):
        top = y - h if (n > 1 and 3 < j < 3 + n) else y
        sh.line((xs[j], top), (xs[j], y - Ht), E.LW_THIN, track=False)
    if n > 1:
        sh.line((xs[3], y - h), (xs[3 + n], y - h), E.LW_THIN, track=False)

    def cell(x0, w, yc, s):
        s = str(s)
        if not s:
            return
        sz = min(E.S25, (w - 1.5) / (E.cw(1.0) * max(len(s), 1)))
        sh.text(x0 + w / 2, yc, s, size=sz, track=False)
    cell(xs[0], wpos, y - hh / 2, "Поз.")
    cell(xs[1], wdes, y - hh / 2, "Обозначение")
    cell(xs[2], wname, y - hh / 2, "Наименование")
    if n > 1:
        cell(xs[3], wq * n, y - h / 2, "Кол. на исполнение" if wq * n >= 36 else "Кол. на исп.")
        for j, d in enumerate(D):
            cell(xs[3 + j], wq, y - h - h / 2, exec_name(d["ex"]))
    else:
        cell(xs[3], wq, y - h / 2, "Кол.")
    cell(xs[3 + n], wnote, y - hh / 2, "Прим.")
    for i, r in enumerate(rows):
        yc = y - hh - i * h - h / 2
        if r.get("section"):
            s = r["section"]
            cell(xs[2], wname, yc, s)
            w = E.cw(E.S25) * len(s)
            sh.line((xs[2] + wname / 2 - w / 2, yc - 1.7), (xs[2] + wname / 2 + w / 2, yc - 1.7), E.LW_THIN,
                    track=False)                  # заголовок раздела подчёркнут (ГОСТ 2.106)
            continue
        cell(xs[0], wpos, yc, r.get("pos", ""))
        cell(xs[1], wdes, yc, r.get("des", ""))
        cell(xs[2], wname, yc, r.get("name", ""))
        for j, q in enumerate(r.get("q") or []):
            cell(xs[3 + j], wq, yc, q)
        cell(xs[3 + n], wnote, yc, r.get("note", ""))
    return y - Ht


def bush_pos_text(d, t):
    """Втулки яруса словами: «поз. 9», «поз. 12, 11 одну на другую»."""
    sp = tier_spans(t)
    ps = [str(d["pos_bush"][Lb]) for _, Lb in sp]
    return "поз. " + ", ".join(ps) + (" одну на другую" if len(ps) > 1 else "")


def two_text(d):
    """Сборка МП из нескольких плат: ярусы втулок и платы снизу вверх (для ТТ)."""
    parts = []
    for i, b in enumerate(d["boards"]):
        t, nm = b["tier"], NAME_ACC.get(b["name"], b["name"])
        if i == 0:
            parts.append(("на втулки %s положить %s плату поз. %d" % (bush_pos_text(d, t), nm, b["pos"]))
                         if tier_spans(t) else ("%s плату поз. %d положить прямо на плату патча" % (nm, b["pos"])))
        else:
            parts.append(("на неё соосно отверстиям поставить втулки %s и положить %s плату поз. %d" % (
                bush_pos_text(d, t), nm, b["pos"])) if tier_spans(t) else
                ("на неё положить %s плату поз. %d" % (nm, b["pos"])))
    return "В %s %s, %s платы кольцами вверх." % (exs_text([d], prep=True), ", ".join(parts),
                                                  "обе" if len(d["boards"]) == 2 else "все")


def sb_tt(D):
    """ТТ сборочного чертежа и ссылки примечаний таблицы состава на пункты ТТ."""
    t, notes = [], {}
    same = lambda a, b: {id(x) for x in a} == {id(x) for x in b}
    t.append("Четыре верхних винта антенны поз. 1 вывернуть, нижние винты оставить (по расчёту они входят в стойки "
             "антенны не глубже чем на %s мм)." % f2(E_BOT))
    dck = next((d["mt"].get("depth_short") for d in D if d.get("stud") and d["mt"].get("depth_short")), None) or \
        next((d["mt"].get("depth_short") for d in D if d["mt"].get("depth_short")), None)
    if dck:                                    # длина нижних винтов антенны только допущение: глубину измерить
        t.append(dck.rstrip(".") + ".")
    b_users, cuts = {}, {}
    for d in D:
        for tr_ in d["tiers"]:
            for _, Lb in tier_spans(tr_):
                us = b_users.setdefault(d["pos_bush"][Lb], [])
                if d not in us:
                    us.append(d)
            c = tr_.get("cut") if tr_.get("spacer") else None
            if c:
                kk_ = (d["pos_bush"][float(c["blank"])], float(c["to"]), float(c["blank"]))
                if d not in cuts.setdefault(kk_, []):
                    cuts[kk_].append(d)
    if cuts:                                   # исполнения указываются, если заготовку берут и другие исполнения
        parts = []
        for (pp, to, Lb), ds in sorted(cuts.items()):
            one = any(abs(L - Lb) < 1e-9 and abs(Lz - L) < 1e-9 for d in ds for Lz, L in bush_spans(d["mt"]))
            q = exs_text(ds) if not same(ds, b_users[pp]) else ""
            q = ", ".join(x for x in (q, "по одной на стойку" if one else "") if x)
            parts.append("поз. %d%s до %s±0,1 мм" % (pp, (" (%s)" % q) if q else "", f2(to)))
        t.append("Втулки " + parts[0].replace(" до ", " укоротить до ", 1) + "".join(", " + p for p in parts[1:]) + ".")
        for (_, _, Lb) in cuts:
            notes[("bush", Lb)] = "п. %d" % len(t)
        if len(D) > 1:
            t[-1] += " Укороченные втулки хранить отдельно по исполнениям."
    s_users, trims = {}, {}
    for d in D:
        if d.get("pos_screw"):
            s_users.setdefault(d["pos_screw"], []).append(d)
        tr = d["mt"].get("trim_to")
        if tr and d.get("pos_screw"):
            trims.setdefault((d["pos_screw"], float(tr), float(d["mt"]["screw_L"])), []).append(d)
    if trims:
        ttol = float(getattr(mpd(), "TRIM_TOL", TRIM_TOL))
        parts = ["поз. %d%s до %s±%s мм" % (pp, (" (%s)" % exs_text(ds)) if not same(ds, s_users[pp]) else "",
                                          f2(tr, 1), f2(ttol, 1)) for (pp, tr, _), ds in sorted(trims.items())]
        t.append("Винты " + parts[0].replace(" до ", " укоротить до ", 1) + "".join(", " + p for p in parts[1:]) + ".")
        for (_, _, L) in trims:
            notes[("screw", L)] = "п. %d" % len(t)
    er = [d["mt"].get("engage_range") or ENGAGE_RANGE for d in D]
    lo, hi = min(float(e[0]) for e in er), max(float(e[1]) for e in er)
    studs = [d for d in D if d.get("stud")]
    if studs:                                  # шпильки из прутка: отрезать, ввернуть до установки втулок и плат
        stol = float(studs[0]["mt"].get("stud_tol") or 0.5)
        turns = int(studs[0]["mt"].get("turns") or 4)
        eng = float(studs[0]["mt"].get("engage") or 1.8)
        pst = mpd().pos_text([d["pos_stud"] for d in studs])
        t.append("Шпильки %s отрезать от полиамидного резьбового прутка М2,5, предельное отклонение длины ±%s мм." % (
            pst, f2(stol, 1)))
        for d in studs:
            notes[("stud", float(d["Lstud"]))] = "п. %d" % len(t)
        t.append("Шпильки %s ввернуть через угловые отверстия платы патча в стойки антенны поз. 1 на %d оборота после "
                 "захода резьбы (ввинчивание %s мм, не больше %s мм) до установки втулок." % (
                     pst, turns, f2(eng, 1), f2(hi, 1)))
    st = [d for d in D if d["stand"]]
    flat = [d for d in D if not d["stand"]]
    if st:
        if studs and len(studs) == len(D):
            s = ("На шпильки надеть втулки (гладкие, без резьбы) до упора в плату патча, на втулки положить плату "
                 "метаповерхности кольцами вверх.")
        else:
            s = ("На угловые отверстия платы патча соосно стойкам антенны поставить втулки (гладкие, без резьбы%s), на "
                 "втулки положить плату метаповерхности кольцами вверх." % (", на шпильки надеть" if studs else ""))
        for d in D:
            if d["two"]:
                s += " " + two_text(d)
            elif d["stand"] and len(tier_spans(d["tiers"][0])) > 1:
                s += " В %s на каждую стойку ставить втулки %s." % (exs_text([d], prep=True),
                                                                     bush_pos_text(d, d["tiers"][0]))
        flat1 = [d for d in flat if not d["two"]]
        if flat1:
            s += " В %s втулок нет, плату метаповерхности положить кольцами вверх прямо на плату патча." % \
                exs_text(flat1, prep=True)
        t.append(s)
    else:
        t.append("Плату метаповерхности положить кольцами вверх прямо на плату патча." if not any(d["two"] for d in D)
                 else " ".join(two_text(d) for d in D if d["two"]))
    ob = sorted([b for d in D for b in d["boards"] if b["oriented"]], key=lambda b: b["pos"])
    if ob:
        kk = [b for b in ob if b["use_key"] and not b.get("key_shift")]
        ks = [b for b in ob if b["use_key"] and b.get("key_shift")]
        mm = [b for b in ob if not b["use_key"]]
        parts = []
        if kk:
            parts.append(("Плату поз. %d установить ключевым отверстием ⌀1,6" % kk[0]["pos"]) if len(kk) == 1 else
                         ("Платы поз. %s установить ключевыми отверстиями ⌀1,6" % ", ".join(str(b["pos"]) for b in kk))
                         + " над ключом антенны поз. 1")
        for b in ks:                           # ключ смещён вдоль кромки: рядом с ключом антенны, не над ним
            nm = "плату поз. %d" % b["pos"]
            if not parts:
                nm = nm[:1].upper() + nm[1:] + " установить"
            vw = b.get("vletter")
            parts.append("%s ключевым отверстием ⌀1,6 рядом с ключом антенны поз. 1 (ключ этой платы смещён от ключа "
                         "антенны на %s мм %s%s%s)" % (
                             nm, f2(abs(b["key_shift"])), "вправо" if b["key_shift"] > 0 else "влево",
                             (" на виде %s%s" % (vw, (" (лист %d)" % b["vsheet"]) if (b.get("vsheet") or 1) > 1
                                                 else "")) if vw else " на виде сверху",
                             ", к углу платы без колец" if (b.get("keyplace") or {}).get("free_corner") else ""))
        if mm:
            nm = ("плату поз. %d" % mm[0]["pos"]) if len(mm) == 1 else \
                ("платы поз. %s" % ", ".join(str(b["pos"]) for b in mm))
            if not parts:
                nm = nm[:1].upper() + nm[1:] + " установить"
            parts.append("%s меткой ориентации у ключа антенны поз. 1, вершиной метки к краю платы со стороны ключа"
                         % nm)
        t.append(", ".join(parts) + ". Поворот %s не допускается, от ориентации рисунка колец относительно ключа "
                 "зависят свойства антенны." % ("этой платы" if len(ob) == 1 else "этих плат"))
    sk = sorted([b for d in D for b in d["boards"] if not b["oriented"] and b["use_key"]], key=lambda b: b["pos"])
    if sk:                                     # симметричные платы с ключом ставятся по ключу, как в паспорте
        one = len(sk) == 1
        nm = ("Плату поз. %d" % sk[0]["pos"]) if one else ("Платы поз. %s" % ", ".join(str(b["pos"]) for b in sk))
        s = "%s %sустановить ключев%s ⌀1,6 над ключом антенны поз. 1, %s рисунок колец при повороте на 90° не " \
            "меняется." % (nm, "тоже " if ob else "", "ым отверстием" if one else "ыми отверстиями",
                           "её" if one else "их")
        if ob:
            t[-1] += " " + s
        else:
            t.append(s)
    scr = [d for d in D if d.get("pos_screw")]
    if scr:
        t.append("Винты %s пропустить через плат%s метаповерхности, втулки и плату патча и ввернуть в стойки антенны "
                 "поз. 1 до прилегания головки без усилия, ввинчивание в стойку %s...%s мм." % (
                     mpd().pos_text([d["pos_screw"] for d in scr]), "ы" if any(d["two"] for d in scr) else "у",
                     f2(lo, 1), f2(hi, 1)))
    alt_n = None
    if studs:
        t.append("На шпильки навернуть гайки поз. %d до прилегания без усилия." % studs[0]["pos_nut"])
    hl = [lab for d in D for _, lab in h_dims(d, True)]
    if hl:
        # высоты плат над платой патча накопительные (втулки и толщины плат под платой), поэтому размеры h не
        # справочные и обеспечиваются подбором втулок, а в колонках из стоек по пункту о них и стоек; предельное
        # отклонение каждого размера по посчитанным отклонениям высоты этой платы (поле tol набора,
        # pkg_mpdata.height_tols, замечание контроля: у нижней платы МП-1 считалось ±0,3 мм)
        hs = sorted(set(hl), key=lambda s_: (s_ == "h", s_))
        alt_any = bool(studs) and all((d["mt"].get("alt") or {}).get("tt") or (d["mt"].get("alt") or {}).get("short")
                                      for d in studs)
        pairs = []
        for d in D:
            nms = [b["name"] for b in d["boards"]]
            tl = mpd().height_tols(d["it"].get("tol"), nms) if hasattr(mpd(), "height_tols") else \
                [float(getattr(mpd(), "H_CHECK_TOL", 0.5))] * len(nms)
            for b, lab in h_dims(d, True):
                i_ = next(i for i, b_ in enumerate(d["boards"]) if b_ is b)
                pairs.append(((lab if len(D) > 1 else b["name"], d), tl[i_]))
        if hasattr(mpd(), "tol_split"):
            base_t, ex_t = mpd().tol_split(pairs)
        else:
            base_t, ex_t = float(getattr(mpd(), "H_CHECK_TOL", 0.5)), []
        segs = []
        for v, ws in ex_t:
            if len(D) == 1:                    # одно исполнение: высоты без букв, исключения по именам плат
                nm_ = ["%s платы" % NAME_GEN.get(w, w) if w else "платы" for w, _ in ws]
                segs.append("%s ±%s мм" % (", ".join(nm_[:-1]) + " и " + nm_[-1] if len(nm_) > 1 else nm_[0],
                                           f2(v, 1)))
                continue
            grp = {}
            for lab in sorted({w for w, _ in ws}, key=lambda s_: (s_ == "h", s_)):
                ds = [d for w, d in ws if w == lab]
                have = [d for d in D if any(l_ == lab for _, l_ in h_dims(d, True))]
                grp.setdefault("" if len(ds) == len(have) else exs_text(ds, prep=True), []).append(lab)
            for wh, labs in grp.items():
                segs.append("размер%s %s%s ±%s мм" % ("а" if len(labs) == 1 else "ов", ", ".join(labs),
                                                      (" в " + wh) if wh else "", f2(v, 1)))
        t.append("%s обеспечить подбором втулок%s, предельное отклонение ±%s мм%s." % (
            ("Размеры " + ", ".join(hs)) if len(D) > 1 else "Высоты плат над платой патча",
            " или стоек" if alt_any else "", f2(base_t, 1), "".join(", " + s_ for s_ in segs)))
    if studs:
        alts = [(d["key"], (d["mt"].get("alt") or {}).get("tt") or (d["mt"].get("alt") or {}).get("short"))
                for d in studs]
        if all(a for _, a in alts):             # допустимая замена шпильки, как в паспорте и на наглядном листе
            t.append("Допускается при отсутствии полиамидного прутка М2,5 вместо шпилек, гаек и втулок между платами "
                     "ставить колонки из полиамидных стоек М2,5 вилка-розетка (ВР, хвостовик %s мм) и розетка-розетка "
                     "(РР) с полиамидным винтом М2,5×%d сверху, ярусы снизу вверх. %s." % (
                         f2(getattr(mpd(), "ALT_TAIL", 6.0)), getattr(mpd(), "ALT_TOP", 6), ". ".join(
                             "%s: %s" % (k, a) for k, a in alts)))
            alt_n = len(t)
    if hasattr(mpd(), "fastener_subst"):
        # допустимые замены крепежа: одни правила и данные с паспортом и примечанием методических указаний
        # (pkg_mpdata.fastener_subst), позиции по той же таблице состава (parts_list, как build_spec)
        ents = [dict(key=d["key"], title=d["title"], mount=d["mt"],
                     boards=[dict(des=b["des"], role=b["role"], name=b["name"]) for b in d["boards"]]) for d in D]
        sub = mpd().fastener_subst(
            [dict(key=d["key"], mount=d["mt"], boards=[dict(name=b["name"], hole_clear=b["hc"],
                                                            side=int((b.get("P") or {}).get("ms_side") or 1))
                                                       for b in d["boards"]]) for d in D],
            mpd().parts_list(ents, PATCH_DES), alt_item=alt_n)
        if sub:
            t.append(sub["tt"])
    if len(D) > 1:
        nmax = max(len(d["boards"]) for d in D)
        t.append("Состав исполнений по таблице состава, втулки, крепёж и размеры %sh, H по таблице исполнений." % (
            "".join("h%d, " % i for i in range(1, nmax))))
    t.append("* Размеры для справок.")
    return t, notes


def fast_cell(mt):
    """Крепёж исполнения для таблицы исполнений: «винт М2,5×12», «винт М2,5×20 (укор. до 16,9)», «шпилька
    М2,5×32»."""
    if mt.get("fastener") == "stud":
        return "шпилька М2,5×%s" % f2(mt["stud_L"])
    if mt.get("screw_L") is None:
        return ""
    s = "винт М2,5×%s" % f2(mt["screw_L"])
    return s + ((" (укор. до %s)" % f2(mt["trim_to"], 1)) if mt.get("trim_to") else "")


def exec_rows(asm, D, short=False):
    """Таблица исполнений: столбцы, ширины по содержимому (шрифт 2,5), строки. Укорачиваемые втулки и винты с длиной
    после укорочения: «3 и 25 (укор. до 20,2)». short - в последнем столбце только ключ МП (узкая таблица)."""
    nmax = max(len(d["boards"]) for d in D)
    cols = ["Обозначение", "Платы", "Втулки, мм", "Крепёж"] + ["h%d, мм" % i for i in range(1, nmax)] + \
        ["h, мм", "H*, мм", "Метаповерхность"]
    rows = []
    for d in D:
        bt = " и ".join("+".join(f2(Lb) if abs(Lb - Lz) < 1e-9 else "%s (укор. до %s)" % (f2(Lb), f2(Lz))
                                 for Lz, Lb in tier_spans(t_)) for t_ in d["tiers"] if tier_spans(t_))
        row = [asm + d["ex"], "поз. " + ", ".join(str(b["pos"]) for b in d["boards"]), bt or "нет", fast_cell(d["mt"])]
        lows = d["boards"][:-1]
        row += [f2(lows[i]["h"]) if i < len(lows) else "нет" for i in range(nmax - 1)]
        row += [f2(d["boards"][-1]["h"]), f2(d["H"], 1), d["key"] if short else "%s %s" % (d["key"], d["title"])]
        rows.append(row)
    if short:
        cols[-1] = "МП"
    widths = [max(12.5, max(E.cw(E.S25) * len(str(r[j])) for r in [cols] + rows) + 2.5) for j in range(len(cols))]
    return cols, widths, rows


def sb_sheets(pdf, out_dir, asm, D, dpi, report):
    """Лист 1 - основное исполнение, таблица состава, таблица исполнений, ТТ; лист 2... - остальные исполнения. Если
    таблицы и ТТ на лист 1 не помещаются, таблица состава и таблица исполнений идут отдельным последним листом."""
    base, others = D[0], D[1:]
    letters = len(D) > 1
    spec = build_spec(asm, D)
    vl = iter(VIEW_LETTERS)
    for d in D:                                # буквы видов на платы под верхней: у каждого исполнения свои
        d["vletters"] = [next(vl) for _ in d["boards"][:-1]]
        d["vletter"] = d["vletters"][0] if d["vletters"] else None
        for i_, b_ in enumerate(d["boards"][:-1]):       # виды идут сверху вниз (exec_layout): первый вид у платы
            b_["vletter"] = d["vletters"][len(d["boards"]) - 2 - i_]   # прямо под верхней

    def posd(d, patch):
        return dict(patch=1 if patch else None, boards=[b["pos"] for b in d["boards"]], screw=d.get("pos_screw"),
                    nut=d.get("pos_nut"), stud=d.get("pos_stud"), bush=d.get("pos_bush") or {})

    def blk(d, kk, label=0.0):
        L_ = exec_layout(d, kk)
        w = L_["left"] + L_["right"]
        h = label + L_["fe"]["up"] + L_["fe"]["down"] + L_["gapv"] + L_["tu"] + L_["td"]
        return w, h

    k1 = None
    for kk in (2, 1, 0.5):
        w, h = blk(base, kk)
        if w <= 228 - 25 and h <= SB_TOP - 8:
            k1 = kk
            break
    if k1 is None:
        report["errors"].append("СБ лист 1: основное исполнение не помещается даже в масштабе 1:2")
        k1 = 0.5
    nsheets = 1
    # остальные исполнения на листах формы 2а: у каждого свой масштаб (не крупнее 2:1); на лист - как можно больше
    # исполнений подряд, масштабы - наибольшие, при которых виды помещаются (над основной надписью формы 2а - выше её)
    W2, LAB = 385.0, 12.0
    STAMP_X, STAMP_Y = 228.0, 23.0

    def layout2(group, km):
        ws = [blk(d, km[id(d)], LAB)[0] for d in group]
        tot = sum(ws) + 10 * (len(group) - 1)
        if tot > W2:
            return None
        pad = max(0.0, (W2 - tot) / (len(group) + 1))
        x, xs = 25 + pad, []
        for d, w in zip(group, ws):
            lim = STAMP_Y if x + w > STAMP_X else 8.0
            if SB_TOP - blk(d, km[id(d)], LAB)[1] < lim:
                return None
            xs.append(x)
            x += w + 10 + pad
        return xs

    def best_assign(group):
        best = None
        for combo in itertools.product((2, 1, 0.5), repeat=len(group)):
            km = {id(d): kk for d, kk in zip(group, combo)}
            if layout2(group, km) is not None:
                sc = (min(combo), sum(combo))
                if best is None or sc > best[0]:
                    best = (sc, km)
        return None if best is None else best[1]

    sheets2, ks = [], {}
    rest = list(others)
    while rest:                                # сначала масштаб не мельче 1:1, затем как можно больше исполнений на лист
        cand = [(m_, best_assign(rest[:m_])) for m_ in range(len(rest), 0, -1)]
        cand = [(m_, km) for m_, km in cand if km]
        good = [c for c in cand if min(c[1].values()) >= 1.0 - 1e-9]
        if cand:
            m_, km = good[0] if good else cand[0]
        else:
            m_, km = 1, {id(rest[0]): 0.5}
            report["errors"].append("СБ: исполнение %s не помещается на лист даже в масштабе 1:2" % rest[0]["ex"])
        sheets2.append(rest[:m_])
        ks.update(km)
        rest = rest[m_:]
    nsheets += len(sheets2)
    # лист, на котором стоят виды каждого исполнения: ТТ ссылаются на вид на плату с номером листа («на виде Д
    # (лист 3)»), если вид не на листе 1 с ТТ
    for b_ in base["boards"]:
        b_["vsheet"] = 1
    for i_, group in enumerate(sheets2):
        for d in group:
            for b_ in d["boards"]:
                b_["vsheet"] = 2 + i_
    tt, notes = sb_tt(D)
    for r in spec:
        nt = [x for x in ("БЧ" if r.get("bch") else "", notes.get(r.get("note_key"), "")) if x]
        if nt:
            r["note"] = ", ".join(nt)
    # ---------------------------------------------------------------- лист 1: раскладка до создания листа
    L1 = exec_layout(base, k1)
    fe = L1["fe"]
    xc = 25 + L1["left"]
    zb = SB_TOP - fe["up"]
    yc = zb - fe["down"] - L1["gapv"] - L1["tu"]
    y_views = yc - L1["td"]
    _tmp = E.Sheet("A3", title="-")                     # поля листа формы 1: левый край и верх основной надписи
    sh_x0, sh_stamp = _tmp.x0, _tmp.stamp_top
    import matplotlib.pyplot as _plt           # noqa: PLC0415
    _plt.close(_tmp.fig)
    # правая колонка: таблица состава, таблица исполнений, ТТ над основной надписью (подбор высоты строк); если ТТ
    # не помещается, таблица исполнений переносится на поле под виды, а ТТ продолжается второй колонкой слева от
    # основной надписи (ГОСТ 2.316, колонка не шире 185 мм); у длинных наименований МП в таблице исполнений только ключ
    ex_opts = [exec_rows(asm, D)] + ([exec_rows(asm, D, short=True)] if letters else [])
    items_tt = nb(tt)
    x_r, w_r = sh_x0 + 4, 180.0
    x_l = 25.0
    w_l = min(185.0, sh_x0 - 6.0 - x_l)

    def fit(on1, single=False):
        """Место таблиц и ТТ на листе 1. on1: таблица состава и таблица исполнений на листе 1, иначе на нём только
        ТТ (таблицы на отдельном листе). single: ТТ только одной колонкой над основной надписью (шаг строк меньше, но
        не меньше 4,4 мм при шрифте 2,5, ГОСТ 2.304), вторая колонка слева от основной надписи только если одной
        колонкой не помещается (замечание контроля). -> (hr, step, ex_left, ecols, ewid, erows, m_tt, y_lt) или
        None."""
        ex1 = letters and on1
        for ecols, ewid, erows in (ex_opts if ex1 else ex_opts[:1]):
            for ex_left in ((True, False) if ex1 else (False,)):  # таблица исполнений под видами, если есть место
                if ex1 and ((ex_left and 25 + sum(ewid) > 240) or (not ex_left and 246 + sum(ewid) > X_MAX + 0.5)):
                    continue
                for hr, step in (((6.5, 5.0), (6.0, 5.0), (5.5, 5.0), (5.5, 4.6), (5.0, 4.4)) if on1 else
                                 ((6.5, 5.0), (6.5, 4.6), (6.5, 4.4))):
                    if ex1 and ex_left:                # таблица под видами не касается основной надписи
                        tb = y_views - 17.0 - (len(D) + 1) * hr
                        if tb < sh_stamp + 3.0 and 25 + sum(ewid) > sh_x0 - 4.0:
                            continue
                    y_spec = (SPEC_Y - ((2 if len(D) > 1 else 1) + len(spec)) * hr) if on1 else 295.0
                    y_ex = y_spec - 12.0 - (len(D) + 1) * hr if (ex1 and not ex_left) else y_spec
                    cap_r = int((y_ex - 5.0 - 3.0 - (sh_stamp + 5)) // step) + 1
                    y_lt = y_views - 10.0
                    if ex1 and ex_left:
                        y_lt -= 7.0 + (len(D) + 1) * hr
                        if y_lt < 10.0:
                            continue
                        y_lt -= 8.0
                    cap_l = int((y_lt - 10.0) // step) + 1 if y_lt > 10.0 else 0
                    m = tt_split(items_tt, w_r, w_l, cap_r, cap_l)
                    if m is not None and (not single or m == len(items_tt)):
                        return (hr, step, ex_left, ecols, ewid, erows, m, y_lt)
        return None

    on1 = True
    choice = fit(True, True) or fit(True)
    if choice is None:                         # много позиций: таблицы на отдельный лист, на листе 1 виды и ТТ
        on1 = False
        choice = fit(False, True) or fit(False)
        say("СБ: таблица состава (%d поз.), таблица исполнений и ТТ на лист 1 не помещаются, таблицы вынесены на "
            "отдельный лист" % len([r for r in spec if r.get("pos")]))
    if choice is None:
        report["errors"].append("СБ лист 1: ТТ не помещаются даже без таблицы состава и таблицы исполнений")
        ecols, ewid, erows = ex_opts[-1]
        choice = (6.5, 4.4, False, ecols, ewid, erows, len(items_tt), 0.0)
    hr, step, ex_left, ecols, ewid, erows, m_tt, y_lt = choice
    if not on1:
        nsheets += 1
    # ---------------------------------------------------------------- лист 1
    sh = new_sheet("A3", title="Антенна с метаповерхностью\nСборочный чертёж", code=asm + "СБ",
                   scale=E.scale_str(k1), mass="", sheet="1", sheets=str(nsheets))
    draw_front(sh, base, k1, xc, zb, posd(base, True), letters)
    draw_exec_top(sh, base, k1, xc, yc, k1, report, " лист 1", L1)
    if on1:
        yt = spec_table(sh, 246, SPEC_Y, spec, D, h=hr)
        if letters:
            if ex_left:
                sh.table(25, y_views - 10.0 - 7.0, ecols, erows, ewid, h=hr, title="Таблица исполнений")
            else:
                sh.table(246, yt - 12, ecols, erows, ewid, h=hr, title="Таблица исполнений")
    tnotes(sh, items_tt[:m_tt], y=sh.stamp_top + 5, step=step, width=w_r)
    if m_tt < len(items_tt):                   # продолжение ТТ колонкой слева от основной надписи, сверху вниз
        lines = tt_lines(items_tt[m_tt:], w_l, start=m_tt + 1)
        for i_, s_ in enumerate(lines):
            sh.text(x_l, y_lt - step * i_, s_, ha="left", size=E.S25)
    stem = "01_%sСБ_Антенна_с_метаповерхностью" % asm + ("_лист1" if nsheets > 1 else "")
    res = [(stem, finish(sh, pdf, out_dir, stem, dpi, report), "%sСБ лист 1 «Антенна с метаповерхностью. Сборочный "
            "чертёж», A3, М %s, основное исполнение (%s%s)%s, ТТ" % (
                asm, E.scale_str(k1), base["key"],
                "" if not base["two"] else ", две платы, вид А на нижнюю плату" if base["nb"] == 2 else
                ", %s, виды %s на платы под верхней" % (N_PLAT.get(base["nb"], "%d плат" % base["nb"]),
                                                       " и ".join(base["vletters"])),
                (", таблица состава" + (", таблица исполнений" if letters else "")) if on1 else ""))]
    # ---------------------------------------------------------------- листы 2...
    for sn, grp in enumerate(sheets2, 2):
        sh = new_sheet("A3", code=asm + "СБ", form="2a", sheet=str(sn))
        xs2 = layout2(grp, ks) or [25.0 + sum(blk(q, ks[id(q)], LAB)[0] + 10 for q in grp[:i]) for i in range(len(grp))]
        for d, x in zip(grp, xs2):
            kk = ks[id(d)]
            L_ = exec_layout(d, kk)
            fe = L_["fe"]
            xc = x + L_["left"]
            zb = SB_TOP - LAB - fe["up"]
            lab = "Исполнение %s" % d["ex"] + ("" if abs(kk - k1) < 1e-9 else " (%s)" % E.scale_str(kk))
            draw_front(sh, d, kk, xc, zb, posd(d, False), letters, label=lab, label_y=SB_TOP - 4.0)
            yc = zb - fe["down"] - L_["gapv"] - L_["tu"]
            draw_exec_top(sh, d, kk, xc, yc, k1, report, " лист %d" % sn, L_)
        stem = "01_%sСБ_Антенна_с_метаповерхностью_лист%d" % (asm, sn)
        res.append((stem, finish(sh, pdf, out_dir, stem, dpi, report), "%sСБ лист %d (форма 2а), %s" % (
            asm, sn, ", ".join("исполнение %s (%s, М %s)" % (d["ex"], d["key"], E.scale_str(ks[id(d)])) for d in grp))))
    if not on1:                                # отдельный лист: таблица состава и таблица исполнений
        sn = nsheets
        sh = new_sheet("A3", code=asm + "СБ", form="2a", sheet=str(sn))
        wt = 180.0
        xs_ = 100.0                            # правее графы 26 (70 мм от рамки у верхнего левого угла)
        yt = spec_table(sh, xs_, SPEC_Y, spec, D, h=6.5, total=wt)
        if letters:
            ecols, ewid, erows = ex_opts[0]
            yb = yt - 14.0 - (len(D) + 1) * 6.5
            xe = xs_ if xs_ + sum(ewid) <= X_MAX + 0.5 else 25.0
            under = xe + sum(ewid) <= X_MAX + 0.5 and yb >= 9.0 and (
                yb >= sh.stamp_top + 4.0 or xe + sum(ewid) <= sh.x0 - 4.0)
            if xs_ + wt + 12.0 + sum(ewid) <= X_MAX + 0.5:         # справа от таблицы состава
                sh.table(xs_ + wt + 12.0, SPEC_Y, ecols, erows, ewid, h=6.5, title="Таблица исполнений")
            elif under:                                            # под таблицей состава
                sh.table(xe, yt - 14.0, ecols, erows, ewid, h=6.5, title="Таблица исполнений")
            else:                                                  # узкая (только ключи МП) справа
                ecols, ewid, erows = ex_opts[-1]
                if xs_ + wt + 12.0 + sum(ewid) > X_MAX + 0.5:
                    report["errors"].append("СБ лист %d: таблица исполнений не помещается" % sn)
                sh.table(xs_ + wt + 12.0, SPEC_Y, ecols, erows, ewid, h=6.5, title="Таблица исполнений")
        stem = "01_%sСБ_Антенна_с_метаповерхностью_лист%d" % (asm, sn)
        res.append((stem, finish(sh, pdf, out_dir, stem, dpi, report), "%sСБ лист %d (форма 2а), таблица состава%s" % (
            asm, sn, ", таблица исполнений" if letters else "")))
    return res


# =============================================================================================== вывод
def text_rect(t, rnd, inv, shrink=0.3):
    """Рамка надписи в мм листа (cx, cy, полуширина, полувысота, угол): у надписи, повёрнутой не на 0° и не на 90°,
    по её собственной оси (описанный прямоугольник повёрнутой надписи больше самой надписи и задевает соседние
    линии), иначе описанный прямоугольник. shrink - запас на поля шрифта."""
    bb = t.get_window_extent(rnd)
    (a0, b0), (a1, b1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
    cx, cy = (a0 + a1) / 2, (b0 + b1) / 2
    r0 = t.get_rotation()                     # исходный угол восстанавливается точно (не по модулю 180°)
    rot = r0 % 180.0
    if min(rot % 90.0, 90.0 - rot % 90.0) < 1e-6:
        return (cx, cy, abs(a1 - a0) / 2 - shrink, abs(b1 - b0) / 2 - shrink, 0.0)
    t.set_rotation(0.0)
    bb0 = t.get_window_extent(rnd)
    t.set_rotation(r0)
    (c0, d0), (c1, d1) = inv.transform([[bb0.x0, bb0.y0], [bb0.x1, bb0.y1]])
    return (cx, cy, abs(c1 - c0) / 2 - shrink, abs(d1 - d0) / 2 - shrink, rot)


def rect_corners(r):
    cx, cy, hw, hh, a = r
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return [(cx + c * u - s * v, cy + s * u + c * v) for u, v in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]


def seg_rect(p, q, r):
    """Проходит ли отрезок pq через повёрнутую рамку r (text_rect)."""
    cx, cy, hw, hh, a = r
    if hw <= 0 or hh <= 0:
        return False
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    loc = lambda x, y: ((x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c)
    return seg_box(loc(*p), loc(*q), (-hw, -hh, hw, hh))


def rects_hit(r1, r2):
    """Перекрываются ли две повёрнутые рамки (теорема о разделяющей оси)."""
    if r1[2] <= 0 or r1[3] <= 0 or r2[2] <= 0 or r2[3] <= 0:
        return False
    A, B = rect_corners(r1), rect_corners(r2)
    for poly in (A, B):
        for i in range(4):
            ex, ey = poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]
            nx, ny = -ey, ex
            pa = [nx * x + ny * y for x, y in A]
            pb = [nx * x + ny * y for x, y in B]
            if max(pa) <= min(pb) or max(pb) <= min(pa):
                return False
    return True


def check_exact(sh):
    """Дополнение к sh.check(): точное пересечение отслеживаемых линий с рамками надписей (check() проверяет линию
    по 9 точкам и пропускает надпись на длинной линии между точками; у наклонных надписей рамка по оси надписи), все
    надписи листа попарно (и таблицы), выноски параллельно штриховке меди (ГОСТ 2.316, угол меньше 20°), пересечения
    выносок между собой, выноски ближе VERT_MIN к вершинам контуров платы и колец, полки ближе SHELF_EDGE к кромке
    платы, выноски через контуры колец на видах сверху СБ."""
    sh.fig.canvas.draw()
    rnd, inv = sh.fig.canvas.get_renderer(), sh.ax.transData.inverted()
    bad = []
    tracked = set(id(t) for t in sh.texts)
    rects = []
    for t in sh.ax.texts:
        if not t.get_text().strip():
            continue
        rects.append((text_rect(t, rnd, inv), t.get_text(), id(t) in tracked))
    for r, s, tr in rects:
        if not tr:
            continue
        for p, q in sh.segs:
            if seg_rect(p, q, r):
                bad.append("текст/линия (точно): «%s» около (%.0f, %.0f)" % (s[:40], r[0], r[1]))
                break
        for p, q in getattr(sh, "_axes", []):
            if seg_rect(p, q, r):
                bad.append("текст/осевая: «%s» около (%.0f, %.0f)" % (s[:40], r[0], r[1]))
                break
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            if rects_hit(rects[i][0], rects[j][0]):
                bad.append("текст/текст (все надписи): «%s» и «%s»" % (rects[i][1][:30], rects[j][1][:30]))
    leads = getattr(sh, "_lead", [])
    for p, q in leads:
        for dl, Lc, c in hatch_bad(sh, p, q):
            bad.append("выноска почти параллельна штриховке меди (%.0f°, %.1f мм) около (%.0f, %.0f)" % (dl, Lc, *c))
        v = near_vertex(sh, p, q, VERT_MIN)
        if v is not None:
            bad.append("выноска ближе %s мм к вершине контура около (%.0f, %.0f)" % (f2(VERT_MIN), v[0], v[1]))
        if any(seg_x(p, q, a, b) for a, b in sh._ringsegs):
            bad.append("выноска пересекает контур кольца на виде сверху около (%.0f, %.0f)" % q)
    for i in range(len(leads)):
        for j in range(i + 1, len(leads)):
            if seg_x(leads[i][0], leads[i][1], leads[j][0], leads[j][1]):
                bad.append("выноски пересекаются около (%.0f, %.0f)" % leads[i][1])
    for a, b in getattr(sh, "_shelf", []):
        if shelf_near_edge(sh, a, b):
            bad.append("полка выноски ближе %s мм к кромке платы около (%.0f, %.0f)" % (f2(SHELF_EDGE), a[0], a[1]))
    return sorted(set(bad))


def finish(sh, pdf, out_dir, stem, dpi, report):
    c1, c2 = sh.check(), check_exact(sh)
    bad = c1 + c2
    report["sheets"].append(dict(stem=stem, check=c1, check_exact=c2))
    say("%-60s check() %s, точная проверка %s" % (stem, "= 0" if not c1 else "НАЕЗДЫ %d" % len(c1),
                                                  "= 0" if not c2 else "НАЕЗДЫ %d" % len(c2)))
    for b in bad:
        say("    " + b)
    sh.to_dxf(out_dir / (stem + ".dxf"))
    sh.save(pdf, out_dir / (stem + ".png"), dpi=dpi)
    return bad


def readme(out_dir, asm, D, listing):
    L = ["Чертежи ЕСКД. Антенна с метаповерхностью %s" % asm, "",
         "Сборочный чертёж антенны с метаповерхностью %sСБ (исполнения по платам метаповерхностей) и чертежи плат "
         "метаповерхностей. Антенна микрополосковая %s входит в сборку как сборочная единица, её чертежи в пакете "
         "антенны." % (asm, PATCH_DES),
         "Оформление по ГОСТ 2.301 (A3), 2.104 (форма 1, на последующих листах сборочного чертежа форма 2а), 2.304 "
         "(шрифт тип Б), 2.302 (масштабы), 2.305, 2.306 (штриховка меди), 2.307 (размеры), 2.308 (позиционный допуск "
         "рамкой под полкой выноски, базы А и Б), 2.316 (ТТ без заголовка), 2.109 и 2.113 (позиции, таблица состава "
         "с количеством на каждое исполнение, таблица исполнений, переменные размеры %sh и H, надпись «Поз. ... не "
         "показаны»), 2.417 (платы печатные)." % "".join("h%d, " % i for i in range(1, max(d["nb"] for d in D))),
         "Графы «Разраб.», «Пров.», «Т.контр.», «Н.контр.», «Утв.», литера и организация не заполнены. Код "
         "организации МГТУ условный.", "",
         "Листы. Все листы в Чертежи_ЕСКД_%s.pdf, каждый лист также в PNG и DXF (мм листа, слои CONTOUR, TEXT, "
         "HOLES)." % asm]
    L += ["  %s  %s" % s for s in listing]
    simple = sorted(p.name for p in out_dir.glob("Наглядный*"))
    if simple:
        L += ["Наглядный чертёж (простой чертёж-пояснение, не ЕСКД): " + ", ".join(simple) + "."]
    L += ["", "Платы метаповерхностей"]

    def ori_text(b):
        if b["oriented"] and b["use_key"]:
            return "ключевое отверстие ⌀1,6" + ((" смещено от оси платы на %s мм" % f2(abs(b["key_shift"])))
                                                 if b.get("key_shift") else "")
        if b["oriented"]:
            return "метка ориентации краской на стороне 1"
        return ("рисунок колец симметричен при повороте на 90°, ориентация не важна" +
                (", ключевое отверстие ⌀1,6 есть" if b["use_key"] else ", ключа и метки нет"))

    def tier_text(t):
        sp = tier_spans(t)
        if not sp:
            return "втулок нет"
        return "втулки " + " + ".join((f2(Lb) + " мм, укоротить до " + f2(Lz) + "±0,1") if abs(Lb - Lz) > 1e-9 else
                                      f2(Lb) for Lz, Lb in sp) + " мм"
    for d in D:
        mt = d["mt"]
        ex = "основное исполнение" if not d["ex"] else "исполнение " + d["ex"]
        bl = []
        for b in d["boards"]:
            bl.append("%s %s × %s × %s мм, колец %d, %s, фотошаблоны %s\\%s" % (
                b["des"], f2(b["Sm"]), f2(b["Sm"]), f2(b["tm"]), len(b["rings"]), ori_text(b), GERBER_ROOT, b["gdir"]))
        if d["two"]:
            head = "  %s %s, %s, %s. %s" % (d["key"], d["title"], ex, N_PLAT.get(d["nb"], "%d плат" % d["nb"]), " ".join(
                "%s плата %s." % (b["name"].capitalize(), s_) for b, s_ in zip(d["boards"], bl)))
            wh = [t_.get("where") or ("под нижнюю плату" if i_ == 0 else "между платами")
                  for i_, t_ in enumerate(d["tiers"])]
            mnt = ", ".join("%s %s" % (w_, tier_text(t_)) for w_, t_ in zip(wh, d["tiers"]))
            mnt = mnt[:1].upper() + mnt[1:] + "."
            gaps = "Высоты плат над платой патча %sh %s мм" % ("".join("h%d %s мм, " % (i_ + 1, f2(b["h"]))
                                                 for i_, b in enumerate(d["boards"][:-1])), f2(d["boards"][-1]["h"]))
        else:
            head = "  %s %s, %s, плата %s." % (d["key"], d["title"], ex, bl[0])
            mnt = (tier_text(d["tiers"][0])[:1].upper() + tier_text(d["tiers"][0])[1:] + ".") if d["stand"] else \
                "Втулок нет, плата лежит на плате патча."
            gaps = "Зазор h %s мм" % f2(d["boards"][-1]["h"])
        fs = mt.get("fast_short") or ""                # один текст крепежа из pkg_mpdata.mount_info во всех документах
        sc = (fs[:1].upper() + fs[1:] + ", " + (mt.get("engage_text") or "")) if fs else "Крепёж не подобран"
        L.append("%s %s %s. %s, габаритная высота H %s мм." % (head, mnt, sc, gaps, f2(d["H"], 1)))
    try:
        m_ = mpd()
    except Exception:                         # noqa: BLE001
        m_ = None
    ksh = [b for d in D for b in d["boards"] if b["use_key"] and b.get("key_shift")]
    spc = ", ".join(f2(v) for v in getattr(m_, "SPACERS", ()))
    er = D[0]["mt"].get("engage_range") or ENGAGE_RANGE
    rule = next((d["mt"].get("rule") for d in D if d["mt"].get("rule")), "")
    any_cut = any(t_.get("cut") for d in D for t_ in d["tiers"] if t_.get("spacer"))
    nbmax = max(d["nb"] for d in D)
    multi = ""
    if nbmax > 1:
        multi = (" У метаповерхности из нескольких плат втулки стоят ярусами, под нижнюю плату и между платами, все "
                 "платы кольцами вверх.")
    dck = next((d["mt"].get("depth_check") for d in D if d.get("stud") and d["mt"].get("depth_check")), None) or \
        next((d["mt"].get("depth_check") for d in D if d["mt"].get("depth_check")), None)
    L += ["", "Крепление платы метаповерхности",
          "  Четыре верхних винта антенны снимаются. На угловые отверстия платы патча, над стойками М2,5×5 антенны, "
          "ставятся гладкие полиамидные (нейлон) втулки ⌀5/⌀2,7, на втулки плата метаповерхности кольцами вверх.%s "
          "Один полиамидный винт М2,5 на стойку (или шпилька М2,5 из полиамидного резьбового прутка с "
          "полиамидной гайкой сверху) проходит через платы метаповерхности, втулки и плату патча и входит в стойку "
          "антенны на %s...%s мм. Принято, что нижний винт антенны М2,5×4 через плату земли 1,5 мм занимает нижние "
          "%s мм стойки (длина нижних винтов в паспорте антенны не указана, это допущение), поэтому ввинчивание больше "
          "%s мм недопустимо." % (multi, f2(er[0], 1), f2(er[1], 1), f2(E_BOT), f2(er[1], 1))] + \
         (["  %s." % dck.rstrip(".")] if dck else []) + [
          "  Крепёж. %s." % (rule.rstrip(".") if rule else "Ближайшая стандартная длина с ввинчиванием в пределах "
                                                             "выше"),
          ("  Втулки стандартных длин %s мм. Нестандартный зазор набирается втулками одна на другую, а если так не "
           "набрать, втулка укорачивается до размера ±0,1 мм." if any_cut else
           "  Втулки стандартных длин %s мм, без подрезки. Зазор, которого нет в ряду, набирается втулками одна на "
           "другую.") % (spc or "3, 5, 8, 10, 12, 15, 20") +
          " При зазоре меньше %s мм втулок нет, плата лежит на плате патча (или на плате под ней)." %
          f2(getattr(m_, "GM_MIN", 0.5)),
          "", "Шероховатость",
          "  Знак шероховатости на чертежах плат не ставится, так же как на платах антенны МГТУ.758754.281, "
          "МГТУ.758754.282 и на других печатных платах пакетов. Поверхности фольгированного стеклотекстолита и меди "
          "по чертежу не обрабатываются, шероховатость фрезерованного контура и сверлёных отверстий конструкцией не "
          "обусловлена (ГОСТ 2.309, п. 1.1), их качество задаёт ГОСТ 23752-79 (п. 1 ТТ плат). Знак шероховатости "
          "остальных поверхностей ставится на чертежах механически обрабатываемых деталей.",
          "", "Принятые допущения",
          "  * Предельные отклонения контура плат ±0,2 мм, толщина справочная, как у плат антенны того же "
          "изготовителя.",
          "  * Позиционный допуск отверстий ⌀0,2 (M) по формуле плавающего крепежа (отверстие 2,7 мм, винт или шпилька "
          "М2,5).",
          ] + (["  * Метка ориентации (у плат без ключевого отверстия, рисунок которых несимметричен при повороте на "
                "90°) наносится маркировочной краской не ближе 1 мм к меди и 1,5 мм к кромке. Её наносит лаборатория "
                "на готовую плату, изготовитель печатных плат маркировку не наносит. У симметричного рисунка метки и "
                "пункта ТТ об ориентации нет."]
               if any(b["mark"] is not None and not b["use_key"] for d in D for b in d["boards"]) else []) + \
         (["  * Ключевое отверстие ⌀1,6 %s смещено вдоль кромки от штатного места (%s; %s), где на остальных платах "
           "и на плате патча оно стоит на оси платы: в штатном месте проходит медь колец. Место выбрано так, чтобы от "
           "края отверстия до меди было не меньше %s мм, до втулки ⌀5 углового отверстия не меньше %s мм, до края "
           "платы не меньше %s мм. Координаты отверстия в таблице отверстий чертежа платы." % (
               ", ".join("платы %s (на %s мм)" % (b["des"], f2(abs(b["key_shift"]))) for b in ksh),
               f2(KEY[0]), f2(KEY[1]), f2(getattr(m_, "KEY_SHIFT_CU", 1.5)), f2(getattr(m_, "KEY_SHIFT_BUSH", 1.0)),
               f2(getattr(m_, "KEY_SHIFT_EDGE", 2.0)))] if ksh else []) + [
          "  * Соединитель SMA, стойки, втулки, винты, шпильки и гайки на сборочном чертеже показаны упрощённо, размер "
          "H справочный (соединитель условно показан фланцем 1,6 мм и корпусом 7,2 мм, головка винта 1,7 мм, гайка "
          "2 мм, конец шпильки над гайкой от %s мм по длине шпильки)." % f2(getattr(m_, "STUD_OVER", 1.5)),
          "  * Шпильки из резьбового прутка записаны в раздел «Детали» таблицы состава как детали без чертежа (БЧ), "
          "их размеры и материал даны в наименовании и ТТ.",
          "  * Плотность FR4 1,85 г/см³ для массы плат, масса сборки не указана."]
    txt = "\n".join(L) + "\n"
    (out_dir / "README.txt").write_bytes(txt.replace("\n", "\r\n").encode("utf-8"))


def is_inside(p, d):
    try:
        p.resolve().relative_to(d.resolve())
        return True
    except ValueError:
        return False


def main():
    ap = argparse.ArgumentParser(description="Чертежи ЕСКД набора плат метаповерхностей")
    ap.add_argument("kit")
    ap.add_argument("out")
    ap.add_argument("--dpi", type=int, default=110)
    ap.add_argument("--report", help="служебный отчёт JSON (только вне папки вывода)")
    ap.add_argument("--log", help="служебный журнал (только вне папки вывода)")
    ap.add_argument("--final", action="store_true", help="сборка пакета: при ошибках набора листы не пишутся "
                                                         "(так и по умолчанию)")
    ap.add_argument("--draft", action="store_true", help="писать листы и при ошибках набора (просмотр пробного "
                                                         "набора), код выхода всё равно 2")
    a = ap.parse_args()
    out = Path(a.out)
    for p_ in (a.report, a.log):
        if p_ and is_inside(Path(p_), out):
            raise SystemExit("служебный файл %s внутри папки вывода %s (решение 4)" % (p_, out))
    if a.final and a.draft:
        raise SystemExit("--final и --draft вместе не задаются")
    kit = json.loads(Path(a.kit).read_text(encoding="utf-8"))
    asm = kit.get("assembly") or ASSEMBLY
    items = kit.get("items") or []
    if not items:
        raise SystemExit("в наборе нет плат")
    report = dict(date=datetime.datetime.now().isoformat(timespec="seconds"), kit=str(a.kit), out=str(out), sheets=[],
                  errors=[], warnings=[], items=[])
    exs = [str(it.get("execution") or "") for it in items]
    if exs[0] != "" or len(set(exs)) != len(exs):
        report["errors"].append("исполнения: первое должно быть основным (пустым), повторов быть не должно: %s" % exs)
    keys = [str(it.get("key") or "") for it in items]
    if len(set(keys)) != len(keys):
        report["errors"].append("ключи МП повторяются: %s" % keys)
    D = [prep_item(it, len(items)) for it in items]
    des = [b["des"] for d in D for b in d["boards"]]
    if len(set(des)) != len(des):
        report["errors"].append("обозначения плат повторяются: %s" % des)
    for d in D:
        report["errors"] += ["%s: %s" % (d["key"], e) for e in d["err"]]
        report["warnings"] += ["%s: %s" % (d["key"], w) for w in d["warn"]]
        mt = d["mt"]
        bds = [dict(role=b["role"], name=b["name"], designation=b["des"], rings=len(b["rings"]),
                    hole_clearance=round(b["hc"], 3), key_clearance=round(b["kc"], 3), key_hole=b["use_key"],
                    key_xy=list(b["key_xy"]) if b["use_key"] else None, key_shift=b.get("key_shift") or 0.0,
                    sym=b["sym"], oriented=b["oriented"], mark=b["mark"], mark_side=b["mark_side"], gm=b["gm_model"],
                    h=round(b["h"], 3), gerber_dir="%s\\%s" % (GERBER_ROOT, b["gdir"]), mass_g=round(b["mass"], 2),
                    regular=b["regular"]) for b in d["boards"]]
        report["items"].append(dict(
            key=d["key"], tag=d["it"].get("tag"), designation=d["des"], execution=d["ex"], two_layer=d["two"],
            n_boards=d["nb"],
            rings=len(d["rings"]), hole_clearance=round(d["hc"], 3), key_clearance=round(d["kc"], 3),
            key_hole=d["use_key"], sym=d["sym"], oriented=d["oriented"], mark=d["mark"], mark_side=d["mark_side"],
            gm=d["gm_model"], spacer=d["stand"], tiers=[tier_spans(t) for t in d["tiers"]], bushings=bush_spans(mt),
            screw=mt.get("screw_L"), screw_calc=mt.get("screw_calc"), trim_to=mt.get("trim_to"),
            fastener=mt.get("fastener") or "screw", stud_L=mt.get("stud_L"),
            designations=[b["des"] for b in d["boards"]],
            len_range=mt.get("len_range"), engage=mt.get("eng_range"), engage_range=mt.get("engage_range"),
            stack=round(d["stack"], 3), H=round(d["H"], 3), gerber_dir=bds[0]["gerber_dir"],
            gerber_dirs=[b["gerber_dir"] for b in bds], boards=bds, mass_g=round(d["mass"], 2), regular=d["regular"]))
    for w in report["warnings"]:
        say("ВНИМАНИЕ:", w)
    pre_err = list(report["errors"])
    pdfp = out / ("Чертежи_ЕСКД_%s.pdf" % asm)
    if pre_err and not a.draft:
        say("листы не пишутся: ошибки набора (для просмотра ключ --draft)")
    else:
        if pre_err:
            say("ЧЕРНОВИК: ошибки набора, листы только для просмотра")
        out.mkdir(parents=True, exist_ok=True)
        for old in ("README_ЕСКД.txt", "eskd_report.json"):      # прежние имена этого генератора
            if (out / old).exists():
                (out / old).unlink()
                say("удалён прежний служебный файл %s" % (out / old))
        listing = []
        with PdfPages(pdfp) as pdf:
            for stem, bad, desc in sb_sheets(pdf, out, asm, D, a.dpi, report):
                listing.append((stem, desc))
            bs = sorted([b for d in D for b in d["boards"]], key=lambda b: (b["des"], b["key"], b["role"]))
            nb_of = {d["key"]: d["nb"] for d in D}
            for i, b in enumerate(bs, 2):
                stem = "%02d_%s_Плата_%s" % (i, b["des"], b["label"].replace(" ", "_"))
                board_sheet(pdf, out, stem, b, a.dpi, report)
                listing.append((stem, "%s «Плата метаповерхности %s» (%s%s), A3" % (
                    b["des"], b["label"], b["title"],
                    (", плата метаповерхности из %s" % N_PLAT_GEN.get(nb_of[b["key"]], "нескольких плат"))
                    if b["name"] else "")))
        readme(out, asm, D, listing)
        report["pdf"] = str(pdfp)
    bad = sum(len(s["check"]) + len(s["check_exact"]) for s in report["sheets"])
    say("листов %d, наездов %d, ошибок %d, предупреждений %d" % (len(report["sheets"]), bad, len(report["errors"]),
                                                                len(report["warnings"])))
    for e in report["errors"]:
        say("ОШИБКА:", e)
    if a.report:
        Path(a.report).parent.mkdir(parents=True, exist_ok=True)
        Path(a.report).write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.log:
        Path(a.log).parent.mkdir(parents=True, exist_ok=True)
        Path(a.log).write_text("\n".join(LOG) + "\n", encoding="utf-8")
    sys.exit(0 if bad == 0 and not report["errors"] else 2)


if __name__ == "__main__":
    main()
