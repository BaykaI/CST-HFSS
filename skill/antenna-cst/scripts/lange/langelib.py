# -*- coding: utf-8 -*-
"""Параметрическая модель микрополоскового моста Ланге (развёрнутая схема, N пальцев) для CST Studio Suite 2026.

Все размеры заданы параметрами проекта CST (вкладка Parameter List) и тем же словарём Python.
Число пальцев N и способ перемычек jtype меняют состав модели, поэтому они выбираются при построении.

Геометрия (вид сверху, +z к наблюдателю, размеры в мм):
  пальцы вдоль x, область связи x = -L/2 ... +L/2, палец k = 1 (верхний, +y) ... N (нижний), шаг pitch = w + s;
  проводник A: нечётные пальцы, проводник B: чётные;
  левый конец: нечётные пальцы объединены шиной в плоскости платы (в обход концов чётных), чётные пальцы 2 ... N-2
  заканчиваются площадками и соединены перемычкой с пальцем N; правый конец получен поворотом на 180 градусов;
  подводы 50 Ом: feed = "perp" уходят от углов гребёнки в стороны +-y с плавным расширением и разведением
  (опорный вариант), feed = "div" продолжают гребёнку и плавно расходятся (порты на гранях x);
  при площадках шире шага пальцев концы разводятся веером (fanp, fx).
Порты (волноводные на торцах подводящих линий, нормировка 50 Ом):
  1  вход            левый верхний  (проводник A)
  2  прямой выход    правый верхний (проводник A, соединён со входом по постоянному току)
  3  связанный       левый нижний   (проводник B)
  4  развязанный     правый нижний  (проводник B)
Назначение портов проверяется по результату: langemetrics.check_roles.

Перемычки (jtype):
  "top"  навесная сверху без вырезов в земле: чип-перемычка (тело jeps > 1) или проволочка/ленточка (jeps = 1);
  "via"  два переходных отверстия и полоска на обратной стороне в окне земли.
Трапеция травления: параметр etch (суммарный подтрав) учтён прямоугольным сечением средней ширины w - etch/2.
Уход ширины при изготовлении: dw (ширина всех проводников гребёнки и подводов +dw, зазоры -dw).

Запуск одного расчёта:
  python langelib.py <имя> '{"L": 3.0, "w": 0.16}' [сетка] [img]
сетки: fd1 (грубая, для поиска), fd (рабочая), fdx (мелкая), td, tdx (временной решатель, порт 1).
Значения по умолчанию соответствуют опорному мосту (params_ref.json).
"""
import hashlib
import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

import numpy as np

import langemetrics as lm

ROOT = Path(r"C:\WORK\lange")
RUNS = ROOT / "runs"
RES = ROOT / "results"
CACHE = RES / "cache"

# ----------------------------------------------------------------------------- параметры
# Значения по умолчанию = опорный прямой мост (ядро FR4 0,51 мм, зазор 0,100 мм, проволочные перемычки), см. params_ref.json.
DEFAULT = dict(
    # подложка и металл
    h=0.51, eps=4.35, tand=0.022,       # ядро FR4, значения на 12,6 ГГц (tech.md)
    tcu=0.045, sig=5.8e7, rough=0.002,  # медь после гальваники, проводимость См/м, шероховатость СКО, мм
    # гребёнка
    N=4, w=0.1557, s=0.1, L=3.012,      # число пальцев, ширина пальца и зазор по основанию, длина области связи
    etch=0.015, dw=0.0,                 # суммарный подтрав (трапеция), уход ширины при изготовлении
    # концы гребёнки
    jtype="top",
    pjx=0.30, pjy=0.12,                 # площадка перемычки вдоль x и вдоль y (pjy меньше пальца: площадки нет)
    gp=0.10,                            # зазор от площадки до соседней меди
    wb=0.49,                            # ширина шины, объединяющей пальцы в плоскости платы
    lj=0.5114,                          # расстояние между центрами опор перемычки (для проволочки 2*(w + s))
    fanp=0.0, fx=0.0,                   # веер на концах: прибавка шага пальцев в зоне площадок и длина косого участка
    # навесная перемычка: проволочка 0,15 мм на высоте 0,15 мм (чип 0402 и отверстия: JUMPERS)
    jw=0.15, jterm=0.15, jh=0.15, jtk=0.10, jair=0.0, jeps=1.0,
    # перемычка через отверстия
    dv=0.20, wst=0.40, gw=0.20, hbair=3.0,
    # подводы 50 Ом: feed = "perp" уходят от углов гребёнки в стороны +-y, "div" расходятся вдоль оси гребёнки (порты на гранях x)
    feed="perp",
    w50=0.96, lt=1.2644, lf=1.5,        # ширина линии 50 Ом, длина перехода, длина прямого участка до порта
    fdx=0.6, hov=0.4844,                # для feed = "perp": разведение осей линий и заход головки на гребёнку
    fdy=0.03,                           # для feed = "div": зазор между портами одной грани
    hsa=0.0, hsb=0.9,                   # для feed = "div": добавка к высоте шины (A) и ширина начала перехода (B)
    # паяльная маска над гребёнкой: 0 нет, 1 есть
    mask=0, tm=0.025, epsm=3.5, tandm=0.025, mxo=0.0, myo=0.30,
    # расчётная область и порты: порт шире линии на kp*h в каждую сторону и выше платы на ph*h;
    # xm - расстояние от края порта до открытой границы (меньше 3-4 мм даёт ложные потери подводов)
    ha=5.0, kp=3.5, ph=6.0, xm=4.0,
    fmin=9.0, fmax=16.0,
)
# миниатюрные варианты (langemini.py). topo: "line" прямой мост, "fold" гребёнка согнута подковой.
# При topo = "line" и cm = 0 эти ключи на модель не влияют и в ключ кэша не входят.
MINI = dict(
    topo="line",
    gi=0.40,                            # fold: внутренний диаметр изгиба (зазор между ветвями при lv = 0)
    swap=0, lv=0.0, ce=0.15, cb=0.05,   # fold: перестановка проводников в середине изгиба (1: есть), прямой участок
                                        # в середине изгиба, полудлина косых переходов, запас торца пальца до косого
    gb=0.15, ltb=2.0, lfb=1.5,          # fold: подводы портов 3 и 4 вдоль оси: прямой участок от конца пальца, переход, линия
    ym=1.75, xl=3.0,                    # fold: запас платы за портами 3, 4 по y и за изгибом по x
    cm=0.0, cesl=0.0, cesr=0.0,         # конденсатор между проводниками на каждом конце: пФ, нГн, Ом (0 пФ: нет)
    cin=0.05, cxo=0.0,                  # заход выводов конденсатора на медь и сдвиг вдоль шины от её середины
)
DEFAULT.update(MINI)
# необязательные ключи: при значении по умолчанию на модель не влияют и в ключ кэша не входят.
# epsxy - проницаемость подложки в плоскости платы (анизотропия ткани); 0: подложка изотропна (eps по всем осям)
EXTRA = dict(epsxy=0.0)
DEFAULT.update(EXTRA)
STRUCT = ("N", "jtype", "mask", "feed", "topo", "swap")  # ключи, меняющие состав модели (в CST пишутся для справки)

