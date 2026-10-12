# -*- coding: utf-8 -*-
"""Помощники чертежей ВВ12 поверх общей библиотеки C:\\WORK\\gostlib\\eskd.py (eskd.py не изменяется).

  Sheet2       - лист eskd + форма 2 основной надписи ГОСТ 2.104 (первый лист текстового документа, 185×40)
  RV           - вид с поворотом осей: p = O + k·M·(u, v)
  Scene        - видимость (алгоритм художника): тела сзади-вперёд, линии задних тел обрезаются передними
  hatch        - штриховка ГОСТ 2.306 (металл - 45°, неметалл - сетка, узкие сечения - зачернить)
  wavy, pos, fm, kg, arc_pts, fillet_corner, table_rows, write_dxf
"""
import math
import sys

import numpy as np
from matplotlib.path import Path as MPath
from matplotlib.collections import LineCollection
from matplotlib.patches import Circle, PathPatch

sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402


# ============================================================================================ числа
def fm(x, nd=2):
    """Число с десятичной запятой без хвостовых нулей: fm(1.50) -> '1,5'."""
    t = "%.*f" % (nd, x)
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    if t == "-0":
        t = "0"
    return t.replace(".", ",")


def f2(x, nd=2):
    """Число с фиксированным числом знаков: f2(1.5) -> '1,50'."""
    return ("%.*f" % (nd, x)).replace(".", ",").replace("-0,00", "0,00")


def kg(m_kg):
    if m_kg >= 1:
        return fm(m_kg, 2)
    if m_kg >= 0.1:
        return fm(m_kg, 2)
    if m_kg >= 0.01:
        return fm(m_kg, 3)
    return fm(m_kg, 4)


# ============================================================================================ форма 2
class Sheet2(E.Sheet):
    """Форма 2 (ГОСТ 2.104, первый лист текстового документа: спецификация) - form='2'; иначе как eskd.Sheet."""

    def _frame(self, title, code, material, scale, mass, sheet, sheets, org, liter):
        if self.form != "2":
            return super()._frame(title, code, material, scale, mass, sheet, sheets, org, liter)
        self.hstamp = 40
        W, H = self.W, self.H
        S, s_ = E.LW_S, E.LW_THIN
        L = lambda p, q, w=S: self.line(p, q, w, track=False)
        T = lambda x, y, t, sz=E.S25, **kw: self.text(x, y, t, size=sz, track=False, **kw)
        self.poly([(20, 5), (W - 5, 5), (W - 5, H - 5), (20, H - 5)], S, track=False)
        x0, y0 = self.x0, self.y0
        X = lambda x: x0 + x
        Y = lambda y: y0 + y
        self.poly([(X(0), Y(0)), (X(185), Y(0)), (X(185), Y(40)), (X(0), Y(40))], S, track=False)
        self.keepout.append((X(0), Y(0), X(185), Y(40)))
        for xx in (17, 40, 55, 65):
            L((X(xx), Y(0)), (X(xx), Y(40)))
        L((X(7), Y(20)), (X(7), Y(40)))
        for yy in (5, 10, 15, 30, 35):
            L((X(0), Y(yy)), (X(65), Y(yy)), s_)
        for yy in (20, 25):
            L((X(0), Y(yy)), (X(65), Y(yy)))
        for t, xa, xb in (("Изм.", 0, 7), ("Лист", 7, 17), ("№ докум.", 17, 40), ("Подп.", 40, 55), ("Дата", 55, 65)):
            T(X((xa + xb) / 2), Y(22.5), t, 0.6 if xb - xa < 8 else E.S25)
        for i, t in enumerate(("Разраб.", "Пров.", "Н.контр.", "Утв.")):
            T(X(1), Y(17.5 - 5 * i), t, ha="left")
        L((X(65), Y(25)), (X(185), Y(25)))                    # графа 2 сверху 15 мм
        L((X(135), Y(0)), (X(135), Y(25)))
        L((X(135), Y(15)), (X(185), Y(15)))
        L((X(135), Y(20)), (X(185), Y(20)))
        L((X(150), Y(15)), (X(150), Y(25)))
        L((X(165), Y(15)), (X(165), Y(25)))
        for xx in (140, 145):
            L((X(xx), Y(15)), (X(xx), Y(20)), s_)
        T(X(142.5), Y(22.5), "Лит.")
        T(X(157.5), Y(22.5), "Лист")
        T(X(175), Y(22.5), "Листов")
        T(X(157.5), Y(17.5), str(sheet), E.S35)
        T(X(175), Y(17.5), str(sheets), E.S35)
        for i, ch in enumerate(str(liter)[:3]):
            T(X(137.5 + 5 * i), Y(17.5), ch, E.S35)
        T(X(125), Y(32.5), code, min(E.S70, 112 / (E.cw(1.0) * max(len(code), 1))))
        tl = title.split(chr(10))
        sz1 = min(E.S50, 64 / (E.cw(1.0) * max(len(t) for t in tl)))
        for i, t in enumerate(tl):
            T(X(100), Y(12.5 + (len(tl) - 1) * 3.6 - 7.2 * i), t, sz1)
        if org:
            T(X(160), Y(7.5), org, min(E.S35, 46 / (E.cw(1.0) * len(org))))
        yy = 5
        for h, t in ((25, "Инв. № подл."), (35, "Подп. и дата"), (25, "Взам. инв. №"), (25, "Инв. № дубл."),
                     (35, "Подп. и дата")):
            self.poly([(8, yy), (20, yy), (20, yy + h), (8, yy + h)], S, track=False)
            L((13, yy), (13, yy + h))
            T(10.5, yy + h / 2, t, E.S25, rot=90)
            yy += h
        self.poly([(20, H - 19), (90, H - 19), (90, H - 5), (20, H - 5)], S, track=False)
        T(55, H - 12, code, min(E.S50, 66 / (E.cw(1.0) * max(len(code), 1))), rot=180)
        self.keepout.append((20, H - 19, 90, H - 5))
        T(X(95), 2.4, "Копировал")
        T(X(160), 2.4, "Формат %s" % self.fmt)


