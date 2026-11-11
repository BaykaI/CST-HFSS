# -*- coding: utf-8 -*-
"""Детали антенны Вивальди ВВ 7 кВ, вариант N200P2_8ba9c5d3, для производственного пакета (копия и правка
C:\\WORK\\viv7kv\\parts\\build_parts.py, оригинал не меняется). Оставлена только ветка финала: развязка полухомутом
и вход N. Отличия от оригинала (по независимой проверке 10.11.2026):
 - пластик вкладыша = огибающая минус ВСЕ вставленные детали (точное прилегание, без воздушных полостей): гнёзда лап по
   реальному телу со скруглённой кромкой, ответный выступ под косой срез трубки, гнездо полухомута и полувтулки по их
   форме, стакан розетки по её хвосту и кабелю;
 - деление корпус / крышка: крышке принадлежит всё над z = 0 в следах лап и рамки, в пазу трубки, полухомута, кабеля и
   хвоста розетки (детали укладываются в корпус сверху, крышка закрывает их без поднутрений); остальное ниже z = 5 -
   корпус; отверстие крышки под штифт от z = 0;
 - торцы перекладин рамки по месту пайки: правой - по трубке R4,5, левой - по полухомуту R7 (без нахлёста);
 - трубка 9×0,8 (внутр. ⌀7,4); жила кабеля заподлицо с торцом ПЭ (y = -3); оплётка и оболочка кабеля без нахлёста;
 - хвост розетки N полый под кабель; винты М3 фланца - стержень по внутреннему диаметру резьбы;
 - винты М4 вкладыша перенесены с y = -30 на y = -27 (стенка до полухомута).
Системный Python 3.12 с CadQuery 2.8.  python build_parts7.py  ->  pkg/step/*.step, pkg/parts7.json"""
import json
import sys
from pathlib import Path

import numpy as np
import cadquery as cq

sys.stdout.reconfigure(encoding="utf-8")
SRC = Path(r"C:\WORK\viv7kv\parts")
D = Path(__file__).parent
OUT = D / "step"
OUT.mkdir(exist_ok=True)
tag = "N200P2_8ba9c5d3"
G = json.load(open(SRC / ("geom_%s.json" % tag), encoding="utf-8"))
P = G["P"]
t = P["t"]
h = t / 2
ys_, xs_ = np.array(G["ys"]), np.array(G["xs"])
xs = lambda y: float(np.interp(y, ys_, xs_))
Lb, Lbk, Wb, Tb = P["Lb"], P["Lbk"], P["Wb"], P["Tb"]
ytg, ysl, rsl = P["ytg"], P["ysl"], P["rsl"]
ro, rd, yj = P["ro"], P["rd"], P["yj"]
ZP, TS = 5.0, 13.5
RTI = 3.7                         # трубка 9×0,8: внутр. ⌀7,4
RHO_PL = 1.27                     # PETG (ABS 1,05)
_u, _c, _i = cq.Workplane.union, cq.Workplane.cut, cq.Workplane.intersect
cq.Workplane.union = lambda self, o=None, clean=False, **k: _u(self, o, clean=clean, **k)
cq.Workplane.cut = lambda self, o, clean=False, **k: _c(self, o, clean=clean, **k)
cq.Workplane.intersect = lambda self, o, clean=False, **k: _i(self, o, clean=clean, **k)
info = {}


def poly(pts, z0, z1):
    raw = [(float(p[0]), float(p[1])) for p in pts]
    pts = [raw[0]]
    for p in raw[1:]:
        if np.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 0.05:
            pts.append(p)
    if np.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) < 0.05:
        pts = pts[:-1]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").add(cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0)))


def cyl_y(r, y0, y1, x=0.0, z=0.0):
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


def one_solid(wp):
    """Слияние касающихся тел детали в одно тело (fuse + clean); иначе STEP содержит несколько тел."""
    sol = [s for o in wp.vals() for s in (o.Solids() if hasattr(o, "Solids") else [o])]
    if len(sol) <= 1:
        return wp
    f = sol[0].fuse(*sol[1:])
    try:
        f = f.clean()
    except Exception:
        pass
    return cq.Workplane("XY").add(f)


MULTI = ("p9_vint", "p9c_vint_flanec")          # наборы крепежа - несколько тел законно