JUMPERS = dict(
    wire=dict(jtype="top", pjx=0.30, pjy=0.12, lj=0.5114, jw=0.15, jterm=0.15, jh=0.15, jtk=0.10, jair=0.0, jeps=1.0),
    # чип и отверстия требуют площадок 0,4 мм: пальцы на концах разводятся веером (fanp, fx), см. jumper_params
    chip0402=dict(jtype="top", pjx=0.50, pjy=0.40, lj=0.80, jw=0.50, jterm=0.20, jh=0.38, jtk=0.02, jair=0.03, jeps=9.8),
    via=dict(jtype="via", pjx=0.40, pjy=0.40, lj=0.75, dv=0.20, wst=0.40, gw=0.20),
)


def jumper_params(P, kind):
    """Параметры перемычки вида kind (wire, chip0402, via) для моста P, с веером пальцев под площадку, если она шире шага."""
    P = full_params(P)
    j = dict(JUMPERS[kind])
    ns = evaluate(P)
    if kind == "wire":
        j["lj"] = round(2 * ns["pitch"], 4)
        return j
    fan = round(max(j["pjy"] / 2 + ns["gp"] + ns["w_e"] / 2 + 0.005 - ns["pitch"], 0.0), 3)
    j.update(fanp=fan, fx=round(max(0.3, 1.5 * fan / 0.42), 2) if fan > 0 else 0.0)
    if kind == "via":
        j["lj"] = round(max(0.8, 2 * (ns["pitch"] + fan) + 0.05), 3)
    return j

# производные параметры проекта CST (выражения), порядок важен
def derived(N, feed="div", topo="line"):
    d = [
        ("w_e", "w-etch/2+dw"),             # расчётная ширина пальца
        ("w_l", "w50-etch/2+dw"),           # расчётная ширина линии 50 Ом
        ("pitch", "w+s"),
        ("pitch_e", "pitch+fanp"),           # шаг пальцев в зоне площадок (после веера)
        ("x_f", "L/2+fx"),                  # конец косого участка веера
        ("x_j", "x_f+gp+pjx/2"),            # центр площадки перемычки
        ("x_bi", "x_f+2*gp+pjx"),           # внутренняя кромка шины
        ("x_bo", "x_bi+wb"),                # наружная кромка шины
        ("y_1", "%.10g*pitch" % ((N - 1) / 2.0)),
        ("y_1e", "%.10g*pitch_e" % ((N - 1) / 2.0)),
        ("z_p", "ph*h"),
    ]
    if topo == "fold":
        d += [("Wc", "%d*w+%d*s" % (N, N - 1)),    # ширина гребёнки по основанию
              ("rc", "gi/2+Wc/2"),                 # радиус средней линии изгиба = полурасстояние между осями ветвей
              ("La", "(L-3.14159265359*rc-lv)/2"), # прямой участок каждой ветви (L - длина области связи по средней линии)
              ("ya", "rc+lv/2"),                   # ось ветви
              ("c0", "La-L/2"),                    # сдвиг концевых узлов прямого моста на концы ветвей
              ("x_hi", "x_f-hov"),
              ("x_fc", "(x_bo+x_hi)/2+fdx"),
              ("y_a", "y_1e+w_e/4"),
              ("y_tap", "y_1e+w_e/2+lt"),
              ("yb", "w_l/2+kp*h+fdy"),            # ось линий портов 3 и 4
              ("Y_b", "yb+w_l/2+kp*h+ym"),         # плоскость портов 1 и 2
              ("lfa", "Y_b-ya-y_tap"),             # прямой участок линий, уходящих в стороны
              ("xb0", "c0+x_bo+gb"),
              ("xb1", "xb0+ltb"),
              ("X_b", "xb1+lfb"),                  # плоскость портов 3 и 4
              ("X_a", "-(rc+Wc/2+xl)")]            # левый край платы
    elif feed == "div":
        d += [("y_fc", "w_l/2+kp*h+fdy"),          # ось подводящей линии у порта
              ("X_b", "x_bo+lt+lf"),               # половина размера платы по x, плоскость портов
              ("Y_b", "y_fc+w_l/2+kp*h+xm")]       # половина размера платы по y
    else:
        d += [("x_hi", "x_f-hov"),                 # внутренняя кромка головки подвода
              ("x_fc", "(x_bo+x_hi)/2+fdx"),       # ось подводящей линии
              ("y_a", "y_1e+w_e/4"),
              ("y_tap", "y_1e+w_e/2+lt"),
              ("Y_b", "y_tap+lf"),                 # половина размера платы по y, плоскость портов
              ("X_b", "x_fc+w_l/2+kp*h+xm")]       # половина размера платы по x
    return d


MESH = dict(
    fd0=dict(cpw=6, cpb=8, minp=2, maxp=4, dS=0.05, adapt=[14.5]),
    fd1=dict(cpw=6, cpb=8, minp=3, maxp=8, dS=0.02, adapt=[10.7, 14.5]),
    fd=dict(cpw=8, cpb=10, minp=5, maxp=12, dS=0.005, adapt=[10.7, 12.6, 14.5]),
    fdx=dict(cpw=12, cpb=16, minp=8, maxp=20, dS=0.002, adapt=[10.7, 12.6, 14.5]),
    fdxx=dict(cpw=16, cpb=20, minp=12, maxp=18, dS=0.001, adapt=[10.7, 12.6, 14.5]),
    td=dict(td=1, spw=20, spb=20, ratio=40, edge=4, gpu=0),
    tdx=dict(td=1, spw=30, spb=30, ratio=60, edge=6, gpu=0),
)


def full_params(P=None):
    d = dict(DEFAULT)
    d.update(P or {})
    d["N"] = int(d["N"])
    d["mask"] = int(d["mask"])
    d["swap"] = int(d.get("swap", 0))
    return d


def auto_fdx(P, margin=0.03):
    """Разведение подводов fdx, при котором порты на одной грани не перекрываются (с запасом margin)."""
    P = full_params(P)
    if P["feed"] != "perp":
        return float(P["fdx"])
    ns = evaluate(dict(P, fdx=0.0))
    need = ns["w_l"] / 2 + ns["kp"] * ns["h"] + margin - ns["x_fc"]
    return float(max(round(need + 0.005, 2), 0.0))


def evaluate(P):
    """Числовые значения всех параметров и производных (как их посчитает CST)."""
    ns = {k: float(v) for k, v in P.items() if not isinstance(v, str)}
    for k, e in derived(int(P["N"]), P.get("feed", "div"), P.get("topo", "line")):
        ns[k] = float(eval(e, {"__builtins__": {}}, ns))
    return ns


