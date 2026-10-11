# -*- coding: utf-8 -*-
"""Геометрия меди и отверстий двух плат патча с U-щелями, в мм, по параметрам модели CST.
Система координат МОДЕЛИ: центр плат (0;0) = ось штыря, ось y - вдоль микрополоски (SMA на торце y = -d_Y/2), вид сверху.
Gerber: начало - левый нижний угол платы, X = x + d_X/2, Y = y + d_Y/2.
Медь в модели: PEC/медь толщиной t = 0,1 мм (реально фольга 35 мкм)."""
import math

# ---- производственные решения (не из модели разработчика; влияние проверено расчётом, см. ПАСПОРТ)
PIN_D = 3.16         # штырь D3,16 = d1 модели (точёный); пруток D3,2 проверен: prod__pin32 -> КСВН 1,40 (на границе)
PIN_HOLE = 3.4       # готовое металлизированное отверстие под штырь в обеих платах (+0,1/-0; зазор под штырь D3,16 и припой HASL)
PIN_RING_B = 4.2     # кольцевая площадка снизу платы Б вокруг отв. штыря (для металлизации; поясок 0,4 мм)
PIN_BLANK = 12.0     # длина заготовки штыря: верхний конец подрезается заподлицо с патчем после пайки
EDGE = 0.3           # отступ меди от контура платы
EDGE_SMA = 0.25      # отступ меди от торца SMA (y = -d_Y/2); ножки разъёма перекрывают его


def build(P):
    """P - словарь значений параметров (числа). Возвращает описание плат."""
    dX, dY = P["d_X"], P["d_Y"]
    a, b, a0 = P["a"], P["b"], P["a0"]
    G = dict(dX=dX, dY=dY, h1=P["h1"], h2=P["h2"], h3=P["h3"])
    # ---------- верхняя плата B: патч (сверху) с двумя U-щелями
    px0, px1, py0, py1 = a0 - a / 2, a0 + a / 2, -b / 2, b / 2
    U1 = u_slot(a0 + a / 2 - P["c1"], P["b1"] / 2, P["w1"], P["a1"], -1)   # малая U: основание у +x, плечи к -x
    U2 = u_slot(a0 - a / 2 + P["c2"], P["b2"] / 2, P["w2"], P["a2"], +1)   # большая U: основание у -x, плечи к +x
    G["patch"] = dict(rect=(px0, px1, py0, py1), U1=U1, U2=U2)
    # ---------- нижняя плата A: сверху микрополоска 50 Ом + трансформатор + площадка штыря + площадки SMA
    w0, wT, LT, dT = P["w0"], P["w_T"], P["L_T"], P["d_T"]
    y_edge = -dY / 2 + EDGE_SMA
    G["line"] = (-w0 / 2, w0 / 2, y_edge, -LT)                 # x1, x2, y1, y2 (в модели - от самого торца)
    G["trans"] = (-wT / 2, wT / 2, -LT, 0.0)
    G["pad"] = (0.0, 0.0, dT)
    G["feed_poly"] = feed_outline(w0, wT, LT, dT, y_edge)
    sx, sw, sl, se = P["sma_x"], P["sma_w"], P["sma_l"], P["sma_e"]
    # площадки ножек земли SMA: в Gerber от торца+0,25 до торца+(sma_e+sma_l); в модели CST - от торца+sma_e (см. recipes.P_SMA)
    G["sma_pads"] = [(-sx - sw / 2, -sx + sw / 2, y_edge, -dY / 2 + se + sl), (sx - sw / 2, sx + sw / 2, y_edge, -dY / 2 + se + sl)]
    G["sma_pads_model"] = [(-sx - sw / 2, -sx + sw / 2, -dY / 2 + se, -dY / 2 + se + sl), (sx - sw / 2, sx + sw / 2, -dY / 2 + se, -dY / 2 + se + sl)]
    G["sma_vias"] = [(-sx, -dY / 2 + P["via_y"], P["via_d"]), (sx, -dY / 2 + P["via_y"], P["via_d"])]
    # земля снизу платы A
    G["gnd"] = (-dX / 2 + EDGE, dX / 2 - EDGE, -dY / 2 + EDGE_SMA, dY / 2 - EDGE)
    so = [(sxx * P["p_so"], syy * P["p_so"]) for sxx, syy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    G["standoffs"] = [(x, y, P["d_hole"]) for x, y in so]
    G["key"] = (P["k_x"], 0.0, P["d_key"])
    G["gnd_clear"] = [(0.0, 0.0, P["d4"])] + [(x, y, P["d_clr"]) for x, y in so] + [(P["k_x"], 0.0, P["d_kclr"])]
    G["pin"] = (0.0, 0.0, PIN_HOLE)
    G["d1"] = P["d1"]; G["d4"] = P["d4"]; G["dT"] = dT
    # отверстия по платам: (x, y, D, назначение, металлизация)
    mech = [(x, y, d, "стойка М3", False) for x, y, d in G["standoffs"]] + [(G["key"][0], 0.0, G["key"][2], "ключ", False)]
    G["holes_A"] = [(0.0, 0.0, PIN_HOLE, "штырь", True)] + [(x, y, d, "земля SMA", True) for x, y, d in G["sma_vias"]] + mech
    G["holes_B"] = [(0.0, 0.0, PIN_HOLE, "штырь", True)] + mech
    return G


def u_slot(xb, yb, w, alen, s):
    """U-щель: основание - отрезок x = xb, y = -yb..yb; плечи - y = +-yb от xb до xb + s*alen; ширина w (по оси линии),
    углы прямые (TraceFromCurve GapType 2), концы плеч срезаны без продления (RoundStart/End False).
    Возвращает: многоугольник (8 вершин, обход против часовой стрелки) и 3 прямоугольника (x1,x2,y1,y2)."""
    h = w / 2
    xo, xi, xe = xb - s * h, xb + s * h, xb + s * alen     # внешний край основания, внутренний, концы плеч
    poly = [(xe, yb + h), (xo, yb + h), (xo, -yb - h), (xe, -yb - h), (xe, -yb + h), (xi, -yb + h), (xi, yb - h), (xe, yb - h)]
    if s < 0:
        poly = poly[::-1]
    lo, hi = min(xe, xo), max(xe, xo)
    rects = [(lo, hi, yb - h, yb + h), (lo, hi, -yb - h, -yb + h), (min(xo, xi), max(xo, xi), -yb - h, yb + h)]
    return dict(poly=poly, rects=rects, xb=xb, yb=yb, w=w, alen=alen, s=s, x_end=xe, x_out=xo, x_in=xi)


def feed_outline(w0, wT, LT, dT, y_edge, n=48):
    """Контур объединения: микрополоска w0 (от y_edge до -LT) + трансформатор wT (-LT..0) + круглая площадка dT в (0;0)."""
    R = dT / 2
    yc = -math.sqrt(R * R - (wT / 2) ** 2)          # пересечение кромки трансформатора с окружностью
    a0 = math.atan2(yc, wT / 2); a1 = math.atan2(yc, -wT / 2) + 2 * math.pi
    arc = [(R * math.cos(a0 + (a1 - a0) * i / n), R * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    return [(-w0 / 2, y_edge), (w0 / 2, y_edge), (w0 / 2, -LT), (wT / 2, -LT)] + arc + [(-wT / 2, -LT), (-w0 / 2, -LT)]


def poly_area(p):
    return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def patch_area(G):
    x0, x1, y0, y1 = G["patch"]["rect"]
    return (x1 - x0) * (y1 - y0) - abs(poly_area(G["patch"]["U1"]["poly"])) - abs(poly_area(G["patch"]["U2"]["poly"]))
