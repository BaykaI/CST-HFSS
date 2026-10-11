# -*- coding: utf-8 -*-
"""Геометрия меди и сверловки двух плат патча с U-щелями (по параметрам и истории модели CST).
Координаты модели: начало - центр платы, x вправо, y вверх (линия питания уходит к торцу y = -d_Y/2), вид сверху.
Gerber/Excellon: начало - левый нижний угол платы, X = x + d_X/2, Y = y + d_Y/2.

Из истории CST (ModelHistory.json):
  patch  solid2: брусок a x b, z = h1+h2+h3 .. +t, минус 2 U-щели (TraceFromCurve, ширина w1/w2, углы прямые -
         проверено объёмом тела), затем сдвиг на (a0*cos(ang), a0*sin(ang)) (скрытый пункт 23 НЕ исполняется).
  щель 1: ломаная (a/2-c1-a1, b1/2) -> (a/2-c1, b1/2) -> (a/2-c1, -b1/2) -> (a/2-c1-a1, -b1/2), ширина w1 (U открыт к -x)
  щель 2: ломаная (-a/2+c2+a2, b2/2) -> (-a/2+c2, b2/2) -> (-a/2+c2, -b2/2) -> (-a/2+c2+a2, -b2/2), ширина w2 (U открыт к +x)
  земля  solid3: d_X x d_Y, z = -t..0, вырез D d4 в центре (solid11)
  линия  solid9: w0, y = -d_Y/2 .. -L_T; трансформатор solid8: w_T, y = -L_T .. 0; площадка solid10: D d_T в (0,0), z = h1..h1+t
  штырь  solid4: D d1 в (0,0), z = -t .. h1+h2+h3+t (проходит обе платы)."""
import math

EDGE = 0.30          # отступ меди от контура (Резонит)
EDGE_SMA = 0.25      # отступ линии и площадок SMA от торца с разъёмом
PIN_HOLE = 1.6       # металлизированное отверстие под штырь D1,5 (готовый диаметр)


def u_slot(xb, xe, half_b, w):
    """U-щель с прямыми углами: основание - вертикаль x = xb, плечи на y = +-half_b до x = xe; ширина w.
    Возвращает контур (против часовой)."""
    s = 1.0 if xe < xb else -1.0          # s=+1: плечи уходят влево от основания (щель открыта к -x)
    xo = xb + s * w / 2                  # внешняя кромка основания
    xi = xb - s * w / 2                  # внутренняя кромка основания
    yo, yi = half_b + w / 2, half_b - w / 2
    pts = [(xe, yo), (xo, yo), (xo, -yo), (xe, -yo), (xe, -yi), (xi, -yi), (xi, yi), (xe, yi)]
    if area(pts) < 0:
        pts = pts[::-1]
    return pts


def area(loop):
    return 0.5 * sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(loop, loop[1:] + loop[:1]))


def shift(loop, dx, dy):
    return [(x + dx, y + dy) for x, y in loop]