def ty(k, N):
    """Выражение для координаты y оси пальца k (1 - верхний)."""
    return "(%.10g*pitch)" % ((N + 1) / 2.0 - k)


def tye(k, N):
    """То же в зоне площадок на концах гребёнки (шаг pitch_e)."""
    return "(%.10g*pitch_e)" % ((N + 1) / 2.0 - k)


def neg(e):
    return "-(%s)" % e


# ----------------------------------------------------------------------------- геометрия (выражения)
def end_shapes(P, feeds=True):
    """Фигуры ЛЕВОГО конца гребёнки (feeds = False: без подводящих линий). Возвращает словарь списков:
      bus   фигуры проводника A (шина и подвод),  keep  вырезы в пальцах A вокруг площадок,
      jmp   фигуры проводника B (площадки, посадочное место, подвод, перемычка),
      body  диэлектрическое тело чипа,  gwin  окна в земле.
    Фигура: ("rect", x0, x1, y0, y1, z0, z1) | ("poly", [(x, y), ...]) | ("cyl", xc, yc, r, z0, z1)."""
    N = int(P["N"])
    jt = P["jtype"]
    y1, yN = tye(1, N), tye(N, N)
    out = dict(bus=[], keep=[], jmp=[], body=[], gwin=[])
    # шина нечётных пальцев и верхний подвод
    out["bus"].append(("rect", "-x_bo", "-x_bi", "%s-w_e/2" % tye(N - 1, N), "%s+w_e/2" % y1, "0", "tcu"))
    if not feeds:
        pass
    elif P.get("feed", "div") == "div":
        # подводы продолжают гребёнку и плавно расходятся: A от шины вверх, B от пальца N вниз, порты на грани x
        xs, xt = "-(x_bo-wb/2)", "-(x_bo+lt)"
        out["bus"].append(("poly", [(xs, "%s+w_e/2+hsa" % y1), (xs, "%s-w_e/2" % tye(N - 1, N)), (xt, "y_fc-w_l/2"),
                                    ("-X_b", "y_fc-w_l/2"), ("-X_b", "y_fc+w_l/2"), (xt, "y_fc+w_l/2")]))
        out["jmp"].append(("poly", [(xs, "%s+w_e/2" % yN), (xs, "%s+w_e/2-hsb" % yN), (xt, "-(y_fc+w_l/2)"),
                                    ("-X_b", "-(y_fc+w_l/2)"), ("-X_b", "-(y_fc-w_l/2)"), (xt, "-(y_fc-w_l/2)")]))
    else:
        feed = [("-x_bo", "y_a"), ("-x_hi", "y_a"), ("-(x_fc-w_l/2)", "y_tap"), ("-(x_fc-w_l/2)", "Y_b"),
                ("-(x_fc+w_l/2)", "Y_b"), ("-(x_fc+w_l/2)", "y_tap")]
        out["bus"].append(("poly", feed))
        # нижний подвод (проводник B, палец N)
        out["jmp"].append(("poly", [(x, neg(y)) for x, y in feed][::-1]))
    enc = list(range(2, N - 1, 2))                       # чётные пальцы внутри шины: 2 ... N-2
    xa, xb = "-(x_j+pjx/2)", "-(x_j-pjx/2)"
    for k in enc:
        yk = tye(k, N)
        out["keep"].append(("rect", "-(x_j+pjx/2+gp)", "-(x_j-pjx/2-gp)", "%s-pjy/2-gp" % yk, "%s+pjy/2+gp" % yk,
                            "-0.01", "tcu+0.01"))
        out["jmp"].append(("rect", xa, xb, "%s-pjy/2" % yk, "%s+pjy/2" % yk, "0", "tcu"))
    if not enc:
        return out
    ytop = tye(enc[0], N)                                 # верхняя опора перемычки
    yl = "(%s-lj)" % tye(enc[-1], N)                      # нижняя опора на проводнике пальца N
    ns = evaluate(P)
    yl_n = ((N + 1) / 2.0 - enc[-1]) * ns["pitch_e"] - ns["lj"]
    yN_top = ((N + 1) / 2.0 - N) * ns["pitch_e"] + ns["w_e"] / 2
    if yl_n + ns["pjy"] / 2 > yN_top + 1e-6:
        # короткая перемычка (чип 0201): площадка выступает над пальцем N, палец N-1 сужается вырезом с обеих сторон
        out["jmp"].append(("rect", xa, xb, "%s-pjy/2" % yl, "%s+pjy/2" % yl, "0", "tcu"))
        out["keep"].append(("rect", "-(x_j+pjx/2+gp)", "-(x_j-pjx/2-gp)", yl, "%s+pjy/2+gp" % yl, "-0.01", "tcu+0.01"))
    else:
        out["jmp"].append(("rect", xa, xb, "%s-pjy/2" % yl, "%s+w_e/2" % yN, "0", "tcu"))   # посадочное место
    if jt == "top":
        ja, jb = "-(x_j+jw/2)", "-(x_j-jw/2)"
        for yc in [tye(k, N) for k in enc] + [yl]:
            out["jmp"].append(("rect", ja, jb, "%s-jterm/2" % yc, "%s+jterm/2" % yc, "tcu/2", "tcu+jh+jtk"))
        out["jmp"].append(("rect", ja, jb, "%s-jterm/2" % yl, "%s+jterm/2" % ytop, "tcu+jh", "tcu+jh+jtk"))
        if float(P["jeps"]) > 1.0:
            out["body"].append(("rect", ja, jb, "%s+jterm/2" % yl, "%s-jterm/2" % ytop, "tcu+jair", "tcu+jh"))
    elif jt == "via":
        for yc in [tye(k, N) for k in enc] + [yl]:
            out["jmp"].append(("cyl", "-x_j", yc, "dv/2", "-h-tcu", "tcu/2"))
        out["jmp"].append(("rect", "-(x_j+wst/2)", "-(x_j-wst/2)", "%s-wst/2" % yl, "%s+wst/2" % ytop, "-h-tcu", "-h"))
        out["gwin"].append(("rect", "-(x_j+wst/2+gw)", "-(x_j-wst/2-gw)", "%s-wst/2-gw" % yl, "%s+wst/2+gw" % ytop,
                            "-h-tcu-0.01", "-h+0.01"))
    else:
        raise ValueError("jtype: top или via")
    return out


def rot(sh):
    """Поворот фигуры на 180 градусов вокруг оси z."""
    if sh[0] == "rect":
        _, x0, x1, y0, y1, z0, z1 = sh
        return ("rect", neg(x1), neg(x0), neg(y1), neg(y0), z0, z1)
    if sh[0] == "poly":
        return ("poly", [(neg(x), neg(y)) for x, y in sh[1]])
    if sh[0] == "cyl":
        _, xc, yc, r, z0, z1 = sh
        return ("cyl", neg(xc), neg(yc), r, z0, z1)
    raise ValueError(sh[0])


