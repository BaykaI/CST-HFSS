# -*- coding: utf-8 -*-
"""CAD деталей антенны 7 кВ по geom_<tag>.json (CadQuery, системный Python 3.12) -> parts/stl/*.stl + parts/parts_<tag>.json
(объёмы, массы, габариты). Состав:
 1 лапа правая с ножкой, 2 лапа левая с перемычкой (лист 3 мм, вместе с половинами рамки);
 3 трубка-балун (Ø9/7,3, прямой косой рез); 4 кабель RG-213 (разделка); 5 корпус вкладыша с языком (ПЭ, z -8...+5);
 6 крышка вкладыша (ПЭ, z +5...+8, выступы над металлом); 7 канты (ПЭ Ø7, на кромки щели; в зоне языка - верхняя половина);
 8 кольца ферритовые; 9 винты капроновые М4.
python build_parts.py [tag]"""
import json
import sys
from pathlib import Path

import numpy as np
import cadquery as cq

D = Path(__file__).parent
tag = sys.argv[1] if len(sys.argv) > 1 else "TG70"
G = json.load(open(D / ("geom_%s.json" % tag), encoding="utf-8"))
P = G["P"]
t = P["t"]
h = t / 2
OUT = D / "stl"
OUT.mkdir(exist_ok=True)
ys_, xs_ = np.array(G["ys"]), np.array(G["xs"])
xs = lambda y: float(np.interp(y, ys_, xs_))
Lb, Lbk, Wb, Tb = P["Lb"], P["Lbk"], P["Wb"], P["Tb"]
ytg, ysl, rsl = P.get("ytg", 0.0), P["ysl"], P["rsl"]
ro, rd, ri, yj = P["ro"], P["rd"], P["ri"], P["yj"]
ZP = 5.0                          # плоскость разъёма корпус / крышка (не через зазор щели)
PRINT = float(P.get("eps_b", 2.3)) > 2.45   # корпус печатный (PETG/ABS: eps ~2,7, tg ~0,01), иначе ПЭ-500
MAT_PL, RHO_PL = ("печать PETG/ABS/PP, 100 %", 1.27) if PRINT else ("ПЭ-500", 0.95)
# без «clean» (слияние граней): на скруглённой кромке ShapeUpgrade падает «Courbes non jointives»
_u, _c, _i = cq.Workplane.union, cq.Workplane.cut, cq.Workplane.intersect
cq.Workplane.union = lambda self, o=None, clean=False, **k: _u(self, o, clean=clean, **k)
cq.Workplane.cut = lambda self, o, clean=False, **k: _c(self, o, clean=clean, **k)
cq.Workplane.intersect = lambda self, o, clean=False, **k: _i(self, o, clean=clean, **k)
info = {}


def poly(pts, z0, z1):
    raw = [(float(p[0]), float(p[1])) for p in pts]
    pts = [raw[0]]
    for p in raw[1:]:                           # без близких соседних точек (вырожденные рёбра OCC)
        if np.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 0.05:
            pts.append(p)
    if np.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.05:
        pts = pts[:-1]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").add(cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0)))


def cyl_y(r, y0, y1, x=0.0, z=0.0):
    """Цилиндр по оси y от y0 до y1 (y1 > y0)."""
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0)))


def cyl_z(r, z0, z1, x, y):
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, z1 - z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1)))


def sweep_circle(path_xy, r):
    pts = [cq.Vector(float(x), float(y), 0.0) for x, y in path_xy]
    keep = [pts[0]]
    for p in pts[1:]:
        if (p - keep[-1]).Length > 0.3:
            keep.append(p)
    path = cq.Workplane("XY").spline(keep, includeCurrent=False)
    t0 = (keep[1] - keep[0]).normalized()
    pl = cq.Plane(origin=keep[0], xDir=cq.Vector(0, 0, 1), normal=t0)
    return cq.Workplane(pl).circle(r).sweep(path, transition="round")


def slot_prism(y0, y1, z0=-20, z1=20, n=80):
    yy = np.linspace(y0, y1, n)
    pr = [(xs(y), y) for y in yy] + [(-xs(y), y) for y in yy[::-1]]
    return poly(pr, z0, z1)


