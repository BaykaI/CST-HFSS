# -*- coding: utf-8 -*-
"""Ветка S1 (теги S1_): антенна R3_n5 (H 21) на односторонних платах. Куб 300, платы до 100 x 100.

Все платы односторонние, медь СВЕРХУ, металлизированных отверстий нет, все пайки на верхней стороне платы в момент,
когда над ней ещё ничего нет. Уровни h в cubelib от z_top (верх FR4 нижней платы), под нижней платой плёнка 0,1 мм.
  нижняя плата FR4 tp (0,5) Lp x Lp, медь земли gnd x gnd сверху;
  плата шляпы FR4 t_hb (0,764) L2 x L2 на воздушном зазоре g1 над медью земли, медь шляпы a8 x a8 сверху (h_hat);
    окно r_hs под штырь питания, окна под кольца перемычек;
  плата диска FR4 t_db (0,764) L3 x L3 на зазоре g2 над медью шляпы, диск r_d сверху (hd), в центре островок ввода
    в окне диска: ёмкость ввода C_f только зазором s_f в одном слое меди (fmode "ring": круглый островок r_i;
    "petal": островок r_i с n_pet лепестками w_pet x l_pet, окно повторяет контур с зазором s_f).
Штыри (неметаллизированные отверстия, пайка сверху):
  штыри шляпы pins8 (Ø d8p) от меди земли сквозь плату шляпы, пайка на медь земли и на шляпу;
  штыри диска (n3, Ø d3p) на радиусе rp3 (угол phi3) от низа платы шляпы (торец заподлицо) сквозь плату шляпы и плату
    диска, пайка на шляпу и на диск;
  перемычки jpos (Ø dj) от меди земли сквозь плату шляпы, пайка на кольцо r_jr в окне шляпы (зазор jwin);
  штырь питания Ø df одним куском от кабеля (порт) сквозь окно шляпы до верха платы диска, пайка на островок.
Допуски: etch (подтрав по всему контуру меди: медь меньше на etch, окна и зазоры шире на 2 etch), dg1, dg2 (зазоры),
eps (все FR4), t_hb, t_db.
"""
import copy
import math
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
import cubelib as L  # noqa: E402

TCU = 0.035
E0 = 8.854e-3      # пФ/мм

BASE = dict(
    tp=0.5, g_air=0.1, Lp=100.0, gnd=99.0,
    g1=14.067, t_hb=0.764, L2=100.0, a8=99.0,
    p8=23.6, d8p=1.5, pins8=None,
    g2=4.70, t_db=0.764, r_d=27.9, L3=None, rp3=13.0, n3=4, phi3=0.0, d3p=1.5, pin3_through=1,
    jpos=[[7.0, 0.0], [-7.0, 0.0]], dj=0.8, r_jr=0.7, jwin=0.30,
    df=1.3, r_hs=1.65,
    fmode="ring", r_i=4.5, s_f=0.30, n_pet=0, w_pet=1.0, l_pet=3.0, phi_pet=45.0, r_pet0=None,
    etch=0.0, dg1=0.0, dg2=0.0, fil=0.0, fil_w=0.2, fil_mat="PEC", fil_in=0,
    extra_cu=[], extra_sheets=[], extra_pins=[], extra_slabs=[],
    mesh="std", feed="pin", desc="")
PASS = ("eps", "tand", "ff_extra", "ss", "npw", "cable", "board_lossy", "nwl", "nbox", "ratio", "pics", "dry",
        "ff_dth", "ff_dph", "x_cab", "y_cab", "L_cab", "cb_bot")


def diag(d):
    return [[s1 * d, s2 * d] for s1 in (1, -1) for s2 in (1, -1)]


def levels(g):
    hb = TCU + g["g1"] + g["dg1"]
    h_hat = hb + g["t_hb"]
    b3 = h_hat + TCU + g["g2"] + g["dg2"]
    hd = b3 + g["t_db"]
    return dict(hb=round(hb, 4), h_hat=round(h_hat, 4), b3=round(b3, 4), hd=round(hd, 4))


def full_height(g):
    lv = levels(g)
    return g["g_air"] + g["tp"] + lv["hd"] + TCU


def g1_for(H, g2=4.7, t_hb=0.764, t_db=0.764, tp=0.5, g_air=0.1):
    return H - (g_air + tp + TCU + t_hb + TCU + g2 + t_db + TCU)


def _rot(pts, a):
    c, s = math.cos(a), math.sin(a)
    return [[round(x * c - y * s, 4), round(x * s + y * c, 4)] for x, y in pts]


def petal_polys(g, grow):
    """Лепестки островка (grow = -etch) или окна (grow = s_f + etch): прямоугольники вдоль радиуса."""
    out = []
    n = int(g["n_pet"])
    if n <= 0:
        return out
    r0 = g["r_pet0"] if g["r_pet0"] is not None else 0.5 * g["r_i"]
    r1 = g["r_i"] + g["l_pet"] + max(grow, -g["l_pet"])
    hw = 0.5 * g["w_pet"] + grow
    for k in range(n):
        a = math.radians(g["phi_pet"] + 360.0 * k / n)
        out.append(_rot([[r0, -hw], [r1, -hw], [r1, hw], [r0, hw]], a))
    return out