def layout(P):
    """Полный набор фигур: проводники A и B, вырезы, тела чипов, окна в земле (всё выражениями)."""
    N = int(P["N"])
    if N < 4 or N % 2:
        raise ValueError("N должно быть чётным, не меньше 4")
    if P.get("topo", "line") == "fold":
        import langemini
        return langemini.fold_layout(P)
    L_ = end_shapes(P)
    R_ = {k: [rot(s) for s in v] for k, v in L_.items()}
    fanned = float(P.get("fx", 0.0)) > 1e-9
    if float(P.get("fanp", 0.0)) > 1e-9 and not fanned:
        raise ValueError("веер: при fanp > 0 нужна длина косого участка fx > 0")

    def left_part(k):
        """Левый конец пальца k: косой участок веера (если есть) и прямой участок в зоне площадок."""
        xend = ("x_bi+wb/2" if k % 2 else ("x_bo" if k == N else "x_j"))
        ya, yb = ty(k, N), tye(k, N)
        if not fanned:
            return [("rect", neg(xend), "-(L/2-w_e/2)", "%s-w_e/2" % ya, "%s+w_e/2" % ya, "0", "tcu")]
        ov = "w_e/2"
        con = [("-(L/2-%s)" % ov, "%s+w_e/2" % ya), ("-(L/2)", "%s+w_e/2" % ya), ("-x_f", "%s+w_e/2" % yb),
               ("-(x_f+%s)" % ov, "%s+w_e/2" % yb), ("-(x_f+%s)" % ov, "%s-w_e/2" % yb), ("-x_f", "%s-w_e/2" % yb),
               ("-(L/2)", "%s-w_e/2" % ya), ("-(L/2-%s)" % ov, "%s-w_e/2" % ya)]
        return [("poly", con), ("rect", neg(xend), "-x_f", "%s-w_e/2" % yb, "%s+w_e/2" % yb, "0", "tcu")]

    trA, trB = [], []
    for k in range(1, N + 1):
        parts = [("rect", "-L/2", "L/2", "%s-w_e/2" % ty(k, N), "%s+w_e/2" % ty(k, N), "0", "tcu")]
        parts += left_part(k) + [rot(sh) for sh in left_part(N + 1 - k)]
        (trA if k % 2 else trB).extend(parts)
    return dict(A=dict(tracks=trA, keep=L_["keep"], add=L_["bus"] + R_["jmp"]),
                B=dict(tracks=trB, keep=R_["keep"], add=R_["bus"] + L_["jmp"]),
                body=L_["body"] + R_["body"], gwin=L_["gwin"] + R_["gwin"])


def numeric(sh, ns):
    ev = lambda e: float(eval(e, {"__builtins__": {}}, ns))
    if sh[0] == "rect":
        v = [ev(e) for e in sh[1:]]
        return ("rect", min(v[0], v[1]), max(v[0], v[1]), min(v[2], v[3]), max(v[2], v[3]), v[4], v[5])
    if sh[0] == "poly":
        return ("poly", [(ev(x), ev(y)) for x, y in sh[1]]) + tuple(sh[2:])
    if sh[0] == "ring":
        return ("ring",) + tuple(ev(e) for e in sh[1:5]) + tuple(sh[5:])
    return (sh[0],) + tuple(ev(e) for e in sh[1:])


def check_geometry(P):
    """Проверки до CST: нормы завода, пересечения, размещение портов. Возвращает (ошибки, замечания, сводка)."""
    if P.get("topo", "line") == "fold":
        import langemini
        return langemini.fold_check(P)
    ns = evaluate(P)
    N = int(P["N"])
    err, warn = [], []
    gap = ns["pitch"] - ns["w_e"]
    if gap < 0.03:
        err.append("расчётный зазор %.3f мм слишком мал" % gap)
    if ns["w_e"] < 0.05:
        err.append("расчётная ширина пальца %.3f мм слишком мала" % ns["w_e"])
    pe = ns["pitch_e"]
    if ns["fx"] > 1e-9:
        import math
        ang = math.atan((N - 1) / 2.0 * ns["fanp"] / ns["fx"])
        gperp = ns["pitch"] * math.cos(ang) - ns["w_e"]
        if gperp < 0.05:
            err.append("веер слишком крутой: зазор между косыми участками %.3f мм (увеличить fx)" % gperp)
        elif gperp < gap - 0.012:
            warn.append("зазор между косыми участками веера %.3f мм меньше зазора гребёнки %.3f" % (gperp, gap))
    # опоры перемычки относительно оси последнего внутреннего пальца (N-2): палец N-1 на -pitch, палец N на -2*pitch
    if ns["lj"] + ns["pjy"] / 2 < 2 * pe - ns["w_e"] / 2 + 0.02:
        err.append("lj = %.3f: площадка перемычки не достаёт до пальца N" % ns["lj"])
    k_top = ns["pjy"] / 2 + ns["gp"]
    if k_top >= pe + ns["w_e"] / 4:
        err.append("вырез вокруг площадки перерезает палец (pjy/2 + gp = %.3f)" % k_top)
    lo = pe + ns["w_e"] / 2                         # нижняя кромка пальца N-1 (расстояние вниз от оси N-2)
    if ns["lj"] - ns["pjy"] / 2 < 2 * pe - ns["w_e"] / 2 - 1e-6:   # площадка выступает над пальцем N
        lo = min(lo, ns["lj"] - ns["pjy"] / 2 - ns["gp"])
    rest = lo - max(k_top, pe - ns["w_e"] / 2)
    if rest < 0.05:
        err.append("перешеек пальца между площадками %.3f мм" % rest)
    elif rest < 0.099:
        warn.append("перешеек пальца у площадки %.3f мм меньше 0,100" % rest)
    if ns["jw"] > ns["pjx"] + 1e-9 and P["jtype"] == "top":
        err.append("перемычка шире площадки")
    if P["jtype"] == "top" and ns["lj"] - ns["jterm"] < ns["pitch"] - ns["pjy"] / 2 + ns["w_e"] / 2 - 1e-9:
        pass
    half = ns["w_l"] / 2 + ns["kp"] * ns["h"]
    if P.get("feed", "div") == "div":
        if ns["fdy"] < 0.01:
            err.append("порты на одной грани перекрываются (fdy)")
    elif ns["x_fc"] - half < 0.01:
        err.append("порты на одной грани перекрываются: ось линии %.2f, полуширина порта %.2f (увеличить fdx или "
                   "уменьшить kp)" % (ns["x_fc"], half))
    if ns["z_p"] > ns["ha"] - 0.2:
        err.append("порт выше расчётной области")
    if ns["s"] < 0.0999:
        warn.append("зазор по основанию %.3f мм меньше нормы завода 0,100" % ns["s"])
    if ns["w"] < 0.0999:
        warn.append("ширина пальца %.3f мм меньше нормы завода 0,100" % ns["w"])
    div = P.get("feed", "div") == "div"
    info = dict(gap_calc=gap, w_calc=ns["w_e"], comb_width=N * ns["w"] + (N - 1) * ns["s"],
                neck=rest, board_x=2 * ns["X_b"], board_y=2 * ns["Y_b"],
                node_x=2 * ns["x_bo"], node_y=2 * (ns["y_1e"] + ns["w_e"] / 2),
                node_with_feeds_x=2 * (ns["x_bo"] + ns["lt"]) if div else 2 * (ns["x_fc"] + ns["w_l"] / 2),
                node_with_feeds_y=2 * (ns["y_fc"] + ns["w_l"] / 2) if div else 2 * ns["y_tap"],
                feed_len=ns["lt"] + ns["lf"])
    return err, warn, info