def save(name, wp, mat=None, rho=None):
    s = wp.val() if hasattr(wp, "val") else wp
    cq.exporters.export(wp, str(OUT / (name + ".stl")), tolerance=0.03, angularTolerance=0.15)
    (D / "step").mkdir(exist_ok=True)
    cq.exporters.export(wp, str(D / "step" / (name + ".step")))
    bb = s.BoundingBox()
    v = s.Volume()
    info[name] = dict(V_cm3=round(v / 1e3, 2), m_g=round(v / 1e3 * rho, 1) if rho else None, mat=mat,
                      bbox=[round(bb.xmin, 1), round(bb.xmax, 1), round(bb.ymin, 1), round(bb.ymax, 1),
                            round(bb.zmin, 1), round(bb.zmax, 1)])
    print("%-14s V = %7.2f см3  bbox x %6.1f..%6.1f y %6.1f..%6.1f z %5.1f..%5.1f" % (
        name, v / 1e3, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax), flush=True)


# ---------- 1, 2: лапы (лист t, кромка щели скруглена R t/2 до yre) ----------
try:
    base = poly(G["armR_rim"], -h, h).union(sweep_circle([(p[0], p[1]) for p in G["rim"]], h + 0.01), clean=False)
    rounded = True
except Exception as e:                       # запасной вариант - острая кромка по вершине
    print("скругление кромки не построено:", e)
    base = poly(G["armR"], -h, h)
    rounded = False
base = base.union(poly(G["frameR"], -h, h))
fx0, fx1, fy0, fy1 = G["foot"]
armR = base.union(box(fx0, fx1, fy0, fy1, -h, h))
tx0, tx1, ty0, ty1 = G["tab"]
armL = base.mirror("YZ").union(box(tx0, tx1, ty0, ty1, -h, h))
DCC = "dcy" in P and "cdc" in P        # компактная развязка: разрыв в левой стойке рамки + 2 чип-конденсатора + клипса
if DCC:
    xo, wl_, g = P["xc"], P["wl"], P.get("dcg", 1.5)
    dcy = P["dcy"]
    frL = poly(G["frameR"], -h, h).mirror("YZ")                       # левая половина рамки
    armOnly = armL.cut(frL)                                            # лапа + перемычка без рамки
    pieceA = armOnly.union(frL.intersect(box(-xo - 1, 0, dcy + g / 2, 400, -h - 1, h + 1)))     # лапа + верх стойки
    pieceB = frL.intersect(box(-xo - 1, 0, -400, dcy - g / 2, -h - 1, h + 1))                  # Г-образная рамка
    armL = pieceA
    xm = -xo + wl_ / 2
    chips, terms = None, None
    for zs in (1, -1):                  # 1812: 4,5 (поперёк прорези, вдоль стойки) x 3,2 x 1,6; выводы по 0,6 мм
        z0, z1 = (h, h + 1.6) if zs > 0 else (-h - 1.6, -h)
        body_c = box(xm - 1.6, xm + 1.6, dcy - 1.65, dcy + 1.65, z0, z1)
        tt = box(xm - 1.6, xm + 1.6, dcy - 2.25, dcy - 1.65, z0, z1).union(box(xm - 1.6, xm + 1.6, dcy + 1.65,
                                                                                  dcy + 2.25, z0, z1))
        chips = body_c if chips is None else chips.union(body_c)
        terms = tt if terms is None else terms.union(tt)
    cw = 5.5                            # клипса ПЭ: две половины по z, ребро в прорези, 2 винта М3
    cx0, cx1, cy0, cy1, cz = -xo - cw, -xo + wl_ + cw, dcy - 9.0, dcy + 9.0, 5.0
    clip_holes = cyl_z(1.65, -cz - 1, cz + 1, -xo - cw / 2, dcy).union(cyl_z(1.65, -cz - 1, cz + 1, -xo + wl_ + cw / 2, dcy))
    bar_p = box(-xo, -xo + wl_, cy0 - 1, cy1 + 1, -h, h)
    chip_p = box(xm - 1.8, xm + 1.8, dcy - 2.45, dcy + 2.45, h - 0.01, h + 1.8).union(
        box(xm - 1.8, xm + 1.8, dcy - 2.45, dcy + 2.45, -h - 1.8, -h + 0.01))
    clipT = box(cx0, cx1, cy0, cy1, 0, cz).cut(bar_p).cut(chip_p).cut(clip_holes)
    clipB = box(cx0, cx1, cy0, cy1, -cz, 0).cut(bar_p.cut(box(-xo, -xo + wl_, dcy - g / 2, dcy + g / 2, -h, h))) \
        .cut(chip_p).cut(clip_holes)                                   # нижняя половина с ребром в прорези