def build(**kw):
    g = copy.deepcopy(BASE)
    unk = [k for k in kw if k not in BASE and k not in PASS and not k.startswith("x_")]
    if unk:
        raise ValueError("неизвестные ключи: %s" % unk)
    g.update(copy.deepcopy(kw))
    if g["pins8"] is None:
        g["pins8"] = diag(g["p8"])
    lv = levels(g)
    hb, h_hat, b3, hd = lv["hb"], lv["h_hat"], lv["b3"], lv["hd"]
    e = float(g["etch"])
    P = dict(t_p=g["tp"], g_air=g["g_air"], Lp=g["Lp"], Wp=g["Lp"], mesh=g["mesh"], a_cube=300.0)
    for k in PASS:
        if k in g:
            P[k] = g[k]
    gnd = g["gnd"] / 2 - e
    P["cu"] = [L.rect(-gnd, gnd, -gnd, gnd, g="gnd")] + copy.deepcopy(g["extra_cu"])
    L2 = g["L2"] / 2
    L3 = (g["L3"] if g["L3"] else 2 * g["r_d"] + 4.0) / 2
    P["slabs"] = [L.rect(-L2, L2, -L2, L2, h=hb, t=g["t_hb"]),
                  L.rect(-L3, L3, -L3, L3, h=b3, t=g["t_db"])] + copy.deepcopy(g["extra_slabs"])
    a8 = g["a8"] / 2 - e
    # шляпа: медь сверху платы шляпы, окно под штырь питания и окна колец перемычек
    hat = [L.rect(-a8, a8, -a8, a8, g="hat", h=h_hat), L.circ(0.0, 0.0, round(g["r_hs"] + e, 4), g="hat", cut=1)]
    rings = []
    for k, (jx, jy) in enumerate(g["jpos"]):
        hat.append(L.circ(jx, jy, round(g["r_jr"] + g["jwin"] + e, 4), g="hat", cut=1))
        rings.append(L.circ(jx, jy, round(g["r_jr"] - e, 4), g="jr%d" % k, h=h_hat))
    # диск с окном островка и островок ввода
    disk = [L.circ(0.0, 0.0, round(g["r_d"] - e, 4), g="disk", h=hd),
            L.circ(0.0, 0.0, round(g["r_i"] + g["s_f"] + e, 4), g="disk", cut=1)]
    isl = [L.circ(0.0, 0.0, round(g["r_i"] - e, 4), g="fIs", h=hd)]
    if g["fmode"] == "petal":
        for pts in petal_polys(g, g["s_f"] + e):
            disk.append(L.poly(pts, g="disk", cut=1))
        for pts in petal_polys(g, -e):
            isl.append(L.poly(pts, g="fIs", h=hd))
    elif g["fmode"] != "ring":
        raise ValueError("fmode: ring или petal")
    P["sheets"] = hat + disk + rings + isl + copy.deepcopy(g["extra_sheets"])
    pins = []
    r8 = g["d8p"] / 2
    for (x, y) in g["pins8"]:
        pins.append({"x": x, "y": y, "h1": 0.0, "h2": round(h_hat, 4), "r": r8})
    r3 = g["d3p"] / 2
    z3 = hb if g["pin3_through"] else h_hat
    for k in range(int(g["n3"])):
        a = math.radians(g["phi3"] + 360.0 * k / g["n3"])
        x, y = round(g["rp3"] * math.cos(a), 4), round(g["rp3"] * math.sin(a), 4)
        pins.append({"x": x, "y": y, "h1": round(z3, 4), "h2": round(hd, 4), "r": r3})
    rj = g["dj"] / 2
    for (jx, jy) in g["jpos"]:
        pins.append({"x": jx, "y": jy, "h1": 0.0, "h2": round(h_hat, 4), "r": rj})
    if g["fil"] > 0:
        # галтели припоя: цилиндр PEC радиусом штырь + fil_w и высотой fil на медь каждой пайки (сверху платы);
        # на кольце перемычки галтель не шире кольца (паяльная маска вокруг)
        fh, fw = float(g["fil"]), float(g["fil_w"])
        def fl(x, y, r, hcu, rmax=None):
            rr = r + fw if rmax is None else min(r + fw, rmax)
            z1 = hcu if g["fil_in"] else hcu + TCU      # fil_in: галтель начинается внутри меди (перекрывает лист)
            pins.append({"x": x, "y": y, "h1": round(z1, 4), "h2": round(hcu + TCU + fh - 0.035, 4), "r": round(rr, 4),
                         "mat": g["fil_mat"]})
        for (x, y) in g["pins8"]:
            fl(x, y, r8, 0.0)
            fl(x, y, r8, h_hat)
        for k in range(int(g["n3"])):
            a = math.radians(g["phi3"] + 360.0 * k / g["n3"])
            x, y = round(g["rp3"] * math.cos(a), 4), round(g["rp3"] * math.sin(a), 4)
            fl(x, y, r3, h_hat)
            fl(x, y, r3, hd)
        for (jx, jy) in g["jpos"]:
            fl(jx, jy, rj, 0.0)
            fl(jx, jy, rj, h_hat, rmax=g["r_jr"] - 0.1)
        fl(0.0, 0.0, g["df"] / 2, hd, rmax=g["r_i"] - 0.3)
    pins += copy.deepcopy(g["extra_pins"])
    P["pins"] = pins
    P["feed"] = g["feed"]
    P["xf"], P["yf"] = 0.0, 0.0
    P["hf"] = round(hd, 4)
    P["r_f"] = g["df"] / 2
    if g["feed"] == "coax":
        P.setdefault("board_lossy", 1)
    if g["desc"]:
        P["desc"] = g["desc"]
    P["_H"] = round(full_height(g), 4)
    P["_lv"] = dict(lv, d8=round(h_hat - TCU, 4), dd=round(hd - h_hat - TCU, 4))
    P["_geo"] = {k: v for k, v in g.items() if k not in ("extra_cu", "extra_sheets", "extra_pins", "extra_slabs")}
    return P


