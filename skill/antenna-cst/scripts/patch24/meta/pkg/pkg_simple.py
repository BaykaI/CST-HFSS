# -*- coding: utf-8 -*-
r"""Наглядный («попсовый», не ГОСТ) комплект к набору метаповерхностей (МП) из колец над изготовленным патчем 2,45 ГГц
с правой круговой поляризацией МГТУ.464656.281. Два или три листа A3 через C:\WORK\gostlib\simple.py:
  лист 1: из чего состоит и как поставить МП: цветной разнесённый вид МП набора с наибольшим числом плат (одна,
          две или три платы; части антенны поз. 1 подписями, ярусы втулок по одной на позицию, платы МП снизу вверх,
          крепёж: винты или шпильки с гайками),
          состав «поз., что, из чего, сколько» с позициями и наименованиями таблицы состава СБ и паспорта
          (pkg_mpdata.parts_list), порядок сборки (у МП из нескольких плат ярусы и все платы, шпильки ввернуть до втулок),
          почему важен поворот, внизу виды сверху всех плат МП над контуром патча с ключом в М 1:1;
  если правый столбец листа 1 мельче FS_MIN1 или виды сверху не помещаются на нём в М 1:1 (большой набор), виды
          сверху всех плат на отдельном листе 2 рядами групп МП в наибольшем масштабе, характеристики на листе 3;
          размер шага колец по паре колец, выносные линии которой не проходят у ключа, метки и отверстий стоек;
  лист характеристик: что показывает каждая МП против патча без МП: таблица характеристик (те же числа и тексты полос, что в
          паспорте, 2θ0,5р и «н/д» по pkg_mpdata.beam_text, вывод словами pkg_mpdata.VERDICT_WORDS), эллипсы
          поляризации (пунктиром патч без МП на средней частоте этой МП из items[i].base; без данных пунктира нет и есть
          подпись), графики K_стU и КЭ на оси по f/f₀ в общем окне частот.

  python pkg_simple.py <kit.json> <папка вывода> [--chars характеристики.json] [--draft]

Все числа, крепёж (решение 1), ключ и метка ориентации и вывод о свойстве МП берутся из единого источника
pkg_mpdata (решение 2): файл --chars, если он построен по тем же данным, иначе тот же расчёт pkg_mpdata.prepare() в
памяти. Кривые графиков и окно частот из того же файла. Геометрия колец для рисунков из mslib.ring_polys (как в
CST и Gerber).
Ошибки сборки по pkg_mpdata (HOLE_KEEP, check_geom, нет места под ключ и метку, параметры не как в расчёте и т. п.,
решение 5): код возврата 2, листы не пишутся; --draft рисует их с красными предупреждениями, код всё равно 2.
Выход: Наглядный_чертёж.pdf, Наглядный_лист1.png, Наглядный_лист2.png (и Наглядный_лист3.png у большого набора). Строки
таблицы характеристик, по которым сделан вывод, окрашены по своему изменению (verdict marks), строка вывода по выводу,
под таблицей легенда цвета. Код возврата 0, если замечаний проверки нет
(simple.check, надписи графиков, наезды надписей на линии и контуры, служебные сведения, тире и КСВН в надписях),
1 при замечаниях проверки."""
import argparse
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\patch24\meta")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import simple as S                                       # noqa: E402
from simple import fm                                    # noqa: E402
import mslib                                             # noqa: E402
import pkg_mpdata as D                                   # noqa: E402
try:                                                     # сверка ключа, метки и винта с чертежами ЕСКД
    import pkg_eskd as _ESKD                             # noqa: E402
except Exception:                                        # noqa: BLE001
    _ESKD = None
import matplotlib                                        # noqa: E402
import matplotlib.pyplot as plt                          # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages     # noqa: E402
from matplotlib.colors import to_rgb                     # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402
from matplotlib.path import Path as MPath                 # noqa: E402
from matplotlib.ticker import FixedLocator, MultipleLocator  # noqa: E402
from scipy.spatial import ConvexHull                     # noqa: E402

PL = mslib.PL
BASE = mslib.BASE
F0 = 2.45                       # ГГц, f₀ оси f/f₀
KTH, ETH = 1.4, 0.7             # пороги K_стU и КЭ
ASSEMBLY = "МГТУ.464656.544"
PATCH = "МГТУ.464656.281"
GND_DES, PB_DES = "МГТУ.758754.281", "МГТУ.758754.282"
# крепёж патча (gerber_air.py): плата 55, стойки по углам +-23,5 (D2,7), ключ D1,6 в (0; +23,5)
BB = float(BASE["S"])
CORNER, CORNER_D = BB / 2 - 4.0, 2.7
KEY, KEY_D = (0.0, BB / 2 - 4.0), 1.6
MARK_A = float(getattr(_ESKD, "MARK_A", 3.5)) if _ESKD is not None else 3.5
SPACER_D, SPACER_DI = 5.0, 2.7  # втулка нейлоновая без резьбы (решение 1)
CU, CUE = S.COLORS["медь"]
FR, FRE = S.COLORS["FR4"]
NY, NYE = S.COLORS["нейлон"]
BR, BRE = S.COLORS["латунь"]
SER = list(D.SERIES)    # цвета МП по порядку в наборе, те же, что на графиках характеристик (pkg_mpdata.SERIES)
PATCH_C = "#4d4d4d"                                     # патч без МП
GOOD, WEAK, BAD = "#dff0d3", "#fbefc6", "#f9d6d2"       # подсветка ячеек «свойство есть / слабо / нет»
KST = r"$K_{\mathrm{стU}}$"
TH05 = r"$2\theta_{0{,}5\mathrm{р}}$"
GR_M, DR_M = r"$G_R$", r"$D_R$"
COL_BOTTOM = 142.5              # низ правого столбца листа 1 (выше видов сверху), мм листа
TOP_LAB_Y = 137.5               # строка «Платы МП, вид сверху» и условные обозначения
TOP_BOARD_Y = 118.0             # верх плат на видах сверху
LEAD_W = 26.0                   # подписи выносок справа от вида сверху
VIEW_DX = 8.0                   # от левого края столбца до платы (слева размер шага колец)


def mm(v, n=1):
    """Число с десятичной запятой без лишних нулей."""
    s = fm(v, n)
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


def mhz(f):
    """Частота в МГц с округлением половины вверх, как во всех документах (pkg_mpdata.fmhz)."""
    return D.fmhz(f)


def sgn(v, n=2):
    s = fm(v, n)
    return s if s.startswith("-") or s.strip("0,") == "" else "+" + s


def rich(s):
    """Тексты pkg_mpdata для листа: K_стU, G_R, D_R формулами."""
    return str(s).replace("K_стU", KST).replace("G_R", GR_M).replace("D_R", DR_M).replace("2θ₀,₅р", TH05)


_MATH = [(KST, "\x11" * 4), (TH05, "\x12" * 6), (GR_M, "\x13" * 2), (DR_M, "\x14" * 2)]   # видимая длина формул


def wrapm(s, width_mm, fs, indent=""):
    """simple.wrap, но формулы $...$ считаются по видимой длине, а не по исходному тексту."""
    for m_, ph in _MATH:
        s = s.replace(m_, ph)
    s = s.replace("\u00a0", "\x15")           # неразрывный пробел (число и единица): по нему строка не переносится
    s = S.wrap(s, width_mm, fs, indent)
    for m_, ph in _MATH:
        s = s.replace(ph, m_)
    return s.replace("\x15", " ")


def text_h(ax, body, fs):
    """Высота абзаца на листе по отрисовке, мм (строки с формулами выше обычных, оценка по числу строк занижает)."""
    t = ax.text(0, 0, body, fontsize=fs, va="top", ha="left", linespacing=1.22)
    bb = t.get_window_extent(ax.figure.canvas.get_renderer())
    inv = ax.transData.inverted()
    h = inv.transform((0, bb.y1))[1] - inv.transform((0, bb.y0))[1]
    t.remove()
    return float(h)


def para_h(ax, body, fs, gap, measure=False):
    """Шаг до следующего абзаца block2: по числу строк, при measure не меньше высоты абзаца по отрисовке."""
    h = (body.count("\n") + 1) * fs * 0.3528 * 1.22 + (0.5 if "$" in body else 0.0)   # формулы с индексом выше строки
    if measure:
        h = max(h, text_h(ax, body, fs) + 0.4)
    return h + gap


def block2(ax, x, y, items, width_mm, fs=8.0, gap=1.2, title=None, tfs=9.0, num=None, color="k", measure=False):
    """simple.block с переносом по wrapm. Возвращает нижнюю координату. measure: шаг абзацев по отрисованной высоте
    (длинные абзацы с формулами)."""
    if title:
        ax.text(x, y, title, fontsize=tfs, weight="bold", va="top", zorder=20)
        y -= tfs * 0.3528 * 1.6
    for i, s in enumerate(items):
        pre = ("%d. " % (i + 1)) if num == "1." else ((num + " ") if num else "")
        body = wrapm(pre + s, width_mm, fs, indent="    " if pre else "")
        ax.text(x, y, body, fontsize=fs, va="top", ha="left", zorder=20, linespacing=1.22, color=color)
        y -= para_h(ax, body, fs, gap, measure)
    return y


# ====================================================================== параметры и геометрия МП
def full_params(p):
    return D.ms_full(p)


def rings(P):
    """Кольца: [(outer, inner|None, (xc, yc))] в мм платы; круглые (ms_shape 1) - многоугольниками окружностей."""
    out = []
    circ = int(P.get("ms_shape") or 0) == 1
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    for _, o, i, c in mslib.ring_polys(P):
        if circ:
            ro, ri = P["am"] / 2, P["am"] / 2 - P["wm"]
            o = [(c[0] + ro * math.cos(a), c[1] + ro * math.sin(a)) for a in t]
            i = [(c[0] + ri * math.cos(a), c[1] + ri * math.sin(a)) for a in t] if ri > 0.05 else None
        out.append((np.asarray(o, float), None if i is None else np.asarray(i, float), (float(c[0]), float(c[1]))))
    return out


def patch_poly():
    L, c, hd = BASE["Lx"], BASE["c"], BASE["hand"]
    pts = [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2), (-L / 2, L / 2 - c)]
    return np.array([(x, hd * y) for x, y in pts], float)


def _poly_moments(p):
    x, y = p[:, 0], p[:, 1]
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cr = x * y1 - x1 * y
    sg = 1.0 if cr.sum() >= 0 else -1.0
    ixx = (cr * (x * x + x * x1 + x1 * x1)).sum() / 12 * sg       # ∫x² dA
    iyy = (cr * (y * y + y * y1 + y1 * y1)).sum() / 12 * sg       # ∫y² dA
    ixy = (cr * (x * y1 + 2 * x * y + 2 * x1 * y1 + x1 * y)).sum() / 24 * sg
    return ixx, iyy, ixy


def _axis_angle(polys):
    """Направление вытянутости меди (град) и степень анизотропии по вторым моментам площади."""
    ixx = iyy = ixy = 0.0
    for o, i in polys:
        a = _poly_moments(o)
        b = _poly_moments(i) if i is not None else (0.0, 0.0, 0.0)
        ixx, iyy, ixy = ixx + a[0] - b[0], iyy + a[1] - b[1], ixy + a[2] - b[2]
    psi = 0.5 * math.degrees(math.atan2(2 * ixy, ixx - iyy))
    an = math.hypot(ixx - iyy, 2 * ixy) / max(ixx + iyy, 1e-12)
    return psi, an


def _where(x, y):
    return ("справа" if x > 0 else "слева") + " " + ("вверху" if y > 0 else "внизу")


def _pos_rel(vecs):
    """Лежат ли направления (от центра) на диагонали срезов патча ('same'), на другой ('other') или иначе ('angle')."""
    dp = np.array([1.0, -float(BASE["hand"])]) / math.sqrt(2)
    dq = np.array([1.0, float(BASE["hand"])]) / math.sqrt(2)
    s = o = 0
    for v in vecs:
        v = np.asarray(v, float)
        a, b = abs(float(v @ dp)), abs(float(v @ dq))
        if a > 1.3 * b + 1e-9:
            s += 1
        elif b > 1.3 * a + 1e-9:
            o += 1
    return "same" if (s and not o) else ("other" if (o and not s) else "angle")


def _centers(P, **over):
    Q = dict(P)
    Q.update(over)
    return [c for _, _, c in rings(Q)]


def _minus(a, b):
    return [c for c in a if not any(abs(c[0] - h[0]) < 1e-6 and abs(c[1] - h[1]) < 1e-6 for h in b)]


def geom_info(P, board):
    """Описание рисунка одной платы МП для рисунков и подписей: кольца, убранные и изменённые ячейки (ccut/cscale,
    hcut), положение рисунка относительно срезов патча diag: «cuts» (по диагонали срезов патча), «long» (по длинной
    диагонали патча, без срезов), «angle» (под углом), «sym» (рисунок не меняется при повороте на 90°). Ключ, метка,
    симметрия, петля и зазор до стоек из board (pkg_mpdata, файл характеристик)."""
    R = rings(P)
    allc = _centers(P, ccut=0, cscale=0.0, hcut=0)
    have = [c for _, _, c in R]
    miss = _minus(allc, have)                                       # чего нет на плате
    cut_cells = _minus(allc, _centers(P, cscale=0.0, hcut=0))       # угловые ячейки среза решётки
    cs = float(P.get("cscale") or 0.0)
    if abs(cs - 1.0) < 1e-6:                                         # масштаб 1 - угловые кольца как все
        cut_cells = []
    cut_removed = cut_cells if cs <= 0 else []
    cut_scaled = cut_cells if cs > 0 else []
    hole_removed = _minus(_centers(P, hcut=0), have)                # убраны у стоек (hcut)
    sym90 = bool(board.get("sym90"))
    psi_m, an_m = _axis_angle([(o, i) for o, i, _ in R])
    psi_p, _ = _axis_angle([(patch_poly(), None)])
    d = (psi_m - psi_p + 90.0) % 180.0 - 90.0     # 0: вдоль длинной диагонали патча (без срезов), ±90: вдоль срезов
    cmv = float(P.get("cm") or 0)
    rr = math.radians(float(P.get("rot") or 0))
    loop = board.get("loop")
    rel = {"same": "cuts", "other": "long", "angle": "angle"}          # _pos_rel: same - по диагонали срезов патча
    if sym90 or an_m < 1e-3:
        diag = "sym"
    elif loop and loop.get("along") in ("long_diag", "cut_diag"):
        diag = "long" if loop["along"] == "long_diag" else "cuts"
    elif cut_cells:                                    # по положению изменённых угловых ячеек
        diag = rel[_pos_rel(cut_cells)]
    elif cmv > 1e-6:                                   # срез углов колец: (+x', -y') повёрнутый на rot
        diag = rel[_pos_rel([(math.cos(rr) + math.sin(rr), math.sin(rr) - math.cos(rr))])]
    elif abs(d) < 15:
        diag = "long"
    elif abs(d) > 75:
        diag = "cuts"
    else:
        diag = "angle"
    key = bool((board.get("key") or {}).get("use"))
    kxy = (board.get("key") or {}).get("xy") or list(KEY)
    key_xy = (float(kxy[0]), float(kxy[1])) if key else KEY          # ось ключа платы МП: штатная или смещённая
    key_shift = D.key_shift(board)                                   # смещение вдоль кромки, мм (0: над ключом платы Б)
    mk = board.get("mark")
    mark = None if (key or not mk) else ((float(mk["xy"][0]), float(mk["xy"][1])), int(mk.get("side") or 1), MARK_A)
    hc = float(board.get("hole_clear") or 0.0)
    am = float(P["am"])
    pm = float(P["pm"])
    return dict(R=R, miss=miss, cut_removed=cut_removed, cut_scaled=cut_scaled, hole_removed=hole_removed,
                cut_cells_any=bool(cut_cells), mark=mark, n=len(R), nall=len(allc), sym90=sym90, diag=diag, dpsi=d,
                key=key, key_xy=key_xy, key_shift=key_shift,
                key_free_corner=bool((board.get("key") or {}).get("free_corner")), hc=hc, hole_ok=hc >= float(board.get("hole_keep") or mslib.HOLE_KEEP) - 1e-9, am=am,
                amy=float(P.get("amy") or am), pm=pm, pmy=float(P.get("pmy") or pm), wm=float(P["wm"]),
                cm=float(P.get("cm") or 0), rot=float(P.get("rot") or 0), circ=int(P.get("ms_shape") or 0) == 1,
                side=int(P.get("ms_side") or 1), cscale=cs, loop=loop, text=board.get("text_short") or "")


