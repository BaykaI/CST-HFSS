# -*- coding: utf-8 -*-
"""Антенна на металлическом кубе 140x140x140: параметрическая модель CST (TD, гекса-сетка) и метрики.

Оси: верх куба z = 0, центр верхней грани x = y = 0, куб занимает z от -a_cube до 0 (стенка t_w, отверстие d_h в центре
верхней грани). Плата антенны FR4 лежит на грани голым низом: z от g_air до z_top = g_air + t_p, медь платы
z_top ... z_top + t_cu. Высоты h листов, штырей и полос отсчитываются от z_top (верхняя поверхность FR4).
Подробно: README_lib.md.

    run(de, P, tag, log=print) -> метрики (runs/<тег>/metrics.json, s11.npz, ff.npz, проект <тег>.cst)
    line(m) -> строка журнала по-русски
    enqueue("q.json", [[тег, P], ...]), wait([теги]), load(тег), zq(тег)
    rect/poly/circ/path - сокращения для описания примитивов
"""
import copy
import json
import math
import os
import re
import shutil
import time
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
RUNS = ROOT / "runs"

BANDS = {"B8": (0.880, 0.960), "B3": (1.710, 1.880)}
FC = {"B8": 0.920, "B3": 1.795}
FF_BASE = [0.88, 0.92, 0.96, 1.71, 1.795, 1.88]
MESHES = {"coarse": dict(nwl=12, nbox=12, ratio=20),
          "std": dict(nwl=20, nbox=20, ratio=30),
          "fine": dict(nwl=32, nbox=32, ratio=40)}
C0 = 299792458.0
T_OV = 0.035            # штыри и полосы заходят в лист на 0,035 мм (надёжный контакт в сетке)

DEFAULT = dict(
    # куб
    cube=1, a_cube=140.0, t_w=2.0, d_h=20.0, cube_mat="Al", hollow=1,
    # плата антенны (FR4 Резонит)
    board=1, Lp=130.0, Wp=130.0, t_p=1.5, xp=0.0, yp=0.0, g_air=0.0, eps=4.4, tand=0.02, t_cu=0.035,
    # примитивы
    cu=[], sheets=[], slabs=[], pins=[], vstrips=[],
    # тела в абсолютных координатах (z = 0 верх куба): юбки, дроссели, мачты, см. _xbodies
    xb=[],
    # питание
    feed="pin", xf=0.0, yf=0.0, hf=10.0, r_f=0.65, g_port=0.5, port_r=0.0, gap=None, feed_gnd="gnd", r_ap=0.0,
    # кабель (feed = "coax" или cable = 1: экран кабеля до платы управления; feed = "coax_tem": коаксиал с портом внутри)
    cable=0, x_cab=None, y_cab=None,
    L_cab=60.0, r_ci=0.6, r_cd=2.0, r_co=2.5, eps_cab=2.1, g_pin=1.0,
    cb=1, cb_L=100.0, cb_W=80.0, cb_x=0.0, cb_y=0.0, cb_tcu=0.035, board_lossy=0, cb_t=1.5, cb_bot=0,
    # расчёт
    fmin=0.5, fmax=2.5, ff=None, ff_extra=[], ff_dth=5.0, ff_dph=10.0,
    mesh="std", nwl=0, nbox=0, ratio=0, equil=1.5,
    npw=0, arfilter=0, ss=-50.0, gpu=1, keep=1, dry=0, pics=0, timeout=5400,
)
EXTRA_OK = ("desc", "note")


# ------------------------------------------------------------------ сокращения для примитивов
def rect(x1, x2, y1, y2, **kw):
    d = {"rect": [x1, x2, y1, y2]}
    d.update(kw)
    return d


def poly(pts, **kw):
    d = {"poly": [list(p) for p in pts]}
    d.update(kw)
    return d


def circ(xc, yc, r, ri=0.0, **kw):
    d = {"circ": [xc, yc, r] + ([ri] if ri else [])}
    d.update(kw)
    return d


def path(pts, w, **kw):
    d = {"path": [list(p) for p in pts], "w": w}
    d.update(kw)
    return d


# ------------------------------------------------------------------ теория полосы
def fbw(band):
    a, b = BANDS[band] if isinstance(band, str) else band
    return (b - a) / (0.5 * (a + b))


def k_single(Q, w):
    """Наилучший K_стU на краях полосы w (относительной) при одиночной настройке антенны с добротностью Q."""
    if not (Q and np.isfinite(Q) and Q > 0):
        return None
    x = w * Q
    u = 0.5 * (x + math.sqrt(x * x + 4.0))
    return u * u


def k_bf(Q, w):
    """Предел Боде-Фано: наилучший постоянный K_стU в полосе w при идеальной бесконечной цепи."""
    if not (Q and np.isfinite(Q) and Q > 0):
        return None
    e = math.exp(min(math.pi / (Q * w), 700.0))
    return (e + 1.0) / (e - 1.0)


def q_need(k=1.5, w=fbw("B8")):
    """Наибольшая Q для K_стU <= k в полосе w: одиночная настройка, +1 резонатор, +2 резонатора, Боде-Фано."""
    q1 = (k - 1.0) / (w * math.sqrt(k))
    qbf = math.pi / (w * math.log((k + 1.0) / (k - 1.0)))
    return dict(single=q1, res1=q1 * 12.6 / 4.7, res2=q1 * 15.9 / 4.7, bf=qbf)


# ------------------------------------------------------------------ VBA-примитивы
def _n(v):
    return "%.6f" % float(v)


def _brick(nm, comp, mat, x1, x2, y1, y2, z1, z2):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Xrange "%s", "%s"\n'
            '.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n'
            % (nm, comp, mat, _n(min(x1, x2)), _n(max(x1, x2)), _n(min(y1, y2)), _n(max(y1, y2)), _n(z1), _n(z2)))


def _cyl(nm, comp, mat, xc, yc, r, z1, z2, ri=0.0):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%s"\n'
            '.InnerRadius "%s"\n.Axis "z"\n.Zrange "%s", "%s"\n.Xcenter "%s"\n.Ycenter "%s"\n.Segments "0"\n'
            '.Create\nEnd With\n' % (nm, comp, mat, _n(r), _n(ri), _n(z1), _n(z2), _n(xc), _n(yc)))


def _ext(nm, comp, mat, pts, z1, z2):
    s = ('With Extrude\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.Mode "Pointlist"\n.Height "%s"\n'
         '.Twist "0"\n.Taper "0"\n.Origin "0", "0", "%s"\n.Uvector "1", "0", "0"\n.Vvector "0", "1", "0"\n'
         % (nm, comp, mat, _n(z2 - z1), _n(z1)))
    s += '.Point "%s", "%s"\n' % (_n(pts[0][0]), _n(pts[0][1]))
    for x, y in pts[1:]:
        s += '.LineTo "%s", "%s"\n' % (_n(x), _n(y))
    return s + '.Create\nEnd With\n'


def _clean(pts, closed=True):
    out = []
    for x, y in pts:
        p = (float(x), float(y))
        if not out or abs(p[0] - out[-1][0]) > 1e-6 or abs(p[1] - out[-1][1]) > 1e-6:
            out.append(p)
    if closed and len(out) > 1 and abs(out[0][0] - out[-1][0]) < 1e-6 and abs(out[0][1] - out[-1][1]) < 1e-6:
        out.pop()
    return out


def _san(s):
    s = re.sub(r"[^A-Za-z0-9_]", "_", str(s))
    return s if s and not s[0].isdigit() else "g" + s


def _seg_rect(a, b, w, ext_a, ext_b):
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay)
    if L < 1e-9:
        raise ValueError("нулевой отрезок в path")
    dx, dy = (bx - ax) / L, (by - ay) / L
    nx, ny = -dy, dx
    ax, ay = ax - dx * ext_a, ay - dy * ext_a
    bx, by = bx + dx * ext_b, by + dy * ext_b
    h = w / 2.0
    return [(ax + nx * h, ay + ny * h), (bx + nx * h, by + ny * h), (bx - nx * h, by - ny * h), (ax - nx * h, ay - ny * h)]


