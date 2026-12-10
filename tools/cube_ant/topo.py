# -*- coding: utf-8 -*-
"""Рисунок топологии плат варианта антенны на кубе (по параметрам, без CST):
нижняя плата на грани, верхние платы по высотам, вид сбоку, K_стU(f) и итоги расчёта.
  python topo.py тег [тег ...] [--out папка] [--title "подпись"] [--zoom auto|мм] [--zoomc x,y]
Параметры берутся из runs/<тег>/metrics.json (params) или, если вариант ещё не посчитан, из q.json/qopt.json
(с умолчаниями cubelib.DEFAULT). Рисунок: topo/<тег>.png (и runs/<тег>/topo.png, если папка есть). Только чтение.
Штыри: залитые точки приходят снизу к меди этого слоя, полые кружки уходят от него вверх (штыри между ярусами);
красное кольцо: штырь питания проходит слой насквозь, не касаясь меди.
--zoom добавляет ряд увеличенных видов середины (±мм, auto: по мелким деталям у центра) с истинными диаметрами
штырей на более мелком растре; без --zoom рисунок прежний. --zoomc x,y сдвигает окно увеличения в точку (x; y)
(например, на ловушку в щели), по умолчанию окно в центре.
Штырь, продолжающий штырь питания выше его вершины в той же точке (ввод из двух частей через ёмкость в плате),
рисуется красным, как питание. Если K_стU в полосах больше 10, шкала K_стU растягивается до 100."""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.path import Path as MPath             # noqa: E402
from matplotlib.patches import Rectangle, Circle      # noqa: E402
from matplotlib.gridspec import GridSpec              # noqa: E402

ROOT = Path(r"C:\WORK\cube_ant")
sys.path.insert(0, str(ROOT))
try:
    import cubelib as L                                # только DEFAULT, CST не запускается
    DEFAULT = dict(L.DEFAULT)
except Exception:                                      # pragma: no cover
    DEFAULT = {}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
CU = np.array([0.85, 0.52, 0.17])        # медь
FR4 = np.array([0.80, 0.91, 0.76])       # стеклотекстолит
FACE = np.array([0.86, 0.86, 0.89])      # грань куба
WHITE = np.array([1.0, 1.0, 1.0])
H = 0.1                                   # шаг растра, мм
XS = np.arange(-76.0, 76.0 + H / 2, H)
X, Y = np.meshgrid(XS, XS)
EXT = [XS[0], XS[-1], XS[0], XS[-1]]


def cm(v, nd=1):
    """Число с десятичной запятой."""
    try:
        return (("%." + str(nd) + "f") % float(v)).replace(".", ",")
    except (TypeError, ValueError):
        return "?"


def comma_fmt(x, pos=None):
    s = ("%g" % x)
    return s.replace(".", ",")


# ------------------------------------------------------------------ параметры
def load_params(tag):
    d = ROOT / "runs" / tag
    m = None
    if (d / "metrics.json").exists():
        m = json.load(open(d / "metrics.json", encoding="utf-8"))
        P = dict(DEFAULT)
        P.update(m.get("params") or {})
        return P, m
    for name in ("q.json", "qopt.json"):
        p = ROOT / name
        if p.exists():
            for t, PP in json.load(open(p, encoding="utf-8")):
                if t == tag:
                    P = dict(DEFAULT)
                    P.update(PP)
                    return P, None
    raise SystemExit("нет варианта %s ни в runs, ни в очередях" % tag)


# ------------------------------------------------------------------ растр примитивов
def _seg(a, b, w, ea, eb, GX=None, GY=None):
    X_ = X if GX is None else GX
    Y_ = Y if GY is None else GY
    ax, ay = a
    bx, by = b
    Ls = float(np.hypot(bx - ax, by - ay))
    if Ls < 1e-9:
        return np.zeros_like(X_, bool)
    ux, uy = (bx - ax) / Ls, (by - ay) / Ls
    pad = w + max(ea, eb) + 1
    sel = (X_ >= min(ax, bx) - pad) & (X_ <= max(ax, bx) + pad) & (Y_ >= min(ay, by) - pad) & (Y_ <= max(ay, by) + pad)
    px, py = X_[sel] - ax, Y_[sel] - ay
    t = px * ux + py * uy
    n = -px * uy + py * ux
    m = np.zeros_like(X_, bool)
    m[sel] = (t >= -ea - 1e-9) & (t <= Ls + eb + 1e-9) & (np.abs(n) <= w / 2 + 1e-9)
    return m