def eskd_check(it, n):
    """Сверка ключа, метки (по каждой плате) и винта с pkg_eskd.prep_item (печать расхождений; решает сборщик)."""
    if _ESKD is None:
        return
    try:
        q = dict(it)
        q["params"] = D.ms_keys(it["P"])
        e = _ESKD.prep_item(q, n)
    except Exception as ex:                                # noqa: BLE001
        print("  сверка с pkg_eskd.prep_item не выполнена (%s: %s)" % (type(ex).__name__, ex))
        return
    diff = []
    eb = e.get("boards") or [e]
    if len(eb) != len(it["boards"]):
        diff.append("плат %d / %d" % (len(it["boards"]), len(eb)))
    for b, x in zip(it["boards"], eb):
        gi, nm = b["gi"], (b["name"] + " плата: ") if b["name"] else ""
        if bool(x.get("use_key")) != gi["key"]:
            diff.append("%sключ %s / %s" % (nm, "есть" if gi["key"] else "нет", "есть" if x.get("use_key") else "нет"))
        if gi["key"] and x.get("use_key") and x.get("key_xy") is not None and math.hypot(
                gi["key_xy"][0] - x["key_xy"][0], gi["key_xy"][1] - x["key_xy"][1]) > 1e-6:
            diff.append("%sключ в разных местах" % nm)
        if (x.get("mark") is None) != (gi["mark"] is None):
            diff.append("%sметка %s / %s" % (nm, "нет" if gi["mark"] is None else "есть",
                                             "нет" if x.get("mark") is None else "есть"))
        elif gi["mark"] is not None and math.hypot(gi["mark"][0][0] - x["mark"][0],
                                                   gi["mark"][0][1] - x["mark"][1]) > 0.05:
            diff.append("%sметка в разных местах" % nm)
    mt = it["mt"]
    ls = e.get("Ls", e.get("screw"))
    if ls is not None and mt.get("screw_L") is not None and abs(float(ls) - float(mt["screw_L"])) > 1e-6:
        diff.append("винт М2,5×%s / ×%s" % (mt["screw_L"], mm(ls)))
    if diff:
        print("ВНИМАНИЕ: %s расходится с pkg_eskd.prep_item (здесь / ЕСКД): %s" % (it.get("key"), "; ".join(diff)))


def where_words(cells):
    q = []
    for c in cells:
        w = _where(*c)
        if w not in q:
            q.append(w)
    return " и ".join(q)


def asym_clause(gi):
    """Чем несимметричен рисунок платы и где это относительно срезов патча (для фразы «у МП-х <...>»)."""
    cuts = gi["diag"] == "cuts"
    if gi.get("loop"):
        lp = gi["loop"]
        return "петля %s × %s %s" % (mm(lp["long"], 2), mm(lp["short"], 2),
                                    "вдоль длинной диагонали патча, без срезов" if gi["diag"] == "long" else
                                    "вдоль диагонали срезов патча" if cuts else "под углом к диагоналям патча")
    if gi["cut_removed"] or gi["cut_scaled"]:
        what = ("убраны угловые кольца" if gi["cut_removed"] else
                "угловые кольца %s" % ("крупнее" if gi["cscale"] > 1 else "мельче"))
        return what + (" там же, где срезы патча" if cuts else " в других углах, не там, где срезы патча")
    if gi["cm"] > 1e-6:
        return "срезаны углы колец" + (" по той же диагонали, что у патча" if cuts else " по другой диагонали, чем у патча")
    if gi["diag"] == "long":
        return "рисунок вытянут вдоль длинной диагонали патча, без срезов"
    if cuts:
        return "рисунок вытянут вдоль диагонали срезов патча"
    return "рисунок повёрнут под углом к диагоналям патча"


def rel_words(gi):
    """Короткое пояснение положения изменённых углов относительно срезов патча (для подписей под видом)."""
    if gi["diag"] not in ("cuts", "long"):
        return ""
    cuts = gi["diag"] == "cuts"
    if gi["cut_cells_any"]:
        return "там же, где срезы патча" if cuts else "не там, где срезы патча"
    return "по той же диагонали, что срезы патча" if cuts else "по другой диагонали, чем срезы патча"


def orient_words(gi):
    """Как узнать правильное положение платы без ключа."""
    if gi["cut_removed"]:
        return "убранные угловые кольца %s" % where_words(gi["cut_removed"])
    if gi["cut_scaled"]:
        return "%s угловые кольца %s" % ("крупные" if gi["cscale"] > 1 else "мелкие", where_words(gi["cut_scaled"]))
    if gi["cm"] > 1e-6:
        return "срезанные углы колец как на рисунке"
    return "рисунок как на виде сверху"


def patch_cut_words():
    return "справа внизу и слева вверху" if BASE["hand"] > 0 else "справа вверху и слева внизу"


def mark_pts(c, a):
    h = a * math.sqrt(3) / 2
    return [(c[0] - a / 2, c[1] - h / 2), (c[0] + a / 2, c[1] - h / 2), (c[0], c[1] + h / 2)]


# ====================================================================== крепление МП (решение 1, из pkg_mpdata)
def tiers_of(mt):
    """Ярусы втулок крепления снизу вверх (pkg_mpdata mount.tiers; старый вид: один ярус pieces/cut)."""
    if mt.get("tiers"):
        return list(mt["tiers"])
    return [dict(spacer=bool(mt.get("spacer")), pieces=list(mt.get("pieces") or []), cut=mt.get("cut"))]


def tier_spans(t):
    """Втулки яруса на одну стойку снизу вверх: [(длина в сборе, длина заготовки)]."""
    if not t.get("spacer"):
        return []
    out = [(float(p), float(p)) for p in t.get("pieces") or []]
    if t.get("cut"):
        out.append((float(t["cut"]["to"]), float(t["cut"]["blank"])))
    return out


def tier_h(t):
    """Высота яруса втулок в сборе, мм."""
    return float(sum(L for L, _ in tier_spans(t)))


def spacer_words(mt):
    """Втулки МП словами, как в паспорте (mount.spacer_text): «на каждую стойку втулка 3 мм», у двухслойной МП по
    ярусам; без втулок «втулок нет, плата МП лежит на плате патча»."""
    if mt.get("spacer_text"):
        return mt["spacer_text"]
    if not mt.get("spacer"):
        return "втулок нет, плата МП лежит на плате патча"
    sp = [mm(Lb, 2) for t in tiers_of(mt) for _, Lb in tier_spans(t)]
    return "на каждую стойку втулки %s мм" % " + ".join(sp)


def screw_words(mt):
    """Крепёж словами, как в паспорте (mount.fast_short): «винт М2,5×12», «шпилька М2,5×32±0,5 мм с гайкой М2,5»."""
    if mt.get("fast_short"):
        return mt["fast_short"]
    if mt.get("screw_short"):
        return "винт " + mt["screw_short"]
    L = mt.get("screw_L")
    if L is None:
        return "винт М2,5 длиной %s (нет в ряду)" % mm(mt.get("screw_calc") or 0, 2)
    return "винт М2,5×%d%s" % (L, (", укоротить до %s мм" % mm(mt["trim_to"], 1)) if mt.get("trim_to") else "")


def engage_words(mt):
    """«ввинчивание в стойку 1,9 мм» (mount.engage_text)."""
    if mt.get("engage_text"):
        return mt["engage_text"]
    return ("ввинчивание в стойку %s мм" % fm(mt["engage"], 1)) if mt.get("engage") is not None else ""


def spacer_h(mt):
    """Высота всех ярусов втулок, мм."""
    return float(sum(tier_h(t) for t in tiers_of(mt)))


# ====================================================================== характеристики (решение 2, из pkg_mpdata)
def _arr(v):
    return None if v is None else np.array([np.nan if x is None else x for x in v], float)