def rules(g0):
    """Проверка правил изготовимости (мм). Возвращает список нарушений."""
    g = copy.deepcopy(BASE)
    g.update(g0)
    bad = []
    if g["d8p"] < 0.8 or g["d3p"] < 0.8 or g["dj"] < 0.8 or g["df"] < 0.8:
        bad.append("штырь тоньше 0,8")
    # площадка перемычки не меньше Ø + 0,6
    if 2 * g["r_jr"] < g["dj"] + 0.6 - 1e-9:
        bad.append("кольцо перемычки меньше Ø + 0,6")
    if g["jwin"] < 0.15 - 1e-9 or g["s_f"] < 0.15 - 1e-9:
        bad.append("зазор меньше 0,15")
    if 2 * g["r_i"] < g["df"] + 0.6 - 1e-9:
        bad.append("островок меньше Ø + 0,6")
    if g["r_hs"] - g["df"] / 2 < 0.3:
        bad.append("окно шляпы у штыря питания меньше 0,3")
    # окно островка не доходит до площадок штырей диска (медь вокруг отверстия Ø + 0,2 не уже 0,2)
    rwin = g["r_i"] + g["s_f"]
    if g["fmode"] == "petal" and g["n_pet"] > 0:
        rwin = g["r_i"] + g["l_pet"] + g["s_f"]
        # перемычки меди диска между лепестками у основания не уже 0,15
        n = int(g["n_pet"])
        ri = g["r_i"] + g["s_f"]
        free = 2 * math.pi * ri / n - (g["w_pet"] + 2 * g["s_f"])
        if free < 0.15:
            bad.append("медь диска между лепестками у основания %.2f < 0,15" % free)
        if g["w_pet"] < 0.15:
            bad.append("лепесток уже 0,15")
    if rwin > g["rp3"] - g["d3p"] / 2 - 0.1 - 0.5:
        bad.append("окно островка подходит к штырям диска")
    if g["r_d"] > g["rp3"] + 1 and g["r_d"] + 2.0 > 50:
        bad.append("плата диска больше 100")
    for (jx, jy) in g["jpos"]:
        if math.hypot(jx, jy) - g["r_jr"] - g["jwin"] < g["r_hs"] + 0.3:
            bad.append("окно перемычки сливается с окном питания")
    return bad


def cj_of(r_jr, jwin, dj=0.8, h=0.01, **kw):
    """Электростатическая ёмкость перемычки к шляпе (estat.py), пФ."""
    sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
    import estat
    return estat.cj(r_p=dj / 2, r_a=r_jr, r_b=r_jr + jwin, h=h, **kw)


def jwin_for(cj, r_jr=1.5, dj=0.8, lo=0.2, hi=4.0):
    """Зазор окна перемычки jwin при островке r_jr, дающий электростатическую ёмкость cj (пФ)."""
    from scipy.optimize import brentq
    return brentq(lambda s: cj_of(r_jr, s, dj) - cj, lo, hi, xtol=2e-4)


def c_ring(r_i, s, eps=4.4, h=4.9):
    """Грубая оценка ёмкости круглого островка r_i к диску через кольцевой зазор s в одном слое (пФ):
    щель между полуплоскостями, логарифм обрезан размером островка и высотой над шляпой h."""
    ee = (eps + 1) / 2
    w1 = min(r_i, h)
    w2 = h
    cl = E0 * ee / math.pi * (math.log(8 * w1 / s) + math.log(8 * w2 / s))
    return cl * 2 * math.pi * (r_i + s / 2)


if __name__ == "__main__":
    for kw in (dict(), dict(fmode="petal", r_i=2.5, n_pet=6, w_pet=1.0, l_pet=4.0)):
        P = build(**kw)
        Q, mesh, ffl, warn, geo = L.prepare(P)
        print(P["_H"], geo, warn, rules(kw))
    for ri in (3.5, 4.5, 6, 8):
        print(ri, round(c_ring(ri, 0.3), 3), round(c_ring(ri, 0.4), 3))