def mask(it, GX=None, GY=None):
    """Маска примитива на растре (по умолчанию общий растр X, Y с шагом H)."""
    X_ = X if GX is None else GX
    Y_ = Y if GY is None else GY
    if "rect" in it:
        x1, x2, y1, y2 = [float(v) for v in it["rect"]]
        return (X_ >= min(x1, x2) - 1e-9) & (X_ <= max(x1, x2) + 1e-9) & (Y_ >= min(y1, y2) - 1e-9) & (Y_ <= max(y1, y2) + 1e-9)
    if "circ" in it:
        c = [float(v) for v in it["circ"]]
        d2 = (X_ - c[0]) ** 2 + (Y_ - c[1]) ** 2
        ri = c[3] if len(c) > 3 else 0.0
        return (d2 <= c[2] ** 2 + 1e-9) & (d2 >= ri ** 2)
    if "poly" in it:
        pts = np.array(it["poly"], float)
        sel = (X_ >= pts[:, 0].min()) & (X_ <= pts[:, 0].max()) & (Y_ >= pts[:, 1].min()) & (Y_ <= pts[:, 1].max())
        m = np.zeros_like(X_, bool)
        m[sel] = MPath(pts).contains_points(np.column_stack([X_[sel], Y_[sel]]), radius=1e-6)
        return m
    if "path" in it:
        pts = [tuple(map(float, p)) for p in it["path"]]
        clean = [pts[0]]
        for p in pts[1:]:
            if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
                clean.append(p)
        w = float(it["w"])
        n = len(clean) - 1
        m = np.zeros_like(X_, bool)
        for k in range(n):
            m |= _seg(clean[k], clean[k + 1], w, w / 2 if k > 0 else 0.0, w / 2 if k < n - 1 else 0.0, X_, Y_)
        return m
    return np.zeros_like(X_, bool)


def bbox(it):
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


def copper(items, defgroup, level=None, tcu=0.035, GX=None, GY=None):
    """Медь группы списка (объединение минус вырезы). level - высота листа (для sheets) или None (для cu)."""
    X_ = X if GX is None else GX
    order, G = [], {}
    for it in items:
        g = str(it.get("g", defgroup))
        if g not in G:
            G[g] = dict(add=[], cut=[])
            order.append(g)
        G[g]["cut" if it.get("cut") else "add"].append(it)
    tot = np.zeros_like(X_, bool)
    for g in order:
        adds, cuts = G[g]["add"], G[g]["cut"]
        if not adds:
            continue
        h0 = float(adds[0].get("h", 0.0))
        m = np.zeros_like(X_, bool)
        for it in adds:
            if level is None or abs(float(it.get("h", 0.0)) - level) < 0.02:
                m |= mask(it, GX, GY)
        if not m.any():
            continue
        for it in cuts:
            hc = float(it.get("h", h0))
            if level is None or abs(hc - level) < 0.02 or "h" not in it:
                m &= ~mask(it, GX, GY)
        tot |= m
    return tot


def auto_zoom(P):
    """Полуширина окна увеличенного вида, мм: по мелким деталям (не больше 30 мм) у центра; None, если их нет."""
    ext = []
    for key in ("cu", "sheets", "slabs"):
        for it in P.get(key) or []:
            b = bbox(it)
            if b is None:
                continue
            if max(b[1] - b[0], b[3] - b[2]) <= 30.0:
                ext.append(max(abs(b[0]), abs(b[1]), abs(b[2]), abs(b[3])))
    if not ext:
        return None
    return float(min(40.0, max(6.0, np.ceil(max(ext) + 2.0))))


# ------------------------------------------------------------------ рисунок
def view_half(P):
    """Полуширина обзорного окна: грань куба, но не шире самой большой платы антенны + 8 мм (на кубе 300 с платами
    100 рисунок показывает антенну, а не всю грань; на кубе 140 окно прежнее, ±74 мм)."""
    A = float(P.get("a_cube", 140)) / 2
    ext = float(P.get("Lp", 130)) / 2
    for s in P.get("slabs") or []:
        x1, x2, y1, y2 = s["rect"]
        ext = max(ext, abs(x1), abs(x2), abs(y1), abs(y2))
    for it in list(P.get("sheets") or []) + list(P.get("cu") or []):
        if not it.get("cut"):
            try:
                bx = _bbox_any(it)
                ext = max(ext, *[abs(v) for v in bx])
            except Exception:
                pass
    return min(A + 4, ext + 8)


def _bbox_any(it):
    if "rect" in it:
        return it["rect"]
    if "circ" in it:
        c = it["circ"]
        return [c[0] - c[2], c[0] + c[2], c[1] - c[2], c[1] + c[2]]
    pts = np.array(it.get("poly") or it.get("path"), float)
    return [pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max()]


