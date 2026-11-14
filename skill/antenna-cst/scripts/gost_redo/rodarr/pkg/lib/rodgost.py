# -*- coding: utf-8 -*-
"""Семейство rodarr (ФАР Ku 14,3 ГГц на стержнях с ферритовыми ФВ): общие средства чертежей ЕСКД поверх C:\\WORK\\gostlib\\eskd.py.

  Geo(pkg_root, groups)  - геометрия из STL пакета (01_STEP_STL, мм; групповая STL = несколько замкнутых оболочек):
                            section(group, axis, value, uv) -> замкнутые контуры; bbox, volume, nbodies;
                            section_split(..., key) - то же с разбиением по оболочкам (разные детали в одной STL).
  params_bas(path)       - параметры модели из макроса CST 2024 (*.bas, StoreParameter) -> {имя: значение}.
  GView(sh, ox, oy, k)   - вид (eskd.V) + draw(контуры, штриховка ГОСТ 2.306, обрыв волнистой линией ГОСТ 2.303);
                            draw_merged - одна деталь из нескольких тел модели (без внутренних границ), с обрывом.
  HM(...)/HN(...)        - штриховка: металл (наклонные 45°/135°), неметалл (сетка) с шагом/сдвигом для смежных деталей;
                            шаг не менее 1 мм (ГОСТ 2.306: 1...10 мм); смежные детали - другой наклон/шаг/сдвиг.
  pos(...)               - номер позиции ГОСТ 2.109 (точка на детали, полка, шрифт 5).
  fcf_x(...)             - рамка допуска ГОСТ 2.308 с дополнительным знаком биения ('runout').
eskd.py не меняется (общая библиотека)."""
import math
import re
import struct
import sys
from pathlib import Path

import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.path import Path as MPath

import os  # noqa: E402

for _p in (os.environ.get("ESKD_LIB", ""), r"C:\WORK\gostlib", os.path.dirname(os.path.abspath(__file__))):
    if _p and os.path.exists(os.path.join(_p, "eskd.py")):
        sys.path.insert(0, _p)
        break
import eskd as E  # noqa: E402  (общая библиотека ЕСКД; на другом ПК - ESKD_LIB или копия eskd.py рядом)

RHO = {"Д16Т": 2.78e-3, "Rexolite": 1.05e-3, "Li-феррит": 4.8e-3, "керамика": 3.9e-3}   # г/мм³ (оценка для массы)


# ============================================================================================ геометрия
def read_stl(fn):
    b = Path(fn).read_bytes()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        v = [list(map(float, ln.split()[1:4])) for ln in b.decode(errors="ignore").splitlines()
             if ln.strip().startswith("vertex")]
        t = np.array(v).reshape(-1, 3, 3)
    else:
        n = struct.unpack("<I", b[80:84])[0]
        a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        t = a["v"].reshape(-1, 3, 3).astype(float)
    return t * 1000 if np.abs(t).max() < 1 else t


def shells(tri):
    """Разбить групповую STL на замкнутые оболочки (тела идут подряд: префикс замыкается - конец оболочки)."""
    key = np.round(tri, 3)
    out, start, opened = [], 0, {}
    for i in range(len(tri)):
        v = [tuple(key[i, j]) for j in range(3)]
        for a, b in ((v[0], v[1]), (v[1], v[2]), (v[2], v[0])):
            e = (a, b) if a < b else (b, a)
            if e in opened:
                del opened[e]
            else:
                opened[e] = 1
        if not opened:
            out.append(tri[start:i + 1])
            start = i + 1
    if start < len(tri):
        out.append(tri[start:])
    return out


def mesh_volume(tri):
    return abs(float(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum()) / 6.0)


def _slice(tri, axis, value):
    d = tri[:, :, axis] - value
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    segs = []
    for t, s in zip(tri, d):
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (s[i] > 0) != (s[j] > 0):
                u = s[i] / (s[i] - s[j])
                pts.append(t[i] + u * (t[j] - t[i]))
        if len(pts) == 2:
            segs.append(pts)
    return segs


def _simplify(P, tol=1e-3):
    keep = []
    n = len(P)
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) > tol * max(np.linalg.norm(c - a), 1e-9):
            keep.append(b)
    return np.array(keep) if len(keep) > 2 else P