def _shape(it, nm, comp, mat, z1, z2):
    """Тело (тела) по описанию примитива it; возвращает (код VBA, [имена тел])."""
    if "rect" in it:
        x1, x2, y1, y2 = [float(v) for v in it["rect"]]
        if abs(x2 - x1) < 1e-6 or abs(y2 - y1) < 1e-6:
            raise ValueError("вырожденный rect %s" % it["rect"])
        return _brick(nm, comp, mat, x1, x2, y1, y2, z1, z2), [nm]
    if "circ" in it:
        c = [float(v) for v in it["circ"]]
        return _cyl(nm, comp, mat, c[0], c[1], c[2], z1, z2, c[3] if len(c) > 3 else 0.0), [nm]
    if "poly" in it:
        pts = _clean(it["poly"])
        if len(pts) < 3:
            raise ValueError("poly: меньше 3 точек")
        return _ext(nm, comp, mat, pts, z1, z2), [nm]
    if "path" in it:
        pts = _clean(it["path"], closed=False)
        w = float(it["w"])
        if len(pts) < 2 or w <= 0:
            raise ValueError("path: нужны >= 2 точек и w > 0")
        code, names = "", []
        n = len(pts) - 1
        for k in range(n):
            a, b = pts[k], pts[k + 1]
            nmk = nm if k == 0 else "%s_p%d" % (nm, k)
            ea, eb = (w / 2 if k > 0 else 0.0), (w / 2 if k < n - 1 else 0.0)
            if abs(a[0] - b[0]) < 1e-9 or abs(a[1] - b[1]) < 1e-9:       # вдоль оси - брусок
                q = _seg_rect(a, b, w, ea, eb)
                xs, ys = [p[0] for p in q], [p[1] for p in q]
                code += _brick(nmk, comp, mat, min(xs), max(xs), min(ys), max(ys), z1, z2)
            else:
                code += _ext(nmk, comp, mat, _seg_rect(a, b, w, ea, eb), z1, z2)
            names.append(nmk)
        return code, names
    raise ValueError("примитив без rect/poly/circ/path: %s" % it)


def _bbox(it):
    if "rect" in it:
        x1, x2, y1, y2 = [float(v) for v in it["rect"]]
        return min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
    if "circ" in it:
        xc, yc, r = [float(v) for v in it["circ"][:3]]
        return xc - r, xc + r, yc - r, yc + r
    if "poly" in it or "path" in it:
        pts = np.array(it.get("poly") or it.get("path"), float)
        h = float(it.get("w", 0)) / 2 if "path" in it else 0.0
        return pts[:, 0].min() - h, pts[:, 0].max() + h, pts[:, 1].min() - h, pts[:, 1].max() + h
    return None


def _groups(items, comp, zr, defgroup, defmat):
    """Группы примитивов: тела группы g объединяются, элементы с cut вычитаются из своей группы.
    zr(it) -> (z1, z2) для элемента. Возвращает код VBA."""
    order, G = [], {}
    for it in items:
        g = _san(it.get("g", defgroup))
        if g not in G:
            G[g] = dict(add=[], cut=[])
            order.append(g)
        G[g]["cut" if it.get("cut") else "add"].append(it)
    code = ""
    for g in order:
        adds, cuts = G[g]["add"], G[g]["cut"]
        if not adds:
            raise ValueError("группа %s состоит только из вырезов" % g)
        mat = adds[0].get("mat", defmat)
        names = []
        for k, it in enumerate(adds):
            z1, z2 = zr(it)
            c, nm = _shape(it, g if k == 0 else "%s_%d" % (g, k), comp, mat, z1, z2)
            code += c
            names += nm
        base = names[0]
        for nm in names[1:]:
            code += 'Solid.Add "%s:%s", "%s:%s"\n' % (comp, base, comp, nm)
        for k, it in enumerate(cuts):
            z1, z2 = zr(dict(adds[0], **{kk: vv for kk, vv in it.items() if kk in ("h", "t")}))
            c, nm = _shape(it, "%s_c%d" % (g, k), comp, mat, z1 - 0.01, z2 + 0.01)
            code += c
            for x in nm:
                code += 'Solid.Subtract "%s:%s", "%s:%s"\n' % (comp, base, comp, x)
    return code, order


def _mat_code(Q, extra_d):
    s = ('With Material\n.Reset\n.Name "FR4"\n.Type "Normal"\n.Epsilon "%s"\n.Mue "1"\n.TanD "%s"\n.TanDFreq "1.0"\n'
         '.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.2", "0.6", "0.2"\n.Create\nEnd With\n'
         % (_n(Q["eps"]), _n(Q["tand"])))
    s += ('With Material\n.Reset\n.Name "Cu"\n.Type "Lossy metal"\n.Sigma "5.8e7"\n.Mue "1"\n.Rho "8930"\n'
          '.Colour "1", "0.6", "0.2"\n.Create\nEnd With\n')
    s += ('With Material\n.Reset\n.Name "Al"\n.Type "Lossy metal"\n.Sigma "3.56e7"\n.Mue "1"\n.Rho "2700"\n'
          '.Colour "0.75", "0.75", "0.8"\n.Create\nEnd With\n')
    s += ('With Material\n.Reset\n.Name "PTFE"\n.Type "Normal"\n.Epsilon "%s"\n.Mue "1"\n.TanD "0.0002"\n.TanDFreq "1.0"\n'
          '.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.9", "0.9", "0.9"\n.Create\nEnd With\n' % _n(Q["eps_cab"]))
    for nm, (e, t) in extra_d.items():
        s += ('With Material\n.Reset\n.Name "%s"\n.Type "Normal"\n.Epsilon "%s"\n.Mue "1"\n.TanD "%s"\n.TanDFreq "1.0"\n'
              '.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.5", "0.7", "0.9"\n.Create\nEnd With\n' % (nm, _n(e), _n(t)))
    return s


# ------------------------------------------------------------------ параметры и проверки
def ztop(Q):
    return float(Q["g_air"]) + float(Q["t_p"])