def panel(ax, title, layers, P, marks, show_hole, grid=None, win=None, zbox=None, zc=(0.0, 0.0)):
    """Вид слоя сверху. grid = (XS, X, Y, EXT) своего растра (для увеличенного вида), win - полуширина окна, мм
    (тогда штыри и штырь питания рисуются истинного диаметра), zbox - рамка окна увеличения на общем виде,
    zc - центр окна увеличения (x, y), мм."""
    A = float(P.get("a_cube", 140)) / 2
    XS_, X_, Y_, EXT_ = (XS, X, Y, EXT) if grid is None else grid
    zx, zy = float(zc[0]), float(zc[1])
    img = np.ones(X_.shape + (3,))
    face = (np.abs(X_) <= A) & (np.abs(Y_) <= A)
    img[face] = FACE
    for kind, m in layers:
        img[m] = FR4 if kind == "fr4" else CU
    ax.imshow(img, origin="lower", extent=EXT_, interpolation="nearest")
    for kind, m in layers:
        if m.any():
            ax.contour(X_[0, :], Y_[:, 0], m.astype(float), levels=[0.5],
                       colors=["#2f6b2a" if kind == "fr4" else "#7a3f06"], linewidths=0.6)
    ax.add_patch(Rectangle((-A, -A), 2 * A, 2 * A, fill=False, ec="#555", lw=1.0, ls="-"))
    if show_hole:
        r = float(P.get("d_h", 20)) / 2
        ax.add_patch(Circle((0, 0), r, fill=False, ec="#333", lw=0.8, ls="--"))
    true = win is not None
    for kind, x, y, lab in marks:
        if kind == "feed":
            if true and lab:
                ax.add_patch(Circle((x, y), lab, fc="#d01c1c", ec="k", lw=0.6, zorder=5))
            else:
                ax.plot([x], [y], "o", ms=7, mfc="#d01c1c", mec="k", mew=0.6, zorder=5)
        elif kind == "feedthru":                        # штырь питания проходит слой насквозь
            if true and lab:
                ax.add_patch(Circle((x, y), lab, fill=False, ec="#d01c1c", lw=1.5, zorder=5))
            else:
                ax.plot([x], [y], "o", ms=8, mfc="none", mec="#d01c1c", mew=1.5, zorder=5)
        elif kind == "pin":                             # штырь приходит к меди слоя снизу
            if true and lab:
                ax.add_patch(Circle((x, y), lab, fc="k", ec="k", lw=0.5, alpha=0.8, zorder=5))
            else:
                ax.plot([x], [y], "o", ms=5, mfc="k", mec="k", zorder=5)
        elif kind == "pinup":                           # штырь уходит от меди слоя вверх
            if true and lab:
                ax.add_patch(Circle((x, y), lab, fill=False, ec="k", lw=1.3, zorder=5))
            else:
                ax.plot([x], [y], "o", ms=6, mfc="white", mec="k", mew=1.3, zorder=5)
        elif kind == "pinthru":                         # штырь проходит уровень слоя насквозь (через окно)
            if true and lab:
                ax.add_patch(Circle((x, y), lab, fill=False, ec="k", lw=1.1, ls="--", zorder=5))
            else:
                ax.plot([x], [y], "o", ms=6, mfc="white", mec="k", mew=1.0, zorder=5)
                ax.plot([x], [y], "x", ms=4, mec="k", mew=1.0, zorder=6)
        elif kind == "strip":
            ax.plot(x, y, "-", color="k", lw=2.5, zorder=5)
        elif kind == "gap":
            ax.plot(x, y, "-", color="#d01c1c", lw=2.0, zorder=6)
            ax.plot(x, y, "o", ms=4, color="#d01c1c", zorder=6)
        elif kind == "coax":
            ax.add_patch(Circle((x, y), lab, fill=False, ec="#d01c1c", lw=1.0, ls=":"))
        elif kind == "line50":
            ax.plot(x, y, "--", color="#d01c1c", lw=1.2, zorder=6)
            ax.annotate("линия 50 Ом от кабеля\n(в расчёте идеальная)", (0.5 * (x[0] + x[1]), 0.5 * (y[0] + y[1])),
                        xytext=(-30, 18), textcoords="offset points", fontsize=7, color="#a01010")
        elif kind == "gapcube":
            ax.plot([x], [y], "X", ms=9, mfc="#d01c1c", mec="k", mew=0.6, zorder=6)
            ax.annotate("порт к грани\n(оценка нагрузки цепи)", (x, y), xytext=(-60, -32), textcoords="offset points",
                        fontsize=7, color="#a01010", arrowprops=dict(arrowstyle="-", color="#a01010", lw=0.6))
    if win is None:
        V = view_half(P)
        ax.set_xlim(-V, V)
        ax.set_ylim(-V, V)
        ax.set_aspect("equal")
        tk = np.arange(-10 * np.floor(V / 10), 10 * np.floor(V / 10) + 0.1, 10)
        ax.set_xticks(tk)
        ax.set_yticks(tk)
        ax.tick_params(labelsize=7)
        ax.grid(True, color="#999", lw=0.3, alpha=0.6)
        if zbox:
            ax.add_patch(Rectangle((zx - zbox, zy - zbox), 2 * zbox, 2 * zbox, fill=False, ec="#1f4e9c", lw=0.9,
                                   ls="--", zorder=6))
    else:
        from matplotlib.ticker import FuncFormatter
        ax.set_xlim(zx - win, zx + win)
        ax.set_ylim(zy - win, zy + win)
        ax.set_aspect("equal")
        step = 2.0 if win <= 12 else 5.0
        for c0, setmaj in ((zx, ax.set_xticks), (zy, ax.set_yticks)):
            tk = np.arange(np.ceil((c0 - win) / step) * step, c0 + win + 1e-9, step)
            setmaj(tk)
            mn = np.arange(np.ceil(c0 - win), c0 + win + 1e-9, 1.0)
            setmaj(mn, minor=True)
        ax.xaxis.set_major_formatter(FuncFormatter(comma_fmt))
        ax.yaxis.set_major_formatter(FuncFormatter(comma_fmt))
        ax.tick_params(labelsize=7)
        ax.grid(True, which="major", color="#777", lw=0.4, alpha=0.7)
        ax.grid(True, which="minor", color="#aaa", lw=0.25, alpha=0.5)
    ax.set_xlabel("x, мм")
    ax.set_ylabel("y, мм")
    ax.set_title(title, fontsize=10)