# ----------------------------------------------------------------------------- VBA
def _brick(name, comp, mat, sh):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n'
            '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n'
            % ((name, comp, mat) + tuple(sh[1:])))


def _poly(name, comp, mat, sh, z0="0", hgt="tcu"):
    pts = sh[1]
    if len(sh) > 2:                     # ("poly", точки, z0, высота): фигура не в слое меди платы (перемычка)
        z0, hgt = sh[2], sh[3]
    s = ('With Extrude\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Mode "Pointlist"\n'
         '.Height "%s"\n.Twist "0"\n.Taper "0"\n.Origin "0", "0", "%s"\n.Uvector "1", "0", "0"\n'
         '.Vvector "0", "1", "0"\n.Point "%s", "%s"\n' % ((name, comp, mat, hgt, z0) + tuple(pts[0])))
    for q in list(pts[1:]) + [pts[0]]:
        s += '.LineTo "%s", "%s"\n' % tuple(q)
    return s + '.Create\nEnd With\n'


def _cyl(name, comp, mat, sh):
    _, xc, yc, r, z0, z1 = sh
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%s"\n'
            '.InnerRadius "0"\n.Axis "z"\n.Zrange "%s", "%s"\n.Xcenter "%s"\n.Ycenter "%s"\n'
            '.Segments "0"\n.Create\nEnd With\n' % (name, comp, mat, r, z0, z1, xc, yc))


def _ring(name, comp, mat, sh):
    """Половина кольца (x <= xc) в слое меди: ("ring", xc, yc, r_in, r_out) или четверть:
    ("ring", xc, yc, r_in, r_out, "u") верхняя (y >= yc), "d" нижняя."""
    xc, yc, r0, r1 = sh[1:5]
    q = sh[5] if len(sh) > 5 else ""
    cut = ""
    if q:
        ya_, yb_ = ("(%s)-1.2*(%s)" % (yc, r1), yc) if q == "u" else (yc, "(%s)+1.2*(%s)" % (yc, r1))
        cut = (_brick(name + "_d", comp, mat, ("rect", "(%s)-1.2*(%s)" % (xc, r1), "(%s)+1.2*(%s)" % (xc, r1), ya_, yb_,
                                               "-0.01", "tcu+0.01"))
               + 'Solid.Subtract "%s:%s", "%s:%s_d"\n' % (comp, name, comp, name))
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%s"\n'
            '.InnerRadius "%s"\n.Axis "z"\n.Zrange "0", "tcu"\n.Xcenter "%s"\n.Ycenter "%s"\n'
            '.Segments "0"\n.Create\nEnd With\n' % (name, comp, mat, r1, r0, xc, yc)
            + _brick(name + "_c", comp, mat, ("rect", xc, "(%s)+1.2*(%s)" % (xc, r1), "(%s)-1.2*(%s)" % (yc, r1),
                                              "(%s)+1.2*(%s)" % (yc, r1), "-0.01", "tcu+0.01"))
            + 'Solid.Subtract "%s:%s", "%s:%s_c"\n' % (comp, name, comp, name) + cut)


def _shape(name, comp, mat, sh):
    return {"rect": _brick, "poly": _poly, "cyl": _cyl, "ring": _ring}[sh[0]](name, comp, mat, sh)


def _conductor(name, spec):
    """Проводник одним телом: пальцы, вырезы вокруг площадок, затем шина, подводы, площадки и перемычка."""
    s = ""
    first = None
    for i, sh in enumerate(spec["tracks"]):
        nm = name if first is None else "%s_t%d" % (name, i)
        s += _shape(nm, "cu", "Cu", sh)
        if first is None:
            first = nm
        else:
            s += 'Solid.Add "cu:%s", "cu:%s"\n' % (name, nm)
    for i, sh in enumerate(spec["keep"]):
        s += _shape("%s_k%d" % (name, i), "cu", "Cu", sh)
        s += 'Solid.Subtract "cu:%s", "cu:%s_k%d"\n' % (name, name, i)
    for i, sh in enumerate(spec["add"]):
        s += _shape("%s_a%d" % (name, i), "cu", "Cu", sh)
        s += 'Solid.Add "cu:%s", "cu:%s_a%d"\n' % (name, name, i)
    return s


def store_parameters(prj, P):
    lines = []
    for k, v in P.items():
        if isinstance(v, str):
            continue
        lines.append('  StoreParameter "%s", "%s"' % ("Nfing" if k == "N" else k, repr(float(v))))
    for k, e in derived(int(P["N"]), P.get("feed", "div"), P.get("topo", "line")):
        lines.append('  StoreParameter "%s", "%s"' % (k, e))
    prj.schematic.execute_vba_code("Sub Main()\n" + "\n".join(lines) + "\nEnd Sub\n", timeout=600)