HS = "hs" in P                         # развязка «полухомут»: торец левой перекладины - латунный полухомут на трубке
if HS:                                 # через плёнку фторопласта (ёмкость конструкции, без конденсаторов)
    wl_ = P["wl"]
    yb = -P["hl"] - wl_
    yc_hs = yb + wl_ / 2
    Lh, df_h, ts_h = P["hs"], P.get("dfm", P.get("df", 0.25)), P.get("ts", 0.8)   # физическая толщина = dfm
    eps_hs = 2.1 * P.get("dfm", 0.5) / P.get("df", 0.25)                          # её eps (модель)
    r1h, r2h = ro + df_h, ro + df_h + ts_h
    armL = armL.cut(box(-r2h + 0.3, 0.0, yb - 1, yb + wl_ + 1, -h - 1, h + 1))
    pin_xy = (-r2h - 5.0, yb + wl_ / 2)                       # штифт-фиксатор, как в разомкнутом варианте
    armL = armL.cut(cyl_z(1.5, -h - 1, h + 1, *pin_xy))
    half = box(-30, -1.2, yc_hs - 30, yc_hs + 30, -30, 30)
    polukh = cyl_y(r2h, yc_hs - Lh / 2, yc_hs + Lh / 2).cut(cyl_y(r1h, yc_hs - Lh, yc_hs + Lh)).intersect(half)
    film_hs = cyl_y(r1h, yc_hs - Lh / 2 - 1, yc_hs + Lh / 2 + 1).cut(cyl_y(ro, yc_hs - Lh, yc_hs + Lh)) \
        .intersect(box(-30, -0.2, yc_hs - 30, yc_hs + 30, -30, 30))
DCX = "cdc" in P and "dcy" not in P and "dcf" not in P and not HS   # разрыв у трубки: ушко + 2 чипа / открытый
if DCX:
    wl_, g, dcx = P["wl"], P.get("dcg", 1.5), P.get("dcx", 9.25)
    yb = -P["hl"] - wl_
    xg0, xg1 = -dcx - g / 2, -dcx + g / 2                       # прорезь
    armL = armL.cut(box(xg0, 0.0, yb - 1, yb + wl_ + 1, -h - 1, h + 1))
    OPEN = float(P["cdc"]) <= 0          # разомкнутая рамка: зазор до трубки заполняет ребро вкладыша
    pin_xy = (xg0 - 4.0, yb + wl_ / 2)   # штифт-фиксатор: отверстие Ø3 в перекладине + ПЭ-штифт корпуса
    if OPEN:
        armL = armL.cut(cyl_z(1.5, -h - 1, h + 1, *pin_xy))
    ushko = box(xg1, -ro + 0.01, yb, yb + wl_, -h, h)            # латунное ушко, пайка к трубке
    chips, terms = None, None
    for zs in (1, -1):                  # 1812 вдоль перекладины: 4,5 x 3,2 x 1,6, выводы по 0,6 мм
        z0, z1 = (h, h + 1.6) if zs > 0 else (-h - 1.6, -h)
        yc_ = yb + wl_ / 2
        body_c = box(-dcx - 1.65, -dcx + 1.65, yc_ - 1.6, yc_ + 1.6, z0, z1)
        tt = box(-dcx - 2.25, -dcx - 1.65, yc_ - 1.6, yc_ + 1.6, z0, z1).union(
            box(-dcx + 1.65, -dcx + 2.25, yc_ - 1.6, yc_ + 1.6, z0, z1))
        chips = body_c if chips is None else chips.union(body_c)
        terms = tt if terms is None else terms.union(tt)
    gap_box = box(xg0, -ro if OPEN else xg1, yb, yb + wl_, -h, h)    # ребро вкладыша в прорези
    chipT_p = box(-dcx - 2.45, -dcx + 2.45, yb + wl_ / 2 - 1.8, yb + wl_ / 2 + 1.8, h - 0.01, h + 1.8)
    chipB_p = box(-dcx - 2.45, -dcx + 2.45, yb + wl_ / 2 - 1.8, yb + wl_ / 2 + 1.8, -h - 1.8, -h + 0.01)