def col_of(meta, chars, cv, kind=None):
    """Столбец листа 2: опорные частоты, характеристики chars (pkg_mpdata), кривые, вывод."""
    if not chars:
        return dict(ok=False)
    ref = [float(f) for f in meta.get("ref_freqs") or D.REF_DEF]
    cv = cv or {}
    return dict(ok=True, ref=ref, f0=float(meta.get("f0") or ref[len(ref) // 2]), band=meta.get("band") or
                [ref[0], ref[-1]], ch=chars, verdict=meta.get("verdict"), kind=kind, what=meta.get("what"),
                f=_arr(cv.get("f")), K=_arr(cv.get("K")), fa=_arr(cv.get("fa")), ra=_arr(cv.get("ke_axis")))


def at(c, sect, name, f):
    return (((c.get("ch") or {}).get(sect) or {}).get(name) or {}).get(D.fk(f))


def ke0(c):
    return at(c, "KE", "axis_at", c["f0"]) if c.get("ok") else None


def pol_words(e):
    return D.pol_words(e) if e is not None else ""


# ====================================================================== проверки листа
def _bb_mm(t, r, inv):
    bb = matplotlib.text.Text.get_window_extent(t, r)
    (x0, y0), (x1, y1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
    return x0, y0, x1, y1


def _ticklabels(a):
    out = []
    for axis in (a.xaxis, a.yaxis):
        lo, hi = sorted(axis.get_view_interval())
        for tk in axis.get_major_ticks():
            if lo - 1e-9 <= tk.get_loc() <= hi + 1e-9 and tk.label1.get_visible():
                out.append(tk.label1)
    return out


def all_texts(fig, ax, subaxes):
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    items = []

    def add(t, src):
        s = t.get_text().strip()
        if not s or not t.get_visible():
            return
        items.append((s.replace("\n", " ")[:40], *_bb_mm(t, r, inv), src, t))
    for t in ax.texts:
        add(t, "лист")
    for k, a in enumerate(subaxes):
        for t in a.texts:
            add(t, "гр%d" % k)
        for t in _ticklabels(a):
            add(t, "гр%d" % k)
        for t in (a.xaxis.label, a.yaxis.label, a.title):
            add(t, "гр%d" % k)
        lg = a.get_legend()
        if lg:
            for t in lg.get_texts():
                add(t, "гр%d" % k)
    return items


def _seg_hits_box(p, q, b):
    """Пересекает ли отрезок pq прямоугольник b = (x0, y0, x1, y1) (отсечение Лианга - Барски)."""
    x0, y0, x1, y1 = b
    dx, dy = q[0] - p[0], q[1] - p[1]
    t0, t1 = 0.0, 1.0
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dy, p[1] - y0), (dy, y1 - p[1])):
        if abs(pp) < 1e-12:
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


def geometry_segments(fig, ax):
    """Отрезки всех линий и контуров на основных осях листа (мм), включая стрелки выносок и размеров."""
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    segs = []

    def add_poly(pts, owner, closed):
        pts = np.asarray(pts, float)
        n = len(pts)
        for i in range(n if closed else n - 1):
            segs.append((pts[i], pts[(i + 1) % n], owner))
    for ln in ax.lines:
        if ln.get_visible() and ln.get_linewidth() > 0:
            add_poly(ln.get_xydata(), ln, False)
    for p in ax.patches:
        if not p.get_visible() or p.get_linewidth() <= 0 or p.get_edgecolor()[3] == 0:
            continue
        for poly in p.get_path().to_polygons(p.get_patch_transform()):
            add_poly(poly, p, True)
    for t in ax.texts:
        ap = getattr(t, "arrow_patch", None)
        if ap is None or not t.get_visible():
            continue
        try:
            t.update_positions(r)
            res = ap._get_path_in_displaycoord()
            paths = res[0] if isinstance(res, tuple) else res
            paths = paths if isinstance(paths, list) else [paths]
            for pth in paths:
                for poly in pth.to_polygons(closed_only=False):
                    add_poly(inv.transform(poly), t, False)
        except Exception:                                # noqa: BLE001
            pass
    return segs


def service_patterns(raw):
    """Служебные сведения (решение 4): пути, runs, kit, имена скриптов и файлов JSON, теги прогонов."""
    tags = {str(raw.get("base_tag") or "b0")} | {str(it.get("tag")) for it in raw.get("items") or [] if it.get("tag")}
    for it in raw.get("items") or []:
        for t in it.get("tol") or []:
            tags.add(str(t["tag"] if isinstance(t, dict) else t))
    pats = [("путь", re.compile(r"[A-Za-z]:[\\/]|[\\/]WORK[\\/]", re.I)), ("runs", re.compile(r"(?<![\w])runs(?![\w])")),
            ("kit", re.compile(r"(?<![\w])kit", re.I)), ("скрипт", re.compile(r"\.py\b|\.json\b|\bpkg_\w+|\bmslib\b")),
            ("поле набора", re.compile(r"\b(?:gerber_dir|base_tag|ref_freqs|cuts_dir)\b"))]
    pats += [("тег %s" % t, re.compile(r"(?<![\w.])%s(?![\w])" % re.escape(t))) for t in sorted(tags)]
    return pats


def text_rules(fig, ax, subaxes, name, service):
    """Решение 4 и правила пользователя в надписях листа: служебные сведения, тире, КСВН."""
    bad = 0
    texts = [t.get_text() for t in ax.texts]
    for a in subaxes:
        texts += [t.get_text() for t in list(a.texts) + [a.title, a.xaxis.label, a.yaxis.label]]
    for s in texts:
        for what, rx in service:
            if rx.search(s):
                print("  [%s] служебное (%s) в надписи: «%s»" % (name, what, s.replace("\n", " ")[:60]))
                bad += 1
        for ch in ("\u2014", "\u2013"):
            if ch in s:
                print("  [%s] тире в надписи: «%s»" % (name, s.replace("\n", " ")[:60]))
                bad += 1
        if "КСВН" in s:
            print("  [%s] КСВН в надписи: «%s»" % (name, s[:60]))
            bad += 1
    return bad


def check_sheet(fig, ax, subaxes, name, service=()):
    """simple.check (надписи листа) + надписи графиков + наезды надписей на линии и контуры + решение 4.
    Возвращает число замечаний."""
    bad = S.check(fig, ax, name)
    items = all_texts(fig, ax, subaxes)
    for i in range(len(items)):
        a = items[i]
        if a[5] != "лист" and (a[1] < 4.5 or a[3] > S.W - 4.5 or a[2] < 4.5 or a[4] > S.H - 4.5):
            print("  [%s] за рамкой: %s" % (name, a[0]))
            bad += 1
        for k in range(i + 1, len(items)):
            b = items[k]
            if a[5] == "лист" and b[5] == "лист":
                continue                                   # уже проверено simple.check
            ox = min(a[3], b[3]) - max(a[1], b[1])
            oy = min(a[4], b[4]) - max(a[2], b[2])
            if ox > 0.3 and oy > 0.3:
                print("  [%s] наезд: «%s» / «%s» (%.1f x %.1f мм)" % (name, a[0], b[0], ox, oy))
                bad += 1
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    tb = []
    for a in subaxes:
        bb = a.get_tightbbox(r)
        (x0, y0), (x1, y1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
        tb.append((x0, y0, x1, y1))
    for i in range(len(tb)):
        for k in range(i + 1, len(tb)):
            ox = min(tb[i][2], tb[k][2]) - max(tb[i][0], tb[k][0])
            oy = min(tb[i][3], tb[k][3]) - max(tb[i][1], tb[k][1])
            if ox > 0.3 and oy > 0.3:
                print("  [%s] графики %d и %d перекрываются (%.1f x %.1f мм)" % (name, i, k, ox, oy))
                bad += 1
    # надписи листа против линий и контуров (кроме своей выноски); графики - против надписей листа
    segs = geometry_segments(fig, ax)
    for it in items:
        if it[5] != "лист":
            continue
        t = it[6]
        b = (it[1] + 0.2, it[2] + 0.2, it[3] - 0.2, it[4] - 0.2)
        if b[0] >= b[2] or b[1] >= b[3]:
            continue
        for p, q, owner in segs:
            if owner is t or owner is getattr(t, "_owner", None):
                continue
            if _seg_hits_box(p, q, b):
                print("  [%s] надпись на линии: «%s» (%.1f; %.1f)" % (name, it[0], (p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
                bad += 1
                break
        for k, bx in enumerate(tb):
            ox = min(b[2], bx[2]) - max(b[0], bx[0])
            oy = min(b[3], bx[3]) - max(b[1], bx[1])
            if ox > 0.3 and oy > 0.3:
                print("  [%s] надпись на графике %d: «%s»" % (name, k, it[0]))
                bad += 1
    # подписи на графиках против кривых
    for k, a in enumerate(subaxes):
        pts_lines = []
        for ln in a.lines:
            if ln.get_visible() and getattr(ln, "_curve", False):
                pts_lines.append(inv.transform(a.transData.transform(ln.get_xydata())))
        for t in a.texts:
            if not t.get_text().strip():
                continue
            x0, y0, x1, y1 = _bb_mm(t, r, inv)
            b = (x0 + 0.15, y0 + 0.15, x1 - 0.15, y1 - 0.15)
            if any(_seg_hits_box(pl[i], pl[i + 1], b) for pl in pts_lines for i in range(len(pl) - 1)):
                print("  [%s] подпись на кривой графика %d: «%s»" % (name, k, t.get_text()[:30]))
                bad += 1
    bad += text_rules(fig, ax, subaxes, name, service)
    return bad


# ====================================================================== мелкие помощники рисования
def shade(c, k):
    r, g, b = to_rgb(c)
    return (r * k, g * k, b * k)


def T(ax, x, y, s, **kw):
    return S.txt(ax, x, y, s, **kw)


def ball2(ax, tip, c, n, r=3.0, fs=8.0):
    """Номер позиции в кружке; выноска от края кружка до точки tip (не под цифрой)."""
    v = np.asarray(tip, float) - np.asarray(c, float)
    L = float(np.hypot(*v))
    if L > r:
        p = np.asarray(c, float) + v / L * r
        S.line(ax, [p, tip], lw=0.5, z=18)
    ax.add_patch(Circle(c, r, fc="white", ec="k", lw=0.8, zorder=19))
    ax.text(c[0], c[1], str(n), fontsize=fs if len(str(n)) < 3 else fs - 1.5, ha="center", va="center",
            weight="bold", zorder=20)
    ax.plot(*tip, "o", ms=2.0, color="k", zorder=19)


def color_tag(ax, x, y, col, w=4.0, h=3.2):
    ax.add_patch(Rectangle((x, y - h / 2), w, h, fc=col, ec="none", lw=0, zorder=12))


def line_legend(ax, x, y, entries, fs=7.0):
    """Образцы линий: entries - (цвет, ls, подпись, маркер или None)."""
    cx = x
    for col, ls, s, mk in entries:
        if mk == "+":
            S.line(ax, [(cx + 2.5, y), (cx + 5.5, y)], color=col, lw=0.6, z=12)
            S.line(ax, [(cx + 4.0, y - 1.5), (cx + 4.0, y + 1.5)], color=col, lw=0.6, z=12)
        elif mk == "tri":
            ax.add_patch(Polygon(mark_pts((cx + 4.0, y), 3.2), closed=True, fc=col, ec=col, lw=0.3, zorder=12))
        elif mk == "o":
            ax.add_patch(Circle((cx + 4.0, y), 1.6, fc="none", ec=col, lw=0.7, zorder=12))
        else:
            S.line(ax, [(cx, y), (cx + 8.0, y)], color=col, lw=0.8, ls=ls, z=12)
        T(ax, cx + 9.5, y, s, fs=fs)
        cx += 9.5 + len(s) * 0.58 * fs * 0.3528 + 6.0
    return cx


# ====================================================================== разнесённый вид (аксонометрия)
class Iso:
    """Простейшая аксонометрия с художником: элементы добавляются от дальних к ближним, снизу вверх."""

    def __init__(self, az=33.0, el=26.0):
        a, e = math.radians(az), math.radians(el)
        self.ca, self.sa, self.ce, self.se = math.cos(a), math.sin(a), math.cos(e), math.sin(e)
        self.items = []
        self.anchor = {}

    def uv(self, pts):
        p = np.asarray(pts, float).reshape(-1, 3)
        xp = p[:, 0] * self.ca - p[:, 1] * self.sa
        yp = p[:, 0] * self.sa + p[:, 1] * self.ca
        return np.column_stack([xp, yp * self.se + p[:, 2] * self.ce])

    def yp(self, x, y):
        return x * self.sa + y * self.ca

    def add(self, kind, uv, **st):
        self.items.append((kind, np.asarray(uv, float), st))

    def poly3(self, pts, **st):
        self.add("poly", self.uv(pts), **st)

    def line3(self, pts, **st):
        self.add("line", self.uv(pts), **st)

    def circle3(self, xc, yc, z, r, n=36, **st):
        t = np.linspace(0, 2 * np.pi, n, endpoint=False)
        self.poly3(np.column_stack([xc + r * np.cos(t), yc + r * np.sin(t), np.full(n, z)]), **st)

    def box(self, x0, x1, y0, y1, z0, z1, fc, ec, lw=0.5):
        self.poly3([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], fc=shade(fc, 0.80), ec=ec, lw=lw)
        self.poly3([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], fc=shade(fc, 0.68), ec=ec, lw=lw)
        self.poly3([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], fc=fc, ec=ec, lw=lw)

    def cyl(self, xc, yc, z0, z1, r, fc, ec, lw=0.45, cap=None, hole=None):
        c0 = self.uv([(xc, yc, z0)])[0]
        c1 = self.uv([(xc, yc, z1)])[0]
        t = np.linspace(np.pi, 2 * np.pi, 25)
        lo0 = np.column_stack([c0[0] + r * np.cos(t), c0[1] + r * self.se * np.sin(t)])
        lo1 = np.column_stack([c1[0] + r * np.cos(t[::-1]), c1[1] + r * self.se * np.sin(t[::-1])])
        self.add("poly", np.vstack([lo0, lo1]), fc=shade(fc, 0.86), ec=ec, lw=lw)
        tt = np.linspace(0, 2 * np.pi, 49)
        self.add("poly", np.column_stack([c1[0] + r * np.cos(tt), c1[1] + r * self.se * np.sin(tt)]),
                 fc=cap if cap is not None else fc, ec=ec, lw=lw)
        if hole:                                   # сквозное отверстие втулки на верхнем торце
            self.add("poly", np.column_stack([c1[0] + hole * np.cos(tt), c1[1] + hole * self.se * np.sin(tt)]),
                     fc="#9a9a9a", ec=ec, lw=lw * 0.8)
        return c0, c1

    def side_pt(self, xc, yc, z, r, side):
        """Точка на силуэте вертикального цилиндра (side = -1 слева, +1 справа)."""
        c = self.uv([(xc, yc, z)])[0]
        return np.array([c[0] + side * r, c[1]])

    def bbox(self):
        a = np.vstack([it[1] for it in self.items])
        return a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()

    def render(self, ax, X0, Y0, K, z=3.0):
        for kind, uv, st in self.items:
            pts = np.column_stack([X0 + K * uv[:, 0], Y0 + K * uv[:, 1]])
            if kind == "poly":
                ax.add_patch(Polygon(pts, closed=True, fc=st.get("fc", "none"), ec=st.get("ec", "k"), lw=st.get("lw", 0.5),
                                     ls=st.get("ls", "-"), zorder=st.get("z", z)))
            else:
                ax.plot(pts[:, 0], pts[:, 1], color=st.get("color", "k"), lw=st.get("lw", 0.6), ls=st.get("ls", "-"),
                        zorder=st.get("z", z), solid_capstyle="round", dash_capstyle="butt")


def exploded_scene(it):
    """Сцена разнесённого вида одной МП (Iso с якорями позиций в координатах u, v). Крепление по решению 1: ярусы
    втулок и платы МП снизу вверх (у МП из двух или трёх плат: втулки, плата, втулки, плата...), длинные винты сверху
    (в стойки патча). Каждая плата МП поднята так, чтобы было видно то, что под ней (патч, кольца нижней платы)."""
    I = Iso()
    hb, ga, td = BASE["hb"], BASE["ga"], BASE["td"]
    sb = BB / 2
    boards, mt = it["boards"], it["mt"]
    tiers = (tiers_of(mt) + [dict(spacer=False)] * len(boards))[:len(boards)]
    tcu = 0.45                                # медь земли (условно утолщена, чтобы была видна)
    E = 8.0                                   # разнос по высоте, мм модели
    zA0, zA1 = 0.0, hb
    zS0 = zA1 + E
    zS1 = zS0 + ga
    zB0 = zS1 + E
    zB1 = zB0 + td
    pp = patch_poly()
    below_yp, z = max(I.yp(x, y) for x, y in pp), zB1
    lay = []
    for b, t in zip(boards, tiers):
        sm, tm = float(b["P"]["Sm"]) / 2, float(b["P"]["tm"])
        gh = tier_h(t)
        yp_ms = min(I.yp(x, y) for x in (-sm, sm) for y in (-sm, sm))
        zM0 = max(z + (0.6 * E + gh + E if gh > 0 else E), z + (below_yp - yp_ms) * I.se / I.ce + 3.0)
        # втулки яруса стоят прямо на угловых отверстиях платы под ними: столбик у переднего угла начинается на своём
        # отверстии и не читается как деталь, висящая над полем колец; плата над втулками поднята (разнесена)
        lay.append(dict(b=b, t=t, sm=sm, tm=tm, gh=gh, zM0=zM0, zM1=zM0 + tm, zG1=z + gh, zG0=z))
        z = zM0 + tm
        pts = [tuple(p) for o, _, _ in b["gi"]["R"] for p in o] or [(x, y) for x in (-sm, sm) for y in (-sm, sm)]
        below_yp = max(I.yp(x, y) for x, y in pts)
    top = lay[-1]
    stud = mt.get("fastener") == "stud"
    Lw = float(mt.get("stud_L") or 10) if stud else float(mt.get("trim_to") or mt.get("screw_L") or
                                                         mt.get("screw_calc") or 10)
    zW0 = top["zM1"] + E
    zN0 = zW0 + Lw + 0.6 * E                     # гайка над шпилькой (разнесено)
    zsma = zA0 - tcu - 1.6 - 2.6 * E             # верх фланца SMA (вынесен вниз, чтобы не прятался под платой А)
    corners = [(sx * CORNER, sy * CORNER) for sx in (-1, 1) for sy in (-1, 1)]
    corners.sort(key=lambda c: -I.yp(*c))        # от дальних к ближним
    cl = min(corners, key=lambda c: I.uv([(c[0], c[1], 0)])[0][0])   # крайняя левая на рисунке
    cr = max(corners, key=lambda c: I.uv([(c[0], c[1], 0)])[0][0])   # крайняя правая
    ztop = (zN0 + D.NUT_H) if stud else (zW0 + Lw + 1.8)
    for x, y in corners:                         # оси крепежа (видны в промежутках)
        I.line3([(x, y, zA0 - tcu - 3.0), (x, y, ztop + 2.0)], color="#777777", lw=0.35, ls=(0, (8, 2, 1.5, 2)))
    xf = BASE["xf"]
    # ---- SMA (вынесен вниз) и жила до платы А
    I.cyl(xf, 0.0, zsma - 1.6 - 9.5, zsma - 1.6, 3.2, BR, BRE)
    I.box(xf - 6.35, xf + 6.35, -6.35, 6.35, zsma - 1.6, zsma, BR, BRE)
    I.line3([(xf, 0.0, zsma), (xf, 0.0, zA0 - tcu)], color=CUE, lw=1.1)
    I.anchor["sma"] = I.side_pt(xf, 0.0, zsma - 1.6 - 5.0, 3.2, -1)
    # ---- плата А: медь снизу, FR4, нижние винты патча
    for x, y in corners:
        I.cyl(x, y, zA0 - tcu - 1.7, zA0 - tcu, 2.3, NY, NYE)
    I.box(-sb, sb, -sb, sb, zA0 - tcu, zA0, CU, CUE, lw=0.4)
    I.box(-sb, sb, -sb, sb, zA0, zA1, FR, FRE)
    for x, y in corners:
        I.circle3(x, y, zA1, CORNER_D / 2, fc="white", ec="#555555", lw=0.4)
    I.circle3(*KEY, zA1, KEY_D / 2, fc="white", ec="#555555", lw=0.4)
    I.circle3(xf, 0.0, zA1, 0.75, fc="white", ec="#555555", lw=0.4)
    I.anchor["A"] = I.uv([(-sb, 0.3 * sb, (zA0 + zA1) / 2)])[0]
    # ---- между А и Б: стойки 5 мм, жила SMA и закоротка (вытянуты по разносу)
    mid = [("s", x, y) for x, y in corners] + [("pin", xf, 0.0), ("sh", 0.0, 0.0)]
    mid.sort(key=lambda q: -I.yp(q[1], q[2]))
    for kind, x, y in mid:
        if kind == "s":
            I.cyl(x, y, zS0, zS1, 2.4, NY, NYE)
        else:
            I.line3([(x, y, zA1), (x, y, zB0)], color=CUE if kind == "pin" else CU, lw=1.1)
    I.anchor["S5"] = I.side_pt(cl[0], cl[1], (zS0 + zS1) / 2, 2.4, -1)
    # ---- плата Б: FR4, патч сверху
    I.box(-sb, sb, -sb, sb, zB0, zB1, FR, FRE)
    I.poly3(np.column_stack([pp, np.full(len(pp), zB1)]), fc=CU, ec=CUE, lw=0.5)
    I.circle3(0.0, 0.0, zB1, 1.2, fc=shade(CU, 0.75), ec=CUE, lw=0.3)
    for x, y in corners:
        I.circle3(x, y, zB1, CORNER_D / 2, fc="white", ec="#555555", lw=0.4)
    I.circle3(*KEY, zB1, KEY_D / 2, fc="white", ec="#555555", lw=0.4)
    I.anchor["B"] = I.uv([(-sb, 0.3 * sb, (zB0 + zB1) / 2)])[0]
    L_, c_, hd = BASE["Lx"], BASE["c"], BASE["hand"]
    I.anchor["cut"] = I.uv([(L_ / 2 - c_ / 2 + 0.6, hd * (-L_ / 2 + c_ / 2 + 0.6), zB1)])[0]
    # ---- ярусы втулок и платы МП снизу вверх; ось ключей видна в промежутках между платами
    zlo = zB1
    for li, L in enumerate(lay):
        b, gi, sm = L["b"], L["b"]["gi"], L["sm"]
        zk = L["zM1"] + 0.01 if (gi["key"] and not gi["key_shift"]) else L["zM0"]
        I.line3([(KEY[0], KEY[1], zlo), (KEY[0], KEY[1], zk)], color=S.HV, lw=0.8, ls=(0, (6, 2, 1.5, 2)))
        if li == 0:                               # видимая часть оси ключа под первой платой МП
            hull_pts = I.uv([(x, y, z_) for x in (-sm, sm) for y in (-sm, sm) for z_ in (L["zM0"], L["zM1"])])
            hull = MPath(hull_pts[ConvexHull(hull_pts).vertices])
            zs = np.linspace(zlo, L["zM0"], 200)
            vis = [z_ for z_ in zs if not hull.contains_point(I.uv([(KEY[0], KEY[1], z_)])[0])]
            zv = max(vis) if vis else zlo
            I.anchor["keyline"] = I.uv([(KEY[0], KEY[1], zlo + 0.55 * (zv - zlo))])[0]
        if L["gh"] > 0:
            sp = tier_spans(L["t"])                       # втулки яруса снизу вверх (каждая своя позиция)
            for x, y in corners:
                zz = L["zG0"]
                for Lz, _ in sp:
                    I.cyl(x, y, zz, zz + Lz, SPACER_D / 2, NY, NYE, hole=SPACER_DI / 2)
                    zz += Lz
            zz = L["zG0"]
            for pi_, (Lz, _) in enumerate(sp):
                I.anchor["G%d_%d" % (li, pi_)] = I.side_pt(cr[0], cr[1], zz + Lz / 2, SPACER_D / 2, 1)
                zz += Lz
        I.box(-sm, sm, -sm, sm, L["zM0"], L["zM1"], FR, FRE)
        side = gi["side"]
        for o, i, _ in gi["R"]:
            I.poly3(np.column_stack([o, np.full(len(o), L["zM1"])]), fc=CU if side > 0 else shade(FR, 0.9), ec=CUE,
                    lw=0.35, ls="-" if side > 0 else (0, (2, 1.5)))
            if i is not None:
                I.poly3(np.column_stack([i, np.full(len(i), L["zM1"])]), fc=FR if side > 0 else shade(FR, 0.9),
                        ec=CUE, lw=0.35, ls="-" if side > 0 else (0, (2, 1.5)))
        for x, y in corners:
            I.circle3(x, y, L["zM1"], CORNER_D / 2, fc="white", ec="#555555", lw=0.4)
        if gi["key"]:
            I.circle3(*gi["key_xy"], L["zM1"], KEY_D / 2, fc="white", ec="#555555", lw=0.4)
        elif gi["mark"] and gi["mark"][1] == 1:
            (mx, my), _, ma = gi["mark"]
            I.poly3([(x, y, L["zM1"]) for x, y in mark_pts((mx, my), ma)], fc="#222222", ec="#222222", lw=0.3)
        I.anchor["M%d" % li] = I.uv([(0.55 * sm, -sm, (L["zM0"] + L["zM1"]) / 2)])[0]
        zlo = L["zM1"]
    # ---- крепёж сверху (сквозь платы МП, втулки и плату Б в стойку патча): винты или шпильки с гайками
    for x, y in corners:
        I.cyl(x, y, zW0, zW0 + Lw, 1.2, NY, NYE, lw=0.35)
        if stud:
            I.cyl(x, y, zN0, zN0 + D.NUT_H, D.NUT_S / 2 + 0.4, NY, NYE, hole=1.25)
        else:
            I.cyl(x, y, zW0 + Lw, zW0 + Lw + 1.8, 2.3, NY, NYE)
    if stud:
        I.anchor["W"] = I.side_pt(cr[0], cr[1], zW0 + 0.6 * Lw, 1.2, 1)
        I.anchor["N"] = I.side_pt(cr[0], cr[1], zN0 + D.NUT_H / 2, D.NUT_S / 2 + 0.4, 1)
    else:
        I.anchor["W"] = I.side_pt(cr[0], cr[1], zW0 + Lw + 0.9, 2.3, 1)
    return I


# ====================================================================== лист 1
CHARS_SHEET = 2                 # номер листа характеристик (3, если виды сверху на отдельном листе)
FS_MIN1 = 6.2                   # кегль правого столбца листа 1 не мельче этого, иначе виды сверху на отдельном листе
COL_BOTTOM_SPLIT = 20.0         # низ правого столбца листа 1, когда виды сверху на отдельном листе


def fit_font(kit, items, parts, bottom, fs_max=7.0, fs_min=5.4, rotation=True):
    """Наибольший кегль правого столбца листа 1 (шаг 0,2), при котором столбец кончается не ниже bottom; None, если
    не помещается и при fs_min."""
    fs = fs_max
    while fs >= fs_min - 1e-9:
        f_, a_ = plt.subplots(figsize=(S.W / 25.4, S.H / 25.4))
        a_.set_xlim(0, S.W)
        a_.set_ylim(0, S.H)
        yb, _ = right_column(a_, kit, items, fs, parts, rotation)
        plt.close(f_)
        if yb >= bottom:
            return round(fs, 1)
        fs -= 0.2
    return None


def sheet1(Sh, kit, items, pdf, png, service, draft, parts, split=False, fs=None, tv_plan_=None, rotation=True):
    """Лист 1: разнесённый вид, состав, порядок сборки, поворот (rotation=False: на листе видов сверху); без split
    внизу виды сверху всех плат."""
    fig, ax = Sh.new_sheet(1, "Из чего состоит и как поставить метаповерхность", foot1(kit, items))
    col_bottom = COL_BOTTOM_SPLIT if split else COL_BOTTOM
    if fs is None:                                    # кегль правого столбца: столбец кончается выше видов сверху
        fs = fit_font(kit, items, parts, col_bottom, rotation=rotation) or 5.4
    yb, pos = right_column(ax, kit, items, fs, parts, rotation)
    bad = 0
    if yb < col_bottom:
        print("  [лист 1] правый столбец заходит на виды сверху (низ %.1f мм)" % yb)
        bad += 1
    # ------------------------------------------------ разнесённый вид (МП с наибольшим числом плат, из равных первая)
    it0 = max(items, key=lambda q: len(q["boards"]))
    I = exploded_scene(it0)
    u0, v0, u1, v1 = I.bbox()
    box = (34.0, (30.0 if split else COL_BOTTOM + 11.0), 164.0, 258.0)
    K = min((box[2] - box[0]) / (u1 - u0), (box[3] - box[1]) / (v1 - v0))
    X0 = (box[0] + box[2]) / 2 - K * (u0 + u1) / 2
    Y0 = (box[1] + box[3]) / 2 - K * (v0 + v1) / 2
    I.render(ax, X0, Y0, K)
    dx0, dx1 = X0 + K * u0, X0 + K * u1
    dy1 = Y0 + K * v1
    rest_ = [it for it in items if it is not it0]
    others = [it["key"] for it in rest_]

    def _fz(it):
        return ((it.get("mt") or (it.get("c") or {}).get("mount") or it.get("mount") or {}).get("fastener") or "")
    f0_ = _fz(it0)
    diff_f = [it["key"] for it in rest_ if _fz(it) and f0_ and _fz(it) != f0_]
    tail_ = ""
    if diff_f:                               # коротко, чтобы не наезжать на заголовок таблицы состава
        tail_ = ", у %s %s" % (D.join_and(diff_f), "винт вместо шпильки" if f0_ == "stud" else
                               "шпилька вместо винта")
    nb0 = len(it0["boards"])
    of_n = {2: "двух плат", 3: "трёх плат"}.get(nb0, "%d плат" % nb0)
    less = [it for it in rest_ if len(it["boards"]) != nb0]          # МП с другим числом плат
    if less and not tail_:
        by_n = {}
        for it in less:
            by_n.setdefault(len(it["boards"]), []).append(it["key"])
        tail_ = "".join(", у %s %s" % (D.join_and(ks), {1: "одна плата", 2: "плат две", 3: "плат три"}.get(n_, ""))
                        for n_, ks in sorted(by_n.items()))
        ttl = "Разнесённый вид (%s из %s%s, порядок тот же)" % (it0["key"], of_n, tail_)
    elif it0["two"]:
        ttl = ("Разнесённый вид (%s из %s, остальные так же%s)" % (it0["key"], of_n, tail_) if tail_ else
               "Разнесённый вид (на рисунке %s из %s%s)" % (
                   it0["key"], of_n, ", остальные ставятся так же" if others else ""))
    else:
        ttl = ("Разнесённый вид (%s, остальные так же%s)" % (it0["key"], tail_) if tail_ else
               "Разнесённый вид (на рисунке %s, остальные ставятся так же)" % it0["key"])
    T(ax, 12.0, 271.0, ttl, fs=9, weight="bold", va="top")
    A = {k: (X0 + K * v[0], Y0 + K * v[1]) for k, v in I.anchor.items()}
    patch_labels(ax, A, dx0)                          # части антенны поз. 1 подписями, номер позиции 1 у скобки
    k0 = it0["key"]
    right = [("W", pos[(k0, "W")])] + ([("N", pos[(k0, "N")])] if (k0, "N") in pos else [])
    for li in range(len(it0["boards"])):
        right.append(("M%d" % li, pos[(k0, "M", li)]))
        pi_ = 0
        while "G%d_%d" % (li, pi_) in A and (k0, "G", li, pi_) in pos:
            right.append(("G%d_%d" % (li, pi_), pos[(k0, "G", li, pi_)]))
            pi_ += 1
    place_balls(ax, A, right, dx1 + 9.0)
    kl = A["keyline"]
    gis = [b["gi"] for b in it0["boards"]]
    if all(g["key"] and not g["key_shift"] for g in gis):
        klab = "ключи ⌀1,6\nна одной оси"
    elif all(g["key"] for g in gis):
        klab = "ключи ⌀1,6 на одной оси\n(у нижней платы ключ\nсмещён вдоль кромки)" if (
            gis[0]["key_shift"] and not any(g["key_shift"] for g in gis[1:])) else \
            "ключи ⌀1,6 у одной кромки\n(смещённый ключ рядом\nс осью ключей)"
    elif any(g["mark"] and not g["sym90"] for g in gis):
        klab = "ключ платы Б\n(на плате МП\nметка-треугольник)"
    else:
        klab = "ключ платы Б\n(у платы МП ключа нет,\nположение любое)"
    S.lead(ax, kl, (dx0 - 4.0, kl[1] + 9.0), klab, fs=7.0, ha="right")
    ct = A["cut"]
    S.lead(ax, ct, (dx1 + 1.0, ct[1] - 9.0), "срезанные\nуглы патча", fs=7.0)
    xa = (dx0 + dx1) / 2
    ax.annotate("", xy=(xa, dy1 + 8.0), xytext=(xa, dy1 + 1.0), zorder=15,
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color=S.HV, mutation_scale=9))
    T(ax, xa + 2.0, dy1 + 5.0, "излучение вверх", fs=7.0, color=S.HV)
    S.swatch_legend(ax, 14.0, (22.0 if split else COL_BOTTOM + 3.0), [(CU, CUE, "медь"), (FR, FRE, "FR4"),
                                                                      (NY, NYE, D.PA), (BR, BRE, "SMA")], fs=7.0)
    # ------------------------------------------------ виды сверху всех плат МП (если не на отдельном листе)
    if not split:
        top_views(ax, items, draft, plan=tv_plan_)
    bad += check_sheet(fig, ax, [], "лист 1", service)
    Sh.save(pdf, fig, png)
    return bad


VIEWS_Y_LAB, VIEWS_Y_BOT = 268.0, 16.5   # лист видов сверху: строка заголовка и низ поля
ROT_FS = 7.4                             # кегль блока «Почему важен поворот» на листе видов сверху


def rotation_on_views(items, draft):
    """Помещается ли блок «Почему важен поворот» под видами сверху на отдельном листе (тогда его нет на листе 1)."""
    k, rows = tv_plan(items, draft, 8.0, S.W - 8.0, VIEWS_Y_LAB - 4.5 - VIEWS_Y_BOT, True)
    if k is None:
        return False
    free = VIEWS_Y_LAB - 4.5 - VIEWS_Y_BOT - sum(h for _, _, h in rows)
    need = _block_h(rotation_text(items), S.W - 24.0, ROT_FS, 0.7) + ROT_FS * 0.3528 * 1.6 + 6.0
    return free >= need


def sheet_views(Sh, kit, items, pdf, png, service, draft, n, rotation=False):
    """Отдельный лист видов сверху всех плат МП (большой набор): группы МП рядами, масштаб наибольший; если есть место,
    под видами блок «Почему важен поворот»."""
    fig, ax = Sh.new_sheet(n, "Платы метаповерхностей, вид сверху", foot1(kit, items))
    plan = tv_plan(items, draft, 8.0, S.W - 8.0, VIEWS_Y_LAB - 4.5 - VIEWS_Y_BOT, True)
    top_views(ax, items, draft, y_lab=VIEWS_Y_LAB, y_bot=VIEWS_Y_BOT, multirow=True, plan=plan,
              label="Вид со стороны колец")
    if rotation and plan[0] is not None:
        y0 = VIEWS_Y_LAB - 4.5 - sum(h for _, _, h in plan[1]) - 2.0
        block2(ax, 12.0, y0, rotation_text(items), S.W - 24.0, fs=ROT_FS, gap=0.7, title="Почему важен поворот",
               tfs=9.0)
    bad = check_sheet(fig, ax, [], "лист %d" % n, service)
    Sh.save(pdf, fig, png)
    return bad


def right_column(ax, kit, items, fs, parts, rotation=True):
    """Состав набора (позиции и наименования как в таблице состава СБ и паспорте, pkg_mpdata.parts_list), порядок
    сборки и «почему важен поворот» (rotation=False: этот блок на листе видов сверху). Возвращает (низ столбца, номера
    позиций для разнесённого вида)."""
    byk = {it["key"]: it for it in items}
    rows = [["Поз.", "Что", "Из чего", "Сколько"]]
    pos = {}
    for r in parts:
        n, k = r["pos"], r["kind"]
        tot = str(max(r["q"]) if k == "asm" else sum(r["q"]))
        if k == "asm":
            rows.append([str(n), "Антенна %s, готовый патч (не разбирать): плата земли А %s, 4 стойки М2,5×5, плата "
                                 "патча Б %s, розетка SMA" % (r["des"], GND_DES, PB_DES),
                         "FR4 1,5, %s, латунь" % D.PA, tot])
            continue
        if k == "board":
            it = byk[r["keys"][0]]
            b = it["boards"][r["bi"]]
            nm = ("%s плата" % b["name"].capitalize()) if b["name"] else "Плата"
            rows.append([str(n), "%s %s «%s», %s" % (nm, it["key"], it["title"], b["des"]),
                         "FR4 %s, медь %s, колец %d" % (mm(b["P"]["tm"], 2), "сверху" if b["gi"]["side"] > 0 else
                                                       "снизу", b["gi"]["n"]), tot])
            pos[(it["key"], "M", r["bi"])] = n
            continue
        who = []
        for key in r["keys"]:
            mt = byk[key]["mt"]
            w = key
            if k == "bush":
                cuts = [t["cut"]["to"] for t in tiers_of(mt) if t.get("spacer") and t.get("cut") and
                        abs(float(t["cut"]["blank"]) - r["L"]) < 1e-9]
                if cuts:
                    w += " укоротить до %s±0,1" % " и ".join(mm(c, 2) for c in cuts)
                for li, t in enumerate(tiers_of(mt)):
                    for pi_, (_, Lb) in enumerate(tier_spans(t)):
                        if abs(Lb - r["L"]) < 1e-9:
                            pos.setdefault((key, "G", li, pi_), n)
            elif k == "screw":
                if mt.get("trim_to"):
                    w += " укоротить до %s±%s" % (mm(mt["trim_to"], 1), fm(D.TRIM_TOL, 1))
                pos[(key, "W")] = n
            elif k == "stud":
                pos[(key, "W")] = n
            elif k == "nut":
                pos[(key, "N")] = n
            who.append(w)
        # наименование как в паспорте и таблице состава СБ (pkg_mpdata.parts_list), пояснения в столбце «Из чего»
        mat = {"bush": D.PA + ", гладкая, без резьбы",
               "stud": "%s, отрезок резьбового прутка М2,5, длина ±%s мм" % (D.PA, fm(D.STUD_TOL, 1))}.get(k, D.PA)
        rows.append([str(n), "%s (%s)" % (r["name"], ", ".join(who)), mat, tot])
    xt, wt = 184.0, 228.0
    T(ax, xt, 271.0, "Состав набора (позиции как в сборочном чертеже %sСБ и паспорте)" % kit.get("assembly",
                                                                                                ASSEMBLY),
      fs=10, weight="bold", va="top")
    y = S.table(ax, xt, 265.5, [10, 122, 76, 20], rows, fs=fs, aligns=["center", "left", "left", "center"])
    other = [r["pos"] for r in parts if r["kind"] in ("screw", "bush", "nut", "stud")]
    note = "Поз. 1 это готовый патч %s, его не разбирать. Его 4 верхних винта снимаются и хранятся отдельно, " \
           "вместо них ставятся втулки и крепёж МП (%s)." % (kit.get("patch", PATCH), D.pos_text(other))
    notes_ = [note]
    bush = [r["pos"] for r in parts if r["kind"] == "bush"]
    if bush and hasattr(D, "SUB_MATS"):      # допустимая замена втулок одной строкой, условия в паспорте
        notes_.append("Втулки %s допускается заменять гладкими втулками из %s (условия в паспорте, раздел 2)." % (
            D.pos_text(bush), D.SUB_MATS))
    y = block2(ax, xt, y - 1.8, notes_, wt, fs=fs)
    y = block2(ax, xt, y - 2.2, assembly_steps(items), wt, fs=fs, gap=0.7, title="Как поставить метаповерхность",
               tfs=8.8, num="1.")
    if rotation:
        y = block2(ax, xt, y - 1.8, rotation_text(items), wt, fs=fs, gap=0.7, title="Почему важен поворот", tfs=8.8)
    return y, pos


MARK_SHORT = "у ключа платы Б, вершиной к краю платы со стороны ключа"   # как в паспорте и ТТ СБ


def orient_clause(b):
    """Как положить одну плату: «ключом ⌀1,6 над ключом платы Б», «меткой у ключа платы Б, вершиной к краю платы со
    стороны ключа», «в любом положении»."""
    gi = b["gi"]
    if gi["key"] and gi["key_shift"]:
        return "ключом ⌀1,6 рядом с ключом платы Б (ключ этой платы смещён от него на %s мм %s%s, если смотреть " \
               "сверху при ключе платы Б у дальней кромки)" % (
                   mm(abs(gi["key_shift"]), 2), D.key_side(gi["key_shift"]),
                   ", к углу без колец" if gi["key_free_corner"] else "")
    if gi["key"]:
        return "ключом ⌀1,6 над ключом платы Б"
    if gi["mark"] and not gi["sym90"]:
        return "меткой-треугольником " + MARK_SHORT
    return "в любом положении (рисунок при повороте на 90° не меняется)"


def assembly_steps(items):
    """Порядок сборки: шаги для всех МП набора, у МП из нескольких плат ярусы втулок и все платы снизу вверх; винты
    или шпильки с гайками по крепежу каждой МП."""
    trim = [it for it in items if it["mt"].get("trim_to")]
    cut = any(t.get("cut") for it in items for t in tiers_of(it["mt"]) if t.get("spacer"))
    studs = [it["key"] for it in items if it["mt"].get("fastener") == "stud"]
    screws = [it["key"] for it in items if it["mt"].get("fastener") != "stud"]
    steps = [
        "Снять %s патча без МП (если можно, и КЭ, КУ), это опорные значения для листа %d." % (KST, CHARS_SHEET),
        "Выкрутить 4 верхних винта платы Б и отложить. Нижние винты, стойки и пайку патча не трогать."]
    prep = []
    if trim or cut:
        prep.append("%s с пометкой «укоротить до» заранее укоротить" % ("Винты и втулки" if trim else "Втулки"))
    if studs:
        alt_ok = all(it["mt"].get("alt") for it in items if it["mt"].get("fastener") == "stud")
        prep.append("шпильки отрезать от полиамидного резьбового прутка М2,5 по длине из таблицы (±%s мм)%s" % (
            fm(D.STUD_TOL, 1), ", если прутка нет, собрать на колонках из полиамидных стоек М2,5 по допустимой "
                               "замене под видами сверху" if alt_ok else ""))
    if prep:
        s = ", ".join(prep) + "."
        steps.append(s[:1].upper() + s[1:])
    if studs:
        steps.append("У %s ввернуть 4 шпильки через угловые отверстия платы Б в стойки патча на %d оборота после "
                     "захода резьбы (%s мм), не до упора. Перед первой сборкой проверить свободную глубину резьбы "
                     "стойки: до лёгкого упора должно быть не меньше %d оборотов, иначе ввинчивать на оборот меньше, "
                     "чем до упора (не меньше %d). Если до упора меньше %d оборотов, заменить нижний винт антенны более "
                     "коротким." % (D.join_and(studs), D.STUD_TURNS, fm(D.ENGAGE_STUD, 1),
                                    D.STUD_TURNS + 1, D.STUD_TURNS_MIN, D.STUD_TURNS))
    low = []
    for it in items:
        t0 = tiers_of(it["mt"])[0]
        sp = tier_spans(t0)
        if sp:
            # неразрывные пробелы: сумма длин втулок и «мм» не разрываются переносом строки
            s = " + ".join(mm(L, 2) for L, _ in sp) + " мм" + (" столбиком" if len(sp) > 1 else "")
        else:
            s = "без втулок"
        low.append("у %s %s" % (it["key"], s))
    steps.append("На угловые отверстия платы Б%s поставить втулки (%s)." % (" (у шпилек на шпильки)" if studs else "",
                                                                          ", ".join(low)))
    single = ["%s %s" % (it["key"], orient_clause(it["boards"][0])) for it in items if not it["two"]]
    s = "Положить плату МП кольцами вверх" + ((", " + ", ".join(single)) if single else "") + "."
    groups = []          # МП из нескольких плат с одинаковой ориентацией плат в одной фразе, втулки ярусов у каждой
    for it in items:
        if not it["two"]:
            continue
        ts, nb_ = tiers_of(it["mt"]), len(it["boards"])
        sps = [tier_spans(ts[i]) if i < len(ts) else [] for i in range(1, nb_)]
        cl = (tuple(orient_clause(b) for b in it["boards"]), tuple(bool(x) for x in sps))
        g = next((g for g in groups if g["cl"] == cl), None)
        if g is None:
            g = dict(cl=cl, its=[], names=[b["name"] for b in it["boards"]])
            groups.append(g)
        g["its"].append((it["key"], [(" + ".join(mm(L, 2) for L, _ in x) + " мм") if x else ""
                                     for x in sps]))
    for g in groups:
        ocl, has = g["cl"]
        keys = [k for k, _ in g["its"]]
        names = g["names"]
        txt = " У %s %s%s, %s %s" % (D.join_and(keys), "по " if len(keys) > 1 else "", D.n_boards_text(len(ocl)),
                                     D.name_acc(names[0]), ocl[0])
        for i in range(1, len(ocl)):
            vals = [v[i - 1] for _, v in g["its"]]
            if not has[i - 1]:
                mid = "на неё положить"
            elif len(set(vals)) == 1:
                mid = "на её отверстия поставить втулки %s и сверху положить" % vals[0]
            else:
                mid = "на её отверстия поставить втулки (%s) и сверху положить" % ", ".join(
                    "%s у %s" % (v, k) for k, v in zip(keys, vals))
            txt += ", %s %s %s" % (mid, D.name_acc(names[i]), ("тоже " + ocl[i]) if ocl[i] == ocl[i - 1] else ocl[i])
        s += txt + "."
    steps.append(s)
    er = [it["mt"].get("engage_range") for it in items if it["mt"].get("engage_range")]
    e_txt = (" на %s...%s мм" % (fm(min(e[0] for e in er), 1), fm(max(e[1] for e in er), 1))) if er else ""
    # винты и гайки одним шагом (шагов не больше 8, ПРАВИЛА_КД §5)
    if screws:
        sc_two = any(it["two"] for it in items if it["mt"].get("fastener") != "stud")
        s = "%sропустить через плат%s МП, втулки и плату Б 4 полиамидных винта М2,5 (длина по таблице) и ввернуть в " \
            "стойки патча%s" % (("У %s п" % D.join_and(screws)) if studs else "П", "ы" if sc_two else "у", e_txt)
        if studs:
            s += ", у %s навернуть на шпильки полиамидные гайки М2,5" % D.join_and(studs)
        steps.append(s + ". Затягивать до прилегания, без усилия (плата не должна выгибаться).")
    elif studs:
        steps.append("Навернуть на шпильки полиамидные гайки М2,5 до прилегания, без усилия (плата не должна "
                     "выгибаться).")
    steps.append("Подключить кабель к SMA, снять %s, КЭ и КУ, сравнить с листом %d. Без МП вернуть на место верхние "
                 "винты патча." % (KST, CHARS_SHEET))
    return steps


def patch_labels(ax, A, dx0, fs=7.0):
    """Части готовой антенны (поз. 1 по СБ) подписями слева от разнесённого вида: плата земли А, стойки, плата патча
    Б, розетка SMA; подписи объединены скобкой с номером позиции 1."""
    labs = [("B", "плата патча Б"), ("S5", "стойки М2,5×5"), ("A", "плата земли А"), ("sma", "розетка SMA")]
    pts = sorted([(A[k][1], k, s) for k, s in labs], reverse=True)
    ys = []
    for yv, _, _ in pts:
        ys.append(yv if not ys else min(yv, ys[-1] - 5.5))
    xt = dx0 - 4.0
    wmax = max(len(s) for _, s in labs) * 0.6 * fs * 0.3528
    for (yv, k, s), yy in zip(pts, ys):
        S.lead(ax, A[k], (xt, yy), s, fs=fs, ha="right")
    xb = xt - wmax - 3.0
    y_hi, y_lo = ys[0] + 2.0, ys[-1] - 2.0
    S.line(ax, [(xb + 1.5, y_hi), (xb, y_hi), (xb, y_lo), (xb + 1.5, y_lo)], lw=0.6, z=18)
    ym = (y_hi + y_lo) / 2
    ball2(ax, (xb, ym), (xb - 5.0, ym), 1)


def place_balls(ax, A, lst, x):
    """Номера позиций в столбик x на высоте якорей, разнос не меньше 7,5 мм."""
    pts = sorted([(A[k][1], k, n) for k, n in lst], reverse=True)
    ys = []
    for yv, k, n in pts:
        yy = yv if not ys else min(yv, ys[-1] - 7.5)
        ys.append(yy)
    for (yv, k, n), yy in zip(pts, ys):
        ball2(ax, A[k], (x, yy), n)


def key_or_mark(items):
    """«ключу» или «ключу или метке»: метка упоминается, только если она есть у какой-нибудь платы набора."""
    return "ключу или метке" if any(b["gi"]["mark"] for it in items for b in it["boards"]) else "ключу"


def rotation_text(items):
    pc = patch_cut_words()
    out = ["Срезанные углы патча (%s на виде сверху) дают круговую поляризацию, поэтому несимметричную плату МП "
           "ставят по %s, как в расчёте." % (pc, key_or_mark(items))]
    desc = []
    for it in items:
        e = ke0(it["c"])
        cl = [asym_clause(b["gi"]) for b in it["boards"] if b["gi"]["diag"] != "sym"]
        if e is None or not cl:
            continue
        if it["two"]:
            parts = ["на %s плате %s" % (D.name_gen(b["name"]), asym_clause(b["gi"]))
                     for b in it["boards"] if b["gi"]["diag"] != "sym"]
            cl_t = ", ".join(parts)
        else:
            cl_t = cl[0]
        desc.append((it, e, cl_t))
    for it, e, cl_t in desc[:3]:
        out.append("У %s %s, поляризация на оси %s (КЭ %s)." % (it["key"], cl_t, pol_words(e), fm(e, 2)))
    es = [e for _, e, _ in desc]
    if len(es) >= 2 and max(es) - min(es) >= 0.3:
        out.append("Поворот платы на 90° переставляет диагональ и меняет поляризацию.")
    elif desc:
        out.append("Расчёт сделан только для положения по %s." % key_or_mark(items))
    sym = [it for it in items if all(b["gi"]["diag"] == "sym" for b in it["boards"])]
    keyed = [it["key"] for it in sym if any(b["gi"]["key"] for b in it["boards"])]
    free = [it["key"] for it in sym if not any(b["gi"]["key"] for b in it["boards"])]
    many = lambda ks: len(ks) > 1                                                         # noqa: E731
    if keyed:
        out.append("%s при повороте на 90° не меня%s, но и %s ставят по ключу." % (
            D.join_and(keyed), "ются" if many(keyed) else "ется", "их" if many(keyed) else "её"))
    if free:
        out.append("%s при повороте на 90° не меня%s, %s можно ставить любой стороной к ключу." % (
            D.join_and(free), "ются" if many(free) else "ется", "их" if many(free) else "её"))
    return [" ".join(out)]


def _block_h(items, width_mm, fs, gap):
    lh = fs * 0.3528 * 1.22
    return sum((wrapm(s, width_mm, fs).count("\n") + 1) * lh + gap for s in items)


TV_K = (1.0, 0.8, 0.75, 0.6, 0.5, 0.4, 0.3, 0.25, 0.2)      # масштабы видов сверху, от крупного
TV_FIXED = LEAD_W + VIEW_DX + 2.0                             # ширина столбца сверх платы: выноски справа, поле слева


def board_label(b):
    """Подпись платы МП из нескольких плат под её видом сверху."""
    return "%s плата %s, %s\u00a0мм над патчем" % (b["name"].capitalize(), b["des"], mm(b["gm"], 2))


def tv_group_h(it, ws_, k, draft):
    """Высота группы одной МП на видах сверху (шапка, виды, подписи, пояснения, крепление), мм."""
    gw = sum(ws_)
    hb_ = 0.0
    for li, b in enumerate(it["boards"]):
        cap = ((wrapm(board_label(b), (ws_[li] - 6.0) * 0.9, 7.0).count("\n") + 1) * 7.0 * 0.3528 * 1.22 + 1.0) \
            if it["two"] else 0.0
        hb_ = max(hb_, cap + _block_h(sum(top_notes(it, li, draft), []), ws_[li] - 8.0, 6.8, 0.5))
    hm = _block_h([mount_note(it)], gw - 8.0, 6.8, 0.5)
    smax = max(float(b["P"]["Sm"]) for b in it["boards"])
    return 15.0 + head_extra(it, gw) + k * smax + 9.5 + hb_ + 0.8 + hm


def tv_plan(items, draft, x0, x1, height, multirow=True):
    """Раскладка видов сверху: наибольший масштаб из TV_K, при котором группы МП (столбцы по размеру плат) ложатся
    рядами по ширине x1 - x0 и все ряды по высоте в height. -> (k, [(группы ряда, ширины столбцов, высота ряда)])."""
    W = x1 - x0
    for k in TV_K:
        rows, cur = [], []
        for it in items:
            w_it = sum(k * float(b["P"]["Sm"]) + TV_FIXED for b in it["boards"])
            if cur and (sum(w for _, w in cur) + w_it > W + 1e-6) and multirow:
                rows.append(cur)
                cur = []
            cur.append((it, w_it))
        rows.append(cur)
        plan, ok = [], True
        for row in rows:
            base = [k * float(b["P"]["Sm"]) + TV_FIXED for it, _ in row for b in it["boards"]]
            extra = (W - sum(base)) / len(base)
            if extra < -1e-6:
                ok = False
                break
            ws = [b_ + extra for b_ in base]
            u_, hh = 0, 0.0
            for it, _ in row:
                nb_ = len(it["boards"])
                hh = max(hh, tv_group_h(it, ws[u_:u_ + nb_], k, draft))
                u_ += nb_
            plan.append(([it for it, _ in row], ws, hh + 5.0))
        if ok and sum(h for _, _, h in plan) <= height + 1e-6:
            return k, plan
    return None, None


def top_views(ax, items, draft, y_lab=TOP_LAB_Y, y_bot=16.5, multirow=False, plan=None, label="Платы МП, вид сверху"):
    """Виды сверху всех плат МП: на каждую плату свой столбец (у МП из нескольких плат рядом, снизу вверх), над
    столбцами МП шапка, под видами пояснения по плате и крепление МП. Столбцы по размеру плат; на отдельном листе
    (multirow) группы МП рядами. Масштаб наибольший, при котором всё помещается (М 1:1, 1:2, 1:4 подписываются,
    размеры проставлены). Цвет шапки МП как на листе характеристик."""
    x0, x1 = 8.0, S.W - 8.0
    if plan is None:
        plan = tv_plan(items, draft, x0, x1, y_lab - 4.5 - y_bot, multirow)
    k, rows = plan
    if k is None:                                    # не помещается даже в самом мелком масштабе: один ряд
        k = TV_K[-1]
        n_ = sum(len(it["boards"]) for it in items)
        rows = [(list(items), [(x1 - x0) / n_] * n_, y_lab - 4.5 - y_bot)]
    ylab = y_lab
    ttl = "%s%s" % (label, {1.0: " (М 1:1)", 0.5: " (М 1:2)", 0.25: " (М 1:4)"}.get(k, ""))
    T(ax, 12.0, ylab, ttl, fs=9.0, weight="bold")
    o0 = (12.0 + len(ttl) * 0.62 * 9.0 * 0.3528 + 6.0, ylab - 1.2)     # оси x, y видов сверху: за заголовком
    ax.annotate("", xy=(o0[0] + 7.0, o0[1]), xytext=o0, arrowprops=dict(arrowstyle="-|>", lw=0.6, mutation_scale=6),
                zorder=15)
    ax.annotate("", xy=(o0[0], o0[1] + 5.5), xytext=o0, arrowprops=dict(arrowstyle="-|>", lw=0.6, mutation_scale=6),
                zorder=15)
    T(ax, o0[0] + 8.2, o0[1], "x", fs=7.0)
    T(ax, o0[0] + 1.6, o0[1] + 4.8, "y", fs=7.0)
    ent = [("#7a4512", (0, (3, 1.6)), "патч под платой", None), ("#4f4f4f", (0, (6, 1.5, 1, 1.5)), "плата Б", None)]
    if any(b["gi"]["miss"] for it in items for b in it["boards"]):
        ent.append(("#8a8a8a", (0, (1.2, 1.2)), "убранное кольцо", None))
    ent.append(("#7a4512", "-", "точка питания патча", "+"))
    if any(b["gi"]["mark"] for it in items for b in it["boards"]):
        ent.append(("#222222", "-", "метка ориентации", "tri"))
    if draft and any(not b["gi"]["hole_ok"] for it in items for b in it["boards"]):
        ent.append((S.HV, "-", "медь ближе %s мм к стойке" % mm(mslib.HOLE_KEEP, 1), "o"))
    line_legend(ax, max(96.0, o0[0] + 16.0), ylab, ent, fs=7.0)
    order = {id(it): q for q, it in enumerate(items)}
    y_row = ylab - 4.5                                # верх шапок первого ряда
    for row_items, ws, hh in rows:
        xs = [x0 + sum(ws[:i]) for i in range(len(ws) + 1)]
        ytitle = y_row
        ytop_board = ytitle - 15.0
        u = 0
        for it in row_items:
            q = order[id(it)]
            nb_ = len(it["boards"])
            gx0 = xs[u]
            gw = xs[u + nb_] - gx0
            xl = gx0 + 4.0
            color_tag(ax, xl, ytitle, SER[q % len(SER)])
            ttl, sub = title_text(it)
            tt_, sb_ = wrapm(ttl, (gw - 10.0) * 0.9, 7.8), wrapm(sub, gw - 10.0, 7.0)     # жирный шире на 10 %
            ax.text(xl + 6.0, ytitle + 1.6, tt_, fontsize=7.8, weight="bold", va="top", ha="left", zorder=20,
                    linespacing=1.22)
            yy = ytitle + 1.6 - (tt_.count("\n") + 1) * 7.8 * 0.3528 * 1.22 - 1.0
            ax.text(xl + 6.0, yy, sb_, fontsize=7.0, va="top", ha="left", zorder=20, linespacing=1.22)
            dy_t = head_extra(it, gw)                                # шапка в несколько строк опускает виды
            yn_min = None
            for li, b in enumerate(it["boards"]):
                ux0 = xs[u + li]
                cw_ = ws[u + li]
                Sm = float(b["P"]["Sm"])
                cyb = ytop_board - dy_t - k * Sm / 2
                v = S.View(ux0 + VIEW_DX + k * Sm / 2, cyb, k)
                draw_top(ax, v, b["P"], b["gi"], draft)
                yb_ = cyb - k * Sm / 2 - 9.5
                if it["two"]:
                    lab = wrapm(board_label(b), (cw_ - 6.0) * 0.9, 7.0)
                    ax.text(ux0 + 4.0, yb_ + 1.6, lab, fontsize=7.0, weight="bold", va="top", ha="left", zorder=20,
                            linespacing=1.22)
                    yb_ -= (lab.count("\n") + 1) * 7.0 * 0.3528 * 1.22 + 1.0
                nt, wn = top_notes(it, li, draft)
                yn = block2(ax, ux0 + 4.0, yb_, nt, cw_ - 8.0, fs=6.8, gap=0.5)
                if wn:
                    yn = block2(ax, ux0 + 4.0, yn - 1.0, wn, cw_ - 8.0, fs=6.8, gap=0.5, color=S.HV)
                yn_min = yn if yn_min is None else min(yn_min, yn)
            block2(ax, xl, yn_min - 0.8, [mount_note(it)], gw - 8.0, fs=6.8, gap=0.5)
            u += nb_
        y_row -= hh
    return k


def head_extra(it, gw):
    """На сколько мм шапка столбца МП (заголовок и строка под ним) выше однострочной."""
    ttl, sub = title_text(it)
    return (wrapm(ttl, (gw - 10.0) * 0.9, 7.8).count("\n") * 7.8 + wrapm(sub, gw - 10.0, 7.0).count("\n") * 7.0) \
        * 0.3528 * 1.22


def title_text(it):
    """Шапка столбца МП на листе 1: (заголовок, строка под ним)."""
    if it["two"]:
        ttl = "%s «%s», %s" % (it["key"], it["title"], D.n_boards_text(len(it["boards"])))
        sub = "платы %s × %s × %s одна над другой, %s над патчем" % (
            mm(it["boards"][0]["P"]["Sm"]), mm(it["boards"][0]["P"]["Sm"]), mm(it["boards"][0]["P"]["tm"], 2),
            ", ".join("%s на %s мм" % (b["name"], mm(b["gm"], 2)) for b in it["boards"]))
    else:
        b = it["boards"][0]
        ttl = "%s «%s», %s" % (it["key"], it["title"], b["des"])
        sub = "плата %s × %s × %s, %s" % (mm(b["P"]["Sm"]), mm(b["P"]["Sm"]), mm(b["P"]["tm"], 2),
                                          ("на втулках %s мм над патчем" % mm(b["gm"], 2)) if it["mt"].get("spacer")
                                          else "лежит на плате Б")
    return ttl, sub


def pitch_dim(ax, v, gi, avoid):
    """Размер шага колец на виде сверху: пара соседних колец ряда (размер над платой) или столбца (размер слева), у
    которой выносные линии не проходят у ключа, метки и отверстий стоек (avoid: [(x, y, r)] в мм платы)."""
    cen = [c for _, _, c in gi["R"]]
    if len(cen) < 2:
        return
    R = gi["R"]

    def clear_v(x, ya, yb):                          # вертикальная выносная линия x на [ya, yb]
        return all(not (min(ya, yb) - r <= y <= max(ya, yb) + r and abs(x - cx) < r) for cx, y, r in avoid)

    def clear_h(y, xa, xb):
        return all(not (min(xa, xb) - r <= x <= max(xa, xb) + r and abs(y - cy) < r) for x, cy, r in avoid)
    board_half = v.board_half
    cands = []
    ys = sorted(set(round(c[1], 6) for c in cen), reverse=True)
    for yrow in (ys[0],):                            # верхний ряд: размер над платой
        row = sorted(c for c in cen if abs(c[1] - yrow) < 1e-6)
        for a, b in zip(row, row[1:]):
            if abs(b[0] - a[0]) < 1.0:
                continue
            ytop = max(o[:, 1].max() for o, _, c in R if abs(c[1] - yrow) < 1e-6)
            if clear_v(a[0], ytop, board_half + 4.0) and clear_v(b[0], ytop, board_half + 4.0):
                cands.append(("top", a, b, ytop))
                break
    xs = sorted(set(round(c[0], 6) for c in cen))
    for xcol in (xs[0],):                            # левый столбец: размер слева от платы
        col = sorted((c for c in cen if abs(c[0] - xcol) < 1e-6), key=lambda c: c[1])
        for a, b in zip(col, col[1:]):
            if abs(b[1] - a[1]) < 1.0:
                continue
            xleft = min(o[:, 0].min() for o, _, c in R if abs(c[0] - xcol) < 1e-6)
            if clear_h(a[1], xleft, -board_half - 4.0) and clear_h(b[1], xleft, -board_half - 4.0):
                cands.append(("left", a, b, xleft))
                break
    if not cands:
        return
    kind, a, b, e0 = cands[0]
    if kind == "top":
        s = "шаг " + mm(b[0] - a[0], 2)
        xa_, xb_ = v.p(a[0], 0)[0], v.p(b[0], 0)[0]
        wt = len(s) * 0.6 * 7.0 * 0.3528
        tx = None if xb_ - xa_ > wt + 1.5 else xb_ + wt / 2 + 1.5      # узкий размер - надпись справа
        S.hdim(ax, xa_, xb_, v.p(0, board_half)[1] + 4.0, s, yf=(v.p(0, e0)[1], v.p(0, e0)[1]), fs=7.0, tx=tx)
    else:
        s = "шаг " + mm(b[1] - a[1], 2)
        ya_, yb_ = v.p(0, a[1])[1], v.p(0, b[1])[1]
        wt = len(s) * 0.6 * 7.0 * 0.3528
        ty = None if yb_ - ya_ > wt + 1.5 else yb_ + wt / 2 + 1.5      # узкий размер: надпись выше выносной линии
        S.vdim(ax, ya_, yb_, v.p(-board_half, 0)[0] - 4.0, s, xf=(v.p(e0, 0)[0], v.p(e0, 0)[0]), fs=7.0, ty=ty)


def draw_top(ax, v, P, gi, draft):
    Sm = float(P["Sm"])
    sm = Sm / 2
    k = v.k
    v.board_half = sm
    S.fill(ax, v.pts(S.rect(-sm, -sm, sm, sm)), FR, FRE, lw=0.7, z=2.0)
    full = dict(P)
    full.update(ccut=0, cscale=0.0, hcut=0)
    for o, i, c in rings(full):                       # убранные кольца (призраки)
        if any(abs(c[0] - m[0]) < 1e-6 and abs(c[1] - m[1]) < 1e-6 for m in gi["miss"]):
            S.fill(ax, v.pts(o), "none", "#8a8a8a", lw=0.45, z=2.6, ls=(0, (1.2, 1.2)))
    side = gi["side"]
    for o, i, c in gi["R"]:
        S.fill(ax, v.pts(o), CU if side > 0 else "none", CUE, lw=0.4, z=3.0, ls="-" if side > 0 else (0, (2, 1.2)),
               hatch=None if side > 0 else "////")
        if i is not None:
            S.fill(ax, v.pts(i), FR if side > 0 else "none", CUE, lw=0.4, z=3.1, ls="-" if side > 0 else (0, (2, 1.2)))
    sb = BB / 2
    # контуры платы Б и патча под платой МП: под медью колец и вплотную к контуру кольца не рисуются (штриховая линия
    # рядом с контуром кольца читалась как двойной контур кольца), pkg_mpdata.hidden_pieces
    cut = [(np.asarray(o, float), None if i is None else np.asarray(i, float)) for o, i, _ in gi["R"]] if side > 0 \
        else []
    for poly, col_, lw_, z_, ls_ in ((S.rect(-sb, -sb, sb, sb), "#4f4f4f", 0.5, 3.4, (0, (6, 1.5, 1, 1.5))),
                                     (patch_poly(), "#7a4512", 0.8, 3.5, (0, (3, 1.6)))):
        pl = [tuple(map(float, q)) for q in poly]
        for a_, b_ in zip(pl, pl[1:] + pl[:1]):
            for p_, q_ in D.hidden_pieces(a_, b_, cut):
                S.line(ax, [v.p(*p_), v.p(*q_)], color=col_, lw=lw_, z=z_, ls=ls_)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(Circle(v.p(sx * CORNER, sy * CORNER), k * CORNER_D / 2, fc="white", ec="k", lw=0.5, zorder=4))
            if draft and not gi["hole_ok"]:
                ax.add_patch(Circle(v.p(sx * CORNER, sy * CORNER), k * mslib.HOLE_KEEP, fc="none", ec=S.HV, lw=0.7,
                                    zorder=4.2))
    if gi["key"]:
        ax.add_patch(Circle(v.p(*gi["key_xy"]), k * KEY_D / 2, fc="white", ec="k", lw=0.5, zorder=4))
        if gi["key_shift"]:                          # ключ платы Б под платой МП (штатное место ключа)
            ax.add_patch(Circle(v.p(*KEY), k * KEY_D / 2 + 0.3, fc="none", ec="#4f4f4f", lw=0.6, zorder=4.4,
                                ls=(0, (1.5, 1))))
    else:
        ax.add_patch(Circle(v.p(*KEY), k * KEY_D / 2 + 0.3, fc="none", ec="#4f4f4f", lw=0.6, zorder=4, ls=(0, (1.5, 1))))
    xf = BASE["xf"]
    S.line(ax, [v.p(xf - 1.8, 0), v.p(xf + 1.8, 0)], color="#7a4512", lw=0.6, z=3.6)
    S.line(ax, [v.p(xf, -1.8), v.p(xf, 1.8)], color="#7a4512", lw=0.6, z=3.6)
    # размеры: габарит платы и шаг колец (выносные линии шага не у ключа, метки и отверстий)
    S.hdim(ax, v.p(-sm, 0)[0], v.p(sm, 0)[0], v.p(0, -sm)[1] - 5.0, mm(Sm), yf=(v.p(0, -sm)[1], v.p(0, -sm)[1]), fs=7.0)
    avoid = [(KEY[0], KEY[1], KEY_D / 2 + 1.0), (gi["key_xy"][0], gi["key_xy"][1], KEY_D / 2 + 1.0)] + [(sx * CORNER, sy * CORNER, CORNER_D / 2 + 1.0) for sx in (-1, 1)
                                                   for sy in (-1, 1)]
    if gi["mark"]:
        (mx, my), _, ma = gi["mark"]
        avoid.append((mx, my, ma * 0.6 + 1.0))
    pitch_dim(ax, v, gi, avoid)
    # выноски справа от платы: ключ (вверху) и кольцо (внизу)
    xr = v.p(sm, 0)[0] + 3.0
    if gi["key"] and gi["key_shift"]:
        S.lead(ax, v.p(*gi["key_xy"]), (xr, v.p(0, sm)[1] - 1.5),
               "ключ ⌀1,6, смещён на\n%s мм %s от ключа\nплаты Б (штриховой)" % (
                   mm(abs(gi["key_shift"]), 2), D.key_side(gi["key_shift"])), fs=6.8)
    elif gi["key"]:
        S.lead(ax, v.p(*KEY), (xr, v.p(0, sm)[1] - 1.5), "ключ ⌀1,6", fs=6.8)
    elif gi["mark"]:
        (mx, my), mside, ma = gi["mark"]
        pts = v.pts(mark_pts((mx, my), ma))
        if mside == 1:
            ax.add_patch(Polygon(pts, closed=True, fc="#222222", ec="#222222", lw=0.3, zorder=4.5))
        else:
            ax.add_patch(Polygon(pts, closed=True, fc="none", ec="#222222", lw=0.6, ls=(0, (1.5, 1)), zorder=4.5))
        S.lead(ax, v.p(mx + ma * 0.3, my), (xr, v.p(0, sm)[1] - 1.5),
               ("метка ориентации\n%s,\nположение любое" if gi["sym90"] else
                "метка ориентации\n%s, у ключа,\nвершиной к краю +y") % ("сверху" if mside == 1 else "снизу"), fs=6.8)
    else:
        S.lead(ax, v.p(KEY[0] + KEY_D / 2 + 0.3, KEY[1]), (xr, v.p(0, sm)[1] - 1.5),
               "ключа нет,\nположение\nлюбое", fs=6.8)
    wd = [o[:, 0].max() - o[:, 0].min() for o, _, _ in gi["R"]]
    nominal = [r_ for r_, w_ in zip(gi["R"], wd) if abs(w_ - np.median(wd)) < 0.01 * max(np.median(wd), 1e-6) + 1e-6]
    o, i, c = max(nominal or gi["R"], key=lambda r_: r_[2][0] - r_[2][1])
    if gi["circ"]:
        lab = "кольцо ⌀%s,\nполоска %s" % (mm(gi["am"], 2), mm(gi["wm"], 2))
    elif gi.get("loop"):
        lab = "петля %s × %s,\nполоска %s" % (mm(gi["loop"]["long"], 2), mm(gi["loop"]["short"], 2), mm(gi["wm"], 2))
    else:
        lab = "кольцо %s × %s,\nполоска %s" % (mm(gi["am"], 2), mm(gi["amy"], 2), mm(gi["wm"], 2))
    S.lead(ax, v.p(o[:, 0].max(), c[1]), (xr, v.p(0, -sm)[1] + 8.0), lab, fs=6.8)


def top_notes(it, li, draft):
    """Пояснения под видом сверху одной платы: (обычные, предупреждения пробного режима). Рисунок по описанию платы из
    файла характеристик (pkg_mpdata), ориентация по ключу или метке."""
    b = it["boards"][li]
    gi = b["gi"]
    out = []
    txt = gi.get("text") or ""
    if txt:
        out.append(txt[:1].upper() + txt[1:] + ".")
    else:
        out.append("%d колец, шаг %s." % (gi["n"], mm(gi["pm"], 2)))
    if gi["side"] < 0:
        out.append("Кольца на нижней стороне платы (к патчу), на виде заштрихованы.")
    if gi["key"] and gi["key_shift"]:
        kxy = gi["key_xy"]
        out.append("Ключ ⌀1,6 стоит не над ключом платы Б (там медь колец), а рядом: смещён на %s мм %s%s, ось "
                   "ключа в точке (%s; %s) от центра платы. Плату ставить этим ключом рядом с ключом платы Б (+y), "
                   "тогда %s." % (mm(abs(gi["key_shift"]), 2), D.key_side(gi["key_shift"]),
                                  ", к углу без колец" if gi["key_free_corner"] else "", mm(kxy[0], 2), mm(kxy[1], 2),
                                  orient_words(gi)))
    elif gi["key"]:
        out.append("Ключ ⌀1,6 над ключом платы Б.")
    elif gi["mark"] and gi["sym90"]:
        out.append("Ключа нет (мешают кольца), на плате метка-треугольник %s. Рисунок симметричен, поворот на 90° его "
                   "не меняет, плату можно ставить любой стороной к ключу." % (
                       "на стороне колец" if gi["mark"][1] == 1 else "на стороне без меди"))
    elif gi["mark"]:
        out.append("Ключа нет (мешают кольца), вместо него метка-треугольник %s. Метку расположить %s (+y), тогда "
                   "%s." % ("на стороне колец" if gi["mark"][1] == 1 else "на стороне без меди", MARK_SHORT,
                            orient_words(gi)))
    else:
        out.append("Ключа нет (мешают кольца). Рисунок симметричен, поворот на 90° его не меняет, плату ставят в любом "
                   "положении кольцами вверх.")
    warn = []
    if draft and li == len(it["boards"]) - 1:
        warn = ["Внимание! %s." % (x[:1].upper() + x[1:]).rstrip(".") for x in it.get("errors") or []]
    return out, warn


def mount_note(it):
    """Крепление МП под видами (тексты pkg_mpdata.mount_info, как в паспорте): втулки по ярусам, крепёж, ввинчивание."""
    mt = it["mt"]
    e = engage_words(mt)
    s = "Крепление %s: %s, %s%s." % (it["key"], spacer_words(mt), screw_words(mt), (", " + e) if e else "")
    a = mt.get("alt") if mt.get("fastener") == "stud" else None
    if a:                                   # допустимая замена шпильки, как в паспорте (раздел 2) и ТТ СБ
        s += " Если нет полиамидного прутка для шпилек, допустимая замена из полиамидных стоек М2,5: %s." % a["short"]
        # стойки у платы с медью колец близко к отверстию (замечание контроля): ограничение размера под ключ, одни
        # правила и данные с паспортом и ТТ СБ (pkg_mpdata.fastener_subst, it["alt_lims"] из build)
        for q in it.get("alt_lims") or []:
            s += (" Стойки %s %s берут с размером под ключ не больше %s мм (медь колец этой платы в %s мм от оси "
                  "отверстия)." % ("над" if q["up"] else "под", ("%s платой" % D.name_gen(q["name"])) if q["name"]
                                   else "платой МП", D.fg(q["d"]), D.fc(q["hc"], 1)))
    return s


def des_compact(des):
    """Обозначения подряд без повторов кода: «МГТУ.758754.541, .542, .552, МГТУ.758755.546»."""
    out, prev = [], None
    for d in sorted(des):
        head, _, tail = d.rpartition(".")
        out.append(("." + tail) if head == prev else d)
        prev = head
    return ", ".join(out)


def foot1(kit, items):
    des = [b["des"] for it in items for b in it["boards"] if b.get("des")]
    return ("Размеры в мм. Вид сверху со стороны колец, ось x к точке питания патча, ось y к ключу. КД ЕСКД %sСБ, "
            "платы %s, патч %s. Файлы для завода в 01_Gerber_Rezonit." % (
                kit.get("assembly", ASSEMBLY), des_compact(des), kit.get("patch", PATCH)))


# ====================================================================== лист 2
SPEC = [("Что показывает", "show"),
        ("Опорные частоты, МГц", "ref"),
        (KST + " на опорных частотах", "Kref"),
        (KST + " наибольший в рабочей полосе", "Kmax"),
        ("Полоса " + KST + " ≤ 1,4 (доля от средней частоты)", "K14"),
        ("Полоса " + KST + " ≤ 2", "K20"),
        ("Минимумы " + KST + " во всём расчёте, на МГц", "mins"),
        ("Полоса КЭ ≥ 0,7 на оси", "E07"),
        ("КЭ на оси на опорных частотах", "ke"),
        ("КЭ худший в конусе 45° на опорных частотах", "kec"),
        ("Эллипс поляризации на оси на средней опорной частоте (вид сверху, пунктиром патч без МП)", "ell"),
        (GR_M + " правой КП в зените на опорных частотах, дБи", "GR"),
        (DR_M + " правой КП в зените на опорных частотах, дБи", "DR"),
        (TH05 + " правой КП на средней частоте, φ = 0° / 90°", "bw"),
        ("КНД $D$ по обеим поляризациям в зените на опорных частотах, дБи", "Dtot"),
        (TH05 + " суммы правой и левой КП на средней частоте, φ = 0° / 90°", "bwS"),
        ("КПД на опорных частотах", "eff"),
        ("Свойство по расчёту", "verdict")]
ROW_OF = {"K_band_1.4": "K14", "K_band_2.0": "K20", "KE_band_axis_0.7": "E07", "GR_f0": "GR", "DR_f0": "DR",
          "hpbw_f0": "bw", "K_minima": "mins", "K_global_min": "mins", "KE_axis_f0": "ke", "KE_cone_f0": "kec",
          "tau_f0": "ell", "eff_f0": "eff", "K_at": "Kref", "K_max": "Kmax", "K_max_band": "Kmax", "eff": "eff",
          "KE_cone": "kec", "KE_cone_abs": "kec", "Dtot_f0": "Dtot", "hpbw_S": "bwS"}
MARK_C = {"good": GOOD, "bad": BAD, "cost": WEAK}   # лучше / требование не выполнено / хуже при выполненном
#                                                      требовании; «сохранено» не окрашивается (как на сводном листе)


NOTES_BOTTOM = 14.5                                 # низ текста «Как читать таблицу и графики» над подвалом листа, мм


def sheet2(Sh, kit, items, base, window, pdf, png, service, foot="", caveat="", n=2):
    fig, ax = Sh.new_sheet(n, "Что показывает каждая метаповерхность (расчёт CST)", foot)
    cols = [("Патч без МП", None, base, PATCH_C)] + [("%s «%s»" % (it["key"], it["title"]), it, it["c"], SER[q % len(SER)])
                                                       for q, it in enumerate(items)]
    nc = len(cols)
    x0 = 10.0
    wl = 84.0 if nc <= 4 else 64.0
    wc = min(80.0, (S.W - 20.0 - wl) / nc)
    widths = [wl] + [wc] * nc
    hi, parts = {}, {}
    for _, it, c, _ in cols[1:]:                     # строки вывода по своему изменению, строка вывода по выводу
        v = c.get("verdict") or {}
        for r_ in (v.get("marks") or {}):            # все строки по своему изменению: одна функция отметок со
            mk_ = D.row_mark(v, r_)                  # сводным листом и паспортом (pkg_mpdata.row_mark)
            if r_ in ROW_OF and mk_ in MARK_C:
                hi[(it["key"], ROW_OF[r_])] = MARK_C[mk_]
        # K_стU на краях рабочей полосы у широкополосной МП (её свойство, исключение правила трёх опорных частот, как
        # в выводе паспорта): в строке K_стU на опорных частотах окрашено каждое значение на краю по своей отметке
        for r_, iv in (("K_edge_lo", 0), ("K_edge_hi", -1)):
            mk_ = D.row_mark(v, r_)
            if mk_ in MARK_C:
                parts.setdefault((it["key"], "Kref"), {})[iv] = MARK_C[mk_]
        col = {"есть": GOOD, "слабо": WEAK, "нет": BAD}.get(v.get("status"))
        if v.get("tone") == "mixed":                 # выражено ценой КП или согласования: не сплошной зелёный
            col = WEAK
        if col:
            hi[(it["key"], "verdict")] = col
    rngs = {((c.get("ch") or {}).get("calc") or {}).get("range_text") for _, _, c, _ in cols if c.get("ok")}
    for _, _, c, _ in cols:                          # диапазон расчёта у минимумов, если у столбцов он разный
        c["show_range"] = len(rngs) > 1
    rows = [[""] + [nm for nm, _, _, _ in cols]]
    refs_all = {tuple(round(float(x), 4) for x in c["ref"]) for _, _, c, _ in cols if c.get("ok")}
    spec = [(lab, key) for lab, key in SPEC if not (key == "ref" and len(refs_all) == 1)]   # одни опорные частоты у
    #                                                             всех столбцов названы под таблицей, строка не нужна
    for lab, key in spec:
        row = [lab]
        for nm, it, c, _ in cols:
            if key == "show":
                row.append("опорный, в расчёте номинальный вариант 40,1 мм" if it is None else
                           rich(c.get("what") or it["title"]))
            elif key == "ell":
                row.append("\n\n\n\n")
            elif key == "verdict":
                v = c.get("verdict") or {}
                st = v.get("status")
                rest_ = v.get("status_rest")
                if it is not None and st and rest_ is not None:
                    # сначала само свойство, затем остальные характеристики (после двоеточия только свойство, а не
                    # перечень отмеченных жёлтым, замечание контроля)
                    row.append("Свойство выражено: %s.%s" % (rich(v.get("text") or ""), (
                        " " + rich(rest_[:1].upper() + rest_[1:]) + ".") if rest_ else ""))
                    continue
                row.append("" if it is None else ("%s: %s" % (rich(v.get("status_table") or v.get("status_text") or
                                                                   D.VERDICT_WORDS.get(st, st)),
                                                              rich(v.get("text") or "")))
                           if st else rich(v.get("text") or "-"))
            else:
                row.append(cell2(c, key))
        rows.append(row)
    yb = table2(ax, x0, 271.0, widths, rows, cols, hi, [k for _, k in spec], parts=parts)
    xl_ = S.swatch_legend(ax, x0, yb - 3.6, [(GOOD, "#999999", "с МП лучше, чем без МП"),
                                            (WEAK, "#999999", "хуже, требование выполнено"),
                                            (BAD, "#999999", "требование не выполнено")], fs=6.8)
    T(ax, xl_ + 1.0, yb - 3.6, "окрашены отличия от патча больше порога (пороги внизу листа), строка «Свойство по "
                               "расчёту» по выводу (зелёным выражено, жёлтым слабо или ценой других характеристик, "
                               "розовым не выражено)", fs=6.8)
    # ------------------------------------------------ графики: столбец на каждую МП, строки K_стU и КЭ
    T(ax, x0, yb - 9.5, "На графиках штриховая линия показывает патч без МП, сплошная патч с метаповерхностью. По оси "
                        "частот f/f₀, f₀ = 2,45 ГГц. Закрашена рабочая полоса МП, точками подписаны минимумы " + KST + ".",
      fs=7.4, weight="bold")
    ny = len(cols) - 1
    gx0, gx1 = x0, S.W - 10.0
    # текст «Как читать таблицу и графики» стоит над подвалом листа; если он длиннее прежнего места, блок начинается
    # выше, а графики занимают место между таблицей и текстом (высота осей по остатку)
    notes = read_text(items) + ([rich(caveat) + "."] if caveat else [])
    n_fs, n_gap, n_tfs = 6.9, 0.5, 8.4
    n_h = n_tfs * 0.3528 * 1.6 + sum(para_h(ax, wrapm(s_, S.W - 2 * x0, n_fs), n_fs, n_gap, True) for s_ in notes)
    y_notes = max(48.5, NOTES_BOTTOM + n_h)
    gy_top, gy_bot = yb - 14.0, y_notes + 3.5
    gw = (gx1 - gx0) / ny
    # под нижней строкой деления и подпись оси f/f₀, под верхней только деления (ось частот у строк общая), над
    # верхней заголовок, над нижней зазор
    g_low, g_mid, g_title, g_top2 = 10.5, 5.5, 6.5, 2.5
    g_ax = (gy_top - gy_bot - g_low - g_mid - g_title - g_top2) / 2
    subaxes = []
    for q, (nm, it, c, col) in enumerate(cols[1:]):
        for r_ in range(2):
            axp = S.axes_mm(fig, gx0 + q * gw + 14.0, gy_bot + g_low + (1 - r_) * (g_ax + g_mid + g_top2),
                            gw - 20.0, g_ax)
            subaxes.append(axp)
            if r_ == 0:
                plot_k(axp, c, base, col, nm, window)
                axp.set_xlabel("")
            else:
                plot_e(axp, c, base, col, window)
    block2(ax, x0, y_notes, notes, S.W - 2 * x0, fs=n_fs, gap=n_gap, title="Как читать таблицу и графики", tfs=n_tfs,
           measure=True)
    bad = check_sheet(fig, ax, subaxes, "лист %d" % n, service)
    Sh.save(pdf, fig, png)
    return bad


def _trio(vals, nd=2, sign=False):
    """Значения на опорных частотах как в паспорте; «н/д» - нет данных расчёта на этой частоте."""
    if not vals:
        return "н/д"
    return " / ".join("н/д" if v is None else (sgn(v, nd) if sign else fm(v, nd)) for v in vals)


def cell2(c, key):
    if not c.get("ok"):
        return "нет расчёта"
    ch, ref, f0 = c["ch"], c["ref"], c["f0"]
    K, KE, G = ch.get("K") or {}, ch.get("KE") or {}, ch.get("G") or {}
    if key == "ref":
        return " / ".join(mhz(f) for f in ref)
    if key == "Kref":
        return _trio([at(c, "K", "at", f) for f in ref], 2)
    if key == "Kmax":
        m = K.get("max_band") or {}
        return "нет данных" if m.get("K") is None else "%s на %s" % (fm(m["K"], 2), mhz(m["f"]))
    if key in ("K14", "K20"):
        b = K.get("band_1.4" if key == "K14" else "band_2.0")
        return rich(b["cell"]) if b else "нет данных"
    if key == "mins":
        ms = sorted(K.get("minima") or [], key=lambda m: m["f"])
        rt = (ch.get("calc") or {}).get("range_text")
        tail = ("\n(расчёт %s)" % rt) if (rt and c.get("show_range")) else ""
        if not ms:
            return "нет" + tail
        return "\n".join("%s на %s%s" % (fm(m["K"], 2), mhz(m["f"]), ", наименьший" if m.get("lowest") else "")
                         for m in ms) + tail
    if key == "E07":
        b = KE.get("band_axis_0.7")
        return rich(b["cell"]) if b else "нет данных"
    if key == "ke":                                  # формат как в паспорте: знак только у минуса, КУ с 2 знаками
        return _trio([at(c, "KE", "axis_at", f) for f in ref], 2)
    if key == "kec":
        if c.get("kind") == "pol" and KE.get("cone_abs_at"):     # у линейной поляризации худший это наибольший |КЭ|
            bb = ((c.get("base_ch") or {}).get("KE") or {}).get("cone_abs_at") or {}
            vb = [bb.get(D.fk(f)) for f in ref]
            return _trio([at(c, "KE", "cone_abs_at", f) for f in ref], 2) + (
                "\n(наибольший |КЭ|, у патча %s)" % _trio(vb, 2) if all(v_ is not None for v_ in vb) else
                "\n(наибольший |КЭ|)")
        return _trio([at(c, "KE", "cone_at", f) for f in ref], 2)
    if key == "GR":
        return _trio([at(c, "G", "GR_at", f) for f in ref], 2)
    if key == "DR":
        return _trio([at(c, "G", "DR_at", f) for f in ref], 2)
    if key == "eff":
        return _trio([at(c, "G", "eff_at", f) for f in ref], 2)
    if key == "bw":
        return " / ".join(D.beam_text(ch, f0, p0) for p0 in ("0", "90"))
    if key == "Dtot":
        return _trio([at(c, "G", "Dtot_at", f) for f in ref], 2)
    if key == "bwS":                                 # ширина луча по полной мощности (её измеряют в опыте 4)
        d_ = ((ch.get("DN") or {}).get("hpbw_S") or {}).get(D.fk(f0)) or {}
        ws = [(d_.get(p0) or {}).get("w") for p0 in ("0", "90")]
        return "н/д" if all(w_ is None for w_ in ws) else " / ".join(
            "н/д" if w_ is None else "%s°" % fm(w_, 0) for w_ in ws)
    return ""


def mark_values(ax, x0, ytop, s, fs, marks, sep=" / "):
    """Подсветка отдельных значений однострочной ячейки «1,12 / 1,13 / 1,27»: marks {номер значения (-1 последнее):
    цвет}. Прямоугольник под значением без рамки, ниже текста и над заливкой ячейки (проверка наездов и линий его не
    видит). Положение значения по отрисовке: ширина «префикс + значение» минус ширина значения."""
    vals = s.split(sep)
    r = ax.figure.canvas.get_renderer()
    inv = ax.transData.inverted()

    def size(txt):
        t = ax.text(0, 0, txt, fontsize=fs, ha="left", va="top")
        bb = t.get_window_extent(r)
        t.remove()
        (a0, b0), (a1, b1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
        return abs(a1 - a0), abs(b1 - b0)
    for iv, col in sorted(marks.items()):
        k = iv % len(vals)
        pre = (sep.join(vals[:k]) + sep) if k else ""
        w_, h_ = size(vals[k])
        xa = x0 + ((size(pre + vals[k])[0] - w_) if pre else 0.0)
        ax.add_patch(Rectangle((xa - 0.7, ytop - h_ - 0.35), w_ + 1.4, h_ + 0.7, fc=col, ec="none", lw=0,
                               zorder=12.5))


def table2(ax, x0, ytop, widths, rows, cols, hi, keys, parts=None):
    """Таблица листа характеристик. hi {(ключ МП, строка): цвет ячейки}; parts {(ключ МП, строка): {номер значения:
    цвет}} - окраска отдельных значений ячейки (K_стU на краях рабочей полосы у широкополосной МП)."""
    parts = parts or {}
    fs, pad = 6.8, 0.8
    lh = fs * 0.3528 * 1.22
    y = ytop
    keys = [None] + keys
    for i, row in enumerate(rows):
        cells = [wrapm(str(cc), (w - 2 * pad - (4.6 if (i == 0 and j > 0) else 0)) * (0.9 if (i == 0 or j == 0) else 1.0),
                       fs) if cc else ""                     # жирный шрифт шире обычного на 10 %
                 for j, (cc, w) in enumerate(zip(row, widths))]
        nl = max(cc.count("\n") + 1 for cc in cells)
        h = nl * lh + 2 * pad + (0.6 if any("$" in cc for cc in cells) else 0.0)
        x = x0
        for j, (cc, w) in enumerate(zip(cells, widths)):
            fc = "#ececec" if i == 0 else "white"
            if i > 0 and j > 0 and cols[j - 1][1] is not None:
                fc = hi.get((cols[j - 1][1]["key"], keys[i]), fc)
            ax.add_patch(Rectangle((x, y - h), w, h, fc=fc, ec="#333333", lw=0.5, zorder=12))
            if i == 0 and j > 0:
                color_tag(ax, x + pad, y - pad - 1.45, cols[j - 1][3], w=3.4, h=2.6)
                ax.text(x + pad + 4.6, y - pad - 0.1, cc, fontsize=fs, ha="left", va="top", zorder=13, weight="bold",
                        linespacing=1.22)
            elif keys[i] == "ell" and j > 0:
                c = cols[j - 1][2]
                it = cols[j - 1][1]
                c0 = None if it is None else it.get("c0")   # патч без МП на средней частоте этой МП
                if ke0(c) is not None:
                    draw_ellipse(ax, (x + w / 2, y - h / 2), min(h / 2 - 1.3, 6.5), c, cols[j - 1][3], c0)
                if c0 is not None and not ell_ok(c0):
                    ax.text(x + pad, y - h + pad + 0.1, "без МП на %s ГГц нет данных" % fm(c0["f0"], 2), fontsize=5.8,
                            ha="left", va="bottom", zorder=13, color="#555555")
            else:
                ax.text(x + pad, y - pad - 0.1, cc, fontsize=fs, ha="left", va="top", zorder=13, linespacing=1.22,
                        weight="bold" if (i == 0 or j == 0) else "normal")
                pk = (cols[j - 1][1]["key"], keys[i]) if (i > 0 and j > 0 and cols[j - 1][1] is not None) else None
                if pk in parts and cc and "\n" not in cc:
                    mark_values(ax, x + pad, y - pad - 0.1, cc, fs, parts[pk])
            x += w
        y -= h
    return y


def ell_curve(e, tau):
    """Эллипс поляризации по КЭ (знак + у правой) и углу большой оси tau (от x к y), вид сверху.
    Правая КП (e^{jωt}, как в CST) на виде сверху вращается против часовой стрелки."""
    t = np.linspace(0, 2 * np.pi, 181)
    b = min(abs(e), 1.0)
    s = 1.0 if e >= 0 else -1.0
    x, y = np.cos(t), s * b * np.sin(t)
    a = math.radians(tau or 0.0)
    return np.vstack([x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)])


def ell_ok(c):
    """Есть ли данные для эллипса: КЭ на оси и ось τ на средней частоте (у почти круговой поляризации ось не нужна)."""
    e = ke0(c) if c is not None else None
    if e is None:
        return False
    return at(c, "pol", "tau_at", c["f0"]) is not None or abs(e) > D.TAU_KE_MAX


def draw_ellipse(ax, c, R, ch, col, ch0=None):
    """Эллипс поляризации на оси на средней опорной частоте по КЭ и наклону из характеристик pkg_mpdata,
    стрелка - направление вращения вектора E во времени. ch0 - патч без МП на той же частоте (пунктир), без данных
    об оси τ пунктир не рисуется."""
    S.line(ax, [(c[0] - R - 1.5, c[1]), (c[0] + R + 1.5, c[1])], color="#c8c8c8", lw=0.3, z=13)
    S.line(ax, [(c[0], c[1] - R - 1.0), (c[0], c[1] + R + 1.0)], color="#c8c8c8", lw=0.3, z=13)
    if ch0 is not None and ell_ok(ch0):
        e0 = ell_curve(ke0(ch0), at(ch0, "pol", "tau_at", ch0["f0"]))
        ax.plot(c[0] + R * e0[0], c[1] + R * e0[1], color=PATCH_C, lw=0.6, ls=(0, (2, 1.2)), zorder=13.5)
    e = ell_curve(ke0(ch), at(ch, "pol", "tau_at", ch["f0"]))
    ax.plot(c[0] + R * e[0], c[1] + R * e[1], color=col, lw=1.3, zorder=14)
    k, k2 = 45, 53                                   # конец малой оси (t = 90°): там вращение видно лучше всего
    ax.annotate("", xy=(c[0] + R * e[0][k2], c[1] + R * e[1][k2]), xytext=(c[0] + R * e[0][k], c[1] + R * e[1][k]),
                arrowprops=dict(arrowstyle="-|>", lw=1.0, color=col, mutation_scale=8, shrinkA=0, shrinkB=0), zorder=14)


def _axes_common(axp, ylabel, c, win):
    if c.get("ok"):
        axp.axvspan(c["band"][0] / F0, c["band"][1] / F0, color="#e9f3e3", zorder=0, lw=0)
    axp.set_xlim(win[0] / F0, win[1] / F0)
    axp.xaxis.set_major_locator(MultipleLocator(0.05 if win[1] - win[0] < 0.75 else 0.1))
    axp.set_xlabel("f/f₀", fontsize=7, labelpad=1)
    axp.set_ylabel(ylabel, fontsize=7.5, labelpad=1)
    axp.tick_params(labelsize=6.6, pad=1.5)
    axp.grid(alpha=0.25, lw=0.4)
    S.commas(axp)


def fit_ticks(axp, ticks, drop, fs=6.6, k=0.8):
    """Деления оси y без наезда подписей: если соседние подписи стоят теснее k кеглей (высота цифр около 0,72 кегля,
    порог с небольшим запасом; так бывает на низких осях, когда
    таблица над графиками выросла), по очереди убираются деления из drop (от менее важных к более важным). На осях
    обычной высоты набор делений не меняется."""
    lo, hi = axp.get_ylim()
    h_pt = axp.get_position().height * axp.figure.get_figheight() * 72.0
    ticks = [t for t in ticks if lo - 1e-9 <= t <= hi + 1e-9]
    for d in [None] + list(drop):
        if d is not None and d in ticks:
            ticks = [t for t in ticks if t != d]
        gaps = [(b - a) / max(hi - lo, 1e-9) * h_pt for a, b in zip(ticks, ticks[1:])]
        if not gaps or min(gaps) >= k * fs:
            break
    return ticks


def plot_k(axp, c, c0, col, nm, win):
    ymax = 3.0
    for cc, cl, lw, ls, zz in ((c0, PATCH_C, 1.1, (0, (4, 2)), 3), (c, col, 1.7, "-", 4)):
        if cc.get("ok") and cc.get("f") is not None:
            ln, = axp.plot(cc["f"] / F0, cc["K"], color=cl, lw=lw, ls=ls, zorder=zz)
            ln._curve = True
    axp.axhline(KTH, color="#777777", lw=0.6, ls=(0, (1, 1.5)), zorder=2)
    _axes_common(axp, KST, c, win)
    axp.set_ylim(1.0, ymax)
    axp.yaxis.set_major_locator(FixedLocator(fit_ticks(axp, [1.0, 1.4, 2.0, 2.5, 3.0], (2.5,))))
    S.commas(axp)
    axp.set_title(nm, fontsize=7.6, weight="bold", loc="left", pad=3)
    marks = []
    for cc, main in ((c, True), (c0, False)):
        if cc.get("ok"):
            for m in (cc["ch"].get("K") or {}).get("minima") or []:
                f_, k_ = m["f"], m["K"]
                if win[0] < f_ < win[1] and k_ < ymax:
                    axp.plot([f_ / F0], [k_], "o", ms=3.0, color=col if main else PATCH_C, zorder=6, mec="white", mew=0.5)
                    marks.append((f_ / F0, k_, fm(k_, 2), main))
    label_points(axp, marks)


def label_points(axp, marks):
    """Подписи минимумов: перебор мест вокруг точки без наездов на кривые, другие подписи и края графика."""
    fig = axp.figure
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    cpts = [axp.transData.transform(ln.get_xydata()) for ln in axp.lines if getattr(ln, "_curve", False)]
    placed = []
    abox = axp.get_window_extent(r)
    cand = [(0, 8), (0, -8), (10, 5), (-10, 5), (12, -3), (-12, -3), (0, 14), (15, 10), (-15, 10), (0, 20), (20, 15),
            (-20, 15), (0, 26), (24, 4), (-24, 4)]
    far = sorted([(dx, dy) for dx in range(-60, 61, 6) for dy in range(-12, 61, 6) if (dx, dy) not in cand],
                 key=lambda q: math.hypot(*q))                  # запас: дальше от точки, с линией-выноской
    for x, y, s, main in sorted(marks, key=lambda m_: m_[1]):
        ok_t = None
        for dx, dy in cand + far:
            lead = math.hypot(dx, dy) > 10.5                      # подпись не вплотную - тонкая выноска к точке
            t = axp.annotate(s, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=6.4, ha="center",
                             va="center", color="#111111" if main else "#555555", zorder=8,
                             arrowprops=dict(arrowstyle="-", lw=0.4, color="#777777", shrinkA=1, shrinkB=2) if lead else None)
            t.update_positions(r)
            bb = matplotlib.text.Text.get_window_extent(t, r)       # только текст, без выноски
            good = (bb.x0 > abox.x0 + 1 and bb.x1 < abox.x1 - 1 and bb.y0 > abox.y0 + 1 and bb.y1 < abox.y1 - 1)
            if good:
                good = all(bb.x1 < q.x0 - 1 or bb.x0 > q.x1 + 1 or bb.y1 < q.y0 - 1 or bb.y0 > q.y1 + 1 for q in placed)
            if good:
                for pts in cpts:
                    ins = ((pts[:, 0] > bb.x0 - 1.5) & (pts[:, 0] < bb.x1 + 1.5) & (pts[:, 1] > bb.y0 - 1.5) &
                           (pts[:, 1] < bb.y1 + 1.5))
                    if ins.any():
                        good = False
                        break
            if good:
                ok_t = t
                placed.append(bb)
                break
            t.remove()
        if ok_t is None:
            print("  подпись минимума %s не поместилась" % s)


def plot_e(axp, c, c0, col, win):
    lo = -0.2
    for cc in (c, c0):
        if cc.get("ok") and cc.get("fa") is not None:
            sel = (cc["fa"] >= win[0]) & (cc["fa"] <= win[1])
            if sel.any():
                lo = min(lo, float(np.nanmin(cc["ra"][sel])))
    lo = -1.0 if lo < -0.2 else -0.2
    for cc, cl, lw, ls, zz in ((c0, PATCH_C, 1.1, (0, (4, 2)), 3), (c, col, 1.7, "-", 4)):
        if cc.get("ok") and cc.get("fa") is not None:
            ln, = axp.plot(cc["fa"] / F0, cc["ra"], color=cl, lw=lw, ls=ls, zorder=zz)
            ln._curve = True
    axp.axhline(ETH, color="#777777", lw=0.6, ls=(0, (1, 1.5)), zorder=2)
    if lo < -0.5:
        axp.axhline(-ETH, color="#777777", lw=0.6, ls=(0, (1, 1.5)), zorder=2)
    axp.axhline(0.0, color="#999999", lw=0.4, zorder=2)
    _axes_common(axp, "КЭ на оси", c, win)
    axp.set_ylim(lo, 1.0)
    axp.yaxis.set_major_locator(FixedLocator(
        fit_ticks(axp, [-0.2, 0.0, 0.2, 0.4, 0.7, 1.0], (0.2, -0.2, 0.4, 1.0)) if lo > -0.5 else
        fit_ticks(axp, [-1.0, -0.7, -0.4, 0.0, 0.4, 0.7, 1.0], (-0.4, 0.4, -1.0, 1.0))))
    S.commas(axp)


def read_text(items=()):
    refs = {tuple(round(float(x), 4) for x in (it.get("ref_freqs") or D.REF_DEF)) for it in items} |         {tuple(round(float(x), 4) for x in D.REF_DEF)}
    ref_t = ("Опорные частоты %s МГц" % D.join_and([mhz(x) for x in D.REF_DEF])) if len(refs) == 1 else         ("Опорные частоты у каждой МП свои (у патча %s МГц)" % D.join_and([mhz(x) for x in D.REF_DEF]))
    rule = D.mark_rule([dict(key=it["key"], kind=(it.get("c") or {}).get("kind") or it.get("kind")) for it in items],
                       KST)                           # одно правило отметок со сводным листом и паспортом
    return [KST + " (коэффициент стоячей волны по напряжению) показывает согласование антенны с линией передачи 50 Ом. "
            "При 1 отражения нет, при 1,4 отражается около 3 % мощности, при 2 около 11 %. Полоса " + KST + " ≤ 1,4 "
            "это участок частот вокруг средней опорной частоты, где согласование не хуже 1,4. " + ref_t +
            ", полосы и минимумы ищутся во всём расчёте.",
            "Поляризация это направление вектора E в волне. За период конец вектора описывает эллипс поляризации. "
            "КЭ (коэффициент эллиптичности) равен отношению малой оси эллипса к большой. КЭ 1 у круговой поляризации, "
            "0 у линейной. Положительный КЭ у правой поляризации, отрицательный у левой. Правая значит, что вслед "
            "уходящей волне вектор E вращается по часовой стрелке, на виде сверху (навстречу волне) против часовой.",
            "Цветом отмечено отличие от патча больше порога: " + rule["thr"] + ". Не окрашены величины, у которых "
            "«лучше» и «хуже» не определены: " + rule["skip"] + ". " + rule["minima"] + ". " +
            rule.get("three_sheet", "В строках с тремя опорными частотами оценивается значение на f₀") +
            ". Допуски в паспорте, раздел 5.",
            "КУ " + GR_M + " реализованный коэффициент усиления по правой круговой составляющей в зените, с потерями и "
            "рассогласованием, КНД " + DR_M + " = " + GR_M + " / КПД, $D$ то же по обеим поляризациям (полная "
            "мощность). " + TH05 + " это ширина луча по половинной мощности (уровень -3 дБ) в сечениях φ = 0° и 90°, "
            "для правой КП и для суммы правой и левой КП. О направленности МП с линейной поляризацией судят по $D$ и "
            "лучу суммы: её " + GR_M + " и " + DR_M + " ниже из-за перехода мощности в левую составляющую. КПД это доля "
            "мощности генератора, которая излучается. Эллипс патча без МП в столбце МП дан на средней частоте этой "
            "МП. Те же числа в паспорте набора."]


def foot2(items, base, ch):
    """Подвал листа 2: сетка по расчётам (pkg_mpdata.mesh_text), диапазон и даты расчётов."""
    cs = [base] + [it["c"] for it in items]
    calc = [(c.get("ch") or {}).get("calc") or {} for c in cs if c.get("ok")]
    dates = sorted({q.get("date") for q in calc if q.get("date")}, key=lambda s: s[6:] + s[3:5] + s[:2])
    rngs = sorted({q.get("range_text") for q in calc if q.get("range_text")})
    return ("Расчёт CST Studio Suite 2026 для каждой МП над одним и тем же патчем (с SMA и кабелем), %s, "
            "диапазон расчёта %s, расчёты %s. Измерений МП нет." % (
                D.mesh_text(ch), " и ".join(rngs) or "-",
                (dates[0] if len(dates) == 1 else "%s-%s" % (dates[0], dates[-1])) if dates else "-"))


# ====================================================================== сборка
def build(kit_path, out_dir, chars_path=None, draft=False):
    try:
        kit, ch, src = D.prepare(kit_path, chars_path)
    except Exception as ex:                                # noqa: BLE001
        print("ОШИБКА: характеристики не получены: %s: %s" % (type(ex).__name__, ex))
        return 2
    print("характеристики: %s" % src)
    raw = kit["raw"]
    errors = list(ch.get("errors") or [])
    for x in errors:
        print("ОШИБКА: " + x)
    if errors and not draft:
        print("наглядный: листы не построены, ошибок сборки %d (решение 5)" % len(errors))
        return 2
    curves = ch.get("curves") or {}
    items = []
    for n, (e, ic) in enumerate(zip(kit["items"], ch["items"])):
        it = dict(e["item"])
        it.update(key=ic["key"], title=ic.get("title") or "", designation=ic.get("designation") or "")
        it["P"] = full_params(e["item"].get("params") or e["run"].params)
        bjs = ic.get("boards") or [ic.get("board") or {}]
        layers = D.board_params(it["P"])
        it["boards"] = []
        for (role, Pb), bj in zip(layers, bjs):
            it["boards"].append(dict(role=role, name=bj.get("name") or D.ROLE_RU.get(role, ""), P=Pb, bj=bj,
                                     gi=geom_info(Pb, bj), gm=float(Pb["gm"]),
                                     des=bj.get("designation") or (ic.get("designation") if role == "single" else "")))
        it["two"] = len(it["boards"]) > 1
        it["gi"] = it["boards"][-1]["gi"]                   # старое поле: верхняя (единственная) плата
        it["mt"] = ic.get("mount") or {}
        it["errors"] = ic.get("errors") or []
        it["c"] = col_of(ic, ic.get("mp"), curves.get(ic["key"]), ic.get("kind"))
        it["c0"] = col_of(ic, ic.get("base"), curves.get("base"))   # патч без МП на опорных частотах этой МП
        it["c"]["base_ch"] = ic.get("base") or {}                    # характеристики патча рядом (сравнение в ячейке)
        eskd_check(it, len(kit["items"]))
        items.append(it)
    b = ch.get("base") or {}
    base = col_of(b, b.get("chars"), curves.get("base"))
    window = ch.get("window") or [2.20, 2.70]
    for it in items:
        print("%s: %s, крепёж %s" % (it["key"], spacer_words(it["mt"]), screw_words(it["mt"])))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    head = "Патч 2,45 ГГц с правой КП и набор метаповерхностей для лабораторной работы (%s)" % kit.get("assembly",
                                                                                                     ASSEMBLY)
    parts = D.parts_of(ch)
    # ограничения допустимой замены крепежа у плат, где медь колец близко к отверстию (одни правила и данные с
    # паспортом и ТТ СБ, pkg_mpdata.fastener_subst): стойки колонок у такой платы в абзаце крепления МП (mount_note)
    sub = D.fastener_subst(D.subst_entries(ch), parts, (ch.get("base") or {}).get("f0") or D.F0) \
        if hasattr(D, "fastener_subst") else None
    for it in items:
        it["alt_lims"] = [q for q in ((sub or {}).get("limits") or []) if q["key"] == it["key"] and q.get("alt")]
    # два листа, если правый столбец листа 1 не мельче FS_MIN1 и виды сверху на нём в М 1:1, иначе три (виды сверху
    # всех плат на отдельном листе 2, характеристики на листе 3)
    fs1 = fit_font(raw, items, parts, COL_BOTTOM)
    plan1 = tv_plan(items, draft, 8.0, S.W - 8.0, TOP_LAB_Y - 4.5 - 16.5, multirow=False)
    split = not (fs1 is not None and fs1 >= FS_MIN1 - 1e-9 and plan1[0] == 1.0)
    ns = 3 if split else 2
    global CHARS_SHEET
    CHARS_SHEET = ns
    print("наглядный: листов %d (%s)" % (ns, "виды сверху на отдельном листе" if split else
                                         "виды сверху на листе 1, кегль столбца %s" % fm(fs1, 1)))
    for old in out.glob("Наглядный_лист*.png"):            # прежние листы этого генератора (их могло быть больше)
        old.unlink()
    Sh = S.Simple(head, ns)
    service = service_patterns(raw)
    pdf = PdfPages(out / "Наглядный_чертёж.pdf")
    rot_v = split and rotation_on_views(items, draft)        # «Почему важен поворот» под видами сверху, если есть место
    bad = sheet1(Sh, raw, items, pdf, out / "Наглядный_лист1.png", service, draft, parts, split,
                 None if split else fs1, plan1, rotation=not rot_v)
    if split:
        bad += sheet_views(Sh, raw, items, pdf, out / "Наглядный_лист2.png", service, draft, 2, rotation=rot_v)
    bad += sheet2(Sh, raw, items, base, window, pdf, out / ("Наглядный_лист%d.png" % ns), service,
                  foot2(items, base, ch), D.mesh_caveat(ch), n=ns)
    pdf.close()
    for it in items:
        v = it["c"].get("verdict") or {}
        st = v.get("status") or ""
        print("%s «%s»: свойство по расчёту %s: %s" % (it["key"], it["title"], v.get("status_text") or
                                                     D.VERDICT_WORDS.get(st, st) or "-", v.get("text") or ""))
    print("наглядный: замечаний проверки %d, %s%s" % (bad, out, ", ПРОБНЫЙ РЕЖИМ" if draft else ""))
    if errors:
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Наглядный чертёж набора метаповерхностей")
    ap.add_argument("kit")
    ap.add_argument("out")
    ap.add_argument("--chars", help="файл характеристик pkg_mpdata (решение 2)")
    ap.add_argument("--draft", action="store_true", help="пробный режим: рисовать и при ошибках сборки (код 2)")
    a = ap.parse_args()
    sys.exit(build(a.kit, a.out, a.chars, a.draft))