def save(name, wp, mat=None, rho=None):
    if name not in MULTI:
        wp = one_solid(wp)
    s = wp.val() if hasattr(wp, "val") else wp
    cq.exporters.export(wp, str(OUT / (name + ".step")))
    if name not in MULTI:                        # контроль: в STEP должно быть одно тело
        r = cq.importers.importStep(str(OUT / (name + ".step"))).val()
        if len(r.Solids()) > 1:
            sol = r.Solids()
            r = sol[0].fuse(*sol[1:], glue=True).clean()
            cq.exporters.export(cq.Workplane("XY").add(r), str(OUT / (name + ".step")))
            s = r
        assert len(cq.importers.importStep(str(OUT / (name + ".step"))).val().Solids()) == 1, name
    bb = s.BoundingBox()
    v = s.Volume()
    info[name] = dict(V_cm3=round(v / 1e3, 3), m_g=round(v / 1e3 * rho, 2) if rho else None, mat=mat,
                      bbox=[round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2),
                            round(bb.zmin, 2), round(bb.zmax, 2)])
    print("%-16s V = %8.3f см3  bbox x %6.2f..%6.2f y %6.2f..%6.2f z %5.2f..%5.2f" % (
        name, v / 1e3, bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax), flush=True)
    return wp


# ---------- геометрия развязки и трубки ----------
wl_ = P["wl"]
yb = -P["hl"] - wl_                       # низ перекладины рамки
yc_hs = yb + wl_ / 2
Lh, df_h, ts_h = P["hs"], P["dfm"], P["ts"]
r1h, r2h = ro + df_h, ro + df_h + ts_h    # 6 / 7
pin_xy = (-r2h - 5.0, yc_hs)
yt = -yj
Lt = max(55.0, float(round(yt + 10.0 - (yc_hs - Lh / 2), 0)))     # 59
yjk = yt - Lt - 2.0                       # -64: конец оболочки
yf = -Lbk                                 # -80: торец стакана (фланец розетки)
FL = [(sx * 9.15, sz * 9.15) for sx in (1, -1) for sz in (1, -1)]
SCR = [(10.0, -27.0), (-10.0, -27.0), (10.0, -12.0), (-10.0, -12.0)]

# ---------- 1, 2: лапы ----------
base = poly(G["armR_rim"], -h, h).union(sweep_circle([(p[0], p[1]) for p in G["rim"]], h + 0.01))
base = base.union(poly(G["frameR"], -h, h)).union(box(0.0, ro + 0.5, yb, yb + wl_, -h, h))
fx0, fx1, fy0, fy1 = G["foot"]
armR = base.union(box(fx0, fx1, fy0, fy1, -h, h)).cut(cyl_y(ro, yb - 1, yb + wl_ + 1))   # торец по трубке R4,5
tx0, tx1, ty0, ty1 = G["tab"]
armL = base.mirror("YZ").union(box(tx0, tx1, ty0, ty1, -h, h))
armL = armL.cut(box(-r2h + 0.3, 0.0, yb - 1, yb + wl_ + 1, -h - 1, h + 1))           # как в модели: торец x = -6,7 ...
armL = armL.cut(cyl_y(r2h, yb - 1, yb + wl_ + 1))                                    # ... и по полухомуту R7
armL = armL.cut(cyl_z(1.5, -h - 1, h + 1, *pin_xy))                                  # отв. ⌀3 под штифт
save("p1_lapa_prav", armR, "АМг3 лист 3", 2.66)
save("p2_lapa_lev", armL, "АМг3 лист 3", 2.66)

# ---------- 8, 9: полухомут и полувтулка ----------
polukh = cyl_y(r2h, yc_hs - Lh / 2, yc_hs + Lh / 2).cut(cyl_y(r1h, yc_hs - Lh, yc_hs + Lh)) \
    .intersect(box(-30, -1.2, yc_hs - 30, yc_hs + 30, -30, 30))
bush = cyl_y(r1h, yc_hs - Lh / 2 - 1, yc_hs + Lh / 2 + 1).cut(cyl_y(ro, yc_hs - Lh, yc_hs + Lh)) \
    .intersect(box(-30, -0.2, yc_hs - 30, yc_hs + 30, -30, 30))
save("p10_polukhomut", polukh, "Л63 труба 14×1", 8.5)
save("p13_plenka_hs", bush, "PETG, печать 100 %", RHO_PL)