def prepare(P):
    """Полный набор параметров, сетка, список частот дальнего поля, предупреждения. Ошибки - ValueError."""
    unknown = [k for k in P if k not in DEFAULT and k not in EXTRA_OK and not k.startswith("_") and not k.startswith("x_")]
    if unknown:
        raise ValueError("неизвестные ключи P: %s" % ", ".join(sorted(unknown)))
    Q = copy.deepcopy(DEFAULT)
    Q.update(copy.deepcopy(P))
    for k, v in DEFAULT.items():
        if isinstance(v, float) and Q.get(k) is not None:
            Q[k] = float(Q[k])
    if isinstance(Q["mesh"], str):
        if Q["mesh"] not in MESHES:
            raise ValueError("mesh: одно из %s или словарь nwl/nbox/ratio" % list(MESHES))
        mesh = dict(MESHES[Q["mesh"]])
    else:
        mesh = dict(MESHES["std"])
        mesh.update(Q["mesh"])
    for k in ("nwl", "nbox", "ratio"):
        if Q.get(k):
            mesh[k] = int(Q[k])
    ffl = list(FF_BASE if Q["ff"] is None else Q["ff"]) + list(Q["ff_extra"] or [])
    ffl = sorted({round(float(f), 3) for f in ffl})
    warn = []
    out = [f for f in ffl if not (Q["fmin"] <= f <= Q["fmax"])]
    if out:
        warn.append("частоты дальнего поля вне fmin..fmax отброшены: %s" % out)
    ffl = [f for f in ffl if Q["fmin"] <= f <= Q["fmax"]]
    A = Q["a_cube"] / 2.0
    zt = ztop(Q)
    if Q["t_p"] <= 0 or Q["g_air"] < 0:
        raise ValueError("t_p > 0 и g_air >= 0")
    if Q["cube"] and (abs(Q["xp"]) + Q["Lp"] / 2 > A + 1e-6 or abs(Q["yp"]) + Q["Wp"] / 2 > A + 1e-6):
        raise ValueError("плата антенны выходит за верхнюю грань куба")
    if Q["feed"] not in ("pin", "coax", "gap", "coax_tem"):
        raise ValueError("feed: pin, coax, gap или coax_tem")
    if Q["feed"] == "coax":                       # coax = порт как у pin + экран кабеля и плата управления
        Q["cable"] = 1
    if Q["feed"] == "coax_tem":
        Q["cable"] = 0
    Q["x_cab"] = Q["xf"] if Q.get("x_cab") is None else float(Q["x_cab"])
    Q["y_cab"] = Q["yf"] if Q.get("y_cab") is None else float(Q["y_cab"])
    # габариты металла антенны
    bx = []
    zmax = zt + Q["t_cu"] if Q["cu"] else zt
    for it in Q["cu"]:
        if not it.get("cut"):
            bx.append(_bbox(it))
    for it in Q["sheets"]:
        if float(it.get("h", 0)) < 0:
            raise ValueError("лист ниже верхней поверхности платы (h < 0): %s" % it)
        if "h" not in it and not it.get("cut"):
            raise ValueError("у листа нет h: %s" % it)
        if not it.get("cut"):
            bx.append(_bbox(it))
            zmax = max(zmax, zt + float(it["h"]) + float(it.get("t", Q["t_cu"])))
    for it in Q["slabs"]:
        if float(it.get("h", 0)) < 0 or "t" not in it:
            raise ValueError("диэлектрик: h >= 0 и t обязательны: %s" % it)
    for it in Q["pins"]:
        if float(it.get("h1", 0)) < 0 or float(it["h2"]) <= float(it.get("h1", 0)):
            raise ValueError("штырь: 0 <= h1 < h2: %s" % it)
        r = float(it.get("r", 0.5))
        bx.append((it["x"] - r, it["x"] + r, it["y"] - r, it["y"] + r))
        zmax = max(zmax, zt + float(it["h2"]))
    for it in Q["vstrips"]:
        if float(it.get("h1", 0)) < 0 or float(it["h2"]) <= float(it.get("h1", 0)):
            raise ValueError("полоса: 0 <= h1 < h2: %s" % it)
        (x1, y1), (x2, y2) = it["p1"], it["p2"]
        bx.append((min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)))
        zmax = max(zmax, zt + float(it["h2"]))
    if Q["feed"] in ("pin", "coax", "coax_tem") and Q["hf"] > 0:
        zmax = max(zmax, zt + Q["hf"])
    if Q["feed"] in ("pin", "coax") and Q["hf"] <= Q["t_cu"] + Q["g_port"] + 0.05:
        raise ValueError("feed pin/coax: hf должна быть больше t_cu + g_port")
    if Q["feed"] == "gap":
        g = Q["gap"]
        if not (isinstance(g, (list, tuple)) and len(g) == 2 and len(g[0]) == 3 and len(g[1]) == 3):
            raise ValueError("feed gap: gap = [[x1, y1, h1], [x2, y2, h2]]")
    if Q["feed"] == "coax_tem" and not (Q["r_ci"] < Q["r_cd"] < Q["r_co"]):
        raise ValueError("коаксиал: r_ci < r_cd < r_co")
    if Q["cable"] or Q["feed"] == "coax_tem":
        xc, yc = (Q["xf"], Q["yf"]) if Q["feed"] == "coax_tem" else (Q["x_cab"], Q["y_cab"])
        if Q["cube"]:
            if not Q["hollow"]:
                raise ValueError("кабель требует полого куба (hollow = 1)")
            if math.hypot(xc, yc) + Q["r_co"] > Q["d_h"] / 2 - 0.3:
                raise ValueError("кабель не проходит в отверстие d_h с зазором 0,3 мм")
            if Q["L_cab"] < Q["t_w"] + 1 or Q["L_cab"] + Q["cb_t"] + 1 > Q["a_cube"] - Q["t_w"]:
                raise ValueError("L_cab: плата управления должна быть внутри куба")
            if Q["cb"]:
                Ai = A - Q["t_w"] - 0.5
                if abs(Q["cb_x"]) + Q["cb_L"] / 2 > Ai or abs(Q["cb_y"]) + Q["cb_W"] / 2 > Ai:
                    raise ValueError("плата управления касается стенок куба")
        if Q["cb"] and (abs(xc - Q["cb_x"]) > Q["cb_L"] / 2 - Q["r_co"] or abs(yc - Q["cb_y"]) > Q["cb_W"] / 2 - Q["r_co"]):
            raise ValueError("низ кабеля не попадает на плату управления")
    if bx:
        b = np.array(bx, float)
        fp = [float(b[:, 0].min()), float(b[:, 1].max()), float(b[:, 2].min()), float(b[:, 3].max())]
        if Q["cube"] and (fp[0] < -A - 1e-6 or fp[1] > A + 1e-6 or fp[2] < -A - 1e-6 or fp[3] > A + 1e-6):
            warn.append("металл антенны выходит за верхнюю грань куба: x %.1f..%.1f, y %.1f..%.1f" % tuple(fp))
    else:
        fp = None
    geo = dict(z_top=zt, h_ant=zmax, footprint=fp)
    return Q, mesh, ffl, warn, geo


# ------------------------------------------------------------------ построение
def ff_name(f):
    return "ff%d" % int(round(f * 1000))