def _loops(segs, uv):
    """Отрезки сечения одной оболочки -> замкнутые контуры (u, v)."""
    if not segs:
        return []
    kmap, pts = {}, []

    def key(p):
        k = (round(float(p[uv[0]]) / 2e-3), round(float(p[uv[1]]) / 2e-3))
        if k not in kmap:
            kmap[k] = len(pts)
            pts.append((float(p[uv[0]]), float(p[uv[1]])))
        return kmap[k]
    adj = {}
    for s in segs:
        a, b = key(s[0]), key(s[1])
        if a == b:
            continue
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    used, out = set(), []
    for st in list(adj):
        for nb in adj[st]:
            e = (min(st, nb), max(st, nb))
            if e in used:
                continue
            lp, cur = [st], nb
            used.add(e)
            while cur != st:
                lp.append(cur)
                nxt = [q for q in adj[cur] if (min(cur, q), max(cur, q)) not in used]
                if not nxt:
                    break
                used.add((min(cur, nxt[0]), max(cur, nxt[0])))
                cur = nxt[0]
            if len(lp) > 2:
                out.append(_simplify(np.array([pts[i] for i in lp])))
    return out


class Geo:
    """Геометрия пакета по групповым STL из <пакет>\\01_STEP_STL. groups: {группа: имя файла без .stl}."""

    def __init__(self, pkg_root, groups):
        self.dir = Path(pkg_root) / "01_STEP_STL"
        self.groups = groups
        self._sh = {}

    def shells(self, g):
        if g not in self._sh:
            self._sh[g] = shells(read_stl(self.dir / (self.groups[g] + ".stl")))
        return self._sh[g]

    def section(self, g, axis, value, uv):
        out = []
        for t in self.shells(g):
            lo, hi = t[:, :, axis].min(), t[:, :, axis].max()
            if lo < value < hi:
                out += _loops(_slice(t, axis, value), uv)
        return out

    def section_split(self, g, axis, value, uv, key):
        """Сечение с разбиением по оболочкам: key(bbox оболочки [x0,x1,y0,y1,z0,z1]) -> метка; {метка: контуры}.
        Нужно, когда в одной групповой STL - разные детали (половины корпуса, заполнение и вставка рупора)."""
        out = {}
        for t in self.shells(g):
            lo, hi = t[:, :, axis].min(), t[:, :, axis].max()
            if lo < value < hi:
                bb = [float(t[:, :, 0].min()), float(t[:, :, 0].max()), float(t[:, :, 1].min()),
                      float(t[:, :, 1].max()), float(t[:, :, 2].min()), float(t[:, :, 2].max())]
                out.setdefault(key(bb), []).extend(_loops(_slice(t, axis, value), uv))
        return out

    def bbox(self, g):
        t = np.concatenate(self.shells(g))
        return [float(x) for x in (t[:, :, 0].min(), t[:, :, 0].max(), t[:, :, 1].min(), t[:, :, 1].max(),
                                   t[:, :, 2].min(), t[:, :, 2].max())]

    def volume(self, g):
        return sum(mesh_volume(t) for t in self.shells(g))

    def nbodies(self, g):
        return len(self.shells(g))


def params_bas(path):
    """StoreParameter "имя", "выражение" из макроса CST -> значения (выражения вычисляются по порядку)."""
    txt = Path(path).read_text(encoding="cp1251", errors="replace")
    raw = re.findall(r'StoreParameter "([^"]+)", "([^"]*)"', txt)
    env = {"pi": math.pi, "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan, "atn": math.atan,
           "abs": abs}
    P = {}
    for _ in range(4):
        for k, ex in raw:
            if k in P:
                continue
            try:
                P[k] = float(eval(ex.replace("^", "**"), {"__builtins__": {}}, {**env, **P}))
            except Exception:
                pass
    return P


# ============================================================================================ числа
def fm(x, nd=2):
    t = "%.*f" % (nd, x)
    if "." in t:
        t = t.rstrip("0").rstrip(".")
    return t.replace(".", ",")


def kg(mass_g):
    """Масса в кг для основной надписи (3 значащих после запятой, но не меньше 0,001)."""
    m = mass_g / 1000
    if m >= 1:
        return fm(m, 2)
    if m >= 0.01:
        return fm(m, 3)
    return fm(m, 4)