# ---------- 3: трубка-балун 9×0,8 ----------
tube = cyl_y(ro, yt - Lt, yt).cut(cyl_y(RTI, yt - Lt - 1, yt + 1))
y0c, y1c = -yj - P["Lbal"], -yj + 0.01
xc0, xc1 = -ro - 1.0, P["cut_end"] * ro
SLOPE = (xc1 - xc0) / P["Lbal"]                 # плоскость среза через (xc0; y0c) и (xc1; yt) = (2,7; -3), как в CST
ytop = yt + 0.5
cutter = poly([(-ro - 3, y0c - 0.01), (xc0, y0c), (xc1 + SLOPE * (ytop - yt), ytop), (-ro - 3, ytop)], -ro - 2, ro + 2)
tube = tube.cut(cutter)
save("p3_trubka", tube, "Л63 труба 9×0,8", 8.5)
info["p3_trubka"]["cut"] = dict(y_from=round(y0c, 2), y_to=round(-yj, 2), x_top=round(xc1, 2),
                                angle_deg=round(float(np.degrees(np.arctan((xc1 - xc0) / P["Lbal"]))), 2))

# ---------- 11: кабель RG-213 (собранный) ----------
RBR = 4.75                                  # наружный радиус оплётки под оболочкой (условно)
pe = cyl_y(rd, yjk - 4, yt)
core = cyl_y(1.13, yjk - 4, yt)             # жила заподлицо с торцом ПЭ
jacket = cyl_y(5.15, yjk - 4.0, yjk).cut(cyl_y(RBR, yjk - 5, yjk + 1))
braid = cyl_y(RBR, yjk - 4.0, yt - Lt).cut(cyl_y(rd, yjk - 5, yt - Lt + 1)) \
    .union(cyl_y(4.95, yt - Lt, yt - Lt + 8.0).cut(cyl_y(ro, yt - Lt - 1, yt - Lt + 9)))
save("p4_pe", pe.cut(core))
save("p4_core", core)
save("p4_jacket", jacket)
save("p4_braid_asm", braid)
save("p4_braid_prep", cyl_y(5.55, yjk - 12.0, yjk).cut(cyl_y(5.16, yjk - 13, yjk + 1)))

# ---------- 10, 14: розетка N (условно), винты М3 фланца ----------
conn = cyl_y(8.0, yf, yjk - 1.0).union(box(-12.7, 12.7, yf - 2.5, yf, -12.7, 12.7)) \
    .union(cyl_y(7.95, yf - 19.5, yf - 2.5).cut(cyl_y(3.5, yf - 20, yf - 10.5))).union(cyl_y(0.8, yf - 17.5, yf - 10))
conn = conn.cut(cyl_y(5.15, yf - 0.5, yjk - 0.9))           # полость хвоста под кабель (условно)
for x, z in FL:
    conn = conn.cut(cyl_y(1.6, yf - 3, yf + 0.1, x, z))
save("p17_razem_N", conn, "покупная", None)
fscr = None
for x, z in FL:
    s = cyl_y(1.25, yf - 2.5, yf + 7.0, x, z).union(cyl_y(2.75, yf - 4.5, yf - 2.5, x, z))
    fscr = s if fscr is None else fscr.union(s)
save("p9c_vint_flanec", fscr, "ПА6 (капрон)", 1.14)

# ---------- 7: канты ----------
metal = armR.union(armL)
kpath = [(p[0], p[1]) for p in G["kant"]]
kR = sweep_circle(kpath, rsl)
kL = kR.mirror("YZ")
zone = poly(G["tongue"], -rsl, rsl).union(kR).union(kL).intersect(box(-40, 40, Lb, ytg, -10, 10))
sp = slot_prism(Lb - 1, ytg + 1)
upR = zone.intersect(box(0, 40, Lb, ytg, 0, 10)).cut(sp).cut(metal)
upL = zone.intersect(box(-40, 0, Lb, ytg, 0, 10)).cut(sp).cut(metal)
kantR = kR.intersect(box(-40, 60, ytg, ysl + 5, -10, 10)).cut(metal).union(upR)
kantL = kL.intersect(box(-60, 40, ytg, ysl + 5, -10, 10)).cut(metal).union(upL)
save("p7_kant_prav", kantR, "PETG, печать 100 %", RHO_PL)
save("p7_kant_lev", kantL, "PETG, печать 100 %", RHO_PL)
tongue_low = zone.cut(upR).cut(upL).cut(metal)

# ---------- 12-13: винты М4 с гайками ----------
scr = None
for x, y in SCR:
    s = cyl_z(2.0, -Tb - 3.2, Tb, x, y).union(cyl_z(3.6, Tb, Tb + 2.8, x, y)).union(
        cq.Workplane("XY").polygon(6, 7.7).extrude(3.2).translate((x, y, -Tb - 3.2)))
    scr = s if scr is None else scr.union(s)
save("p9_vint", scr, "ПА6 (капрон)", 1.14)