def build(prj, Q, mesh, ffl):
    H = prj.model3d.add_to_history
    zt = ztop(Q)
    tcu = Q["t_cu"]
    A = Q["a_cube"] / 2.0
    dmat, k = {}, 0
    for it in Q["slabs"]:
        key = (float(it.get("eps", Q["eps"])), float(it.get("tand", Q["tand"])))
        if key not in dmat.values():
            k += 1
            dmat["Diel%d" % k] = key
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    H("materials", _mat_code(Q, dmat))
    if Q["cube"]:
        cm = "PEC" if str(Q["cube_mat"]).upper() == "PEC" else "Al"
        s = _brick("Cube", "cube", cm, -A, A, -A, A, -Q["a_cube"], 0.0)
        if Q["hollow"]:
            Ai = A - Q["t_w"]
            s += _brick("Cav", "cube", cm, -Ai, Ai, -Ai, Ai, -Q["a_cube"] + Q["t_w"], -Q["t_w"])
            s += 'Solid.Subtract "cube:Cube", "cube:Cav"\n'
        if Q["d_h"] > 0:
            s += _cyl("Hole", "cube", cm, 0.0, 0.0, Q["d_h"] / 2, -Q["t_w"] - 0.01, 0.01)
            s += 'Solid.Subtract "cube:Cube", "cube:Hole"\n'
        H("cube", s)
    if Q["board"]:
        s = _brick("Sub", "board", "FR4", Q["xp"] - Q["Lp"] / 2, Q["xp"] + Q["Lp"] / 2,
                   Q["yp"] - Q["Wp"] / 2, Q["yp"] + Q["Wp"] / 2, Q["g_air"], zt)
        if Q["cable"] or Q["feed"] == "coax_tem":
            xc, yc = (Q["xf"], Q["yf"]) if Q["feed"] == "coax_tem" else (Q["x_cab"], Q["y_cab"])
            s += _cyl("BHole", "board", "FR4", xc, yc, Q["r_co"], Q["g_air"] - 0.01, zt + 0.01)
            s += 'Solid.Subtract "board:Sub", "board:BHole"\n'
        H("board", s)
    cu_groups = []
    if Q["cu"]:
        s, cu_groups = _groups(Q["cu"], "cu", lambda it: (zt, zt + tcu), "gnd", "Cu")
        H("copper", s)
    if Q["sheets"]:
        s, _ = _groups(Q["sheets"], "sh",
                       lambda it: (zt + float(it.get("h", 0)), zt + float(it.get("h", 0)) + float(it.get("t", tcu))),
                       "s", "Cu")
        H("sheets", s)
    if Q["slabs"]:
        s = ""
        for k, it in enumerate(Q["slabs"]):
            key = (float(it.get("eps", Q["eps"])), float(it.get("tand", Q["tand"])))
            mn = [n for n, v in dmat.items() if v == key][0]
            z1 = zt + float(it["h"])
            c, _ = _shape(it, "D%d" % k, "slab", mn, z1, z1 + float(it["t"]))
            s += c
        H("slabs", s)
    if Q["pins"]:
        s = ""
        for k, it in enumerate(Q["pins"]):
            s += _cyl("Pin%d" % k, "pin", it.get("mat", "PEC"), it["x"], it["y"], float(it.get("r", 0.5)),
                      zt + float(it.get("h1", 0)), zt + float(it["h2"]) + T_OV)
        H("pins", s)
    if Q["vstrips"]:
        s = ""
        for k, it in enumerate(Q["vstrips"]):
            q = _seg_rect(tuple(it["p1"]), tuple(it["p2"]), float(it.get("t", 0.5)), 0.0, 0.0)
            z1, z2 = zt + float(it.get("h1", 0)), zt + float(it["h2"]) + T_OV
            (x1, y1), (x2, y2) = it["p1"], it["p2"]
            if abs(x1 - x2) < 1e-9 or abs(y1 - y2) < 1e-9:
                xs, ys = [p[0] for p in q], [p[1] for p in q]
                s += _brick("VS%d" % k, "pin", it.get("mat", "PEC"), min(xs), max(xs), min(ys), max(ys), z1, z2)
            else:
                s += _ext("VS%d" % k, "pin", it.get("mat", "PEC"), q, z1, z2)
        H("vstrips", s)
    if Q["xb"]:
        H("xbodies", _xbodies(Q))
    # питание
    xf, yf = Q["xf"], Q["yf"]
    zb = -Q["L_cab"]
    if Q["feed"] in ("pin", "coax"):
        zp = zt + tcu
        H("feed pin", _cyl("FeedPin", "feed", "PEC", xf, yf, Q["r_f"], zp + Q["g_port"], zt + Q["hf"] + T_OV))
        p1, p2 = (xf, yf, zp), (xf, yf, zp + Q["g_port"])
    elif Q["feed"] == "gap":
        (x1, y1, h1), (x2, y2, h2) = Q["gap"]
        p1, p2 = (x1, y1, zt + h1), (x2, y2, zt + h2)
    if Q["cable"]:
        # экран кабеля: сплошной PEC-цилиндр r_co от низа меди платы до платы управления (внутренняя линия 50 Ом
        # на |S11| не влияет и заменена портом у платы антенны, как в pin)
        H("cable shield", _cyl("Shield", "feed", "PEC", Q["x_cab"], Q["y_cab"], Q["r_co"], zb, zt))
    if Q["feed"] == "coax_tem":
        ztp = zt + tcu if Q["hf"] <= tcu else zt + Q["hf"] + T_OV
        s = _cyl("Braid", "feed", "PEC", xf, yf, Q["r_co"], zb, zt, ri=Q["r_cd"])
        s += _cyl("Diel", "feed", "PTFE", xf, yf, Q["r_cd"], zb, zt + tcu)
        s += _cyl("Core", "feed", "PEC", xf, yf, Q["r_ci"], zb + Q["g_pin"], ztp)
        s += 'Solid.Insert "feed:Diel", "feed:Core"\n'
        if Q["cu"]:
            g = _san(Q["feed_gnd"])
            if g not in cu_groups:
                raise ValueError("feed_gnd: нет группы меди %s" % g)
            s += _cyl("AP", "cu", "Cu", xf, yf, Q["r_ap"] or Q["r_cd"], zt - 0.01, zt + tcu + 0.01)
            s += 'Solid.Subtract "cu:%s", "cu:AP"\n' % g
        H("feed coax", s)
        zq_ = zb + Q["g_pin"] + 0.5
        p1, p2 = (xf + Q["r_ci"], yf, zq_), (xf + Q["r_cd"], yf, zq_)
    if (Q["cable"] or Q["feed"] == "coax_tem") and Q["cb"]:
        s = _brick("CbCu", "cb", "Cu", Q["cb_x"] - Q["cb_L"] / 2, Q["cb_x"] + Q["cb_L"] / 2,
                   Q["cb_y"] - Q["cb_W"] / 2, Q["cb_y"] + Q["cb_W"] / 2, zb - Q["cb_tcu"], zb)
        if Q["board_lossy"]:
            s += _brick("CbFR4", "cb", "FR4", Q["cb_x"] - Q["cb_L"] / 2, Q["cb_x"] + Q["cb_L"] / 2,
                        Q["cb_y"] - Q["cb_W"] / 2, Q["cb_y"] + Q["cb_W"] / 2, zb - Q["cb_tcu"] - Q["cb_t"], zb - Q["cb_tcu"])
            if Q["cb_bot"]:
                s += _brick("CbCuB", "cb", "Cu", Q["cb_x"] - Q["cb_L"] / 2, Q["cb_x"] + Q["cb_L"] / 2,
                            Q["cb_y"] - Q["cb_W"] / 2, Q["cb_y"] + Q["cb_W"] / 2,
                            zb - 2 * Q["cb_tcu"] - Q["cb_t"], zb - Q["cb_tcu"] - Q["cb_t"])
        H("control board", s)
    H("port", 'With DiscretePort\n.Reset\n.PortNumber "1"\n.Type "SParameter"\n.Label "feed"\n.Impedance "50"\n'
              '.VoltagePortImpedance "0.0"\n.Voltage "1.0"\n.Current "1.0"\n'
              '.SetP1 "False", "%s", "%s", "%s"\n.SetP2 "False", "%s", "%s", "%s"\n'
              '.InvertDirection "False"\n.LocalCoordinates "False"\n.Monitor "True"\n.Radius "%s"\n'
              '.Wire ""\n.Position "end1"\n.Create\nEnd With' % (tuple(_n(v) for v in p1 + p2) + (_n(Q["port_r"]),)))
    fref = min([Q["fmin"] + 0.5 * (Q["fmax"] - Q["fmin"])] + [f for f in ffl if f >= 0.75])
    H("boundaries", 'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n'
                    '.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\n'
                    '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\n'
                    '.MinimumDistanceType "Fraction"\n.MinimumDistanceReferenceFrequencyType "User"\n'
                    '.FrequencyForMinimumDistance "%s"\nEnd With' % _n(fref))
    H("frequency", 'Solver.FrequencyRange "%s", "%s"' % (_n(Q["fmin"]), _n(Q["fmax"])))
    if ffl:
        H("farfield monitors", "".join(
            'With Monitor\n.Reset\n.Name "%s"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%s"\n'
            '.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With\n' % (ff_name(f), _n(f)) for f in ffl))
    H("mesh", 'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\n'
              'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%\n'
              '.Set "StepsPerWaveNear", "' + str(mesh["nwl"]) + '"\n.Set "StepsPerWaveFar", "' + str(mesh["nwl"]) + '"\n'
              '.Set "WavelengthRefinementSameAsNear", "1"\n'
              '.Set "StepsPerBoxNear", "' + str(mesh["nbox"]) + '"\n.Set "StepsPerBoxFar", "1"\n'
              '.Set "RatioLimitGeometry", "' + str(mesh["ratio"]) + '"\n.Set "EquilibrateOn", "1"\n'
              '.Set "Equilibrate", "' + _n(Q["equil"]) + '"\nEnd With')
    s = ('ChangeSolverType "HF Time Domain"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
         '.StimulationPort "1"\n.StimulationMode "1"\n.SteadyStateLimit "%s"\n.MeshAdaption "False"\n'
         '.AutoNormImpedance "True"\n.NormingImpedance "50"\n.CalculateModesOnly "False"\n.SParaSymmetry "False"\n'
         '.StoreTDResultsInCache "False"\n.FullDeembedding "False"\n' % _n(Q["ss"]))
    if Q["npw"]:
        s += '.NumberOfPulseWidths "%d"\n' % int(Q["npw"])
    if Q["arfilter"]:
        s += '.UseArfilter "True"\n.ArMaxEnergyDeviation "0.1"\n.ArPulseSkip "1"\n'
    H("solver", s + 'End With')
    H("acceleration", 'With Solver\n.HardwareAcceleration "%s"\n.MaximumNumberOfGPUs "1"\nEnd With'
      % ("True" if Q["gpu"] else "False"))


