# -*- coding: utf-8 -*-
"""Миниатюрные варианты моста Ланге на той же библиотеке langelib (CST Studio Suite 2026).

Варианты (ключ topo и параметры из langelib.MINI):
  fold   гребёнка согнута подковой: две прямые ветви длиной La и полукольцо радиуса rc между ними.
         Проводник A (пальцы 1, 3; палец 1 наружный) имеет перемычки на обоих концах, проводник B (пальцы 2, 4;
         палец 4 внутренний) имеет шины на обоих концах. Порты 1 (вход) и 2 (прямой) уходят от наружного пальца
         в стороны +y и -y, порты 3 (связанный) и 4 (развязанный) выходят от шин вдоль оси и расходятся.
         (Обратное назначение, шины у наружного проводника, не годится: внутренний палец тогда тянется к порту
         одиночной узкой линией длиной 1,5 мм, K_стU портов 3 и 4 около 11.)
         swap = 1: в середине изгиба (на прямом участке lv) проводники меняются местами: A с пальцев 1, 3 переходит
         на пальцы 2, 4 косыми полосками в слое платы, B с пальцев 2, 4 на пальцы 1, 3 двумя перемычками над ними.
         Тогда каждый проводник половину пути идёт снаружи и половину внутри, мост снова симметричен
         (как прямой: S11 = S44, S22 = S33). Прямой выход (порт 2) при этом выходит вдоль оси, развязанный (порт 4)
         в сторону -y. Без перестановки наружный проводник длиннее внутреннего на pi*(w + s) и имеет вдвое
         большую ёмкость на землю, мост не работает (связь -7 дБ, K_стU входов внутреннего проводника 3,8).
         Длина области связи по средней линии L = 2*La + pi*rc.
  line + cm > 0   прямой мост с укороченной гребёнкой и конденсатором cm (пФ) между проводниками на каждом конце
         (между шиной одного проводника и крайним пальцем другого), cesl (нГн) и cesr (Ом) его паразитные параметры.

Опорные плоскости: у согнутого моста линии портов длиннее, чем у прямого. Чтобы сравнивать потери и фазы,
S-параметры приводятся к длине прямых участков опорного моста (lf = 1,5 мм) по постоянной распространения
линии 50 Ом из расчёта linecal (results/final_ref_line.json).

  python langemini.py <имя> '{"topo": "fold", "gi": 0.4}' [сетка] [img]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

import langelib as ll
import langemetrics as lm

LAM_G = 299.792458 / 12.6 / math.sqrt(3.3998)      # длина волны в линии 50 Ом на 12,6 ГГц, мм
LF_REF = 1.5                                       # прямой участок подводящей линии опорного моста, мм


# ----------------------------------------------------------------------------- линия 50 Ом (приведение плоскостей)
def line_gamma(f):
    """Постоянная распространения линии 50 Ом, 1/мм (f в ГГц): потери и замедление из results/final_ref_line.json."""
    try:
        d = json.loads((ll.RES / "final_ref_line.json").read_text(encoding="utf-8"))
        a = {float(k): v for k, v in d["alpha_dB_mm"].items()}
        eps = float(d["eps_eff_phase"])
    except Exception:
        a, eps = {10.7: 0.04974, 12.6: 0.05736, 14.5: 0.06533}, 3.3998
    n = math.log(a[14.5] / a[10.7]) / math.log(14.5 / 10.7)
    alpha = a[12.6] * (np.asarray(f, float) / 12.6) ** n / 8.685889638
    beta = 2 * np.pi * np.asarray(f, float) * math.sqrt(eps) / 299.792458
    return alpha + 1j * beta


def deembed(f, S, dl):
    """Сдвиг опорных плоскостей портов внутрь на dl[i] мм (отрезки однородной линии 50 Ом убираются)."""
    g = line_gamma(f)
    D = np.exp(np.outer(g, np.asarray(dl, float)))
    return S * D[:, :, None] * D[:, None, :]


def despike(f, S, tol=0.002):
    """Убирает одиночные ложные точки частотной развёртки CST. На частотах адаптации сетки (10,7; 12,6; 14,5 ГГц) в кривую
    иногда попадает отсчёт с промежуточной сетки: одна точка отличается от соседей на 0,003-0,3 по модулю при гладкой
    кривой вокруг (шаг 0,01 ГГц). Такая точка заменяется средним соседей, совпадающие частоты сливаются.
    Возвращает (f, S, список исправленных частот)."""
    f = np.asarray(f, float)
    keep = np.concatenate(([True], np.diff(f) > 1e-9))
    f, S = f[keep], np.array(S[keep])
    bad = []
    n = len(f)
    if n < 9:
        return f, S, bad
    # отклонение точки от среднего соседей (вторая разность): у гладкой кривой оно на порядки меньше, чем у выброса
    d = np.zeros(n)
    d[1:-1] = np.abs(S[1:-1] - 0.5 * (S[:-2] + S[2:])).reshape(n - 2, -1).max(axis=1)
    S0 = S.copy()
    for k in range(1, n - 1):
        if d[k] <= tol or d[k] < d[k - 1] or d[k] < d[k + 1]:
            continue
        w = np.concatenate((d[max(1, k - 8):max(1, k - 1)], d[k + 2:min(n - 1, k + 9)]))
        if len(w) and d[k] > 10 * max(float(np.median(w)), 1e-5):
            S[k] = 0.5 * (S0[k - 1] + S0[k + 1])
            bad.append(float(f[k]))
    return f, S, bad


# ----------------------------------------------------------------------------- подготовка параметров
def prep(P):
    """Полный набор параметров варианта с автоматическими значениями."""
    P = dict(P)
    topo = P.get("topo", "line")
    if topo == "fold":
        P.setdefault("feed", "perp")
        P.setdefault("fdx", 0.0)
        q = ll.full_params(P)
        ns = ll.evaluate(q)
        if "hov" not in P:
            P["hov"] = round(min(q["hov"], max(ns["La"], 0.05)), 4)
        if "lfb" not in P:
            P["lfb"] = round(ll.evaluate(ll.full_params(P))["lfa"], 4)     # равные прямые участки всех четырёх линий
    else:
        if P.get("feed", ll.DEFAULT["feed"]) == "perp" and "fdx" not in P:
            P["fdx"] = ll.auto_fdx(P)
    if "lj" not in P and P.get("jtype", "top") == "top" and float(P.get("jeps", 1.0)) <= 1.0:
        q = ll.full_params(P)
        P["lj"] = round(2 * (q["w"] + q["s"]), 4)
    return ll.full_params(P)


def port_shift(P):
    """На сколько прямые участки линий каждого порта длиннее опорных 1,5 мм."""
    ns = ll.evaluate(P)
    if P.get("topo", "line") == "fold":
        a, b = ns["lfa"] - LF_REF, ns["lfb"] - LF_REF
        return [a, b, b, a] if int(P.get("swap", 0)) else [a, a, b, b]
    return [ns["lf"] - LF_REF] * 4


# ----------------------------------------------------------------------------- геометрия: подкова
def _xf(sh, sg):
    """Концевой узел прямого моста (левый конец, координаты u, v) на конец ветви: x = c0 - u, y = sg*(ya - v).
    Шина узла при этом объединяет два внутренних пальца ветви, перемычка идёт к наружному пальцу."""
    X = lambda e: "c0-(%s)" % e
    Y = (lambda e: "ya-(%s)" % e) if sg > 0 else (lambda e: "-(ya-(%s))" % e)
    if sh[0] == "rect":
        _, x0, x1, y0, y1, z0, z1 = sh
        return ("rect", X(x1), X(x0), Y(y1), Y(y0), z0, z1) if sg > 0 else ("rect", X(x1), X(x0), Y(y0), Y(y1), z0, z1)
    if sh[0] == "poly":
        return ("poly", [(X(x), Y(y)) for x, y in sh[1]])
    if sh[0] == "cyl":
        _, xc, yc, r, z0, z1 = sh
        return ("cyl", X(xc), Y(yc), r, z0, z1)
    raise ValueError(sh[0])


def _my(sh):
    """Зеркало y -> -y."""
    if sh[0] == "poly":
        return ("poly", [(x, "-(%s)" % y) for x, y in sh[1]][::-1])
    raise ValueError(sh[0])


def fold_layout(P):
    N = int(P["N"])
    if float(P.get("fx", 0.0)) > 1e-9 or float(P.get("fanp", 0.0)) > 1e-9:
        raise ValueError("подкова: веер пальцев не предусмотрен (fanp = fx = 0)")
    E = ll.end_shapes(dict(P, feed="perp"), feeds=False)
    e1 = {k: [_xf(s, +1) for s in v] for k, v in E.items()}
    e2 = {k: [_xf(s, -1) for s in v] for k, v in E.items()}
    swap = int(P.get("swap", 0))
    lv = float(P.get("lv", 0.0))
    if swap and N != 4:
        raise ValueError("перестановка проводников в изгибе сделана для четырёх пальцев")
    # подводы от наружного пальца в стороны (как у прямого моста) и от шины вдоль оси с расхождением
    fa = ("poly", [("c0+x_bo", "ya+y_a"), ("c0+x_hi", "ya+y_a"), ("c0+x_fc-w_l/2", "ya+y_tap"), ("c0+x_fc-w_l/2", "Y_b"),
                   ("c0+x_fc+w_l/2", "Y_b"), ("c0+x_fc+w_l/2", "ya+y_tap")])
    ybl, ybt = "ya+%s-w_e/2" % ll.ty(N, N), "ya+%s+w_e/2" % ll.ty(2, N)
    fb = ("poly", [("c0+x_bi", ybl), ("xb0", ybl), ("xb1", "yb-w_l/2"), ("X_b", "yb-w_l/2"),
                   ("X_b", "yb+w_l/2"), ("xb1", "yb+w_l/2"), ("xb0", ybt), ("c0+x_bi", ybt)])
    up = {1: [], 0: []}          # верхняя половина: пальцы нечётные (1) и чётные (0)
    dn = {1: [], 0: []}
    R = lambda k: "rc+%s" % ll.ty(k, N)                     # радиус оси пальца k (1 наружный)
    for k in range(1, N + 1):
        r = R(k)
        kk = N + 1 - k                                      # номер пальца в концевом узле прямого моста
        xend = "x_bi+wb/2" if kk % 2 else ("x_bo" if kk == N else "x_j")
        if lv <= 1e-9 and not swap:
            up[k % 2].append(("ring", "0", "0", "%s-w_e/2" % r, "%s+w_e/2" % r))
        else:
            up[k % 2].append(("ring", "0", "lv/2", "%s-w_e/2" % r, "%s+w_e/2" % r, "u"))
            dn[k % 2].append(("ring", "0", "-lv/2", "%s-w_e/2" % r, "%s+w_e/2" % r, "d"))
        up[k % 2].append(("rect", "0", "c0+(%s)" % xend, "ya+%s-w_e/2" % ll.ty(k, N), "ya+%s+w_e/2" % ll.ty(k, N), "0", "tcu"))
        dn[k % 2].append(("rect", "0", "c0+(%s)" % xend, "-(ya+%s+w_e/2)" % ll.ty(k, N), "-(ya+%s-w_e/2)" % ll.ty(k, N), "0", "tcu"))
        xa, xb = "-(%s+w_e/2)" % r, "-(%s-w_e/2)" % r
        if not swap:
            if lv > 1e-9:
                up[k % 2].append(("rect", xa, xb, "-lv/2", "lv/2", "0", "tcu"))
        elif k % 2:                                         # сверху проводник A: доходит до косого перехода
            up[1].append(("rect", xa, xb, "ce", "lv/2", "0", "tcu"))
            dn[1].append(("rect", xa, xb, "-lv/2", "-(ce+cb)", "0", "tcu"))        # снизу этот палец отдан проводнику B
        else:
            up[0].append(("rect", xa, xb, "ce+cb", "lv/2", "0", "tcu"))
            dn[0].append(("rect", xa, xb, "-lv/2", "-ce", "0", "tcu"))
    if not swap:
        # проводник A: пальцы 1 и 3 (наружный палец с подводами в стороны), проводник B: пальцы 2 и 4 (шины, подводы вдоль оси)
        return dict(A=dict(tracks=up[1] + dn[1], keep=[], add=e1["jmp"] + e2["jmp"] + [fa, _my(fa)]),
                    B=dict(tracks=up[0] + dn[0], keep=e1["keep"] + e2["keep"], add=e1["bus"] + e2["bus"] + [fb, _my(fb)]),
                    body=e1["body"] + e2["body"], gwin=e1["gwin"] + e2["gwin"])
    # перестановка в середине изгиба: сверху A на пальцах 1 и 3, снизу A на пальцах 2 и 4.
    # A переходит с пальца k на палец k + 1 косой полоской в слое платы, B с пальца k на палец k - 1 перемычкой над ней.
    crossA, crossB = [], []
    for k in (1, 3):
        ra, rb = R(k), R(k + 1)
        crossA.append(("poly", [("-(%s+w_e/2)" % ra, "ce+w_e/2"), ("-(%s-w_e/2)" % ra, "ce+w_e/2"), ("-(%s-w_e/2)" % ra, "ce"),
                                ("-(%s-w_e/2)" % rb, "-ce"), ("-(%s-w_e/2)" % rb, "-(ce+w_e/2)"), ("-(%s+w_e/2)" % rb, "-(ce+w_e/2)"),
                                ("-(%s+w_e/2)" % rb, "-ce"), ("-(%s+w_e/2)" % ra, "ce")]))
    for k in (2, 4):
        ra, rb = R(k), R(k - 1)
        yt, yb_ = "ce+cb+jterm", "ce+cb"
        crossB.append(("rect", "-(%s+jw/2)" % ra, "-(%s-jw/2)" % ra, yb_, yt, "tcu/2", "tcu+jh+jtk"))
        crossB.append(("rect", "-(%s+jw/2)" % rb, "-(%s-jw/2)" % rb, "-(%s)" % yt, "-(%s)" % yb_, "tcu/2", "tcu+jh+jtk"))
        crossB.append(("poly", [("-(%s+jw/2)" % ra, yt), ("-(%s-jw/2)" % ra, yt), ("-(%s-jw/2)" % ra, yb_),
                                ("-(%s-jw/2)" % rb, "-(%s)" % yt), ("-(%s+jw/2)" % rb, "-(%s)" % yt), ("-(%s+jw/2)" % rb, "-(%s)" % yb_)],
                       "tcu+jh", "jtk"))
    return dict(A=dict(tracks=up[1] + dn[0], keep=e2["keep"], add=crossA + e1["jmp"] + e2["bus"] + [fa, _my(fb)]),
                B=dict(tracks=up[0] + dn[1], keep=e1["keep"], add=crossB + e1["bus"] + e2["jmp"] + [fb, _my(fa)]),
                body=e1["body"] + e2["body"], gwin=e1["gwin"] + e2["gwin"])


def fold_check(P):
    ns = ll.evaluate(P)
    N = int(P["N"])
    # проверки концевых узлов те же, что у прямого моста
    q = dict(P, topo="line", feed="perp")
    q["fdx"] = ll.auto_fdx(q)
    err, warn, _ = ll.check_geometry(q)
    err = [e for e in err if "порты" not in e]
    if ns["La"] < -1e-9:
        err.append("длина области связи L = %.2f мм меньше длины изгиба %.2f мм" % (ns["L"], math.pi * ns["rc"] + ns["lv"]))
    if int(P.get("swap", 0)) and ns["lv"] / 2 < ns["ce"] + ns["cb"] + ns["jterm"] - 1e-9:
        err.append("прямой участок в середине изгиба lv = %.2f мм короче узла перестановки %.2f мм"
                   % (ns["lv"], 2 * (ns["ce"] + ns["cb"] + ns["jterm"])))
    if int(P.get("swap", 0)):
        d = (ns["pitch"] * ns["cb"] + 2 * ns["ce"] * (ns["pitch"] - ns["w_e"])) / math.hypot(ns["pitch"], 2 * ns["ce"])
        if d < 0.0999:
            err.append("косой переход ближе 0,1 мм к торцу пальца (%.3f мм, увеличить cb или ce)" % d)
        if ns["w_e"] * 2 * ns["ce"] / math.hypot(ns["pitch"], 2 * ns["ce"]) < 0.0999:
            warn.append("косой переход уже 0,100 мм (увеличить ce)")
    if ns["gi"] < 0.0999:
        err.append("зазор между ветвями %.3f мм меньше нормы 0,100" % ns["gi"])
    if ns["La"] - ns["hov"] < -0.2:
        err.append("головка подвода заходит на изгиб (hov = %.2f при La = %.2f)" % (ns["hov"], ns["La"]))
    y4t = ns["ya"] + ((N + 1) / 2.0 - 2) * ns["pitch"] + ns["w_e"] / 2          # верх шины и головки подвода B
    m = (ns["yb"] + ns["w_l"] / 2 - y4t) / max(ns["ltb"], 1e-6)
    gap = ns["pitch"] - ns["w_e"]
    if (ns["gb"] * m + gap) / math.hypot(1.0, m) < 0.0999 or ns["gb"] < 0.0999:
        err.append("переход порта 3 ближе 0,1 мм к шине (увеличить gb)")
    if 2 * (ns["rc"] - (N - 1) / 2.0 * ns["pitch"] - ns["w_e"] / 2) < 0.0999:
        err.append("внутренние пальцы ветвей ближе 0,1 мм")
    if ns["yb"] - ns["w_l"] / 2 - ns["kp"] * ns["h"] < 0.01:
        err.append("порты 3 и 4 перекрываются (fdy)")
    if ns["X_b"] - (ns["c0"] + ns["x_fc"] + ns["w_l"] / 2 + ns["kp"] * ns["h"]) < 0.5:
        err.append("порт 1 выходит за плоскость портов 3 и 4 (увеличить lfb или ltb)")
    if ns["z_p"] > ns["ha"] - 0.2:
        err.append("порт выше расчётной области")
    wc_e = ns["Wc"] - (ns["w"] - ns["w_e"])
    ro = ns["rc"] + wc_e / 2
    end = ns["x_bo"] - ns["L"] / 2
    info = dict(gap_calc=gap, w_calc=ns["w_e"], comb_width=ns["Wc"], La=ns["La"], rc=ns["rc"],
                comb_x=ro + ns["La"], comb_y=2 * ro + ns["lv"],
                node_x=ro + ns["La"] + end, node_y=2 * ro + ns["lv"],
                node_with_feeds_x=ro + max(ns["xb1"], ns["c0"] + ns["x_fc"] + ns["w_l"] / 2),
                node_with_feeds_y=2 * (ns["ya"] + ns["y_tap"]),
                board_x=ns["X_b"] - ns["X_a"], board_y=2 * ns["Y_b"],
                feed_len_a=ns["lt"] + ns["lfa"], feed_len_b=ns["gb"] + math.hypot(ns["ltb"], ns["yb"] - (y4t - ns["w_e"] / 2)) + ns["lfb"])
    return err, warn, info


def cap_points(P):
    """Точки подключения конденсаторов (по два конца на каждый): между шиной и крайним пальцем другого проводника."""
    N = int(P["N"])
    x = "-(x_bi+wb/2)+cxo"
    y1 = "%s-w_e/2+cin" % ll.tye(N - 1, N)
    y2 = "%s+w_e/2-cin" % ll.tye(N, N)
    if P.get("topo", "line") == "fold":
        X = "c0-(%s)" % x
        return [((X, "ya-(%s)" % y1), (X, "ya-(%s)" % y2)), ((X, "-(ya-(%s))" % y1), (X, "-(ya-(%s))" % y2))]
    return [((x, y1), (x, y2)), (("-(%s)" % x, "-(%s)" % y1), ("-(%s)" % x, "-(%s)" % y2))]


# ----------------------------------------------------------------------------- размеры
def sizes(P):
    """Габариты: гребёнка (область связи), гребёнка с концевыми узлами, узел с переходами к линиям 50 Ом. Мм и доли
    длины волны в линии 50 Ом на 12,6 ГГц."""
    P = ll.full_params(P)
    ns = ll.evaluate(P)
    _, _, info = ll.check_geometry(P)
    if P.get("topo", "line") == "fold":
        comb = (info["comb_x"], info["comb_y"])
        ends = (info["node_x"], info["node_y"])
    else:
        wce = info["comb_width"] - (ns["w"] - ns["w_e"])
        comb = (ns["L"], wce)
        ends = (info["node_x"], info["node_y"])
    feeds = (info["node_with_feeds_x"], info["node_with_feeds_y"])
    out = {}
    for nm, (a, b) in (("comb", comb), ("ends", ends), ("node", feeds)):
        a, b = max(a, b), min(a, b)
        out[nm] = dict(a=a, b=b, area=a * b, a_lam=a / LAM_G, b_lam=b / LAM_G, area_lam2=a * b / LAM_G ** 2)
    out["L_center"] = ns["L"]
    out["min_gap"] = ns["s"]
    out["min_width"] = ns["w"]
    return out


# ----------------------------------------------------------------------------- рисунок топологии
def draw(P, ax, zoom=None, labels=True):
    from matplotlib.patches import Polygon, Rectangle, Wedge
    P = ll.full_params(P)
    ns = ll.evaluate(P)
    lay = ll.layout(P)
    fold = P.get("topo", "line") == "fold"
    xa = ns["X_a"] if fold else -ns["X_b"]
    ax.add_patch(Rectangle((xa, -ns["Y_b"]), ns["X_b"] - xa, 2 * ns["Y_b"], fc="#e9f1e6", ec="#7a9a70", lw=1.0, zorder=0))
    CA, CB, CJ = "#c8762b", "#2b6fc8", "#444444"

    def put(sh, col, z):
        sh = ll.numeric(sh, ns)
        if sh[0] == "rect":
            _, x0, x1, y0, y1, z0, z1 = sh
            if z0 > ns["tcu"] * 0.9 and z1 > ns["tcu"] * 1.5:
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=CJ, ec="k", lw=0.5, alpha=0.6, zorder=7))
            elif z1 > ns["tcu"] * 1.5:
                pass
            else:
                ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col, ec="none", zorder=z))
        elif sh[0] == "poly" and len(sh) > 2:
            ax.add_patch(Polygon(sh[1], closed=True, fc=CJ, ec="k", lw=0.5, alpha=0.6, zorder=7))
        elif sh[0] == "poly":
            ax.add_patch(Polygon(sh[1], closed=True, fc=col, ec="none", zorder=z))
        elif sh[0] == "ring":
            xc, yc, r0, r1 = sh[1:5]
            a0, a1 = {"u": (90, 180), "d": (180, 270)}.get(sh[5] if len(sh) > 5 else "", (90, 270))
            ax.add_patch(Wedge((xc, yc), r1, a0, a1, width=r1 - r0, fc=col, ec="none", zorder=z))
    for c, col in (("A", CA), ("B", CB)):
        for sh in lay[c]["tracks"]:
            put(sh, col, 2)
        for sh in lay[c]["add"]:
            put(sh, col, 4)
    if int(P.get("mask", 0)):
        if fold:
            x0, x1, hy = -(ns["rc"] + ns["Wc"] / 2 + ns["myo"]), ns["La"] + ns["mxo"], ns["ya"] + ns["Wc"] / 2 + ns["myo"]
        else:
            x0, x1, hy = -(ns["L"] / 2 + ns["mxo"]), ns["L"] / 2 + ns["mxo"], ns["y_1"] + ns["w_e"] / 2 + ns["myo"]
        ax.add_patch(Rectangle((x0, -hy), x1 - x0, 2 * hy, fc="#1b8e3a", ec="#1b6e2e", lw=0.8, alpha=0.28, zorder=8))
    if float(P.get("cm", 0.0)) > 0:
        ev = lambda e: float(eval(e, {"__builtins__": {}}, ns))
        for (x1, y1), (x2, y2) in cap_points(P):
            xc, ya, yb_ = ev(x1), ev(y1), ev(y2)
            ym_ = (ya + yb_) / 2
            ax.add_patch(Rectangle((xc - 0.15, ym_ - 0.3), 0.3, 0.6, fc="#f2e6c2", ec="k", lw=0.7, zorder=9, alpha=0.9))
    if zoom:
        ax.set_xlim(zoom[0], zoom[1])
        ax.set_ylim(zoom[2], zoom[3])
    else:
        ax.set_xlim(xa - 0.3, ns["X_b"] + (2.6 if fold else 0.3))
        ax.set_ylim(-ns["Y_b"] - 0.9, ns["Y_b"] + 0.9)
        if labels and fold:
            xp = ns["c0"] + ns["x_fc"]
            ax.annotate("1  вход", (xp, ns["Y_b"]), xytext=(0, 8), textcoords="offset points", ha="center", va="bottom")
            sw = int(P.get("swap", 0))
            ax.annotate("4  развязанный" if sw else "2  прямой", (xp, -ns["Y_b"]), xytext=(0, -8), textcoords="offset points",
                        ha="center", va="top")
            ax.annotate("3  связанный", (ns["X_b"], ns["yb"]), xytext=(6, 0), textcoords="offset points", ha="left", va="center")
            ax.annotate("2  прямой" if sw else "4  развязанный", (ns["X_b"], -ns["yb"]), xytext=(6, 0), textcoords="offset points",
                        ha="left", va="center")
        elif labels:
            for n, t, sx, sy in ((1, "вход", -1, 1), (2, "прямой", 1, 1), (3, "связанный", -1, -1), (4, "развязанный", 1, -1)):
                ax.annotate("%d  %s" % (n, t), (sx * ns["x_fc"], sy * ns["Y_b"]), xytext=(0, 9 * sy), textcoords="offset points",
                            ha="center", va="bottom" if sy > 0 else "top")
    ax.set_aspect("equal")
    ax.set_xlabel("x, мм")
    ax.set_ylabel("y, мм")
    from matplotlib.ticker import FuncFormatter
    for a in (ax.xaxis, ax.yaxis):
        a.set_major_formatter(FuncFormatter(lambda v, p: ("%g" % round(v, 6)).replace(".", ",")))
    return ax


# ----------------------------------------------------------------------------- расчёт
def run(de, P, tag, mesh="fd", img=False, keep=False, log=print, use_cache=True):
    """Расчёт варианта: модель, решатель, приведение опорных плоскостей к опорному мосту, метрики."""
    P = prep(P)
    m = ll.run(de, P, tag, mesh=mesh, img=img, keep=keep, log=lambda *a: None, use_cache=use_cache)
    f, S = lm.read_snp(m["snp"])
    f, S, spikes = despike(f, S)
    dl = port_shift(P)
    if max(abs(x) for x in dl) > 1e-6 or spikes:
        S = deembed(f, S, dl)
        snp = ll.RES / (tag + "_de.s4p")
        lm.write_snp(snp, f, S, comment="Мост Ланге, модель %s, сетка %s, плоскости портов приведены к подводам опорного моста "
                     "(сдвиг %s мм)%s\nпорты: 1 вход, 2 прямой, 3 связанный, 4 развязанный"
                     % (tag, mesh, ", ".join("%.3f" % x for x in dl),
                        (", убраны одиночные выбросы на %s ГГц" % ", ".join("%.3f" % x for x in spikes)) if spikes else ""))
    else:
        snp = Path(m["snp"])
    m2 = lm.metrics(f, S)
    m2["despiked"] = spikes
    for k in ("mesh", "solver", "t_min", "params", "derived", "port_info", "geometry", "warnings", "key", "complete_matrix",
              "mesh_stats", "images", "project"):
        m2[k] = m.get(k)
    m2.update(tag=tag, snp=str(snp), snp_raw=m["snp"], port_shift=dl, sizes=sizes(P))
    (ll.RES / (tag + ".json")).write_text(json.dumps(m2, indent=1, ensure_ascii=False), encoding="utf-8")
    log("  %s: %.1f мин; %s" % (tag, m2["t_min"], lm.summary(m2)))
    return m2


if __name__ == "__main__":
    tag = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2].lower().endswith(".json"):     # файл параметров
        P = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    else:                                                               # строка json или пусто
        P = json.loads(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else {}
    mesh = sys.argv[3] if len(sys.argv) > 3 else "fd"
    if mesh == "draw":
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        Pp = prep(P)
        e, w, info = ll.check_geometry(Pp)
        print("ошибки:", e, "замечания:", w)
        print(json.dumps(info, indent=1))
        print(json.dumps(sizes(Pp), indent=1))
        fig, axs = plt.subplots(1, 2, figsize=(15, 7))
        draw(Pp, axs[0])
        ns = ll.evaluate(Pp)
        if Pp["topo"] == "fold":
            draw(Pp, axs[1], zoom=(-ns["rc"] - ns["Wc"] / 2 - 0.3, ns["xb0"] + 1.0, -ns["ya"] - 1.6, ns["ya"] + 1.6))
        else:
            draw(Pp, axs[1], zoom=(-ns["x_bo"] - 0.4, ns["x_bo"] + 0.4, -1.6, 1.6))
        fig.tight_layout()
        out = ll.ROOT / "fig" / (tag + "_layout_test.png")
        fig.savefig(out, dpi=130)
        print(out)
    else:
        de = ll.start_de()
        m = run(de, P, tag, mesh=mesh, img="img" in sys.argv[4:], keep="keep" in sys.argv[4:], use_cache="nocache" not in sys.argv[4:])
        print(json.dumps({k: m[k] for k in ("imb_min", "imb_max", "dph_min", "dph_max", "vswr_ports", "iso_min", "loss_max",
                                             "loss_f0", "port_info", "mesh_stats", "t_min", "roles", "band_all", "sizes")},
                         indent=1, ensure_ascii=False))