# ---------- 4, 5: корпус и крышка вкладыша ----------
parts_all = metal.union(polukh).union(bush).union(tube).union(pe).union(core).union(jacket).union(braid) \
    .union(conn).union(fscr).union(cyl_y(RTI, yt - Lt, yt)).union(cyl_y(8.0, yf, yjk - 1.0)) \
    .union(cyl_y(ro, yc_hs - Lh / 2 - 1, yc_hs + Lh / 2 + 1))
# канал трубки ⌀7,4 целиком (зазор до ПЭ - смазка), хвост розетки целиком, канал ⌀9 под полувтулкой (без поднутрения
# от выступа под срез трубки: карман около 4 мм³ под смазку)
PIN_TOP = ZP + 1.25                       # штифт выступает над плоскостью разъёма на 1,25, отв. в крышке на 0,1 глубже
env = box(-Wb, Wb, -Lbk, Lb, -Tb, Tb).union(box(-Wb, Wb, yf, -50.0, -TS, TS))
foot_print = poly(G["armR"], 0, ZP + 0.01).union(poly(G["armR"], 0, ZP + 0.01).mirror("YZ")) \
    .union(poly(G["frameR"], 0, ZP + 0.01)).union(poly(G["frameR"], 0, ZP + 0.01).mirror("YZ")) \
    .union(box(fx0, fx1, fy0, fy1, 0, ZP + 0.01)).union(box(tx0, tx1, ty0, ty1, 0, ZP + 0.01))
slots = box(-ro, ro, -Lbk - 1, yt, 0, ZP + 0.01) \
    .union(box(-r2h, 0.0, yc_hs - Lh / 2 - 1, yc_hs + Lh / 2 + 1, 0, ZP + 0.01)) \
    .union(box(-4.95, 4.95, yt - Lt, yt - Lt + 8.0, 0, ZP + 0.01)) \
    .union(box(-5.15, 5.15, yjk - 4.0, yt - Lt, 0, ZP + 0.01)) \
    .union(box(-8.0, 8.0, yf, yjk - 1.0, 0, ZP + 0.01))
lid_low = foot_print.union(slots)
fh = None
for x, z in FL:
    c = cyl_y(1.25, yf - 0.1, yf + 8.0, x, z)
    fh = c if fh is None else fh.union(c)
holes = None
for x, y in SCR:
    c = cyl_z(2.1, -TS - 1, TS + 1, x, y)
    holes = c if holes is None else holes.union(c)
body = env.intersect(box(-Wb - 1, Wb + 1, -Lbk - 1, Lb + 1, -TS - 1, ZP)).cut(lid_low).union(tongue_low)
body = body.cut(parts_all).cut(holes).cut(fh)
body = body.union(cyl_z(1.45, -h - 0.01, PIN_TOP, *pin_xy))          # штифт сквозь отв. ⌀3 левой перекладины
lid = env.intersect(box(-Wb - 1, Wb + 1, -Lbk - 1, Lb + 1, ZP, TS + 1)) \
    .union(env.intersect(lid_low).intersect(box(-Wb - 1, Wb + 1, -Lbk - 1, Lb + 1, 0, ZP)))
lid = lid.cut(parts_all).cut(holes).cut(fh).cut(cyl_z(1.55, -0.01, PIN_TOP + 0.1, *pin_xy))
body, lid = one_solid(body), one_solid(lid)
save("p5_korpus", body, "PETG, печать 100 %", RHO_PL)
save("p6_kryshka", lid, "PETG, печать 100 %", RHO_PL)
save("x_shchup", box(-P["xe"], P["xe"], 0.3, 18.0, -h - 0.5, h + 0.5))

info["_P"] = dict(tag=tag, ZP=ZP, TS=TS, screws=SCR, Lb=Lb, ytg=ytg, ysl=ysl, Lbk=Lbk, Wb=Wb, Tb=Tb, xe=P["xe"],
                  hl=P["hl"], wl=wl_, xc=P["xc"], yd=P["yd"], yre=G["rim"][-1][1], yjk=yjk, Lt=Lt, RTI=RTI,
                  ncon=dict(yf=yf, flange=FL),
                  hs=dict(Lh=Lh, df=df_h, ts=ts_h, r1=r1h, r2=r2h, yc=yc_hs, yb=yb, wl=wl_, pin=list(pin_xy),
                          C_pF_PP=round(8.854e-3 * 2.25 * 2 * np.arccos(1.2 / r2h) * Lh / np.log(r1h / ro), 2),
                          C_pF_eps27=round(8.854e-3 * 2.7 * 2 * np.arccos(1.2 / r2h) * Lh / np.log(r1h / ro), 2)))
(D / "parts7.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
print("готово")