def _xbodies(Q):
    """Тела в абсолютных координатах (z = 0 верх куба). Элемент: {"brick": [x1, x2, y1, y2, z1, z2]},
    {"cyl": [xc, yc, r, ri, z1, z2]} или {"ext": [[x, y], ...], "z": [z1, z2]}; "mat": "PEC", "Al", "Cu", "FR4"
    или {"eps": e, "tand": t} (диэлектрик); "g": группа (тела группы объединяются); "cut": 1 вычесть из группы.
    Касание с кубом и антенной не проверяется: гальваника задаётся геометрией."""
    code, G, order, dmat = "", {}, [], {}
    for it in Q["xb"]:
        g = _san(it.get("g", "xb%d" % len(order)))
        if g not in G:
            G[g] = dict(add=[], cut=[])
            order.append(g)
        G[g]["cut" if it.get("cut") else "add"].append(it)
    nl = chr(10)
    for g in order:
        adds, cuts = G[g]["add"], G[g]["cut"]
        if not adds:
            raise ValueError("xb: группа %s только из вырезов" % g)
        m = adds[0].get("mat", "PEC")
        if isinstance(m, dict):
            key = (float(m.get("eps", 1.0)), float(m.get("tand", 0.0)))
            mn = "XD_%d_%d" % (int(round(key[0] * 1000)), int(round(key[1] * 1e5)))
            if mn not in dmat:
                dmat[mn] = key
                code += nl.join(['With Material', '.Reset', '.Name "%s"' % mn, '.Type "Normal"',
                                 '.Epsilon "%s"' % _n(key[0]), '.Mue "1"', '.TanD "%s"' % _n(key[1]),
                                 '.TanDFreq "1.0"', '.TanDGiven "True"', '.TanDModel "ConstTanD"',
                                 '.Colour "0.6", "0.6", "0.9"', '.Create', 'End With']) + nl
            m = mn
        names = []
        for k, it in enumerate(adds + cuts):
            nm = "%s_%d" % (g, k)
            if "brick" in it:
                x1, x2, y1, y2, z1, z2 = [float(v) for v in it["brick"]]
                code += _brick(nm, "xb", m, x1, x2, y1, y2, min(z1, z2), max(z1, z2))
            elif "cyl" in it:
                xc, yc, r, ri, z1, z2 = [float(v) for v in it["cyl"]]
                code += _cyl(nm, "xb", m, xc, yc, r, min(z1, z2), max(z1, z2), ri)
            elif "ext" in it:
                z1, z2 = [float(v) for v in it["z"]]
                code += _ext(nm, "xb", m, _clean(it["ext"]), min(z1, z2), max(z1, z2))
            else:
                raise ValueError("xb: нужен brick, cyl или ext: %s" % it)
            names.append(nm)
        na = len(adds)
        for nm in names[1:na]:
            code += 'Solid.Add "xb:%s", "xb:%s"' % (names[0], nm) + nl
        for nm in names[na:]:
            code += 'Solid.Subtract "xb:%s", "xb:%s"' % (names[0], nm) + nl
    return code


# ------------------------------------------------------------------ расчёт и чтение
def _vba(prj, code, timeout=1800):
    prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=timeout)


def solve(prj, d, timeout=5400):
    t0 = time.time()
    f = Path(d) / "_solver.txt"
    _vba(prj, '  Dim ok As Boolean\n  ok = Solver.Start\n  Dim h As Integer\n  h = FreeFile\n'
              '  Open "%s" For Output As #h\n  Print #h, "ok=" & ok & " cells=" & Mesh.GetNumberOfMeshCells\n'
              '  Close #h' % f, timeout=int(timeout))
    return f.read_text(errors="replace").strip(), time.time() - t0


def mesh_only(prj, d):
    f = Path(d) / "_mesh.txt"
    _vba(prj, '  Mesh.Update\n  Dim h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n'
              '  Print #h, "cells=" & Mesh.GetNumberOfMeshCells\n  Close #h' % f, timeout=1800)
    t = f.read_text(errors="replace")
    mm = re.search(r"cells=(\d+)", t)
    return int(mm.group(1)) if mm else None


def snapshots(prj, d):
    """Снимки модели: сверху, в перспективе и разрез плоскостью x = 0 (вид вдоль x)."""
    out = []
    for view, nm, cut in (("Front", "view_top.png", None), ("Perspective", "view_persp.png", None), ("Right", "view_cut.png", "x")):
        fn = Path(d) / nm
        cp = ('  Plot.CutPlaneNormal "%s"\n  Plot.CutPlaneRatio 0.5\n  Plot.AbovePlaneMode "hide"\n  Plot.ShowCutPlane True\n'
              % cut) if cut else '  Plot.ShowCutPlane False\n'
        try:
            _vba(prj, '  SelectTreeItem "Components"\n  Plot.DrawBox False\n  Plot.WireFrame False\n%s'
                      '  Plot.RestoreView "%s"\n  Plot.ZoomToStructure\n  Plot.Update\n  Plot.ExportImage "%s", 1600, 1100\n'
                      '  Plot.ShowCutPlane False' % (cp, view, fn), 300)
            if fn.exists():
                out.append(nm)
        except Exception:
            pass
    return out