DC = "dcf" in P
if DC:      # развязка по постоянному току: левая перекладина кончается лопаткой; к трубке - отдельная планка с «вилкой»
    xg, g = -P["dcx"], P.get("dcg", 3.0)
    Wl, Hp, Wr = P.get("dcw", 22.0), P.get("dch", 22.0), 8.0
    df, tc, wl_ = P.get("df", 0.25), P.get("tc", 1.0), P["wl"]
    yb = -P["hl"] - wl_
    xl0, xl1, xr0, xr1 = xg - g / 2 - Wl, xg - g / 2, xg + g / 2, xg + g / 2 + Wr
    padL = box(xl0, xl1, yb, yb + Hp, -h, h).edges("|Z and >Y").fillet(3.0)
    armL = armL.cut(box(xl1, 0.0, yb - 1, yb + wl_ + 1, -h - 1, h + 1)).union(padL)
    planka = box(xr0, -ro + 0.01, yb, yb + wl_, -h, h).union(
        box(xr0, xr1, yb, yb + Hp, -h, h).edges("|Z and >Y").fillet(2.0))
    yp0, yp1 = yb + 1.5, yb + Hp - 1.5
    nakT = box(xl0 + 1.5, xr1, yp0, yp1, h + df, h + df + tc).edges("|Z").fillet(2.0)
    nak = nakT.union(nakT.mirror("XY"))
    prT = box(xr0, xr1, yp0, yp1, h, h + df)
    prok = prT.union(prT.mirror("XY"))
    filT = box(xl0 - 2, xr0, yb - 2, yb + Hp + 2, h, h + df)
    film = filT.union(filT.mirror("XY"))
save("p1_lapa_prav", armR, "АМг3 лист 3", 2.66)
save("p2_lapa_lev", armL, "АМг3 лист 3", 2.66)
metal = armR.union(armL)
if DCC:
    save("p2b_ramka_lev", pieceB, "АМг3 лист 3", 2.66)
    save("p14_chip", chips, "керамика C0G", 4.0)
    save("p14_term", terms, "выводы чипа", 8.9)
    save("p15_klipsa_v", clipT, "ПЭ-500", 0.95)
    save("p15_klipsa_n", clipB, "ПЭ-500", 0.95)
    m3 = None
    for x in (-xo - cw / 2, -xo + wl_ + cw / 2):
        s = cyl_z(1.5, -cz - 2.4, cz, x, dcy).union(cyl_z(2.75, cz, cz + 2.0, x, dcy)).union(
            cq.Workplane("XY").polygon(6, 6.4).extrude(2.4).translate((x, dcy, -cz - 2.4)))
        m3 = s if m3 is None else m3.union(s)
    save("p16_vint_m3", m3, "ПА6 (капрон)", 1.14)
    metal = metal.union(pieceB).union(terms)
if HS:
    save("p10_polukhomut", polukh, "Л63 трубка Ø11×0,8", 8.5)
    save("p13_plenka_hs", film_hs, "печатный пластик" if PRINT else "фторопласт Ф-4", RHO_PL if PRINT else 2.2)
    metal = metal.union(polukh)
if DCX and not OPEN:
    save("p10_ushko", ushko, "Л63 лист 3", 8.5)
    save("p14_chip", chips, "керамика C0G", 4.0)
    save("p14_term", terms, "выводы чипа", 8.9)
    metal = metal.union(ushko).union(terms)
if DC:
    save("p10_planka", planka, "Л63 лист 3", 8.5)
    save("p11_nakladki", nak, "Л63 лист 1", 8.5)
    save("p12_prokladki", prok, "латунь фольга 0,25", 8.5)
    save("p13_plenka", film, "фторопласт Ф-4 0,25", 2.2)
    metal = metal.union(planka).union(nak).union(prok)

# ---------- 3: трубка-балун ----------
yt, Lt, rti = -yj, 55.0, 3.65
if HS:                                  # поясок оплётки ниже полухомута (зазор 2 мм)
    Lt = max(55.0, float(round(yt + 10.0 - (yc_hs - Lh / 2), 0)))