# ============================================================================================ вид с поворотом
class RV(E.V):
    """Вид: p = (ox, oy) + k·(M00·u + M01·v, M10·u + M11·v). M по умолчанию - единичная."""

    def __init__(self, sh, ox, oy, k, M=((1, 0), (0, 1))):
        super().__init__(sh, ox, oy, k)
        self.M = np.array(M, float)

    def p(self, x, y):
        u = self.M @ np.array([x, y], float)
        return (self.ox + self.k * u[0], self.oy + self.k * u[1])

    def pts(self, arr):
        return np.array([self.p(*q) for q in arr])


# ============================================================================================ штриховка
def HM(step=1.6, ang=45, phase=0.0):
    return {"ang": [ang], "step": step, "phase": phase}


def HN(step=2.0, phase=0.0):
    return {"ang": [45, 135], "step": step, "phase": phase}


def HS():
    return {"solid": True}


def _orient(loops):
    """Ориентация по глубине вложенности: внешние - против часовой, вложенные - по часовой. Вложенность контура i
    в j - большинство вершин i внутри или на границе j и площадь i меньше (контуры могут касаться границ)."""
    def sarea(L):
        x, y = L[:, 0], L[:, 1]
        return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
    areas = [sarea(L) for L in loops]
    paths = [MPath(L) for L in loops]
    out = []
    for i, L in enumerate(loops):
        pts = L[:: max(1, len(L) // 60)]
        depth = 0
        for j in range(len(loops)):
            if i == j or abs(areas[i]) >= abs(areas[j]):
                continue
            ins = [paths[j].contains_point(p, radius=1e-6) or paths[j].contains_point(p, radius=-1e-6) for p in pts]
            if np.mean(ins) > 0.6:
                depth += 1
        out.append(L if (areas[i] > 0) == (depth % 2 == 0) else L[::-1])
    return out


def _path(loops):
    verts, codes = [], []
    for L in _orient([np.asarray(L, float) for L in loops]):
        verts += [tuple(p) for p in L] + [tuple(L[0])]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(L) - 1) + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


def hatch(sh, loops, spec, lw=E.LW_THIN):
    """Штриховка области (контуры в мм листа, правило чётности)."""
    loops = [np.asarray(L, float) for L in loops if len(L) >= 3]
    if not loops:
        return
    path = _path(loops)
    if spec.get("solid"):
        sh.ax.add_patch(PathPatch(path, fc="k", ec="none", lw=0, zorder=1.5))
        return
    allp = np.concatenate(loops)
    x0, y0 = allp.min(0) - 1
    x1, y1 = allp.max(0) + 1
    segs = []
    st = spec["step"]
    for ang in spec["ang"]:
        a = math.radians(ang)
        d = np.array([math.cos(a), math.sin(a)])
        n = np.array([-d[1], d[0]])
        cs = [np.dot(n, c) for c in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
        c = math.floor((min(cs) - spec["phase"]) / st) * st + spec["phase"]
        Lh = math.hypot(x1 - x0, y1 - y0) + 2
        cm = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
        while c <= max(cs) + 1e-9:
            base = cm + n * (c - np.dot(n, cm))
            segs.append([tuple(base - d * Lh), tuple(base + d * Lh)])
            c += st
    lc = LineCollection(segs, colors="k", linewidths=lw * E.PT, zorder=1.5)
    sh.ax.add_collection(lc)
    lc.set_clip_path(path, sh.ax.transData)


def fill_white(sh, loops, z=1.2):
    sh.ax.add_patch(PathPatch(_path(loops), fc="white", ec="none", lw=0, zorder=z))


# ============================================================================================ линии
def wavy(sh, p, q, amp=0.7, per=6.0):
    """Сплошная волнистая линия обрыва ГОСТ 2.303."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    Ld = np.linalg.norm(q - p)
    if Ld < 1e-6:
        return
    d = (q - p) / Ld
    n = np.array([-d[1], d[0]])
    t = np.linspace(0, Ld, max(8, int(Ld / per * 12)))
    pts = p[None, :] + t[:, None] * d[None, :] + (amp * np.sin(2 * math.pi * t / per))[:, None] * n[None, :]
    sh.ax.plot(pts[:, 0], pts[:, 1], color="k", lw=E.LW_THIN * E.PT, zorder=2.5)
    sh.segs.append((tuple(p), tuple(q)))


def polyline(sh, pts, w=E.LW_MAIN, ls="-", closed=False, track=True, z=2.5):
    pts = np.asarray(pts, float)
    if closed:
        pts = np.vstack([pts, pts[:1]])
    sh.ax.plot(pts[:, 0], pts[:, 1], color="k", lw=w * E.PT, ls=ls, solid_capstyle="butt", zorder=z)
    if track:
        step = max(1, len(pts) // 400)
        idx = list(range(0, len(pts), step))
        if idx[-1] != len(pts) - 1:
            idx.append(len(pts) - 1)
        for i, j in zip(idx[:-1], idx[1:]):
            sh.segs.append((tuple(pts[i]), tuple(pts[j])))


def pos(sh, tip, shelf, n, side="right", dot=True):
    """Номер позиции ГОСТ 2.109: точка на детали, линия-выноска, полка, номер шрифтом 5."""
    s = str(n)
    w = E.cw(E.S50) * len(s) + 2.5
    sh.line(tip, shelf, E.LW_THIN)
    if dot:
        sh.ax.add_patch(Circle(tip, 0.5, fc="k", ec="k", zorder=3))
    else:
        sh.arrow(tuple(tip), np.array(tip) - np.array(shelf), L=2.5, Wd=0.8)
    x2 = shelf[0] + (w if side == "right" else -w)
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.8, s, va="bottom", size=E.S50)


def note(sh, x, y, s, size=E.S25, ha="left", va="center", rot=0):
    return sh.text(x, y, s, ha=ha, va=va, size=size, rot=rot)


def ang_dim(sh, c, r, a0, a1, s, size=E.S35):
    """Угловой размер: дуга радиуса r (мм листа) от a0 до a1 (град) со стрелками, текст у середины."""
    sh.arc(c, r, a0, a1, E.LW_THIN)
    for a, sg in ((a0, -1), (a1, 1)):
        ar = math.radians(a)
        tip = (c[0] + r * math.cos(ar), c[1] + r * math.sin(ar))
        tang = np.array([-math.sin(ar), math.cos(ar)]) * sg
        sh.arrow(tip, tang, L=2.5, Wd=0.8)
    am = math.radians((a0 + a1) / 2)
    sh.text(c[0] + (r + 3) * math.cos(am), c[1] + (r + 3) * math.sin(am), s, size=size)


# ============================================================================================ геометрия
def arc_pts(c, r, a0, a1, n=None):
    """Точки дуги (град), n - число точек (по умолчанию ~ 2° на точку)."""
    if n is None:
        n = max(3, int(abs(a1 - a0) / 2) + 1)
    a = np.radians(np.linspace(a0, a1, n))
    return np.column_stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)])


def fillet_corner(a, b, c, r, n=10):
    """Скругление угла b ломаной a-b-c радиусом r: точки дуги от касания на ab до касания на bc."""
    a, b, c = (np.asarray(v, float) for v in (a, b, c))
    u = (a - b) / np.linalg.norm(a - b)
    v = (c - b) / np.linalg.norm(c - b)
    half = math.acos(max(-1.0, min(1.0, float(np.dot(u, v))))) / 2
    if half < 1e-6:
        return [tuple(b)]
    d = r / math.tan(half)
    p1, p2 = b + u * d, b + v * d
    bis = (u + v) / np.linalg.norm(u + v)
    cc = b + bis * (r / math.sin(half))
    a1 = math.atan2(p1[1] - cc[1], p1[0] - cc[0])
    a2 = math.atan2(p2[1] - cc[1], p2[0] - cc[0])
    da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    t = np.linspace(0, 1, n)
    return [tuple(cc + r * np.array([math.cos(a1 + da * s), math.sin(a1 + da * s)])) for s in t]


def round_poly(pts, radii, n=8):
    """Скругление вершин замкнутой ломаной: radii - {индекс вершины: r}."""
    pts = [tuple(p) for p in pts]
    if np.allclose(pts[0], pts[-1]):
        pts = pts[:-1]
    out = []
    N = len(pts)
    for i in range(N):
        r = radii.get(i, 0)
        if r > 0:
            out += fillet_corner(pts[i - 1], pts[i], pts[(i + 1) % N], r, n)
        else:
            out.append(pts[i])
    return out


def poly_area(pts):
    p = np.asarray(pts, float)
    return 0.5 * abs(float(np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1))))


def arclen(pts):
    p = np.asarray(pts, float)
    return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])


# ============================================================================================ видимость
class Scene:
    """Тела вида в мм листа. add(z, loops, lines): loops - замкнутые контуры (заслоняют тела с меньшим z),
    lines - список (pts, w, ls) видимых рёбер тела (по умолчанию - рёбра loops). render() рисует видимые части."""

    def __init__(self, sh):
        self.sh = sh
        self.items = []

    def add(self, z, loops, lines=None, w=E.LW_MAIN, ls="-", occlude=True, clip=True):
        loops = [np.asarray(L, float) for L in loops]
        if lines is None:
            lines = [(np.vstack([L, L[:1]]), w, ls) for L in loops]
        self.items.append(dict(z=z, loops=loops, lines=lines, occlude=occlude, clip=clip))

    def render(self, step=0.25):
        items = sorted(self.items, key=lambda d: d["z"])
        for i, it in enumerate(items):
            occ = [MPath(L) for j in items[i + 1:] if j["occlude"] and j["z"] > it["z"] for L in j["loops"]]
            for pts, w, ls in it["lines"]:
                pts = np.asarray(pts, float)
                if not it["clip"] or not occ:
                    polyline(self.sh, pts, w, ls)
                    continue
                dense = [pts[0]]
                for a, b in zip(pts[:-1], pts[1:]):
                    n = max(1, int(np.hypot(*(b - a)) / step))
                    for t in np.linspace(0, 1, n + 1)[1:]:
                        dense.append(a + (b - a) * t)
                dense = np.array(dense)
                mids = (dense[:-1] + dense[1:]) / 2
                hid = np.zeros(len(mids), bool)
                for pth in occ:
                    hid |= pth.contains_points(mids, radius=-0.05) & pth.contains_points(mids, radius=0.05)
                run = []
                for k in range(len(mids)):
                    if not hid[k]:
                        if not run:
                            run = [dense[k]]
                        run.append(dense[k + 1])
                    elif run:
                        if len(run) > 1:
                            polyline(self.sh, run, w, ls)
                        run = []
                if len(run) > 1:
                    polyline(self.sh, run, w, ls)


# ============================================================================================ таблицы
def table_rows(sh, x, y, cols, rows, widths, h=5.0, hh=7.0, size=E.S25, title=None):
    """Таблица с отдельной высотой шапки hh и строк h; левый верхний угол (x, y). Возвращает нижнюю границу."""
    Wt = sum(widths)
    n = len(rows)
    if title:
        sh.text(x + Wt / 2, y + 4.5, title, size=E.S35)
    ybot = y - hh - n * h
    sh.rect(x, ybot, Wt, y - ybot, E.LW_MAIN, track=False)
    sh.line((x, y - hh), (x + Wt, y - hh), E.LW_MAIN, track=False)
    for i in range(1, n):
        sh.line((x, y - hh - i * h), (x + Wt, y - hh - i * h), E.LW_THIN, track=False)
    xx = x
    for wcol in widths[:-1]:
        xx += wcol
        sh.line((xx, y), (xx, ybot), E.LW_THIN, track=False)
    xx = x
    for wcol, cell in zip(widths, cols):
        lines = str(cell).split("\n")
        for k, s in enumerate(lines):
            sz = min(size, (wcol - 1.5) / (E.cw(1.0) * max(len(s), 1)))
            yy = y - hh / 2 + (len(lines) - 1) * 1.6 - 3.2 * k
            sh.text(xx + wcol / 2, yy, s, size=sz, track=False)
        xx += wcol
    for r, row in enumerate(rows):
        xx = x
        for wcol, cell in zip(widths, row):
            s = str(cell)
            sz = min(size, (wcol - 1.5) / (E.cw(1.0) * max(len(s), 1)))
            sh.text(xx + wcol / 2, y - hh - r * h - h / 2, s, size=sz, track=False)
            xx += wcol
    return ybot


# ============================================================================================ DXF 1:1
def write_dxf(path, layers, texts=(), circles=()):
    """layers: {'CONTOUR': [polyline_pts, ...], 'POCKET': [...]} (мм, 1:1); circles: [(layer, (x, y), r)];
    texts: [(layer, (x, y), h, s)]."""
    import ezdxf
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 4
    colors = {"CONTOUR": 7, "HOLES": 1, "NOTES": 3, "POCKET": 5, "CUT": 6, "AXIS": 8}
    for nm in set(list(layers) + [c[0] for c in circles] + [t[0] for t in texts] + ["NOTES"]):
        doc.layers.add(nm, color=colors.get(nm, 7))
    msp = doc.modelspace()
    for nm, pls in layers.items():
        for pl in pls:
            pl = [tuple(map(float, p)) for p in pl]
            closed = len(pl) > 2 and math.hypot(pl[0][0] - pl[-1][0], pl[0][1] - pl[-1][1]) < 1e-6
            if closed:
                pl = pl[:-1]
            msp.add_lwpolyline(pl, close=closed, dxfattribs={"layer": nm})
    for nm, c, r in circles:
        msp.add_circle(c, r, dxfattribs={"layer": nm})
    for nm, p, hgt, s in texts:
        msp.add_text(s, dxfattribs={"layer": nm, "height": hgt}).set_placement(p)
    doc.saveas(str(path))