def read_results(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()

    def get(tp):
        it = m3.get_result_item(tp, run_id=max(m3.get_run_ids(tp)))
        return np.array(it.get_xdata(), float), np.array([complex(z) for z in it.get_ydata()])

    f, s11 = get("1D Results\\S-Parameters\\S1,1")
    res = dict(f=f, s11_cst=s11, s11=s11, pk=1.0)
    # CST равномерно масштабирует S11 так, чтобы max|S11| = 1, если «сырые» сигналы порта где-то (обычно 0,5...0,55 ГГц,
    # FR4 с потерями) дают |S11| > 1. Масштаб k находится по мощности, ушедшей в порт: P_out = 0,5 Вт * k * |S11|^2.
    # Возвращаем S11 к сырым сигналам (с ними согласованы мощности и КПД CST); k и сырой максимум - в метрики.
    try:
        fo, po = get("1D Results\\Power\\Excitation [1]\\Power Outgoing all Ports")
        g2 = np.abs(s11) ** 2
        pr = np.interp(f, fo, po.real) / 0.5
        sel = g2 > 0.05
        k = float(np.median(pr[sel] / g2[sel])) if sel.any() else 1.0
        if k > 1.0001:
            res["s11"] = s11 * math.sqrt(k)
        res["pk"] = k
        i = int(np.argmax(pr))
        res["raw_max"] = [float(f[i]), float(pr[i])]
    except Exception:
        pass
    try:
        t, e = get("1D Results\\Energy\\Energy [1]")
        res["energy_db"] = float(e.real[-1])
    except Exception:
        pass
    for k, tp in (("rad", "1D Results\\Efficiencies\\Rad. Efficiency [1]"), ("tot", "1D Results\\Efficiencies\\Tot. Efficiency [1]")):
        try:
            x, y = get(tp)
            res[k] = {"%.3f" % a: float(b.real) for a, b in zip(x, y)}
        except Exception:
            pass
    return res


def parse_log(d, tag):
    p = Path(d) / tag / "Result" / "Model.log"
    out = {}
    if not p.exists():
        return out
    txt = p.read_text(encoding="utf-8", errors="replace")
    out["ss"] = "Steady state energy criterion met" in txt
    if "Maximum number of pulse widths simulated" in txt:
        out["ss"] = False
    for key, pat in (("cells", r"Number of mesh cells:\s*(\d+)"), ("steps", r"Simulated number of time steps:\s*(\d+)"),
                     ("pw", r"Number of calculated pulse widths:\s*([\d.eE+-]+)"),
                     ("solver_s", r"Total solver time:\s*([\d.]+)"), ("exc_ns", r"Excitation duration:\s*([\d.eE+-]+)")):
        mm = re.findall(pat, txt)
        if mm:
            try:
                out[key] = float(mm[-1])
            except ValueError:
                pass
    lines = txt.splitlines()
    warns = []
    for i, ln in enumerate(lines):
        if "*** Warning ***" in ln:
            for j in range(i + 1, min(i + 4, len(lines))):
                w = re.sub(r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\s+", "", lines[j]).strip()
                if w:
                    if w not in warns:
                        warns.append(w[:160])
                    break
    out["warnings"] = warns[:10]
    return out


def ff_grid(dth=5.0, dph=10.0):
    th = np.arange(0.0, 180.0 + 1e-9, dth)
    ph = np.arange(0.0, 360.0 - 1e-9, dph)
    return th, ph


def export_ff(prj, d, ffl, dth=5.0, dph=10.0):
    """Комплексные E_theta, E_phi и реализованный КУ (линейно) на сетке theta x phi (оси проекта: theta от +z, phi от +x)."""
    th, ph = ff_grid(dth, dph)
    pts = [(t, p) for t in th for p in ph]
    out = {}
    for f in ffl:
        add = "\n".join('  FarfieldPlot.AddListEvaluationPoint %g, %g, 0, "spherical", "frequency", %g' % (t, p, f) for t, p in pts)
        fn = Path(d) / ("ff_%s.txt" % ff_name(f))
        hdr = ('  FarfieldPlot.Reset\n  FarfieldPlot.SetAxesType "user"\n  FarfieldPlot.Phistart 1, 0, 0\n'
               '  FarfieldPlot.Thetastart 0, 0, 1\n')
        code = ('  SelectTreeItem "Farfields\\%s [1]"\n' % ff_name(f) + hdr +
                '  FarfieldPlot.SetPlotMode "efield"\n  FarfieldPlot.SetScaleLinear True\n  FarfieldPlot.Plottype "3d"\n'
                '  FarfieldPlot.Plot\n' + add + '\n  FarfieldPlot.CalculateList ""\n'
                '  Dim a, b, c, e, g, i As Long, h As Integer\n'
                '  a = FarfieldPlot.GetList("Spherical linear theta re")\n  b = FarfieldPlot.GetList("Spherical linear theta im")\n'
                '  c = FarfieldPlot.GetList("Spherical linear phi re")\n  e = FarfieldPlot.GetList("Spherical linear phi im")\n'
                + hdr + '  FarfieldPlot.SetPlotMode "realized gain"\n  FarfieldPlot.SetScaleLinear True\n'
                '  FarfieldPlot.Plottype "3d"\n  FarfieldPlot.Plot\n' + add + '\n  FarfieldPlot.CalculateList ""\n'
                '  g = FarfieldPlot.GetList("Spherical abs")\n'
                '  h = FreeFile\n  Open "%s" For Output As #h\n' % fn +
                '  Print #h, "rad=" & FarfieldPlot.GetRadiationEfficiency\n  Print #h, "tot=" & FarfieldPlot.GetTotalEfficiency\n'
                '  For i = 0 To UBound(a)\n    Print #h, a(i) & " " & b(i) & " " & c(i) & " " & e(i) & " " & g(i)\n  Next i\n'
                '  Close #h')
        _vba(prj, code, 1800)
        L = [x.strip() for x in open(fn, errors="replace") if x.strip()]
        rad = float(L[0].split("=")[1].replace(",", "."))
        tot = float(L[1].split("=")[1].replace(",", "."))
        arr = np.array([[float(v.replace(",", ".")) for v in x.split()] for x in L[2:2 + len(pts)]])
        if arr.shape[0] != len(pts):
            raise RuntimeError("дальнее поле %s: %d точек вместо %d" % (ff_name(f), arr.shape[0], len(pts)))
        sh = (len(th), len(ph))
        out[f] = dict(Et=(arr[:, 0] + 1j * arr[:, 1]).reshape(sh), Ep=(arr[:, 2] + 1j * arr[:, 3]).reshape(sh),
                      G=arr[:, 4].reshape(sh), rad=rad, tot=tot)
        try:
            fn.unlink()
        except OSError:
            pass
    return th, ph, out


# ------------------------------------------------------------------ метрики
def _trap(y, x):
    y, x = np.asarray(y, float), np.asarray(x, float)
    return float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(x)))


def _db(x):
    return float(10 * np.log10(max(float(x), 1e-12)))


def ff_metrics(th, ph, F):
    """КУ (реализованный) в зените и наибольший, пояс углов места 0...30° (theta 60...90°), верх/низ, доля E_theta."""
    G, Et, Ep = F["G"], F["Et"], F["Ep"]
    tr = np.radians(th)
    s = np.sin(tr)
    E2 = np.abs(Et) ** 2 + np.abs(Ep) ** 2
    Gm = G.mean(axis=1)
    i_mid = int(np.argmin(np.abs(th - 90)))
    up = _trap(Gm[:i_mid + 1] * s[:i_mid + 1], tr[:i_mid + 1])
    dn = _trap(Gm[i_mid:] * s[i_mid:], tr[i_mid:])
    chk = 0.5 * _trap(Gm * s, tr) / max(F["tot"], 1e-9)            # (1/4pi) интеграл G dOmega / КПД полный, ~1
    belt = (th >= 60 - 1e-9) & (th <= 90 + 1e-9)
    gb = G[belt]
    wb = s[belt][:, None] * np.ones_like(gb)
    rip_rows = [_db(r.max() / max(r.min(), 1e-12)) for r in gb]
    gbm = (gb * wb).sum(axis=0) / wb.sum(axis=0)
    e2b = E2[belt]
    vp = float((np.abs(Et[belt]) ** 2 * wb).sum() / max((e2b * wb).sum(), 1e-30))
    imax = np.unravel_index(int(np.argmax(G)), G.shape)
    return dict(gz=_db(G[0].mean()), gn=_db(G[-1].mean()), gmax=_db(G.max()), gmax_dir=[float(th[imax[0]]), float(ph[imax[1]])],
                belt_mean=_db((gb * wb).sum() / wb.sum()), belt_min=_db(gb.min()), ripple=float(max(rip_rows)),
                ripple_mean=_db(gbm.max() / max(gbm.min(), 1e-12)), updown=_db(up / max(dn, 1e-12)), vpol=vp, chk=float(chk),
                rad=F["rad"], tot=F["tot"])


def zq_curves(f, s11, Q):
    """Z на зажимах антенны (для coax - пересчёт через кабель к плате) и Q по Yaghjian-Best."""
    Zp = 50.0 * (1 + s11) / (1 - s11)
    if Q["feed"] == "coax_tem":
        zt = ztop(Q)
        L = (zt + Q["t_cu"]) - (-Q["L_cab"] + Q["g_pin"] + 0.5)
        beta = 2 * np.pi * f * 1e9 * math.sqrt(Q["eps_cab"]) / C0
        g = s11 * np.exp(2j * beta * L * 1e-3)
        Z = 50.0 * (1 + g) / (1 - g)
    else:
        Z = Zp
    w = 2 * np.pi * f * 1e9
    R, X = Z.real, Z.imag
    dR, dX = np.gradient(R, w), np.gradient(X, w)
    with np.errstate(divide="ignore", invalid="ignore"):
        q = w * np.sqrt(dR ** 2 + (dX + np.abs(X) / w) ** 2) / (2 * R)
    q = np.where(R > 1e-6, q, np.inf)
    return Zp, Z, q