tube = cyl_y(ro, yt - Lt, yt).cut(cyl_y(rti, yt - Lt - 1, yt + 1))
y0c, y1c = -yj - P["Lbal"], -yj + 0.01
xc0, xc1 = -ro - 1.0, P["cut_end"] * ro
cutter = poly([(-ro - 3, y0c - 0.01), (xc0, y0c - 0.01), (xc1, y1c + 0.5), (-ro - 3, y1c + 0.5)], -ro - 2, ro + 2)
tube = tube.cut(cutter)
save("p3_trubka", tube, "латунь Л63", 8.5)
info["p3_trubka"]["cut"] = dict(y_from=round(y0c, 2), y_to=round(-yj, 2), x_top=round(xc1, 2),
                                angle_deg=round(float(np.degrees(np.arctan((xc1 - xc0) / P["Lbal"]))), 1))

# ---------- 4: кабель RG-213 (сборка: оплётка на пояске трубки) и разделка (оплётка отогнута) ----------
yjk = yt - Lt - 2.0                                     # конец оболочки
pe = cyl_y(rd, yjk - 2, yt)
core = cyl_y(1.13, yjk - 2, yt + 0.05)
jacket = cyl_y(5.15, -250.0, yjk)
braid_asm = cyl_y(4.95, yt - Lt, yt - Lt + 8.0).cut(cyl_y(ro - 0.01, yt - Lt - 1, yt - Lt + 9)).union(
    cyl_y(5.3, yjk - 3, yt - Lt).cut(cyl_y(rd, yjk - 4, yt - Lt + 1)))
braid_prep = cyl_y(5.55, yjk - 12.0, yjk).cut(cyl_y(5.16, yjk - 13, yjk + 1))
NCON = float(P.get("nconn", 0)) > 0     # вход антенны - фланцевая розетка N на отрезке RG-213 под вкладышем
if NCON:
    yf = -Lbk                           # верх фланца = торец ПЭ-стакана вкладыша
    jacket = cyl_y(5.15, yjk - 4.0, yjk)
    FL = [(sx * 9.15, sz * 9.15) for sx in (1, -1) for sz in (1, -1)]
    conn = cyl_y(8.0, yf, yjk - 1.0).union(box(-12.7, 12.7, yf - 2.5, yf, -12.7, 12.7)) \
        .union(cyl_y(7.95, yf - 19.5, yf - 2.5).cut(cyl_y(3.5, yf - 20, yf - 10.5))).union(cyl_y(0.8, yf - 17.5, yf - 10))
    for x, z in FL:
        conn = conn.cut(cyl_y(1.6, yf - 3, yf + 0.1, x, z))
    save("p17_razem_N", conn, "покупная", None)
    fscr = None
    for x, z in FL:
        s = cyl_y(1.5, yf - 2.5, yf + 7.0, x, z).union(cyl_y(2.75, yf - 4.5, yf - 2.5, x, z))
        fscr = s if fscr is None else fscr.union(s)
    save("p9c_vint_flanec", fscr, "ПА6 (капрон)", 1.14)
save("p4_pe", pe)
save("p4_core", core)
save("p4_jacket", jacket)
save("p4_braid_asm", braid_asm)
save("p4_braid_prep", braid_prep)

# ---------- 7: канты; язык (зона Lb...ytg) ----------
kpath = [(p[0], p[1]) for p in G["kant"]]
kR = sweep_circle(kpath, rsl)
kL = kR.mirror("YZ")
zone = poly(G["tongue"], -rsl, rsl).union(kR).union(kL).intersect(box(-40, 40, Lb, ytg, -10, 10))
sp = slot_prism(Lb - 1, ytg + 1)
upR = zone.intersect(box(0, 40, Lb, ytg, 0, 10)).cut(sp).cut(metal)
upL = zone.intersect(box(-40, 0, Lb, ytg, 0, 10)).cut(sp).cut(metal)
kantR = kR.intersect(box(-40, 60, ytg, ysl + 5, -10, 10)).cut(metal).union(upR)
kantL = kL.intersect(box(-60, 40, ytg, ysl + 5, -10, 10)).cut(metal).union(upL)
save("p7_kant_prav", kantR, MAT_PL, RHO_PL)
save("p7_kant_lev", kantL, MAT_PL, RHO_PL)
tongue_low = zone.cut(upR).cut(upL).cut(metal)

# ---------- 5, 6: вкладыш (корпус + крышка) ----------
blk = box(-Wb, Wb, -Lbk, Lb, -Tb, Tb)
pocket = poly(G["armR"], -h, ZP + 0.01).union(poly(G["armR"], -h, ZP + 0.01).mirror("YZ")) \
    .union(poly(G["frameR"], -h, ZP + 0.01)).union(poly(G["frameR"], -h, ZP + 0.01).mirror("YZ")) \
    .union(box(fx0, fx1, fy0, fy1, -h, ZP + 0.01)).union(box(tx0, tx1, ty0, ty1, -h, ZP + 0.01))