def build(prj, P, mesh="fd"):
    """Строит модель в открытом проекте. Вся геометрия, сетка и решатель в History List."""
    P = full_params(P)
    err, warn, info = check_geometry(P)
    if err:
        raise ValueError("; ".join(err))
    lay = layout(P)
    store_parameters(prj, P)
    H = prj.model3d.add_to_history
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    fr4 = ('With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "eps"\n.Mue "1"\n.TanD "tand"\n'
           '.TanDFreq "12.6"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.25","0.55","0.3"\n'
           '.Transparency "30"\n.Create\nEnd With\n')
    aniso = float(P.get("epsxy", 0.0)) > 0
    if aniso:
        # анизотропная подложка: в плоскости платы epsxy, по нормали eps. CST не считает моды портов на анизотропном
        # материале, поэтому анизотропна только область моста (гребёнка, концевые узлы, переходы), под прямыми
        # участками линий 50 Ом и в портах остаётся изотропный материал с eps (поле там почти вертикальное)
        if P.get("topo", "line") != "line" or P.get("feed", "perp") != "perp":
            raise ValueError("анизотропия подложки задаётся только для прямого моста с подводами в стороны")
        fr4 += ('With Material\n.Reset\n.Name "FR4a"\n.Type "Anisotropic"\n.EpsilonX "epsxy"\n.EpsilonY "epsxy"\n'
               '.EpsilonZ "eps"\n.MuX "1"\n.MuY "1"\n.MuZ "1"\n.TanDX "tand"\n.TanDY "tand"\n.TanDZ "tand"\n'
               '.TanDFreq "12.6"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.25","0.55","0.3"\n'
               '.Transparency "30"\n.Create\nEnd With\n')
    H("materials",
      fr4 +
      'With Material\n.Reset\n.Name "Mask"\n.Type "Normal"\n.Epsilon "epsm"\n.Mue "1"\n.TanD "tandm"\n'
      '.TanDFreq "12.6"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.1","0.4","0.15"\n'
      '.Transparency "50"\n.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Chip"\n.Type "Normal"\n.Epsilon "jeps"\n.Mue "1"\n.TanD "0.0005"\n'
      '.TanDFreq "12.6"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.15","0.15","0.15"\n'
      '.Create\nEnd With\n'
      'With Material\n.Reset\n.Name "Cu"\n.FrqType "all"\n.Type "Lossy metal"\n'
      '.MaterialUnit "Frequency", "GHz"\n.MaterialUnit "Geometry", "mm"\n.Mue "1"\n.Kappa "sig"\n'
      '.LossyMetalSIRoughness "rough"\n.Colour "0.85","0.55","0.2"\n.Create\nEnd With')
    # подложка и земля
    fold = P.get("topo", "line") == "fold"
    xa_b = "X_a" if fold else "-X_b"
    s = _brick("Sub", "pcb", "FR4", ("rect", xa_b, "X_b", "-Y_b", "Y_b", "-h", "0"))
    s += _brick("Gnd", "cu", "Cu", ("rect", xa_b, "X_b", "-Y_b", "Y_b", "-h-tcu", "-h"))
    for i, sh in enumerate(lay["gwin"]):
        s += _shape("gwin%d" % i, "cu", "Cu", sh)
        s += 'Solid.Subtract "cu:Gnd", "cu:gwin%d"\n' % i
    if aniso:
        s += _brick("SubA", "pcb", "FR4a", ("rect", "-(x_fc+w_l/2+0.5)", "x_fc+w_l/2+0.5", "-y_tap", "y_tap", "-h", "0"))
        s += 'Solid.Insert "pcb:Sub", "pcb:SubA"\n'
    H("substrate and ground", s)
    H("conductor A", _conductor("A", lay["A"]))
    H("conductor B", _conductor("B", lay["B"]))
    if P["jtype"] == "via":
        H("via holes", 'Solid.Insert "pcb:Sub", "cu:A"\nSolid.Insert "pcb:Sub", "cu:B"')
    if lay["body"]:
        s = ""
        for i, sh in enumerate(lay["body"]):
            s += _shape("chip%d" % i, "jumper", "Chip", sh)
            s += 'Solid.Insert "jumper:chip%d", "cu:A"\nSolid.Insert "jumper:chip%d", "cu:B"\n' % (i, i)
        H("chip bodies", s)
    if P["mask"] and fold:
        H("solder mask",
          _brick("Mask", "pcb", "Mask", ("rect", "-(rc+Wc/2+myo)", "La+mxo", "-(ya+Wc/2+myo)", "ya+Wc/2+myo", "0", "tcu+tm"))
          + 'Solid.Insert "pcb:Mask", "cu:A"\nSolid.Insert "pcb:Mask", "cu:B"')
    elif P["mask"]:
        H("solder mask",
          _brick("Mask", "pcb", "Mask", ("rect", "-(L/2+mxo)", "L/2+mxo", "-(y_1+w_e/2+myo)", "y_1+w_e/2+myo",
                                         "0", "tcu+tm"))
          + 'Solid.Insert "pcb:Mask", "cu:A"\nSolid.Insert "pcb:Mask", "cu:B"')
    via = P["jtype"] == "via"
    H("boundaries",
      'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "%s"\n.Zmax "open"\n'
      '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\nEnd With\n'
      'With Background\n.XminSpace "0.0"\n.XmaxSpace "0.0"\n.YminSpace "0.0"\n.YmaxSpace "0.0"\n'
      '.ZminSpace "%s"\n.ZmaxSpace "ha"\nEnd With' % ("open" if via else "electric", "hbair" if via else "0.0"))
    if fold:
        xa_, xb_ = "c0+x_fc-w_l/2-kp*h", "c0+x_fc+w_l/2+kp*h"
        ya, yb = "yb-w_l/2-kp*h", "yb+w_l/2+kp*h"
        if int(P.get("swap", 0)):       # проводники переставлены в середине изгиба: прямой выход идёт вдоль оси
            ports = [(1, "in", "ymax", xa_, xb_, "Y_b", "Y_b"), (2, "direct", "xmax", "X_b", "X_b", neg(yb), neg(ya)),
                     (3, "coupled", "xmax", "X_b", "X_b", ya, yb), (4, "isolated", "ymin", xa_, xb_, "-Y_b", "-Y_b")]
        else:
            ports = [(1, "in", "ymax", xa_, xb_, "Y_b", "Y_b"), (2, "direct", "ymin", xa_, xb_, "-Y_b", "-Y_b"),
                     (3, "coupled", "xmax", "X_b", "X_b", ya, yb), (4, "isolated", "xmax", "X_b", "X_b", neg(yb), neg(ya))]
    elif P["feed"] == "div":
        ya, yb = "y_fc-w_l/2-kp*h", "y_fc+w_l/2+kp*h"
        ports = [(1, "in", "xmin", "-X_b", "-X_b", ya, yb), (2, "direct", "xmax", "X_b", "X_b", ya, yb),
                 (3, "coupled", "xmin", "-X_b", "-X_b", neg(yb), neg(ya)), (4, "isolated", "xmax", "X_b", "X_b", neg(yb), neg(ya))]
    else:
        xa_, xb_ = "x_fc-w_l/2-kp*h", "x_fc+w_l/2+kp*h"
        ports = [(1, "in", "ymax", neg(xb_), neg(xa_), "Y_b", "Y_b"), (2, "direct", "ymax", xa_, xb_, "Y_b", "Y_b"),
                 (3, "coupled", "ymin", neg(xb_), neg(xa_), "-Y_b", "-Y_b"), (4, "isolated", "ymin", xa_, xb_, "-Y_b", "-Y_b")]
    s = ""
    for n, lab, ori, x0, x1, y0, y1 in ports:
        s += ('With Port\n.Reset\n.PortNumber "%d"\n.Label "%s"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
              '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
              '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n'
              '.Zrange "-h-tcu", "z_p"\n.Create\nEnd With\n' % (n, lab, ori, x0, x1, y0, y1))
    H("ports", s)
    if float(P.get("cm", 0.0)) > 0:
        import langemini
        s = ""
        for i, ((x1, y1), (x2, y2)) in enumerate(langemini.cap_points(P)):
            s += ('With LumpedElement\n.Reset\n.SetName "Cm%d"\n.Folder ""\n.SetType "RLCSerial"\n.SetR "cesr"\n'
                  '.SetL "cesl*1e-9"\n.SetC "cm*1e-12"\n.SetGs "0"\n.SetI0 "1e-14"\n.SetT "300"\n'
                  '.SetP1 "False", "%s", "%s", "tcu"\n.SetP2 "False", "%s", "%s", "tcu"\n.SetInvert "False"\n'
                  '.SetMonitor "False"\n.SetRadius "0.0"\n.Wire ""\n.Position "end1"\n.Create\nEnd With\n'
                  % (i + 1, x1, y1, x2, y2))
        H("capacitors", s)
    H("frequency", 'Solver.FrequencyRange "fmin", "fmax"')
    M = MESH[mesh]
    if M.get("td"):
        H("mesh and solver",
          'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
          'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
          '.Set "StepsPerWaveNear", "%g"\n.Set "StepsPerWaveFar", "%g"\n.Set "WavelengthRefinementSameAsNear", "1"\n'
          '.Set "StepsPerBoxNear", "%g"\n.Set "StepsPerBoxFar", "1"\n'
          '.Set "RatioLimitGeometry", "%g"\n.Set "EdgeRefinementOn", "1"\n.Set "EdgeRefinementRatio", "%g"\n'
          '.Set "EquilibrateOn", "1"\n.Set "Equilibrate", "1.5"\nEnd With\n'
          'ChangeSolverType "HF Time Domain"\n'
          'With Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.StimulationPort "%s"\n.StimulationMode "All"\n'
          '.SteadyStateLimit "-40"\n.MeshAdaption "False"\n.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
          '.CalculateModesOnly "False"\n.SParaSymmetry "False"\n.StoreTDResultsInCache "False"\n'
          '.HardwareAcceleration "%s"\n.MaximumNumberOfGPUs "1"\nEnd With'
          % (M["spw"], M["spw"], M["spb"], M["ratio"], M.get("edge", 4), M.get("stim", "1"),
             "True" if M.get("gpu", 1) else "False"))
    else:
        ad = '.AddSampleInterval "%g", "%g", "%d", "Equidistant", "True"\n' % (M["adapt"][0], M["adapt"][-1], len(M["adapt"]))
        H("mesh and solver",
          'With Mesh\n.MeshType "Tetrahedral"\nEnd With\n'
          'With MeshSettings\n.SetMeshType "Tet"\n.Set "Version", 1%%\n'
          '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n'
          '.Set "StepsPerBoxNear", "%d"\n.Set "StepsPerBoxFar", "1"\n'
          '.Set "VolMeshGradation", "1.5"\n.Set "SrfMeshGradation", "1.5"\nEnd With\n'
          'With MeshAdaption3D\n.SetType "HighFrequencyTet"\n.SetAdaptionStrategy "Energy"\n'
          '.MinPasses "%d"\n.MaxPasses "%d"\n.MaxDeltaS "%g"\n.NumberOfDeltaSChecks "1"\n'
          '.MultiFrequencyRefinement "True"\nEnd With\n'
          'ChangeSolverType "HF Frequency Domain"\n'
          'With FDSolver\n.Reset\n.SetMethod "Tetrahedral", "General purpose"\n.Stimulation "All", "All"\n'
          '.MeshAdaptionTet "True"\n.AutoNormImpedance "True"\n.NormingImpedance "50"\n'
          '.ResetSampleIntervals "all"\n%s'
          '.AddSampleInterval "", "", "", "Automatic", "False"\n'
          '.SetNumberOfResultDataSamples "701"\nEnd With\n'
          'On Error Resume Next\nFDSolver.SweepMinimumSamples "%d"\nOn Error GoTo 0'
          % (M["cpw"], M["cpw"], M["cpb"], M["minp"], M["maxp"], M["dS"], ad, int(M.get("smin", 15))))
    return dict(warn=warn, info=info)