def _band(f, k, fc, thr):
    i0 = int(np.argmin(np.abs(f - fc)))
    if k[i0] > thr:
        return None
    lo = hi = i0
    while lo > 0 and k[lo - 1] <= thr:
        lo -= 1
    while hi < len(f) - 1 and k[hi + 1] <= thr:
        hi += 1
    return [round(float(f[lo]), 4), round(float(f[hi]), 4)]


def s_metrics(f, s11, Q):
    g = np.abs(s11)
    k = (1 + g) / (1 - np.minimum(g, 0.9999))
    Zp, Z, q = zq_curves(f, s11, Q)
    m = dict(K={}, Kedge={}, Kc={}, fmin={}, Kmin={}, band15={}, band20={}, Z={}, Zp={}, Q={}, Klim={})
    for b, (a, c) in BANDS.items():
        sel = (f >= a - 1e-9) & (f <= c + 1e-9)
        ke = np.interp([a, c], f, k)
        m["K"][b] = float(max(k[sel].max(), ke.max()))
        m["Kedge"]["%.3f" % a], m["Kedge"]["%.3f" % c] = float(ke[0]), float(ke[1])
        fc = FC[b]
        m["Kc"]["%.3f" % fc] = float(np.interp(fc, f, k))
        wdw = (f > a - 0.25) & (f < c + 0.25)
        i = int(np.argmin(np.where(wdw, k, np.inf)))
        m["fmin"][b], m["Kmin"][b] = float(f[i]), float(k[i])
        m["band15"][b], m["band20"][b] = _band(f, k, fc, 1.5), _band(f, k, fc, 2.0)
        zc = complex(np.interp(fc, f, Z.real) + 1j * np.interp(fc, f, Z.imag))
        zpc = complex(np.interp(fc, f, Zp.real) + 1j * np.interp(fc, f, Zp.imag))
        m["Z"][b] = [round(zc.real, 2), round(zc.imag, 2)]
        m["Zp"][b] = [round(zpc.real, 2), round(zpc.imag, 2)]
        qc = float(np.interp(fc, f, np.where(np.isfinite(q), q, 1e6)))
        m["Q"][b] = qc
        w = fbw(b)
        m["Klim"][b] = dict(single=k_single(qc, w), bf=k_bf(qc, w))
    # пики R и резонансы (X = 0) в 0,6...2,4 ГГц
    R, X = Z.real, Z.imag
    sel = np.where((f >= 0.6) & (f <= 2.4))[0]
    pk = [i for i in sel[1:-1] if R[i] > R[i - 1] and R[i] >= R[i + 1]]
    pk = sorted(pk, key=lambda i: -R[i])
    keep = []
    for i in pk:
        if all(abs(f[i] - f[j]) > 0.05 for j in keep):
            keep.append(i)
        if len(keep) >= 6:
            break
    def q_fwhm(i):
        """Добротность пика R по ширине на половине высоты: f0 / (f2 - f1); None, если половина не найдена."""
        h = 0.5 * R[i]
        j = i
        while j > 0 and R[j] > h:
            j -= 1
        k_ = i
        while k_ < len(R) - 1 and R[k_] > h:
            k_ += 1
        if R[j] > h or R[k_] > h:
            return None
        f1 = f[j] + (h - R[j]) / (R[j + 1] - R[j]) * (f[j + 1] - f[j])
        f2 = f[k_ - 1] + (R[k_ - 1] - h) / (R[k_ - 1] - R[k_]) * (f[k_] - f[k_ - 1])
        return round(float(f[i] / max(f2 - f1, 1e-9)), 2)
    m["Rpk"] = [[round(float(f[i]), 4), round(float(R[i]), 2), round(float(X[i]), 2), round(float(q[i]), 2), q_fwhm(i)]
                for i in sorted(keep)]
    res = []
    for i in sel[:-1]:
        if X[i] == 0 or X[i] * X[i + 1] < 0:
            t = X[i] / (X[i] - X[i + 1]) if X[i] != X[i + 1] else 0.0
            fr = f[i] + t * (f[i + 1] - f[i])
            res.append([round(float(fr), 4), round(float(R[i] + t * (R[i + 1] - R[i])), 2),
                        round(float(q[i] + t * (q[i + 1] - q[i])), 2) if np.isfinite(q[i]) and np.isfinite(q[i + 1]) else None,
                        "посл" if X[i + 1] > X[i] else "пар"])
    m["res"] = res[:12]
    return m, k, Zp, Z, q


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (np.floating, float)):
        v = float(o)
        return v if math.isfinite(v) else None
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.ndarray):
        return _jsonable(o.tolist())
    return o


def _write_json(path, obj):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(_jsonable(obj), ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, path)


# ------------------------------------------------------------------ один вариант
def run(de, P, tag, log=print):
    if not re.fullmatch(r"[A-Za-z0-9_.\-]+", tag):
        raise ValueError("тег только из латиницы, цифр, _ . -")
    t0 = time.time()
    Q, mesh, ffl, warn, geo = prepare(P)
    d = RUNS / tag
    if d.exists():
        shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True, exist_ok=True)
    path = d / (tag + ".cst")
    prj = de.new_mws()
    ok = False
    try:
        prj.save(str(path), allow_overwrite=True)
        build(prj, Q, mesh, ffl)
        prj.save()
        base = dict(tag=tag, params=Q, mesh=mesh, ff_freqs=ffl, warn=warn, **geo)
        if Q["dry"]:
            cells = mesh_only(prj, d)
            prj.save()
            m = dict(base, dry=True, cells=cells, pics=snapshots(prj, d), t_total=(time.time() - t0) / 60)
            _write_json(d / "metrics.json", m)
            ok = True
            return m
        log("  %s: решатель, сетка %s" % (tag, "/".join(str(mesh[k]) for k in ("nwl", "nbox", "ratio"))))
        st, dt = solve(prj, d, Q["timeout"])
        prj.save()
        if "ok=True" not in st:
            raise RuntimeError("решатель: " + st)
        lg = parse_log(d, tag)
        res = read_results(path)
        f, s11 = res["f"], res["s11"]
        m = dict(base, solver=st, t_min=dt / 60, log=lg, energy_db=res.get("energy_db"), pk=res.get("pk"),
                 raw_max=res.get("raw_max"))
        sb = (f >= 0.8) & (f <= 2.0)
        m["s2max"] = float((np.abs(s11[sb]) ** 2).max()) if sb.any() else None
        if m["s2max"] and m["s2max"] > 1.002:
            m["warn"] = m["warn"] + ["|S11|^2 > 1 в 0,8...2 ГГц (%.4f): недостаточная длительность или сетка" % m["s2max"]]
        mm = re.search(r"cells=(\d+)", st)
        m["cells"] = int(mm.group(1)) if mm else lg.get("cells")
        sm, k, Zp, Z, q = s_metrics(f, s11, Q)
        m.update(sm)
        if Q["feed"] == "coax_tem":
            m["Zcab"] = 60.0 / math.sqrt(Q["eps_cab"]) * math.log(Q["r_cd"] / Q["r_ci"])
        np.savez(d / "s11.npz", f=f, s11=s11, s11_cst=res["s11_cst"], Z=Z, Zp=Zp, Q=q, K=k)
        if ffl:
            try:
                th, ph, F = export_ff(prj, d, ffl, Q["ff_dth"], Q["ff_dph"])
                m["ff"] = {"%.3f" % fr: ff_metrics(th, ph, F[fr]) for fr in ffl}
                m["eff"] = {"%.3f" % fr: [F[fr]["rad"], F[fr]["tot"]] for fr in ffl}
                np.savez(d / "ff.npz", th=th, ph=ph, freqs=np.array(ffl),
                         Et=np.array([F[fr]["Et"] for fr in ffl]), Ep=np.array([F[fr]["Ep"] for fr in ffl]),
                         G=np.array([F[fr]["G"] for fr in ffl]), rad=np.array([F[fr]["rad"] for fr in ffl]),
                         tot=np.array([F[fr]["tot"] for fr in ffl]))
            except Exception as e:                       # S-параметры не теряем из-за сбоя выгрузки ДН
                m["ff_err"] = repr(e)[:500]
                m["eff"] = {k: [v, res.get("tot", {}).get(k)] for k, v in res.get("rad", {}).items()}
                log("  %s: дальнее поле не выгружено: %s" % (tag, repr(e)[:200]))
        if Q["pics"]:
            m["pics"] = snapshots(prj, d)
        m["t_total"] = (time.time() - t0) / 60
        _write_json(d / "metrics.json", m)
        ok = True
        return m
    finally:
        try:
            prj.close()
        except Exception:
            pass
        if ok and not Q["keep"]:
            shutil.rmtree(d / tag, ignore_errors=True)
            try:
                path.unlink()
            except OSError:
                pass