chan = cyl_y(ro, -Lbk - 1, yt).union(box(-ro, ro, -Lbk - 1, yt, 0, ZP + 0.01))
SCR = [(10.0, -30.0), (-10.0, -30.0), (10.0, -12.0), (-10.0, -12.0)]
holes = None
for x, y in SCR:
    c = cyl_z(2.1, -Tb - 1, Tb + 1, x, y)
    holes = c if holes is None else holes.union(c)
body = blk.intersect(box(-Wb - 1, Wb + 1, -Lbk - 1, Lb + 1, -Tb - 1, ZP)).cut(pocket).cut(chan).cut(holes)
body = body.union(tongue_low)
lid = blk.intersect(box(-Wb - 1, Wb + 1, -Lbk - 1, Lb + 1, ZP, Tb + 1)) \
    .union(pocket.intersect(box(-Wb, Wb, -Lbk, Lb, h, ZP))) \
    .union(box(-ro, ro, -Lbk, yt, 0, ZP).cut(cyl_y(ro, -Lbk - 1, yt + 1))).cut(holes)
if NCON:    # ПЭ-стакан под розетку N: утолщение низа вкладыша до z ±13,5, гнёзда кабеля и хвоста розетки, 4 отв. фланца
    TS = 13.5
    cp = cyl_y(5.4, yjk - 4.5, -48.0).union(cyl_y(8.1, yf - 0.1, yjk - 0.9)) \
        .union(box(-5.4, 5.4, yjk - 4.5, -48.0, 0, ZP + 0.01)).union(box(-8.1, 8.1, yf - 0.1, yjk - 0.9, 0, ZP + 0.01))
    fh = None
    for x, z in FL:
        c = cyl_y(1.25, yf - 0.1, yf + 8.0, x, z)
        fh = c if fh is None else fh.union(c)
    body = body.union(box(-Wb, Wb, yf, -50.0, -TS, ZP)).cut(cp).cut(fh)
    lid = lid.union(box(-Wb, Wb, yf, -50.0, ZP, TS)).union(
        box(-5.4, 5.4, yjk - 4.5, -48.0, 0, ZP).cut(cyl_y(5.4, yjk - 5, -47.5))).union(
        box(-8.1, 8.1, yf, yjk - 0.9, 0, ZP).cut(cyl_y(8.1, yf - 1, yjk - 0.5))).cut(fh)
if HS:      # гнездо полухомута с плёнкой в корпусе и крышке (левая половина канала трубки), штифт-фиксатор
    hs_seat = cyl_y(r2h + 0.1, yc_hs - Lh / 2 - 1.5, yc_hs + Lh / 2 + 1.5).intersect(box(-30, 0, yc_hs - 30, yc_hs + 30,
                                                                                          -30, 30))
    body = body.cut(hs_seat).union(cyl_z(1.45, -h - 0.01, ZP + 2.5, *pin_xy))
    lid = lid.cut(hs_seat).cut(cyl_z(1.55, ZP - 0.01, ZP + 2.6, *pin_xy))
if DCX:     # ребро корпуса в прорези (держит зазор), гнёзда под чипы в корпусе и крышке
    body = body.union(gap_box)
    if not OPEN:
        body = body.cut(chipB_p)
        lid = lid.cut(chipT_p)
    else:                               # ПЭ-штифт из корпуса сквозь перекладину в крышку
        body = body.union(cyl_z(1.45, -h - 0.01, ZP + 2.5, *pin_xy))
        lid = lid.cut(cyl_z(1.55, ZP - 0.01, ZP + 2.6, *pin_xy))