# ============================================================================================ штриховка ГОСТ 2.306
def HM(step=1.5, ang=45, phase=0.0):
    """Металл: наклонные линии под 45° (ang=135 - в другую сторону для смежной детали)."""
    return {"ang": [ang], "step": step, "phase": phase}


def HN(step=1.5, phase=0.0):
    """Неметалл: сетка (две системы линий 45°/135°); смежные детали - другой шаг или сдвиг."""
    return {"ang": [45, 135], "step": step, "phase": phase}


def HS():
    """Узкие сечения (< 2 мм на чертеже) - зачернить (ГОСТ 2.306)."""
    return {"solid": True}


def _orient(loops):
    """Ориентация по чётности вложенности: внешние - против часовой, отверстия - по часовой."""
    out = []
    for i, L in enumerate(loops):
        p = L[0] + (L[1] - L[0]) * 0.5
        depth = 0
        for j, M in enumerate(loops):
            if i != j and MPath(M).contains_point(p, radius=0):
                depth += 1
        x, y = L[:, 0], L[:, 1]
        area = 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))
        ccw = area > 0
        out.append(L if ccw == (depth % 2 == 0) else L[::-1])
    return out


def hatch(sh, loops, spec, lw=E.LW_THIN):
    """Штриховка области (контуры в мм листа, правило чётности) линиями под углами spec['ang'] с шагом spec['step']."""
    if not loops:
        return
    loops = _orient([np.asarray(L, float) for L in loops])
    verts, codes = [], []
    for L in loops:
        verts += [tuple(p) for p in L] + [tuple(L[0])]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(L) - 1) + [MPath.CLOSEPOLY]
    path = MPath(verts, codes)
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
        c0 = math.floor((min(cs) - spec["phase"]) / st) * st + spec["phase"]
        L = math.hypot(x1 - x0, y1 - y0) + 2
        cm = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
        c = c0
        while c <= max(cs) + 1e-9:
            base = cm + n * (c - np.dot(n, cm))
            segs.append([tuple(base - d * L), tuple(base + d * L)])
            c += st
    lc = LineCollection(segs, colors="k", linewidths=lw * E.PT, zorder=0.9)   # под контурами, стрелками и разрывами
    sh.ax.add_collection(lc)
    lc.set_clip_path(path, sh.ax.transData)