def draw(tag, out_dir, title=None, zoom=None, zc=(0.0, 0.0)):
    P, m = load_params(tag)
    zc = (float(zc[0]), float(zc[1]))
    tcu = float(P.get("t_cu", 0.035))
    t_p, g_air = float(P.get("t_p", 1.5)), float(P.get("g_air", 0.0))
    zt = g_air + t_p
    feed = P.get("feed", "pin")
    xf, yf, hf = float(P.get("xf", 0)), float(P.get("yf", 0)), float(P.get("hf", 10))
    rf = float(P.get("r_f", 0.65))
    sheets = list(P.get("sheets") or [])
    slabs = list(P.get("slabs") or [])
    pins = list(P.get("pins") or [])
    vstrips = list(P.get("vstrips") or [])
    win = None
    if zoom is not None:
        win = auto_zoom(P) if str(zoom) == "auto" else float(zoom)

    def _is_fcont(p_):
        """Штырь продолжает штырь питания выше его вершины в той же точке (ввод из двух частей)."""
        return (feed in ("pin", "coax", "coax_tem") and abs(float(p_["x"]) - xf) < 1e-6 and
                abs(float(p_["y"]) - yf) < 1e-6 and float(p_.get("h1", 0) or 0) >= hf - 0.05)

    # нижняя плата
    cable = feed in ("coax",) or bool(int(P.get("cable") or 0))
    xc = float(P["x_cab"]) if P.get("x_cab") is not None else xf     # кабель может стоять не под точкой питания
    yc = float(P["y_cab"]) if P.get("y_cab") is not None else yf
    r_ap = (float(P.get("r_ap") or 0) or float(P.get("r_cd", 2.0))) if cable else 0.0

    def low_layers(GX=None, GY=None):
        X_ = X if GX is None else GX
        Y_ = Y if GY is None else GY
        lo = []
        if int(P.get("board", 1)):
            b = {"rect": [float(P["xp"]) - float(P["Lp"]) / 2, float(P["xp"]) + float(P["Lp"]) / 2,
                          float(P["yp"]) - float(P["Wp"]) / 2, float(P["yp"]) + float(P["Wp"]) / 2]}
            lo.append(("fr4", mask(b, GX, GY)))
        cu_ = copper(P.get("cu") or [], "gnd", GX=GX, GY=GY)
        if cable:
            cu_ &= ~(((X_ - xc) ** 2 + (Y_ - yc) ** 2) <= r_ap ** 2)
        lo.append(("cu", cu_))
        return lo

    low = low_layers()
    lmarks = []
    if feed in ("pin", "coax", "coax_tem"):
        lmarks.append(("feed", xf, yf, rf))
    if cable:
        lmarks.append(("coax", xc, yc, float(P.get("r_co", 2.5))))
        if np.hypot(xf - xc, yf - yc) > 3.0 and feed in ("pin", "coax"):
            lmarks.append(("line50", [xc, xf], [yc, yf], None))
    for p in pins:
        if float(p.get("h1", 0)) < 0.1:
            lmarks.append(("pin", float(p["x"]), float(p["y"]), float(p.get("r", 0.5))))
    for s in vstrips:
        if float(s.get("h1", 0)) < 0.1:
            lmarks.append(("strip", [s["p1"][0], s["p2"][0]], [s["p1"][1], s["p2"][1]], None))
    cube_port = False
    if feed == "gap" and P.get("gap"):
        (x1, y1, h1), (x2, y2, h2) = P["gap"]
        if min(h1, h2) < -0.01:                         # порт от грани куба (оценка нагрузки печатной цепи)
            cube_port = True
            lmarks.append(("gapcube", x1, y1, None))
        elif max(h1, h2) < 0.2:
            lmarks.append(("gap", [x1, x2], [y1, y2], None))

    # верхние уровни: высоты листов
    levels = sorted({round(float(s["h"]), 2) for s in sheets if not s.get("cut") and "h" in s})
    # платы над нижней по высоте: имена для подписей (один слой меди = одна панель)
    sl_order = sorted(range(len(slabs)), key=lambda i: float(slabs[i].get("h", 0)))

    def board_name(i):
        r = sl_order.index(i)
        if r == len(sl_order) - 1:
            return "верхняя плата"
        return "средняя плата" if len(sl_order) == 2 else "плата %d" % (r + 2)

    def level_layers(lv, GX=None, GY=None):
        X_ = X if GX is None else GX
        lay, notes = [], []
        tsh = max([float(s.get("t", tcu)) for s in sheets if "h" in s and abs(float(s["h"]) - lv) < 0.02] or [tcu])
        fr = np.zeros_like(X_, bool)
        for si, sl in enumerate(slabs):
            h, t = float(sl.get("h", 0)), float(sl["t"])
            if abs(h - (lv + tsh)) < 0.06:
                fr |= mask(sl, GX, GY)
                notes.append((si, "нижний", t))
            elif abs((h + t) - lv) < 0.06:
                fr |= mask(sl, GX, GY)
                notes.append((si, "верхний", t))
        if fr.any():
            lay.append(("fr4", fr))
        lay.append(("cu", copper(sheets, "s", level=lv, tcu=tcu, GX=GX, GY=GY)))
        return lay, notes

    ups = []
    for lv in levels:
        lay, notes = level_layers(lv)
        mk = []
        if feed in ("pin", "coax", "coax_tem") and abs(hf - lv) < 0.3:
            mk.append(("feed", xf, yf, rf))
        elif feed in ("pin", "coax", "coax_tem") and hf > lv + 0.3:
            mk.append(("feedthru", xf, yf, rf))      # штырь питания проходит этот слой к более высокому
        # габарит слоя (медь этого уровня и плата, на которой она лежит): для штырей, проходящих слой насквозь
        lvb = [bbox(s) for s in sheets if not s.get("cut") and "h" in s and abs(float(s["h"]) - lv) < 0.02]
        lvb += [bbox(slabs[si]) for si, _, _ in notes]
        lvb = [b_ for b_ in lvb if b_]
        for p in pins:
            h1p, h2p = float(p.get("h1", 0)), float(p["h2"])
            px_, py_, pr_ = float(p["x"]), float(p["y"]), float(p.get("r", 0.5))
            if abs(h2p - lv) < 0.3:
                mk.append(("feed" if _is_fcont(p) else "pin", px_, py_, pr_))
            elif abs(h1p - lv) < 0.3:
                mk.append(("feed" if _is_fcont(p) else "pinup", px_, py_, pr_))
            elif h1p < lv - 0.3 and h2p > lv + 0.3 and any(b_[0] <= px_ <= b_[1] and b_[2] <= py_ <= b_[3] for b_ in lvb):
                mk.append(("pinthru", px_, py_, pr_))
        for s in vstrips:
            if abs(float(s["h2"]) - lv) < 0.3:
                mk.append(("strip", [s["p1"][0], s["p2"][0]], [s["p1"][1], s["p2"][1]], None))
        if feed == "gap" and P.get("gap"):
            (x1, y1, h1), (x2, y2, h2) = P["gap"]
            if abs(h1 - lv) < 0.3 or abs(h2 - lv) < 0.3:
                mk.append(("gap", [x1, x2], [y1, y2], None))
        ups.append((lv, lay, mk, notes))

    nup = max(1, len(ups))
    ncol = 1 + nup
    if win:
        fig = plt.figure(figsize=(5.4 * ncol, 12.0 + 4.9))
        gs = GridSpec(4, ncol, height_ratios=[3.3, 3.3, 1.25, 2.1], hspace=0.38, wspace=0.2, figure=fig)
        r_side, r_k = 2, 3
    else:
        fig = plt.figure(figsize=(5.4 * ncol, 12.0))
        gs = GridSpec(3, ncol, height_ratios=[3.3, 1.25, 2.1], hspace=0.38, wspace=0.2, figure=fig)
        r_side, r_k = 1, 2
    ax0 = fig.add_subplot(gs[0, 0])
    nlow = "нижняя плата на грани куба, FR4 %s мм, медь сверху" % cm(t_p, 1)
    panel(ax0, nlow, low, P, lmarks, True, zbox=win, zc=zc)
    titles = []
    for k, (lv, lay, mk, notes) in enumerate(ups):
        axk = fig.add_subplot(gs[0, 1 + k])
        if notes:
            si, side, tsl = notes[0]
            ttl = "%s FR4 %s мм, %s слой меди\nна %s мм над гранью" % (board_name(si), cm(tsl, 1), side, cm(lv + zt, 1))
        else:
            ttl = "медь без платы на %s мм над гранью" % cm(lv + zt, 1)
        titles.append(ttl)
        panel(axk, ttl, lay, P, mk, False, zbox=win, zc=zc)
    if not ups:
        axk = fig.add_subplot(gs[0, 1])
        axk.axis("off")
        axk.text(0.5, 0.5, "верхней платы нет", ha="center", va="center", fontsize=11)
    if win:
        # увеличенный вид середины: свой растр с шагом около 0,01-0,07 мм, истинные диаметры штырей
        hz = max(0.01, win / 600.0)
        XSZ = np.arange(-win, win + hz / 2, hz)
        XZ, YZ = np.meshgrid(XSZ + zc[0], XSZ + zc[1])
        gz = (XSZ, XZ, YZ, [zc[0] + XSZ[0], zc[0] + XSZ[-1], zc[1] + XSZ[0], zc[1] + XSZ[-1]])
        centered = abs(zc[0]) < 1e-9 and abs(zc[1]) < 1e-9
        wtxt = "" if centered else "окно у точки (%s; %s): " % (cm(zc[0], 1), cm(zc[1], 1))
        axz = fig.add_subplot(gs[1, 0])
        panel(axz, ("середина нижней платы, ±%s мм" % cm(win, 0)) if centered else
              (wtxt + "нижняя плата, ±%s мм" % cm(win, 0)), low_layers(XZ, YZ), P, lmarks, True, grid=gz,
              win=win, zc=zc)
        for k, (lv, lay, mk, notes) in enumerate(ups):
            axz = fig.add_subplot(gs[1, 1 + k])
            layz, _ = level_layers(lv, XZ, YZ)
            panel(axz, ("середина: " if centered else wtxt) + titles[k].split("\n")[0], layz, P, mk, False, grid=gz,
                  win=win, zc=zc)

    # вид сбоку (проекция вдоль y)
    axs = fig.add_subplot(gs[r_side, :])
    A = float(P.get("a_cube", 140)) / 2
    axs.add_patch(Rectangle((-A, -6), 2 * A, 6, fc=FACE, ec="#555", lw=0.8))
    axs.text(-min(A, view_half(P)) + 2, -3.2, "грань куба (алюминий)", fontsize=7, va="center")
    if int(P.get("board", 1)):
        axs.add_patch(Rectangle((float(P["xp"]) - float(P["Lp"]) / 2, g_air), float(P["Lp"]), t_p, fc=FR4, ec="#2f6b2a",
                                lw=0.6))
    for b in [bbox(it) for it in (P.get("cu") or []) if not it.get("cut")]:
        if b:
            axs.plot([b[0], b[1]], [zt + tcu / 2] * 2, color=CU, lw=2.2, solid_capstyle="butt")
    for sl in slabs:
        bb = bbox(sl)
        if bb:
            axs.add_patch(Rectangle((bb[0], zt + float(sl.get("h", 0))), bb[1] - bb[0], float(sl["t"]), fc=FR4,
                                    ec="#2f6b2a", lw=0.6))
    for s in sheets:
        if s.get("cut"):
            continue
        bb = bbox(s)
        if bb:
            axs.plot([bb[0], bb[1]], [zt + float(s["h"]) + float(s.get("t", tcu)) / 2] * 2, color=CU, lw=2.2)
    for p in pins:
        fc_ = _is_fcont(p)
        axs.plot([float(p["x"])] * 2, [zt + float(p.get("h1", 0)), zt + float(p["h2"])],
                 color="#d01c1c" if fc_ else "k", lw=1.8 if fc_ else 1.6)
    if feed in ("pin", "coax", "coax_tem") and any(_is_fcont(p_) for p_ in pins):
        zcap = zt + hf + 0.4                            # разрыв штыря питания: ёмкость через плату
        axs.annotate("ввод через ёмкость: площадки\nпо обе стороны платы", xy=(xf, zcap), xytext=(xf + 37, zcap - 8.0),
                     fontsize=7, color="#a01010", arrowprops=dict(arrowstyle="-", color="#a01010", lw=0.6))
    for s in vstrips:                                   # вертикальная полоска: стенка от h1 до h2 между p1 и p2
        x1s, x2s = sorted([float(s["p1"][0]), float(s["p2"][0])])
        z1s, z2s = zt + float(s.get("h1", 0)), zt + float(s["h2"])
        if x2s - x1s < 0.6:
            axs.plot([x1s] * 2, [z1s, z2s], color="k", lw=1.8)
        else:
            axs.add_patch(Rectangle((x1s, z1s), x2s - x1s, z2s - z1s, fc="#555", ec="k", lw=0.6, alpha=0.75,
                                    hatch="////"))
    if feed in ("pin", "coax", "coax_tem"):
        axs.plot([xf] * 2, [zt, zt + hf], color="#d01c1c", lw=1.8)
    if cube_port:
        gx = float(P["gap"][0][0])
        axs.plot([gx] * 2, [0.0, zt], color="#d01c1c", lw=2.5)
    if cable:
        axs.plot([xc] * 2, [zt, -6], color="#d01c1c", lw=3.0, alpha=0.6)
        axs.text(xc + 3, -4.5, "кабель в отверстие", fontsize=7, color="#a01010")
    hant = m.get("h_ant") if m else None
    if hant is not None:
        # полная высота: верх металла или верх самой высокой платы (метрика h_ant платы не учитывает)
        try:
            hant = max([float(hant)] + [zt + float(sl.get("h", 0)) + float(sl["t"]) for sl in slabs])
        except Exception:
            pass
    if hant is None:
        try:
            hant = max([zt + tcu] + [zt + float(s["h"]) + float(s.get("t", tcu)) for s in sheets if not s.get("cut")] +
                       [zt + float(sl.get("h", 0)) + float(sl["t"]) for sl in slabs] +
                       [zt + float(p["h2"]) for p in pins] + ([zt + hf] if feed != "gap" else []))
        except Exception:
            hant = None
    if hant:
        xa = min(A, view_half(P)) + 3
        axs.annotate("", xy=(xa, hant), xytext=(xa, 0), arrowprops=dict(arrowstyle="<->", lw=0.8))
        axs.text(xa + 1.5, hant / 2, "%s мм" % cm(hant, 1), rotation=90, va="center", fontsize=8)
    ztop_plot = (hant or 10) + 3
    Vs = view_half(P)
    axs.set_xlim(-Vs - 4, Vs + 12)
    axs.set_ylim(-6.5, ztop_plot)
    if A > Vs + 4:
        axs.text(Vs - 2, -3.2, "грань %s мм, показана часть" % cm(2 * A, 0), fontsize=7, color="#555", ha="right", va="center")
    axs.set_aspect("equal")
    axs.set_xlabel("x, мм")
    axs.set_ylabel("z, мм")
    axs.set_title("вид сбоку (проекция вдоль y), масштаб 1:1", fontsize=10)
    axs.grid(True, color="#bbb", lw=0.3)

    # K_стU(f) и итоги
    from matplotlib.ticker import FuncFormatter, NullFormatter
    axk = fig.add_subplot(gs[r_k, 0])
    s11p = ROOT / "runs" / tag / "s11.npz"
    if s11p.exists():
        z = np.load(s11p)
        f, K = np.asarray(z["f"]), np.asarray(z["K"])
        sel = (f >= 0.7) & (f <= 2.1)
        inb = ((f >= 0.88) & (f <= 0.96)) | ((f >= 1.71) & (f <= 1.88))
        kmx = 100.0 if (inb.any() and float(np.nanmax(K[inb])) > 10.0) else 10.0   # шкала до 100, если K > 10
        axk.axvspan(0.88, 0.96, color="#9ecae1", alpha=0.5)
        axk.axvspan(1.71, 1.88, color="#9ecae1", alpha=0.5)
        axk.plot(f[sel], np.clip(K[sel], 1, kmx), color="#08519c", lw=1.3)
        axk.axhline(1.5, color="#d01c1c", lw=0.9, ls="--")
        axk.set_yscale("log")
        axk.set_ylim(1, kmx)
        tks = [1, 1.5, 2, 3, 5, 10] + ([20, 50, 100] if kmx > 10 else [])
        axk.set_yticks(tks)
        axk.set_yticklabels([comma_fmt(v) for v in tks])
        axk.yaxis.set_minor_formatter(NullFormatter())
        axk.xaxis.set_major_formatter(FuncFormatter(comma_fmt))
        axk.set_xlabel("f, ГГц")
        axk.set_ylabel("K_стU")
        axk.grid(True, which="both", color="#bbb", lw=0.3)
        axk.set_title("K_стU на входе (полосы B8 и B3 закрашены)", fontsize=10)
    else:
        axk.axis("off")
        axk.text(0.5, 0.5, "ещё не посчитан", ha="center", va="center", fontsize=11)

    # итоги текстом
    desc = title or P.get("desc") or ""
    def _is_via(p_):
        # штырь целиком в толщине одной платы (с медью по обе стороны) = переходное отверстие, не деталь сборки
        a, b = float(p_.get("h1", 0) or 0), float(p_["h2"])
        return any(float(sl.get("h", 0)) - 0.1 <= a and b <= float(sl.get("h", 0)) + float(sl["t"]) + 0.1
                   for sl in slabs)
    n_via = sum(1 for p_ in pins if _is_via(p_))
    nvert = len(pins) - n_via + len(vstrips) + (1 if feed in ("pin", "coax", "coax_tem") else 0)
    info = []
    if hant:
        info.append("Высота над гранью куба: %s мм" % cm(hant, 1))
    parts = []
    nfc = sum(1 for p_ in pins if _is_fcont(p_))
    if feed in ("pin", "coax", "coax_tem"):
        parts.append("штырь питания" if not nfc else "штырь питания из %d частей" % (1 + nfc))
    if pins:
        n_lo = sum(1 for p_ in pins if float(p_.get("h1", 0) or 0) <= 0.05 and not _is_via(p_))
        n_up = len(pins) - n_lo - n_via - nfc
        if n_lo:
            parts.append("штырей к нижней плате %d" % n_lo)
        if n_up:
            parts.append("штырей между ярусами %d" % n_up)
    if vstrips:
        parts.append("вертикальных печатных полосок %d" % len(vstrips))
    if feed == "gap" and not cube_port:
        parts.append("питание по зазору в меди")
    info.append("Вертикальных проводников: %d (%s)" % (nvert, ", ".join(parts) if parts else "нет") +
                ("; переходных отверстий в платах %d" % n_via if n_via else ""))
    if cube_port:
        info.append("Порт в этом расчёте: от грани куба к площадке (нагрузка для печатной цепи);")
        info.append("  в изделии питание от кабеля через печатную линию над гранью, без контакта с кубом")
    if m and m.get("K"):
        K = m["K"]
        Q = m.get("Q") or {}
        info.append("K_стU в полосе не более: %s (B8), %s (B3)" % (cm(K.get("B8"), 2), cm(K.get("B3"), 2)))
        b15 = m.get("band15") or {}
        for b in ("B8", "B3"):
            v = b15.get(b)
            if v and len(v) == 2:
                info.append("  полоса K_стU ≤ 1,5 у %s: %s-%s МГц (%s МГц)" % (
                    b, cm(1000 * v[0], 0), cm(1000 * v[1], 0), cm(1000 * (v[1] - v[0]), 0)))
        info.append("Добротность Q: %s (0,92 ГГц), %s (1,795 ГГц)" % (cm(Q.get("B8"), 1), cm(Q.get("B3"), 1)))
        kl = m.get("Klim") or {}
        if kl.get("B8") and kl.get("B3"):
            info.append("Предел по Q, K_стU в полосе: одиночная настройка %s / %s, Боде-Фано %s / %s" % (
                cm(kl["B8"].get("single"), 2), cm(kl["B3"].get("single"), 2), cm(kl["B8"].get("bf"), 2),
                cm(kl["B3"].get("bf"), 2)))
        eff = m.get("eff") or {}

        def ok(v):
            return v is not None and 0.0 <= v <= 1.05

        e8 = [v[1] for k, v in eff.items() if 0.879 <= float(k) <= 0.961 and ok(v[1])]
        e3 = [v[1] for k, v in eff.items() if 1.709 <= float(k) <= 1.881 and ok(v[1])]
        r8 = [v[0] for k, v in eff.items() if 0.879 <= float(k) <= 0.961 and ok(v[0])]
        r3 = [v[0] for k, v in eff.items() if 1.709 <= float(k) <= 1.881 and ok(v[0])]
        if r8 and r3:
            info.append("КПД излучательный: %s-%s %% (B8), %s-%s %% (B3)" % (
                cm(100 * min(r8), 0), cm(100 * max(r8), 0), cm(100 * min(r3), 0), cm(100 * max(r3), 0)))
        if e8 and e3:
            info.append("КПД полный (с рассогласованием): %s-%s %% (B8), %s-%s %% (B3)" % (
                cm(100 * min(e8), 0), cm(100 * max(e8), 0), cm(100 * min(e3), 0), cm(100 * max(e3), 0)))
    else:
        info.append("Расчёта ещё нет: только топология")
    axi = fig.add_subplot(gs[r_k, 1:])
    axi.axis("off")
    axi.text(0.0, 1.0, "\n".join(info), ha="left", va="top", fontsize=10, transform=axi.transAxes, linespacing=1.6)
    fig.suptitle(desc, fontsize=12, y=0.995)
    fig.text(0.995, 0.003, tag, ha="right", va="bottom", fontsize=7, color="#888")
    fig.text(0.005, 0.003, "медь: оранжевая; FR4: зелёный; грань куба: серая; красный: питание (кольцо: штырь питания "
             "проходит слой насквозь); пунктир: отверстие в грани\nчёрные точки: штыри к меди слоя снизу; полые "
             "кружки: штыри от слоя вверх; кружки с крестиком: штыри проходят слой насквозь" +
             ("; синяя рамка: окно увеличенного вида" if win else ""),
             ha="left", va="bottom", fontsize=7, color="#555")
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / ("%s.png" % tag)
    fig.savefig(out, dpi=110, bbox_inches="tight")
    plt.close(fig)
    if (ROOT / "runs" / tag).exists():
        try:
            import shutil
            shutil.copy(out, ROOT / "runs" / tag / "topo.png")
        except Exception:
            pass
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    out_dir = ROOT / "topo"
    title = None
    zoom = None
    zc = (0.0, 0.0)
    tags = []
    i = 0
    while i < len(args):
        if args[i] == "--out":
            out_dir = Path(args[i + 1])
            i += 2
        elif args[i] == "--title":
            title = args[i + 1]
            i += 2
        elif args[i] == "--zoom":
            zoom = args[i + 1]
            i += 2
        elif args[i] == "--zoomc":                      # центр окна увеличения "x,y" (десятичная точка)
            zc = tuple(float(v) for v in args[i + 1].split(","))
            i += 2
        else:
            tags.append(args[i])
            i += 1
    for t in tags:
        print(draw(t, out_dir, title, zoom, zc))