SCR2 = []
if DC:      # корпус узла развязки = продолжение корпуса и крышки вкладыша влево вдоль перекладины
    hs = h + df + tc                        # полутолщина пакета лопатка + плёнка + накладка
    ylo, yhi = min(yb - 5, -Lbk), yb + Hp + 10
    xe0 = xl0 - 6
    SCR2 = [(xl0 + 3.0, yb + Hp + 5.0), (xr1 - 2.0, yb + Hp + 5.0)]
    holes2 = None
    for x, y in SCR2:
        c = cyl_z(2.1, -Tb - 1, Tb + 1, x, y)
        holes2 = c if holes2 is None else holes2.union(c)
    st_body = box(xl0 - 2, xr1, yb - 2, yb + Hp + 2, -hs, ZP + 0.01)          # гнездо пакета
    bar_body = box(xe0 - 1, xl0 - 2, yb, yb + wl_, -h, ZP + 0.01).union(box(xr1, -Wb + 0.5, yb, yb + wl_, -h, ZP + 0.01))
    body_ext = box(xe0, -Wb, ylo, yhi, -Tb, ZP).cut(st_body).cut(bar_body).cut(holes2)
    lid_ext = box(xe0, -Wb, ylo, yhi, ZP, Tb).union(box(xl0 - 2, xr1, yb - 2, yb + Hp + 2, hs, ZP)) \
        .union(box(xe0, xl0 - 2, yb, yb + wl_, h, ZP)).union(box(xr1, -Wb, yb, yb + wl_, h, ZP)).cut(holes2)
    body = body.union(body_ext)
    lid = lid.union(lid_ext)
save("p5_korpus", body, MAT_PL, RHO_PL)
save("p6_kryshka", lid, MAT_PL, RHO_PL)

# ---------- 8: ферриты, 9: винты ----------
fer = None
for k in range(3):
    ya = yjk - 2.0 - k * 27.0
    f = cyl_y(11.5, ya - 25.0, ya).cut(cyl_y(5.5, ya - 26, ya + 1))
    fer = f if fer is None else fer.union(f)
save("p8_ferrit", fer, "NiZn", 5.0)
scr = None
for x, y in SCR + SCR2:
    s = cyl_z(2.0, -Tb - 3.2, Tb, x, y).union(cyl_z(3.6, Tb, Tb + 2.8, x, y)).union(
        cq.Workplane("XY").polygon(6, 7.7).extrude(3.2).translate((x, y, -Tb - 3.2)))
    scr = s if scr is None else scr.union(s)
save("p9_vint", scr, "ПА6 (капрон)", 1.14)

save("x_shchup", box(-P["xe"], P["xe"], 0.3, 18.0, -h - 0.5, h + 0.5))    # щуп ширины горла (кондуктор)
info["_P"] = dict(tag=tag, rounded=rounded, ZP=ZP, screws=SCR, Lb=Lb, ytg=ytg, ysl=ysl, Lbk=Lbk, Wb=Wb, Tb=Tb,
                  xe=P["xe"], xg=P["xg"], yh=P["yh"], hl=P["hl"], wl=P["wl"], xc=P["xc"], yd=P["yd"],
                  xs_Lb=xs(Lb), xs_ytg=xs(ytg), yre=G["rim"][-1][1], yjk=yjk, Lt=Lt, screws2=SCR2,
                  ncon=dict(yf=yf, flange=FL, Lpig=round(-yt - yf + 6, 0)) if NCON else None,
                  dc=dict(xl0=xl0, xl1=xl1, xr0=xr0, xr1=xr1, yb=yb, Hp=Hp, Wl=Wl, Wr=Wr, g=g, df=df, tc=tc,
                          C_pF=round(2 * 8.854e-3 * 2.1 * (Wl - 1.5) * (Hp - 3) / df, 0)) if DC else None,
                  dcc=dict(xo=xo, wl=wl_, g=g, dcy=dcy, xm=xm, cdc=P["cdc"], clip=[cx0, cx1, cy0, cy1, cz], cw=cw)
                  if DCC else None,
                  hs=dict(Lh=Lh, df=df_h, ts=ts_h, eps=round(eps_hs, 2), r1=r1h, r2=r2h, yc=yc_hs, yb=yb, wl=wl_, pin=list(pin_xy),
                          C_pF=round(8.854e-3 * eps_hs * 2 * np.arccos(1.2 / r2h) * Lh / np.log(r1h / ro), 1)) if HS else None,
                  print=PRINT, mat_pl=MAT_PL,
                  dcx=dict(dcx=dcx, g=g, yb=yb, wl=wl_, cdc=P["cdc"], xg0=xg0, xg1=xg1, open=OPEN,
                           gap_to_tube=round(-ro - xg0, 2), pin=list(pin_xy)) if DCX else None)
(D / ("parts_%s.json" % tag)).write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("готово", tag)