# ----------------------------------------------------------------------------- расчёт и выгрузка
def solve(prj, d, td=False, timeout=7200):
    t0 = time.time()
    f = d / "_solver.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim ok As Boolean\n  ok = %s.Start\n' % ("Solver" if td else "FDSolver") +
        '  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  Print #h, "ok=" & ok\n  Close #h\nEnd Sub\n' % f, timeout=timeout)
    return f.read_text(errors="replace").strip(), time.time() - t0


def read_results(prj_path):
    """S-параметры (все, что есть), сопротивления линий в портах."""
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    items = m3.get_tree_items()
    S, f, zl = {}, None, {}
    for tp in items:
        if tp.startswith("1D Results\\S-Parameters\\S"):
            nm = tp.split("\\")[-1]
            it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
            f = np.array(it.get_xdata())
            a, b = nm[1:].replace("(1)", "").split(",")
            S[(int(a), int(b))] = np.array([complex(z) for z in it.get_ydata()])
        elif "Port Information" in tp and ("Line Impedance" in tp or "Effective Dielectric" in tp or "Alpha" in tp
                                           or "Beta" in tp):
            try:
                it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
                y = np.array([complex(z) for z in it.get_ydata()])
                zl[tp.split("Port Information\\")[-1]] = float(np.real(y[len(y) // 2]))
            except Exception:
                pass
    tree = [tp for tp in items if tp.startswith("1D Results")]
    return f, S, zl, tree


def to_matrix(f, S, P=None):
    """Полная матрица 4x4. Если посчитан только порт 1 (временной решатель), остальное по симметрии поворота
    (1<->4, 2<->3) и взаимности; чего нет, заполняется нулями с пометкой."""
    n = 4
    M = np.zeros((len(f), n, n), complex)
    have = np.zeros((n, n), bool)
    for (a, b), v in S.items():
        M[:, a - 1, b - 1] = v
        have[a - 1, b - 1] = True
    perm = {0: 3, 1: 2, 2: 1, 3: 0}
    changed = True
    while changed:
        changed = False
        for i in range(n):
            for j in range(n):
                if have[i, j]:
                    for (a, b) in ((j, i), (perm[i], perm[j])):
                        if not have[a, b]:
                            M[:, a, b] = M[:, i, j]
                            have[a, b] = True
                            changed = True
    return M, bool(have.all()), have


def images(prj, d, name="lange"):
    img = d / "img"
    img.mkdir(exist_ok=True)
    out = []
    for view, nm in (("Front", "top"), ("Perspective", "persp")):
        fn = img / ("%s_%s.png" % (name, nm))
        try:
            prj.schematic.execute_vba_code(
                'Sub Main()\n SelectTreeItem "Components"\n Plot.DrawBox False\n Plot.DrawWorkplane "False"\n'
                ' Plot.WireFrame False\n Plot.RestoreView "%s"\n Plot.ZoomToStructure\n Plot.Update\n'
                ' Plot.ExportImage "%s", 400, 300\nEnd Sub\n' % (view, fn), timeout=600)
            time.sleep(1.5)
            prj.schematic.execute_vba_code(
                'Sub Main()\n Plot.Update\n Plot.ExportImage "%s", 1800, 1200\nEnd Sub\n' % fn, timeout=600)
            out.append(str(fn))
        except Exception as e:
            print("снимок", nm, repr(e)[:150], flush=True)
    return out


def volumes(prj, d):
    f = d / "_check.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim h As Integer, i As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  For i = 0 To Solid.GetNumberOfShapes - 1\n'
        '    Print #h, Solid.GetNameOfShapeFromIndex(i) & " " & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n'
        '  Next i\n  Close #h\nEnd Sub\n' % f, timeout=600)
    return f.read_text(errors="replace")


def mesh_stats(d, tag):
    """Число тетраэдров и проходов адаптации из журналов CST (если найдены)."""
    import re
    out = {}
    try:
        txt = (d / tag / "Result" / "Model.log").read_text(errors="replace")
    except Exception:
        return out
    for key, pat, conv in (("cells", r"Number of mesh cells\s*:\s*(\d+)", int),
                           ("dof", r"Degrees of freedom\s*:\s*(\d+)", int),
                           ("deltaS_last", r"All S-Parameters\s*:\s*([\d.eE+-]+)", float)):
        mm = re.findall(pat, txt)
        if mm:
            out[key] = conv(mm[-1])
    mm = re.findall(r"Adaptive mesh refinement pass\s+(\d+)", txt)
    if mm:
        out["passes"] = max(int(x) for x in mm)
    mm = re.findall(r"Mesh cells\D{0,30}?(\d{4,})", txt)
    if mm and "cells" not in out:
        out["cells"] = int(mm[-1])
    out["warnings"] = [ln.strip()[:200] for ln in txt.splitlines() if "arning" in ln][:8]
    return out


def start_de():
    import atexit
    import cst.interface as ci
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    (ROOT / ("_my_cst_pid_%d.txt" % os.getpid())).write_text(str(de.pid()))

    def _close():
        try:
            if de.is_connected():
                de.close()
        except Exception:
            pass
        try:
            (ROOT / ("_my_cst_pid_%d.txt" % os.getpid())).unlink()
        except Exception:
            pass
    atexit.register(_close)
    return de


def cache_key(P, mesh):
    P = full_params(P)
    if P.get("topo", "line") == "line" and float(P.get("cm", 0.0)) == 0.0:
        P = {k: v for k, v in P.items() if k not in MINI}
    P = {k: v for k, v in P.items() if not (k in EXTRA and v == EXTRA[k])}
    txt = json.dumps({k: (round(float(v), 9) if not isinstance(v, str) else v) for k, v in sorted(P.items())},
                     sort_keys=True) + "|" + mesh + "|" + json.dumps(MESH[mesh], sort_keys=True)
    return hashlib.sha1(txt.encode()).hexdigest()[:16]


def log_progress(msg):
    with open(ROOT / "progress.log", "a", encoding="utf-8") as fh:
        fh.write("%s %s\n" % (time.strftime("%H:%M"), msg))


def run(de, P, tag, mesh="fd", img=False, keep=True, log=print, use_cache=True):
    """Один вариант целиком: модель, расчёт, s4p, json с метриками. Повтор тех же параметров берётся из кэша."""
    P = full_params(P)
    for q in (RUNS, RES, CACHE):
        q.mkdir(parents=True, exist_ok=True)
    key = cache_key(P, mesh)
    cf = CACHE / (key + ".json")
    if use_cache and cf.exists() and not img:
        m = json.loads(cf.read_text(encoding="utf-8"))
        if Path(m["snp"]).exists():
            log("  %s: из кэша (%s) %s" % (tag, m["tag"], lm.summary(m)))
            return m
    d = RUNS / tag
    if d.exists():
        for lok in d.rglob("*.lok"):
            try:
                lok.unlink()
            except Exception:
                pass
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    prj_path = d / (tag + ".cst")
    td = bool(MESH[mesh].get("td"))
    prj = de.new_mws()
    shots = []
    try:
        prj.save(str(prj_path), allow_overwrite=True)
        binfo = build(prj, P, mesh)
        prj.save()
        (d / "volumes.txt").write_text(volumes(prj, d), encoding="utf-8")
        if img:
            shots = images(prj, d, tag)
        st, dt = solve(prj, d, td=td)
        prj.save()
    finally:
        try:
            prj.close()
        except Exception:
            pass
    f, S, zl, tree = read_results(prj_path)
    if f is None:
        raise RuntimeError("нет S-параметров (%s)" % st)
    M, complete, have = to_matrix(f, S)
    m = lm.metrics(f, M)
    note = ""
    if not complete:
        # временной решатель с одним возбуждённым портом: часть матрицы неизвестна. Нули в файле не измерены и не
        # посчитаны, поэтому K_стU таких входов и потери при их возбуждении из метрик убраны.
        miss = ["S%d%d" % (i + 1, j + 1) for i in range(4) for j in range(4) if not have[i, j]]
        note = ("\nВНИМАНИЕ: НЕПОЛНАЯ МАТРИЦА. Посчитано возбуждение только части портов, остальное дополнено по симметрии "
                "поворота и взаимности. Элементы %s НЕ ПОСЧИТАНЫ и записаны нулями. Файл не является моделью "
                "четырёхполюсника, матрица непассивна, K_стU этих входов по нему не определять" % ", ".join(miss))
        m["vswr_ports"] = [v if have[i, i] else None for i, v in enumerate(m["vswr_ports"])]
        m["vswr_max"] = max(v for v in m["vswr_ports"] if v is not None)
        m["pass"]["vswr"] = bool(m["vswr_max"] <= lm.REQ["vswr"])
        m["loss_all_max"] = None
        m["missing"] = miss
    snp = RES / (tag + ".s4p")
    lm.write_snp(snp, f, M, comment="Мост Ланге, модель %s, сетка %s\nпорты: 1 вход, 2 прямой, 3 связанный, 4 развязанный"
                 % (tag, mesh) + note)
    m.update(tag=tag, mesh=mesh, solver=st, t_min=dt / 60, params=P, derived=evaluate(P), port_info=zl,
             geometry=binfo["info"], warnings=binfo["warn"], snp=str(snp), key=key, complete_matrix=complete,
             mesh_stats=mesh_stats(d, tag), images=shots, project=str(prj_path) if keep else None)
    (RES / (tag + ".json")).write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    cf.write_text(json.dumps(m, indent=1, ensure_ascii=False), encoding="utf-8")
    if not keep:
        shutil.rmtree(d, ignore_errors=True)
    log("  %s: %.1f мин, %s; %s" % (tag, dt / 60, st, lm.summary(m)))
    return m


if __name__ == "__main__":
    tag = sys.argv[1]
    P = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
    mesh = sys.argv[3] if len(sys.argv) > 3 else "fd"
    de = start_de()
    m = run(de, P, tag, mesh=mesh, img="img" in sys.argv[4:], use_cache="nocache" not in sys.argv[4:])
    print(json.dumps({k: m[k] for k in ("imb_min", "imb_max", "dph_min", "dph_max", "vswr_ports", "iso_min",
                                         "loss_max", "port_info", "mesh_stats", "t_min", "roles")},
                     indent=1, ensure_ascii=False))