def wavy(sh, p, q, amp=0.7, per=6.0):
    """Сплошная волнистая тонкая линия обрыва ГОСТ 2.303 от p до q."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    L = np.linalg.norm(q - p)
    if L < 1e-6:
        return
    d = (q - p) / L
    n = np.array([-d[1], d[0]])
    t = np.linspace(0, L, max(8, int(L / per * 12)))
    pts = p[None, :] + t[:, None] * d[None, :] + (amp * np.sin(2 * math.pi * t / per))[:, None] * n[None, :]
    sh.ax.plot(pts[:, 0], pts[:, 1], color="k", lw=E.LW_THIN * E.PT)
    sh.segs.append((tuple(p), tuple(q)))


def clip_u(L, u0, u1):
    """Сазерленд-Ходжмен по полосе u0 <= u <= u1."""
    P = [tuple(p) for p in L]
    for c, keep in ((u0, lambda p: p[0] >= u0 - 1e-9), (u1, lambda p: p[0] <= u1 + 1e-9)):
        out = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            ia, ib = keep(a), keep(b)
            if ia != ib:
                t = (c - a[0]) / (b[0] - a[0])
                out.append((c, a[1] + t * (b[1] - a[1])))
            if ib:
                out.append(b)
        P = out
        if len(P) < 3:
            return None
    return np.array(P)


class GView(E.V):
    """Вид eskd + контуры сечений из Geo со штриховкой и обрывами."""

    def P(self, u, v):
        return self.p(u, v)

    def draw(self, lps, spec=None, clip=None, clipv=None, lw=E.LW_MAIN, brk=True, ls="-"):
        if clip:
            lps = [c for c in (clip_u(L, *clip) for L in lps) if c is not None]
        if clipv:
            lps = [c[:, ::-1] for c in (clip_u(L[:, ::-1], *clipv) for L in lps) if c is not None]
        if not lps:
            return []
        sheet_loops = []
        for L in lps:
            pts = [self.p(*p) for p in L]
            sheet_loops.append(np.array(pts))
            n = len(L)
            for i in range(n):
                pm, qm = L[i], L[(i + 1) % n]
                p, q = pts[i], pts[(i + 1) % n]
                onb = ((clip and any(abs(pm[0] - c) < 1e-6 and abs(qm[0] - c) < 1e-6 for c in clip)) or
                       (clipv and any(abs(pm[1] - c) < 1e-6 and abs(qm[1] - c) < 1e-6 for c in clipv)))
                if onb:
                    if brk:
                        wavy(self.sh, p, q)
                else:
                    self.sh.line(p, q, lw, ls=ls)
        if spec and spec.get("solid"):
            from matplotlib.patches import PathPatch
            lo = _orient(sheet_loops)
            verts, codes = [], []
            for L in lo:
                verts += [tuple(p) for p in L] + [tuple(L[0])]
                codes += [MPath.MOVETO] + [MPath.LINETO] * (len(L) - 1) + [MPath.CLOSEPOLY]
            self.sh.ax.add_patch(PathPatch(MPath(verts, codes), fc="k", ec="none", lw=0))
        elif spec:
            hatch(self.sh, sheet_loops, spec)
        return sheet_loops

    def box(self, u0, u1, v0, v1, lw=E.LW_MAIN, ls="-"):
        self.poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], lw, ls=ls)

    def draw_merged(self, lps, spec=None, lw=E.LW_MAIN, clip=None, clipv=None):
        """Одна деталь из нескольких тел модели: общий контур без внутренних границ (совпадающие участки рёбер
        разных контуров не рисуются), штриховка - единая. clip/clipv - обрыв по u/v (волнистая линия ГОСТ 2.303)."""
        if clip:
            lps = [c for c in (clip_u(L, *clip) for L in lps) if c is not None]
        if clipv:
            lps = [c[:, ::-1] for c in (clip_u(np.asarray(L)[:, ::-1], *clipv) for L in lps) if c is not None]
        if not lps:
            return
        for p, q in merged_edges(lps):
            onb = ((clip and any(abs(p[0] - c) < 1e-6 and abs(q[0] - c) < 1e-6 for c in clip)) or
                   (clipv and any(abs(p[1] - c) < 1e-6 and abs(q[1] - c) < 1e-6 for c in clipv)))
            if onb:
                wavy(self.sh, self.p(*p), self.p(*q))
            else:
                self.sh.line(self.p(*p), self.p(*q), lw)
        if spec:
            sl = [np.array([self.p(*p) for p in L]) for L in lps]
            if spec.get("solid"):
                pass
            else:
                hatch(self.sh, sl, spec)


def merged_edges(lps, tol=2e-3):
    """Рёбра контуров минус участки, совпадающие с рёбрами других контуров (внутренние границы тел одной детали)."""
    E_ = []
    for i, L in enumerate(lps):
        L = np.asarray(L, float)
        for j in range(len(L)):
            E_.append((i, L[j], L[(j + 1) % len(L)]))
    out = []
    for i, p, q in E_:
        d = q - p
        Ld = float(np.hypot(*d))
        if Ld < 1e-9:
            continue
        u = d / Ld
        n = np.array([-u[1], u[0]])
        cov = []
        for k, a, b in E_:
            if k == i:
                continue
            if abs(np.dot(a - p, n)) > tol or abs(np.dot(b - p, n)) > tol:
                continue
            ta, tb = sorted((np.dot(a - p, u) / Ld, np.dot(b - p, u) / Ld))
            ta, tb = max(ta, 0.0), min(tb, 1.0)
            if tb - ta > 1e-6:
                cov.append((ta, tb))
        cov.sort()
        t = 0.0
        for ta, tb in cov:
            if ta > t + 1e-6:
                out.append((p + u * Ld * t, p + u * Ld * ta))
            t = max(t, tb)
        if t < 1 - 1e-6:
            out.append((p + u * Ld * t, q))
    return out


# ============================================================================================ знаки
def pos(sh, tip, shelf, n, side="right"):
    """Номер позиции ГОСТ 2.109: точка на изображении детали, выноска, полка, номер шрифтом 5 над полкой."""
    s = str(n)
    w = E.cw(E.S50) * len(s) + 2.5
    sh.line(tip, shelf, E.LW_THIN)
    from matplotlib.patches import Circle
    sh.ax.add_patch(Circle(tip, 0.5, fc="k", ec="k"))
    x2 = shelf[0] + (w if side == "right" else -w)
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.8, s, va="bottom", size=E.S50)


def fcf_x(sh, x, y, cells, tip=None, side="left"):
    """eskd.fcf + знак радиального биения 'runout' (стрелка под 45°)."""
    if "runout" not in cells:
        return E.fcf(sh, x, y, cells, tip, side)
    h = 6.0
    xx = x
    for c in cells:
        if c == "runout":
            w = 7.0
            cx, cy = xx + w / 2, y + h / 2
            sh.line((cx - 1.6, cy - 1.8), (cx + 1.4, cy + 1.6), E.LW_THIN, track=False)
            sh.arrow((cx + 1.6, cy + 1.8), (1, 1.1), L=1.4, Wd=0.9)
        else:
            s = c
            w = E.cw(E.S25) * len(s) + 3
            sh.text(xx + w / 2, y + h / 2, s, size=E.S25)
        sh.poly([(xx, y), (xx + w, y), (xx + w, y + h), (xx, y + h)], E.LW_THIN, track=False)
        xx += w
    if tip is not None:
        p0 = {"left": (x, y + h / 2), "right": (xx, y + h / 2), "bottom": (x + 3.5, y), "top": (x + 3.5, y + h)}[side]
        sh.line(p0, tip, E.LW_THIN)
        sh.arrow(tuple(tip), np.array(tip) - np.array(p0), L=2.5, Wd=0.8)
    return xx - x


def label_note(sh, x, y, s, size=E.S35, ha="center"):
    sh.text(x, y, s, size=size, ha=ha)


def clear_hatch(sh, x0, y0, x1, y1):
    """Разрыв штриховки (ГОСТ 2.306) под размерной линией/числом внутри заштрихованной области: белый прямоугольник
    (мм листа) поверх штриховки (zorder 0,9); линии контура (zorder 2) и стрелки, нанесённые позже (zorder 1), - поверх него.
    Вызывать ПОСЛЕ штриховки и ДО простановки размера."""
    from matplotlib.patches import Rectangle
    sh.ax.add_patch(Rectangle((min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0), fc="white", ec="none", lw=0,
                              zorder=1))


# ============================================================================================ замечания рецензента 13.11.2026
# (локальные помощники семейства rodarr; общая C:\WORK\gostlib\eskd.py не меняется)
def rough_on_hext(sh, x_surf, y, x_sign, s, size=E.S35):
    """Шероховатость на ГОРИЗОНТАЛЬНОЙ выносной линии (ГОСТ 2.309 п. 2.1, черт. 7): продолжение линии поверхности y
    от её конца x_surf до знака, вершина знака в (x_sign, y), знак над линией, значение под полкой.
    Для поверхностей, к которым наклонная выноска шла бы через штриховку (замечание 13.11, п. 6; eskd.rough_on_ext - то
    же для вертикальных)."""
    sgn = 1.0 if x_sign > x_surf else -1.0
    sh.line((x_surf, y), (x_sign + sgn * 2.0, y), E.LW_THIN)
    E.rough(sh, (x_sign, y), s, size=size)


def fcf_width(cells):
    """Ширина рамки допуска eskd.fcf / fcf_x, мм листа."""
    w = 0.0
    for c in cells:
        if c in ("flat", "par", "perp", "pos", "round", "conc", "sym", "runout"):
            w += 7.0
        else:
            m = c.endswith("(M)")
            s = c[:-3] if m else c
            w += E.cw(E.S25) * len(s) + 3 + (4 if m else 0)
    return w


def fcf_normal(sh, tip, nrm, L, cells):
    """Рамка допуска с выноской ПО НОРМАЛИ к поверхности (замечание 13.11, п. 5): tip - точка поверхности (мм листа),
    nrm - внешняя нормаль, L - длина выноски. Рамка - горизонтальная, выноска входит в середину её ближнего торца."""
    n = np.asarray(nrm, float) / np.linalg.norm(nrm)
    e = np.asarray(tip, float) + n * L
    w = fcf_width(cells)
    if n[0] <= 0:
        x, side = e[0] - w, "right"
    else:
        x, side = e[0], "left"
    return fcf_x(sh, x, e[1] - 3.0, cells, tip=tuple(tip), side=side)