# ------------------------------------------------------------------ строка журнала
def _c(v, nd=2):
    if v is None:
        return "-"
    try:
        v = float(v)
    except (TypeError, ValueError):
        return str(v)
    if not math.isfinite(v):
        return "-"
    return ("%.*f" % (nd, v)).replace(".", ",")


def _rng(b, nd=3):
    return "нет" if not b else "%s-%s" % (_c(b[0], nd), _c(b[1], nd))


def _z(z):
    return "-" if not z else "%s%sj%s" % (_c(z[0], 0), "+" if z[1] >= 0 else "-", _c(abs(z[1]), 0))


def line(m):
    if m.get("dry"):
        return "%s | только построение: %s млн ячеек, высота %s мм над кубом%s" % (
            m["tag"], _c((m.get("cells") or 0) / 1e6, 2), _c(m.get("h_ant"), 1),
            ("; " + "; ".join(m["warn"])) if m.get("warn") else "")
    s = [m["tag"]]
    for b, (a, c) in BANDS.items():
        e = m["Kedge"]
        s.append("%s K<=%s (края %s/%s, мин %s на %s)" % (b, _c(m["K"][b]), _c(e["%.3f" % a]), _c(e["%.3f" % c]),
                                                       _c(m["Kmin"][b]), _c(m["fmin"][b], 3)))
    s.append("K<=1,5 %s / %s" % (_rng(m["band15"]["B8"]), _rng(m["band15"]["B3"])))
    s.append("K<=2 %s / %s" % (_rng(m["band20"]["B8"]), _rng(m["band20"]["B3"])))
    s.append("Z %s / %s Ом, Q %s / %s" % (_z(m["Z"]["B8"]), _z(m["Z"]["B3"]), _c(m["Q"]["B8"], 1), _c(m["Q"]["B3"], 1)))
    if m.get("ff"):
        def rng_eff(i, band):
            v = [m["eff"][k][i] for k in m["eff"] if BANDS[band][0] - 1e-6 <= float(k) <= BANDS[band][1] + 1e-6]
            return "-" if not v else "%d-%d" % (round(100 * min(v)), round(100 * max(v)))
        s.append("КПД изл %s/%s %%, полн %s/%s %%" % (rng_eff(0, "B8"), rng_eff(0, "B3"), rng_eff(1, "B8"), rng_eff(1, "B3")))

        def pick(b):
            k = "%.3f" % FC[b]
            if k in m["ff"]:
                return m["ff"][k]
            ks = [x for x in m["ff"] if BANDS[b][0] - 1e-6 <= float(x) <= BANDS[b][1] + 1e-6]
            return m["ff"][ks[len(ks) // 2]] if ks else None
        a8, a3 = pick("B8"), pick("B3")
        g = lambda a, k, nd=1: _c(a[k], nd) if a else "-"
        s.append("G зенит %s/%s дБи, пояс 0-30°: ср %s/%s дБи, нер %s/%s дБ, верх/низ %s/%s дБ" % (
            g(a8, "gz"), g(a3, "gz"), g(a8, "belt_mean"), g(a3, "belt_mean"), g(a8, "ripple"), g(a3, "ripple"),
            g(a8, "updown"), g(a3, "updown")))
    lg = m.get("log") or {}
    s.append("%s млн яч, %s мин%s%s" % (_c((m.get("cells") or 0) / 1e6, 2), _c(m.get("t_min"), 1),
                                      "" if lg.get("ss", True) else ", НЕ УСТАНОВИЛОСЬ (%s дБ)" % _c(m.get("energy_db"), 0),
                                      ", S11 CST x1/%s" % _c(math.sqrt(m["pk"]), 4) if (m.get("pk") or 1) > 1.002 else ""))
    if m.get("warn"):
        s.append("; ".join(m["warn"]))
    return " | ".join(s)


# ------------------------------------------------------------------ очередь и результаты
def enqueue(lst, jobs, lock_wait=120.0):
    """Дописать варианты [[тег, P], ...] в список очереди (q.json или qopt.json) под замком <имя>.lock.
    Теги, уже стоящие в списке, пропускаются. Возвращает список добавленных тегов."""
    lp = Path(lst) if os.path.isabs(str(lst)) else ROOT / lst
    lock = lp.with_suffix(".lock")
    for tag, P in jobs:
        if not re.fullmatch(r"[A-Za-z0-9_.\-]+", tag):
            raise ValueError("тег %r: только латиница, цифры, _ . -" % tag)
        prepare(P)                                           # ошибки параметров - сразу, до постановки
    t0 = time.time()
    while True:
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.time() - t0 > lock_wait:
                raise TimeoutError("замок %s занят дольше %g с" % (lock, lock_wait))
            time.sleep(0.5)
    try:
        cur = json.load(open(lp, encoding="utf-8")) if lp.exists() else []
        have = {t for t, _ in cur}
        add = [[t, p] for t, p in jobs if t not in have]
        cur += add
        tmp = lp.with_name(lp.name + ".tmp%d" % os.getpid())
        tmp.write_text(json.dumps(cur, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp, lp)
        return [t for t, _ in add]
    finally:
        os.close(fd)
        try:
            os.remove(lock)
        except OSError:
            pass


def load(tag):
    d = RUNS / tag
    if (d / "metrics.json").exists():
        return json.load(open(d / "metrics.json", encoding="utf-8"))
    if (d / "error.txt").exists():
        return {"tag": tag, "error": (d / "error.txt").read_text(encoding="utf-8", errors="replace")}
    return None


def wait(tags, timeout=530.0, poll=10.0):
    """Ждать результатов (не дольше timeout с). Возвращает {тег: метрики или {"error": ...}} для готовых."""
    t0 = time.time()
    res = {}
    while True:
        for t in tags:
            if t not in res:
                try:
                    r = load(t)
                except Exception:
                    r = None
                if r is not None:
                    res[t] = r
        if len(res) == len(tags) or time.time() - t0 > timeout:
            return res
        time.sleep(poll)


def remetric(tag):
    """Пересчитать метрики по S11 из сохранённого проекта (после правки обработки), ДН и КПД не трогаются."""
    d = RUNS / tag
    m = load(tag)
    Q = m["params"]
    res = read_results(d / (tag + ".cst"))
    f, s11 = res["f"], res["s11"]
    sm, k, Zp, Z, q = s_metrics(f, s11, Q)
    m.update(sm)
    m.update(pk=res.get("pk"), raw_max=res.get("raw_max"))
    sb = (f >= 0.8) & (f <= 2.0)
    m["s2max"] = float((np.abs(s11[sb]) ** 2).max())
    np.savez(d / "s11.npz", f=f, s11=s11, s11_cst=res["s11_cst"], Z=Z, Zp=Zp, Q=q, K=k)
    _write_json(d / "metrics.json", m)
    return m


def zq(tag):
    """Кривые варианта: f (ГГц), Z на зажимах антенны, Q (Yaghjian-Best), K_стU."""
    z = np.load(RUNS / tag / "s11.npz")
    return z["f"], z["Z"], z["Q"], z["K"]