def build(P, X=None):
    """P - параметры модели, X - производственные параметры (p50extra.EXTRA_PARAMS). Возвращает dict плат."""
    a, b, a0, ang = P["a"], P["b"], P["a0"], P.get("ang", 0.0)
    dx, dy = a0 * math.cos(math.radians(ang)), a0 * math.sin(math.radians(ang))
    BX, BY = P["d_X"], P["d_Y"]
    patch = shift([(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)], dx, dy)
    s1 = shift(u_slot(a / 2 - P["c1"], a / 2 - P["c1"] - P["a1"], P["b1"] / 2, P["w1"]), dx, dy)
    s2 = shift(u_slot(-a / 2 + P["c2"], -a / 2 + P["c2"] + P["a2"], P["b2"] / 2, P["w2"]), dx, dy)
    Xp = X or {}
    so_x, so_d, so_cl = Xp.get("so_x", 14.0), Xp.get("so_d", 2.7), Xp.get("so_cl", 0.3)
    mech = [(sx * so_x, sy * so_x, so_d) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    # плата А: верх - линия, трансформатор, площадка; площадки SMA
    w0, wT, LT, dT = P["w0"], P["w_T"], P["L_T"], P["d_T"]
    yE = -BY / 2 + EDGE_SMA
    A_top = [("линия 50 Ом", [(-w0 / 2, yE), (w0 / 2, yE), (w0 / 2, -LT), (-w0 / 2, -LT)]),
             ("трансформатор", [(-wT / 2, -LT), (wT / 2, -LT), (wT / 2, 0.0), (-wT / 2, 0.0)])]
    A_top_pads = [(0.0, 0.0, dT)]
    sma = None
    if X:
        g0 = w0 / 2 + Xp["sma_g"]; g1 = g0 + Xp["sma_w"]
        y1, y2 = -BY / 2 + Xp["sma_e"], -BY / 2 + Xp["sma_e"] + Xp["sma_l"]
        xc = (g0 + g1) / 2
        sma = dict(g0=g0, g1=g1, y1=y1, y2=y2, xc=xc,
                   vias=[(sx * xc, yy, Xp["sma_v"]) for sx in (1, -1) for yy in (y1 + 0.8, y2 - 0.8)])
        A_top += [("площадка SMA (земля)", [(g0, y1), (g1, y1), (g1, y2), (g0, y2)]),
                  ("площадка SMA (земля)", [(-g1, y1), (-g0, y1), (-g0, y2), (-g1, y2)])]
    gnd = [(-BX / 2 + EDGE, -BY / 2 + EDGE), (BX / 2 - EDGE, -BY / 2 + EDGE), (BX / 2 - EDGE, BY / 2 - EDGE), (-BX / 2 + EDGE, BY / 2 - EDGE)]
    A_bot_clear = [(0.0, 0.0, P["d4"])] + ([(x, y, d + 2 * so_cl) for x, y, d in mech] if X else [])
    # отверстия под штырь - НЕметаллизированные, без площадок снизу (как в модели разработчика; площадки снизу
    # ухудшали КСВН - расчёт lossy_t035_pads); штырь паяется к площадке D d_T сверху платы А и к патчу сверху платы Б
    A_bot_pads = []
    A_pth = [(x, y, d, "земля SMA") for x, y, d in sma["vias"]] if sma else []
    A_npth = [(0.0, 0.0, PIN_HOLE, "штырь")] + ([(x, y, d, "стойка") for x, y, d in mech] if X else [])
    B_pth = []
    B_bot_pads = []
    B_npth = [(0.0, 0.0, PIN_HOLE, "штырь")] + ([(x, y, d, "стойка") for x, y, d in mech] if X else [])
    return dict(
        BX=BX, BY=BY, patch=patch, slots=[s1, s2], mech=mech, sma=sma,
        A=dict(top=A_top, top_pads=A_top_pads, bot=gnd, bot_clear=A_bot_clear, bot_pads=A_bot_pads, pth=A_pth, npth=A_npth),
        B=dict(top=patch, top_clear=[s1, s2], bot_pads=B_bot_pads, pth=B_pth, npth=B_npth),
        patch_area=area(patch) - abs(area(s1)) - abs(area(s2)),
        gnd_area_model=BX * BY - math.pi * (P["d4"] / 2) ** 2)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, r"C:\WORK\prod\patch50")
    import p50lib as L
    G = build(L.P0)
    print("площадь меди патча %.4f мм2 (CST: объём/t = 31.37629/0.1 = 313.7629)" % G["patch_area"])
    print("земля %.4f (CST 121.66254/0.1 = 1216.6254)" % G["gnd_area_model"])
    for s in G["slots"]:
        print("щель", ["(%.3f, %.3f)" % p for p in s])
    xs = [p[0] for p in G["patch"]]; ys = [p[1] for p in G["patch"]]
    print("патч x %.4f..%.4f y %.4f..%.4f (CST -6.9287..8.0776, -11.6408..11.6408)" % (min(xs), max(xs), min(ys), max(ys)))
