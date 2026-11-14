# -*- coding: utf-8 -*-
"""Комплект чертежей ЕСКД для 4 пакетов патч-антенны 2,45 ГГц с круговой поляризацией (семейство patch24, номера 281-299).

Геометрия плат берётся ТОЛЬКО из файлов фотошаблонов (Gerber RS-274X) и файлов сверловки (Excellon) пакетов
(01_Gerber_Rezonit), толщины и сборка - из ЗАКАЗ_README.txt/ПАСПОРТ.txt пакетов и параметров
C:\\WORK\\patch24\\thick_fr4\\final_*.json. Генераторы пакетов не перезапускаются, eskd.py не меняется.

Документы на пакет: сборочный чертёж антенны (СБ, с таблицей состава) + чертёж каждой платы (ГОСТ 2.417).
Выход в <пакет>\\03_Чертежи: Чертежи_ЕСКД_<обозначение антенны>.pdf, PNG и DXF каждого листа, README.txt.
Запуск: "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" eskd_patch24.py  (PYTHONIOENCODING=utf-8)"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import matplotlib
from matplotlib.patches import PathPatch, Rectangle, Circle
from matplotlib.path import Path as MPath
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\WORK\gostlib")
import eskd as E  # noqa: E402

matplotlib.rcParams["hatch.linewidth"] = 0.35
LIB = Path.home() / "Desktop" / "Антенны в продакшн" / "Патчи"
SRC = Path(r"C:\WORK\patch24\thick_fr4")
RHO_FR4, RHO_CU, T_CU = 1.85e-3, 8.9e-3, 0.035      # г/мм³, мм
HATCH_CU = "////"                                    # медь (металл) - 45°
HATCH_FR4 = "xxxx"                                   # стеклотекстолит (неметалл) - в клетку, ГОСТ 2.306
LOG = []
TOL_CONTOUR = "±0,2"     # контур плат: допущение 14.11 (как в пакетах плат clover4/eeg/meteo того же завода), см. ТТ п. 2

def f2(v, nd=2):
    s = ("%.*f" % (nd, round(v, nd) + 0.0)).rstrip("0").rstrip(".")
    return s.replace(".", ",")


def f2z(v):
    return ("%.2f" % v).replace(".", ",")


# ============================================================================== разбор Gerber / Excellon
def parse_gbr(p):
    """-> список элементов: ('region', [(x,y)...], pol) | ('circle', x, y, d, pol) | ('outline', [(x,y)...])."""
    ap, cur, pol, out = {}, None, "D", []
    reg, inreg, path = [], False, []
    for ln in Path(p).read_text(encoding="ascii").split("\n"):
        ln = ln.strip()
        m = re.match(r"%ADD(\d+)C,([\d.]+)\*%", ln)
        if m:
            ap[int(m.group(1))] = float(m.group(2))
            continue
        if ln.startswith("%LP"):
            pol = ln[3]
            continue
        if ln == "G36*":
            inreg, reg = True, []
            continue
        if ln == "G37*":
            out.append(("region", reg[:-1] if reg[0] == reg[-1] else reg, pol))
            inreg = False
            continue
        m = re.match(r"^D(\d+)\*$", ln)
        if m:
            cur = int(m.group(1))
            continue
        m = re.match(r"X(-?\d+)Y(-?\d+)D0([123])\*", ln)
        if m:
            x, y, d = int(m.group(1)) / 1e6, int(m.group(2)) / 1e6, m.group(3)
            if inreg:
                reg.append((x, y))
            elif d == "3":
                out.append(("circle", x, y, ap[cur], pol))
            else:
                path.append((x, y))
    if path:
        out.append(("outline", path[:-1] if path[0] == path[-1] else path))
    return out


def parse_drl(p):
    tools, cur, holes = {}, None, []
    if not Path(p).exists():
        return holes
    for ln in Path(p).read_text(encoding="ascii").split("\n"):
        m = re.match(r"T(\d+)C([\d.]+)", ln)
        if m:
            tools[int(m.group(1))] = float(m.group(2))
            continue
        m = re.match(r"^T(\d+)$", ln.strip())
        if m:
            cur = tools[int(m.group(1))]
            continue
        m = re.match(r"X([\d.\-]+)Y([\d.\-]+)", ln)
        if m:
            holes.append((float(m.group(1)), float(m.group(2)), cur))
    return holes


def read_board(d):
    d = Path(d)
    n = d.name
    ol = [e for e in parse_gbr(d / (n + "_Contour.gko")) if e[0] == "outline"][0][1]
    xs, ys = [p[0] for p in ol], [p[1] for p in ol]
    S = max(xs) - min(xs)
    assert abs(S - (max(ys) - min(ys))) < 1e-6
    top = parse_gbr(d / (n + "_Top.gtl")) if (d / (n + "_Top.gtl")).exists() else []
    bot = parse_gbr(d / (n + "_Bot.gbl")) if (d / (n + "_Bot.gbl")).exists() else []
    npth, pth = parse_drl(d / (n + "_NPTH.drl")), parse_drl(d / (n + "_PTH.drl"))
    return dict(name=n, S=S, top=top, bot=bot, npth=npth, pth=pth)


def patch_geom(region):
    """Патч со срезанными углами: сторона a, катет среза b, какие углы срезаны (+-1, +-1) относительно центра."""
    pts = np.array(region)
    x0, x1, y0, y1 = pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max()
    a = x1 - x0
    hor = [abs(pts[i][0] - pts[i - 1][0]) for i in range(len(pts)) if abs(pts[i][1] - pts[i - 1][1]) < 1e-9]
    b = a - max(hor)
    corners = []
    for sx, cx in ((-1, x0), (1, x1)):
        for sy, cy in ((-1, y0), (1, y1)):
            if not any(abs(p[0] - cx) < 1e-6 and abs(p[1] - cy) < 1e-6 for p in pts):
                corners.append((sx, sy))
    return a, b, corners, ((x0 + x1) / 2, (y0 + y1) / 2)


# ============================================================================== вспомогательные построения
class VV(E.V):
    """Вид платы: p(x, y) = (ox + k·x', oy + k·y), x' = S - x при mirror (вид со стороны 2)."""

    def __init__(self, sh, ox, oy, k, S, mirror=False):
        super().__init__(sh, ox, oy, k)
        self.S, self.m = S, mirror

    def p(self, x, y):
        return (self.ox + self.k * ((self.S - x) if self.m else x), self.oy + self.k * y)


def hatch_path(sh, outer_list, holes_list, hatch, zorder=1):
    """Штриховка области с вырезами: outer_list - список контуров (мм листа), holes_list - окружности (c, r)."""
    verts, codes = [], []
    for poly in outer_list:
        verts += list(poly) + [poly[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(poly) - 1) + [MPath.CLOSEPOLY]
    for (c, r) in holes_list:
        a = np.linspace(0, -2 * np.pi, 49)            # обход в обратную сторону - вырез
        ring = [(c[0] + r * np.cos(t), c[1] + r * np.sin(t)) for t in a]
        verts += ring
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(ring) - 2) + [MPath.CLOSEPOLY]
    sh.ax.add_patch(PathPatch(MPath(verts, codes), fc="none", ec="k", hatch=hatch, lw=0, zorder=zorder))


def white(t, pad=0.5):
    t.set_bbox(dict(fc="white", ec="none", pad=pad))
    t.set_zorder(5)


def pos(sh, tip, shelf, n, left=False):
    """Номер позиции ГОСТ 2.109: точка на детали, линия-выноска, полка, номер шрифтом 5."""
    sh.ax.add_patch(Circle(tip, 0.55, fc="k", ec="k", zorder=4))
    sh.line(tip, shelf, E.LW_THIN)
    w = 7.0
    x2 = shelf[0] - w if left else shelf[0] + w
    sh.line(shelf, (x2, shelf[1]), E.LW_THIN)
    sh.text((shelf[0] + x2) / 2, shelf[1] + 0.9, str(n), va="bottom", size=E.S50)


def nb(items):
    out = []
    for s in items:
        s = s.replace(" × ", "\u00a0×\u00a0").replace(" = ", "\u00a0=\u00a0")
        s = re.sub(r"(\d) (мм|мкм|МГц|шт\.)", "\\1\u00a0\\2", s)
        s = re.sub(r"(поз\.|отв\.|⌀) (\d)", "\\1\u00a0\\2", s)
        out.append(s)
    return out


def finish(sh, pdf, out_dir, stem):
    bad = sh.check()
    LOG.append("%s: %s" % (stem, "check() = 0" if not bad else "НАЕЗДЫ %d" % len(bad)))
    LOG.extend("    " + b for b in bad)
    sh.to_dxf(out_dir / (stem + ".dxf"))
    sh.save(pdf, out_dir / (stem + ".png"))
    return bad


def mass_board(S, t, holes, cu_area):
    v = S * S * t - sum(np.pi * d * d / 4 * t for _, _, d in holes)
    return v * RHO_FR4 + cu_area * T_CU * RHO_CU


def poly_area(pts):
    p = np.array(pts)
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1)))


def corner_cut_dim(sh, corner, c, sgn, s1, count, shelf_x, shelf_y, drop=8.0):
    """Срез 45° нижнего угла (мм листа): corner - вершина несрезанного угла, c - катет, sgn=+1 правый угол, -1 левый.
    Размер вертикального катета между горизонтальными выносными линиями (снаружи от контура, в сторону sgn),
    стрелки снаружи, «c×45°» на полке выноски, под полкой - количество (как eskd.chamfer_dim, ГОСТ 2.307 п. 7.6;
    замечание рецензента 13.11.2026). shelf_x=None - полка в 8 мм правее размерной линии."""
    xc, yb = corner
    xd = xc + sgn * drop
    p_lo = (xc - sgn * c, yb)                       # конец среза на нижней кромке
    p_hi = (xc, yb + c)                             # конец среза на боковой кромке
    sh.line(p_lo, (xd + sgn * 1.5, yb), E.LW_THIN)
    sh.line(p_hi, (xd + sgn * 1.5, yb + c), E.LW_THIN)
    if c > 8:                                       # стрелки внутри
        sh.line((xd, yb), (xd, yb + c), E.LW_THIN)
        sh.arrow((xd, yb), (0, -1))
        sh.arrow((xd, yb + c), (0, 1))
    else:
        sh.line((xd, yb - 4), (xd, yb + c + 4), E.LW_THIN)
        sh.arrow((xd, yb), (0, 1))
        sh.arrow((xd, yb + c), (0, -1))
    pos = ((xd + 8) if shelf_x is None else shelf_x, shelf_y)
    sh.leader((xd, yb + c / 2), pos, s1, arrow=False)
    if count:
        wsh = E.cw(E.S35) * len(s1) + 2
        sh.text(pos[0] + wsh / 2, pos[1] - 0.8, count, va="top")


# ============================================================================== чертёж платы (ГОСТ 2.417)
def board_sheet(pdf, out_dir, stem, doc):
    """doc: code, title, t, bd (разобранная плата, номинал), variants [(обозн., a, b, папка)], kind, gerber_dir, hand."""
    bd, S, t, kind = doc["bd"], doc["bd"]["S"], doc["t"], doc["kind"]
    k = 2.0
    Bs = S * k
    holes_all = [(x, y, d, False) for x, y, d in bd["npth"]] + [(x, y, d, True) for x, y, d in bd["pth"]]
    holes_all.sort(key=lambda h: (-h[2], round(h[1], 3), round(h[0], 3)))      # крупные сначала, затем по Y, X
    # ---- масса (номинал)
    cu = 0.0
    for side in (bd["top"], bd["bot"]):
        for e in side:
            if e[0] == "region" and e[2] == "D":
                cu += poly_area(e[1])
            elif e[0] == "circle":
                cu += (1 if e[4] == "D" else -1) * np.pi * e[3] ** 2 / 4
    mass = mass_board(S, t, [(x, y, d) for x, y, d, _ in holes_all], cu)
    has_top = bool(bd["top"])
    has_bot = bool(bd["bot"])
    sh = E.Sheet("A3", title=doc["title"], code=doc["code"], material="Стеклотекстолит FR4 Tg135, %s мм" % f2(t, 1),
                 scale=E.scale_str(k), mass=f2(mass / 1000, 3))
    x_left, y_top = 50.0, 262.0
    oy = y_top - Bs
    v = VV(sh, x_left, oy, k, S)
    c0 = S / 2
    # ---- главный вид (сторона 1)
    v.rect(0, 0, S, S)
    v.center((c0, -3), (c0, S + 3))
    v.center((-3, c0), (S + 3, c0))
    patch = None
    for e in bd["top"]:
        if e[0] == "region":
            pts = [v.p(*q) for q in e[1]]
            inside = MPath(e[1]).contains_point
            hatch_path(sh, [pts], [(v.p(x, y), d / 2 * k) for x, y, d, _ in holes_all if inside((x, y))], HATCH_CU)
            sh.poly(pts, E.LW_MAIN)
            patch = patch_geom(e[1])
    discs_top = [e for e in bd["top"] if e[0] == "circle" and e[4] == "D"]
    for e in discs_top:
        if patch is not None:
            continue                                  # площадка внутри патча - часть патча
        cc = v.p(e[1], e[2])
        hatch_path(sh, [[(cc[0] + e[3] / 2 * k * np.cos(a), cc[1] + e[3] / 2 * k * np.sin(a))
                         for a in np.linspace(0, 2 * np.pi, 72, endpoint=False)]],
                   [(v.p(x, y), d / 2 * k) for x, y, d, _ in holes_all
                    if np.hypot(x - e[1], y - e[2]) < e[3] / 2], HATCH_CU)
        sh.circle(cc, e[3] / 2 * k)
    for x, y, d, plated in holes_all:
        sh.ax.add_patch(Circle(v.p(x, y), d / 2 * k, fc="white", ec="none", zorder=1.5))
        v.circle(x, y, d / 2)
        if plated:
            pass
    # ---- номера отверстий
    for i, (x, y, d, pl) in enumerate(holes_all, 1):
        dx, dy = np.sign(x - c0), np.sign(y - c0)
        if dx == 0 and dy == 0:
            dx, dy = 1, 1
        if dx == 0:
            dx, dy = 1, 0
        if dy == 0:
            dx, dy = (1, 1) if dx > 0 else (-1, 1)
        r = d / 2 * k + 2.4
        for e in discs_top:
            if patch is None and np.hypot(e[1] - x, e[2] - y) < 1e-6:
                r = e[3] / 2 * k + 2.6
        px, py = v.p(x, y)
        tt = sh.text(px + dx * r * 0.85, py + dy * r * 0.85, str(i), size=E.S35)
        white(tt, 0.3)
    sh.text(x_left - 3.5, oy - 3.5, "0", size=E.S35)
    # ---- размеры главного вида
    v.dim((0, 0), (0, S), -12, f2(S) + TOL_CONTOUR, orient="v")          # габарит с допуском (замечание 13.11, п. 2)
    if patch is not None:
        a, b, corners, (pcx, pcy) = patch
        xL, xR, yB, yT = pcx - a / 2, pcx + a / 2, pcy - a / 2, pcy + a / 2
        # горизонтальный размер a: над платой (от левой и правой кромок патча)
        pl_top = [q for q in [(xL, yT), (xL, yT - b), (xR, yT), (xR, yT - b)]
                  if any(abs(q[0] - p[0]) < 1e-6 and abs(q[1] - p[1]) < 1e-6 for p in
                         [tuple(z) for z in [e for e in bd["top"] if e[0] == "region"][0][1]])]
        pL = [q for q in pl_top if abs(q[0] - xL) < 1e-6][0]
        pR = [q for q in pl_top if abs(q[0] - xR) < 1e-6][0]
        sh.dim(v.p(*pL), v.p(*pR), (y_top + 8) - max(v.p(*pL)[1], v.p(*pR)[1]),
               "a" if len(doc["variants"]) > 1 else f2(a))
        # вертикальный размер a: справа
        rB = [(xR, yB), (xR, yB + b)]
        rT = [(xR, yT), (xR, yT - b)]
        allp = [tuple(z) for z in [e for e in bd["top"] if e[0] == "region"][0][1]]
        qB = [q for q in rB if any(abs(q[0] - p[0]) < 1e-6 and abs(q[1] - p[1]) < 1e-6 for p in allp)][0]
        qT = [q for q in rT if any(abs(q[0] - p[0]) < 1e-6 and abs(q[1] - p[1]) < 1e-6 for p in allp)][0]
        sh.dim(v.p(*qB), v.p(*qT), (x_left + Bs + 10) - v.p(*qB)[0], "a" if len(doc["variants"]) > 1 else f2(a),
               orient="v")
        # срез угла: размером катета с выносными линиями (замечание рецензента 13.11.2026, п. 4)
        cr = [c for c in corners if c[1] < 0][0]                      # нижний срез
        s_b = ("b" if len(doc["variants"]) > 1 else f2(b)) + "×45°"
        corner_cut_dim(sh, v.p(xR if cr[0] > 0 else xL, yB), b * k, 1 if cr[0] > 0 else -1, s_b, "2 угла",
                       (x_left + Bs + 6) if cr[0] > 0 else v.p(xL, 0)[0] - 8 + 13,
                       (v.p(0, yB)[1] - 4) if cr[0] > 0 else oy - 9)
    for e in discs_top:
        if patch is not None:
            continue
        cc = v.p(e[1], e[2])
        r = e[3] / 2 * k
        sh.leader((cc[0] + r * 0.707, cc[1] - r * 0.707), (x_left + Bs + 6, cc[1] - 26), "⌀" + f2(e[3]))
        v.dim((c0, c0), (e[1], e[2]), (oy - 9) - v.p(c0, c0)[1], f2(e[1] - c0))
    # ---- вид сбоку (под главным): толщина, стрелка «Б»
    ys = oy - 22
    sh.rect(x_left, ys - t * k, Bs, t * k)
    sh.dim((x_left, ys - t * k), (x_left + Bs, ys - t * k), -9, f2(S) + TOL_CONTOUR)
    sh.dim((x_left + Bs, ys - t * k), (x_left + Bs, ys), 8, f2(t, 1) + "*", orient="v")   # толщина - по материалу
    if has_bot:
        ax_ = x_left + Bs * 0.78
        sh.line((ax_, ys + 13), (ax_, ys + 2.5), E.LW_THIN)
        sh.arrow((ax_, ys + 1.0), (0, -1), L=3.5, Wd=1.3)
        sh.text(ax_ - 4.5, ys + 9, "Б", size=E.S50)
    # ---- вид Б (сторона 2)
    if has_bot:
        xb = x_left + Bs + 48
        vb = VV(sh, xb, oy, k, S, mirror=True)
        E.view_label(sh, xb + Bs / 2, y_top + 9, "Б")
        vb.rect(0, 0, S, S)
        vb.center((c0, -3), (c0, S + 3))
        vb.center((-3, c0), (S + 3, c0))
        regions = [e for e in bd["bot"] if e[0] == "region" and e[2] == "D"]
        clears = [e for e in bd["bot"] if e[0] == "circle" and e[4] == "C"]
        cdisc = [e for e in bd["bot"] if e[0] == "circle" and e[4] == "D"]
        for e in regions:
            pts = [vb.p(*q) for q in e[1]]
            hatch_path(sh, [pts], [(vb.p(c[1], c[2]), c[3] / 2 * k) for c in clears], HATCH_CU)
            sh.poly(pts, E.LW_THIN)
            for c in clears:
                vb.circle(c[1], c[2], c[3] / 2, w=E.LW_MAIN)
        if not regions:
            for c in cdisc:
                cc = vb.p(c[1], c[2])
                ring = [(cc[0] + c[3] / 2 * k * np.cos(a), cc[1] + c[3] / 2 * k * np.sin(a))
                        for a in np.linspace(0, 2 * np.pi, 72, endpoint=False)]
                hatch_path(sh, [ring], [(vb.p(x, y), d / 2 * k) for x, y, d, _ in holes_all
                                        if np.hypot(x - c[1], y - c[2]) < c[3] / 2], HATCH_CU)
                vb.circle(c[1], c[2], c[3] / 2)
        for x, y, d, pl in holes_all:
            sh.ax.add_patch(Circle(vb.p(x, y), d / 2 * k, fc="white", ec="none", zorder=1.5))
            vb.circle(x, y, d / 2)
        # размеры вида Б
        if regions:
            g = {}
            for c in clears:
                g.setdefault(round(c[3], 3), []).append(c)
            for dia, lst in sorted(g.items(), key=lambda q: -len(q[1])):
                c = lst[0]
                cc = vb.p(c[1], c[2])
                r = c[3] / 2 * k
                n = len(lst)
                s = ("%d выреза ⌀%s" % (n, f2(dia))) if n > 1 else "Вырез ⌀%s" % f2(dia)
                if n > 1:                             # нижний левый угол вида -> вниз-влево
                    cc = min([vb.p(q[1], q[2]) for q in lst], key=lambda p: p[0] + p[1])
                    sh.leader((cc[0] - r * 0.707, cc[1] - r * 0.707), (cc[0] - 8, cc[1] - 16), s, ha="right")
                elif abs(c[1] - c0) < 1e-6:          # ключ (верх по центру) -> вверх
                    sh.leader((cc[0] + r * 0.707, cc[1] + r * 0.707), (cc[0] + 12, y_top + 6), s)
                else:                                 # под жилу -> вниз-влево
                    sh.leader((cc[0] + r * 0.707, cc[1] - r * 0.707), (cc[0] + 30, oy - 10), s, ha="left")
        else:
            for c in cdisc:
                cc = vb.p(c[1], c[2])
                r = c[3] / 2 * k
                if abs(c[1] - c0) < 1e-6:
                    sh.leader((cc[0] + r * 0.707, cc[1] + r * 0.707), (cc[0] + 16, cc[1] + 30), "⌀" + f2(c[3]))
                else:
                    sh.leader((cc[0] - r * 0.707, cc[1] - r * 0.707), (cc[0] - 12, cc[1] - 24), "⌀" + f2(c[3]),
                              ha="right")
                    vb.dim((c0, c0), (c[1], c[2]), (oy - 8) - vb.p(c0, c0)[1], f2(c[1] - c0))
    # ---- таблица отверстий
    rows = []
    for i, (x, y, d, pl) in enumerate(holes_all, 1):
        rows.append([str(i), f2(d), f2z(x), f2z(y), "есть" if pl else "нет"])
    yt = 108
    sh.table(25, yt, ["№ отв.", "⌀ отв., мм", "X, мм", "Y, мм", "Металлизация"], rows, [14, 19, 17, 17, 24], h=6.5,
             title="Таблица отверстий")
    # ---- таблица исполнений
    if len(doc["variants"]) > 1:
        vr = [[cd, f2z(a_), f2z(b_), gd] for cd, a_, b_, gd in doc["variants"]]
        sh.table(124, yt, ["Обозначение", "a, мм", "b, мм", "Фотошаблоны (папка)"], vr, [42, 13, 13, 34], h=6.5,
                 title="Таблица исполнений")
    # ---- ТТ
    sh.tnotes(nb(doc["tt"]), y=sh.stamp_top + 5)
    return finish(sh, pdf, out_dir, stem)


# ============================================================================== сборочный чертёж
def sb_sheet(pdf, out_dir, stem, P):
    k = 2.0
    S = P["S"]
    sh = E.Sheet("A3", title="Антенна микрополосковая\nСборочный чертёж", code=P["ant"] + "СБ", scale=E.scale_str(k),
                 mass="")
    # ---------------- разрез А-А (плоскость y = 0, взгляд в сторону +y), z = 0 - нижняя сторона платы 1
    xc, z0 = 112.0, 214.0 if P["kind"] == "air" else 216.0
    X = lambda x: xc + k * x
    Z = lambda z: z0 + k * z
    layers = P["layers"]                              # [(z0, z1, pos, holes_x[(x, d)])]
    for (za, zb, pn, hx) in layers:
        segs = [(-S / 2, S / 2)]
        for (hx_, hd) in sorted(hx):
            nseg = []
            for a, b in segs:
                if a < hx_ - hd / 2 < b:
                    nseg += [(a, hx_ - hd / 2), (hx_ + hd / 2, b)]
                else:
                    nseg.append((a, b))
            segs = nseg
        for a, b in segs:
            pts = [(X(a), Z(za)), (X(b), Z(za)), (X(b), Z(zb)), (X(a), Z(zb))]
            sh.poly(pts, E.LW_MAIN, hatch=HATCH_FR4)
    xf = P["xf"]
    # соединитель SMA (упрощённо, не рассекается): фланец 12,7, корпус, жила
    FL, FT = 12.7, 1.6
    sma_fl = (X(xf - FL / 2), Z(-FT), X(xf + FL / 2), Z(0))
    sh.ax.add_patch(Rectangle((sma_fl[0], sma_fl[1]), sma_fl[2] - sma_fl[0], sma_fl[3] - sma_fl[1], fc="white",
                              ec="none", zorder=2.6))
    for ln in [((xf - FL / 2, -FT), (xf + FL / 2, -FT)), ((xf - FL / 2, -FT), (xf - FL / 2, 0)),
               ((xf + FL / 2, -FT), (xf + FL / 2, 0))]:
        sh.line((X(ln[0][0]), Z(ln[0][1])), (X(ln[1][0]), Z(ln[1][1])))
        sh.ax.lines[-1].set_zorder(3)
    BW, BL = 6.35, 7.2
    sh.rect(X(xf - BW / 2), Z(-FT - BL), BW * k, BL * k)
    for dz in (1.5, 3.0, 4.5, 6.0):
        sh.line((X(xf - BW / 2), Z(-FT - dz)), (X(xf + BW / 2), Z(-FT - dz)), E.LW_THIN, track=False)
    zp = P["z_pin"]
    sh.rect(X(xf - 0.635), Z(0), 1.27 * k, zp * k)
    sh.center((X(xf), Z(-FT - BL - 3)), (X(xf), Z(zp + 2)))
    sh.center((X(0), Z(-FT - BL - 3)), (X(0), Z(P["H"] + 3)))
    # крепёж (за плоскостью разреза, виден)
    for sx in (-1, 1):
        xx = sx * P["corner"]
        for part in P["fasteners"]:
            za, zb, w, ls = part
            x0_, x1_ = xx - w / 2, xx + w / 2
            if za < 0 and x1_ > xf - FL / 2 and x0_ < xf + FL / 2:       # закрыто фланцем SMA
                if zb <= -FT or True:
                    x0_ = max(x0_, xf + FL / 2) if xx > xf else x0_
                    x1_ = min(x1_, xf - FL / 2) if xx < xf else x1_
                    if x1_ - x0_ < 0.2:
                        continue
                    sh.line((X(x0_), Z(za)), (X(x1_), Z(za)))
                    if x1_ == xx + w / 2:
                        sh.line((X(x1_), Z(za)), (X(x1_), Z(zb)))
                    if x0_ == xx - w / 2:
                        sh.line((X(x0_), Z(za)), (X(x0_), Z(zb)))
                    if zb < 0:
                        sh.line((X(x0_), Z(zb)), (X(x1_), Z(zb)))
                    continue
            sh.rect(X(x0_), Z(za), (x1_ - x0_) * k, (zb - za) * k)
    if P["kind"] == "air":                            # перемычка в центре
        sh.rect(X(-0.5), Z(-0.75), 1.0 * k, (P["H"] + 1.5) * k)
    E.view_label(sh, xc, Z(P["H"]) + 24, "А–А")
    # размеры разреза
    sh.dim((X(S / 2), Z(0)), (X(S / 2), Z(P["H"])), 40, f2(P["H"], 1) + "*", orient="v")
    sh.dim((X(0), Z(-FT - BL - 3)), (X(xf), Z(-FT - BL - 3)), -4, f2(xf) + "*")
    if P["kind"] == "air":
        sh.dim((X(-S / 2), Z(P["tA"])), (X(-S / 2), Z(P["tA"] + P["gap"])), -10, f2(P["gap"], 1) + "*", orient="v")
    # позиции на разрезе
    for (tip, shelf, n, left) in P["pos_sec"](X, Z):
        pos(sh, tip, shelf, n, left)
    # ---------------- вид сверху (под разрезом)
    yc = 112.0
    Xp = lambda x: xc + k * x
    Yp = lambda y: yc + k * y
    sh.rect(Xp(-S / 2), Yp(-S / 2), S * k, S * k)
    sh.center((Xp(-S / 2 - 4), Yp(0)), (Xp(S / 2 + 4), Yp(0)))
    sh.center((Xp(0), Yp(-S / 2 - 4)), (Xp(0), Yp(S / 2 + 4)))
    sh.poly([(Xp(x), Yp(y)) for x, y in P["patch_pts"]], E.LW_MAIN)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sh.circle((Xp(sx * P["corner"]), Yp(sy * P["corner"])), P["head_d"] / 2 * k)
    sh.circle((Xp(0), Yp(P["key"])), 1.6 / 2 * k)
    if P["kind"] == "air":
        sh.circle((Xp(0), Yp(0)), 1.0 / 2 * k)
    E.cutmark(sh, (Xp(-S / 2) - 12, Yp(0)), (1, 0), "А", (0, 1))
    E.cutmark(sh, (Xp(S / 2) + 12, Yp(0)), (-1, 0), "А", (0, 1))
    sh.dim((Xp(-S / 2), Yp(-S / 2)), (Xp(S / 2), Yp(-S / 2)), -9, f2(S) + "*", tpos=0.35)   # габариты СБ - справочные; число не на осевой
    sh.dim((Xp(S / 2), Yp(-S / 2)), (Xp(S / 2), Yp(S / 2)), 24, f2(S) + "*", orient="v")
    sh.leader((Xp(0) - 0.8, Yp(P["key"]) + 0.8), (Xp(-S / 2) + 4, Yp(S / 2) + 10), "Ключ ⌀1,6", ha="left")
    for (tip, shelf, n, left) in P["pos_plan"](Xp, Yp):
        pos(sh, tip, shelf, n, left)
    # ---------------- таблица состава
    sh.table(246, 287, ["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], P["bom"], [10, 42, 72, 10, 30],
             h=6.5)
    sh.tnotes(nb(P["tt"]), y=sh.stamp_top + 5)
    return finish(sh, pdf, out_dir, stem)


# ============================================================================== пакеты
def tt_board(kind, gdir, single=False, plated=False, variants=False, bot=False, none_cu=False):
    t = []
    if none_cu:
        t.append("Фольгу удалить полностью с обеих сторон.")
    elif single:
        t.append("Плата односторонняя: фольга медная 35 мкм только на стороне 2; металлизация отверстий отсутствует.")
    else:
        t.append("Фольга медная 35 мкм; проводящий рисунок - на стороне 1" + (" и стороне 2 (вид Б)." if bot else
                                                                            ", сторона 2 без меди."))
    t.append("Плата должна соответствовать ГОСТ 23752-79; класс точности 4 по ГОСТ Р 53429-2009 (предельные "
             "отклонения размеров отверстий и проводящего рисунка).")
    if not none_cu:
        t.append("Проводящий рисунок выполнять по файлам фотошаблонов из папки 01_Gerber_Rezonit\\%s; размеры на "
                 "чертеже - для контроля." % gdir)
    t.append("Координаты отверстий - от угла 0 (вид со стороны 1); диаметры отверстий - готовые%s." %
             (" (после металлизации)" if plated else ""))
    if not none_cu:
        if single:
            t.append("Вырезы в меди концентричны отверстиям; отступ меди от контура платы 0,3 мм.")
        t.append("Покрытие открытой меди - иммерсионное золото или горячее лужение.")
    t.append("Паяльную маску и маркировку не наносить" + ("; обозначение исполнения указать на бирке партии."
                                                         if variants else "."))
    t.append("* Размер для справок.")
    return t


def stack_pkg(folder, ant, nums, json_name, polar):
    """Пакет плат FR4 (А земля, Б проставка xN, В диск, Г патч x5 исполнений)."""
    F = json.load(open(SRC / json_name, encoding="utf-8"))
    G = LIB / folder / "01_Gerber_Rezonit"
    A, Bp, C = read_board(G / "A_GND"), read_board(G / "B_SPACER"), read_board(G / "C_DISC")
    pdirs = sorted(G.glob("D_PATCH_L*"), key=lambda p: float(p.name.split("_L")[1]))
    PB = [read_board(p) for p in pdirs]
    tA, tB, nB, tC, tD = F.get("tA", 1.6), F.get("tB", 1.6), int(F.get("nB", 3)), F.get("tC", 1.6), F["td"]
    H = tA + nB * tB + tC + tD
    assert abs(H - F["h"]) < 1e-6
    S = A["S"]
    c0 = S / 2
    w = S
    wd = 1 if w <= 20 else 2 if w <= 30 else 3 if w <= 50 else 4 if w <= 80 else 5
    cA, cB, cC, cD = ["МГТУ.75875%d.%d" % (wd, n) for n in nums]
    xf = [x for x, y, d in A["npth"] if abs(d - 1.5) < 1e-6][0] - c0
    corner = [x for x, y, d in A["npth"] if abs(d - 2.7) < 1e-6 and x > c0][0] - c0
    key = [y for x, y, d in A["npth"] if abs(d - 1.6) < 1e-6][0] - c0
    variants = []
    for i, pb in enumerate(PB, 1):
        reg = [e for e in pb["top"] if e[0] == "region"][0][1]
        a, b, corners, _ = patch_geom(reg)
        variants.append(("%s-%02d" % (cD, i), a, b, pb["name"]))
    nom = 2                                            # номинал - средний (eps 4,5)
    nom_code = variants[nom][0]
    docs = [
        dict(code=cA, title="Плата земли", t=tA, bd=A, kind="gnd", variants=[], short="Плата_земли",
             tt=tt_board("gnd", "A_GND", single=True, bot=True)),
        dict(code=cB, title="Плата-проставка", t=tB, bd=Bp, kind="spacer", variants=[], short="Плата_проставка",
             tt=tt_board("sp", "B_SPACER", none_cu=True)),
        dict(code=cC, title="Плата диска", t=tC, bd=C, kind="disc", variants=[], short="Плата_диска",
             tt=tt_board("disc", "C_DISC", plated=True)),
        dict(code=cD, title="Плата патча", t=tD, bd=PB[nom], kind="patch", variants=variants, short="Плата_патча",
             tt=tt_board("patch", "D_PATCH_L<a> (по исполнению)", variants=True)),
    ]
    reg = [e for e in PB[nom]["top"] if e[0] == "region"][0][1]
    ppts = [(x - c0, y - c0) for x, y in reg]
    zl = [(0, tA, 1, [(xf, 1.5)])]
    z = tA
    for i in range(nB):
        zl.append((z, z + tB, 2, [(xf, 1.5)]))
        z += tB
    zl.append((z, z + tC, 3, [(xf, 1.5)]))
    z += tC
    zl.append((z, z + tD, 4, []))
    zpin = tA + nB * tB + tC
    head_d, head_h, nut_h, nut_w, scr_l = 4.5, 1.7, 2.0, 5.0, 16.0
    fast = [(H, H + head_h, head_d, "-"), (-nut_h, 0, nut_w, "-"), (H - scr_l, -nut_h, 2.5, "-")]
    P = dict(kind="stack", ant=ant, S=S, H=H, xf=xf, corner=corner, key=key, layers=zl, z_pin=zpin, fasteners=fast,
             patch_pts=ppts, head_d=head_d)
    nSc = 4

    def pos_sec(X, Z):
        L = X(-S / 2) - 14
        R = X(S / 2) + 22
        return [((X(-14), Z(tA * 0.5)), (L, Z(-9)), 1, True),
                ((X(-10), Z(tA + tB * 0.5)), (L, Z(1.0)), 2, True),
                ((X(-14), Z(tA + nB * tB + tC * 0.5)), (L, Z(H + 2)), 3, True),
                ((X(-6), Z(H - tD * 0.5)), (L + 10, Z(H + 8)), 4, True),
                ((X(xf + 2.0), Z(-1.6 - 5.0)), (R, Z(-12)), 5, False),
                ((X(corner + 1.0), Z(H + head_h * 0.6)), (R, Z(H + 8)), 6, False),
                ((X(corner + 2.0), Z(-nut_h * 0.5)), (R, Z(-4.5)), 7, False)]

    def pos_plan(Xp, Yp):
        return []
    P["pos_sec"], P["pos_plan"] = pos_sec, pos_plan
    vtxt = ", ".join(v[0][-3:] for v in variants)
    P["bom"] = [
        ["", "", "Документация", "", ""],
        ["", ant + "СБ", "Сборочный чертёж", "", ""],
        ["", "", "Детали", "", ""],
        ["1", cA, "Плата земли", "1", ""],
        ["2", cB, "Плата-проставка", str(nB), ""],
        ["3", cC, "Плата диска", "1", ""],
        ["4", nom_code, "Плата патча", "1", "исп. по п. 5"],
        ["", "", "Прочие изделия", "", ""],
        ["5", "", "Соединитель коаксиальный типа SMA", "1", "розетка, фланец"],
        ["6", "", "Винт М2,5×16 полиамидный", str(nSc), ""],
        ["7", "", "Гайка М2,5 полиамидная", str(nSc), ""],
        ["", "", "Материалы", "", ""],
        ["8", "", "Проволока медная ⌀1,2", "0,01 м", "см. п. 3"],
        ["9", "", "Припой ПОС 61 ГОСТ 21931-76", "", "по потребности"],
    ]
    P["tt"] = [
        "Платы поз. 1-4 собрать в пакет без зазоров, совместив ключевые отверстия ⌀1,6 всех плат; патч платы поз. 4 - "
        "сверху. Поворот платы поз. 4 относительно ключа не допускается (меняется направление вращения %s "
        "поляризации)." % polar,
        "Фланец соединителя поз. 5 припаять к меди стороны 2 платы поз. 1 припоем поз. 9; жилу пропустить через "
        "отверстия плат поз. 1-3 и припаять к площадке платы поз. 3.",
        "Если жила соединителя выступает над фланцем менее чем на %s мм, нарастить её проволокой поз. 8." %
        f2(zpin, 1),
        "Пакет стянуть винтами поз. 6 с гайками поз. 7.",
        "Исполнение платы поз. 4 (%s) выбирают на первой антенне партии: центр рабочей полосы по КСВН - 2450 МГц; "
        "номинальное исполнение %s." % (vtxt, nom_code[-3:]),
        "* Размеры для справок.",
    ]
    return P, docs, [(cA, "Плата земли"), (cB, "Плата-проставка (%d шт.)" % nB), (cC, "Плата диска"),
                     (cD, "Плата патча, исполнения -01…-%02d" % len(variants))], dict(H=H, tA=tA, tB=tB, nB=nB, tC=tC,
                                                                                       tD=tD, xf=xf, S=S)


def air_pkg(folder, ant, cA, cB, json_name, polar):
    F = json.load(open(SRC / json_name, encoding="utf-8"))
    G = LIB / folder / "01_Gerber_Rezonit"
    A = read_board(G / "A_GND")
    pdirs = sorted(G.glob("B_PATCH_L*"), key=lambda p: float(p.name.split("_L")[1]))
    PB = [read_board(p) for p in pdirs]
    tA, gap, tB = F["hb"], F["ga"], F["td"]
    H = tA + gap + tB
    assert abs(H - F["h"]) < 1e-6
    S = A["S"]
    c0 = S / 2
    xf = [x for x, y, d in A["npth"] if abs(d - 1.5) < 1e-6][0] - c0
    corner = [x for x, y, d in A["npth"] if abs(d - 2.7) < 1e-6 and x > c0][0] - c0
    key = [y for x, y, d in A["npth"] if abs(d - 1.6) < 1e-6][0] - c0
    variants = []
    for i, pb in enumerate(PB, 1):
        reg = [e for e in pb["top"] if e[0] == "region"][0][1]
        a, b, corners, _ = patch_geom(reg)
        variants.append(("%s-%02d" % (cB, i), a, b, pb["name"]))
    nom = 1
    nom_code = variants[nom][0]
    docs = [
        dict(code=cA, title="Плата земли", t=tA, bd=A, kind="gnd", variants=[], short="Плата_земли",
             tt=tt_board("gnd", "A_GND", single=True, bot=True)),
        dict(code=cB, title="Плата патча", t=tB, bd=PB[nom], kind="patch", variants=variants, short="Плата_патча",
             tt=tt_board("patch", "B_PATCH_L<a> (по исполнению)", plated=True, variants=True, bot=True)),
    ]
    reg = [e for e in PB[nom]["top"] if e[0] == "region"][0][1]
    ppts = [(x - c0, y - c0) for x, y in reg]
    zl = [(0, tA, 1, [(xf, 1.5), (0, 1.2)]), (tA + gap, H, 2, [(0, 1.1)])]
    head_d, head_h, st_w = 4.5, 1.7, 5.0
    fast = [(H, H + head_h, head_d, "-"), (-head_h, 0, head_d, "-"), (tA, tA + gap, st_w, "-")]
    P = dict(kind="air", ant=ant, S=S, H=H, xf=xf, corner=corner, key=key, layers=zl, z_pin=tA + gap,
             fasteners=fast, patch_pts=ppts, head_d=head_d, tA=tA, gap=gap)

    def pos_sec(X, Z):
        L = X(-S / 2) - 24
        R = X(S / 2) + 24
        return [((X(-12), Z(tA * 0.5)), (L, Z(-6)), 1, True),
                ((X(-12), Z(tA + gap + tB * 0.5)), (L, Z(H + 7)), 2, True),
                ((X(0.0), Z(tA + gap * 0.7)), (X(-8), Z(H + 13)), 3, True),
                ((X(xf + 2.0), Z(-1.6 - 5.0)), (R, Z(-12)), 4, False),
                ((X(corner + 1.5), Z(tA + gap * 0.5)), (R, Z(tA + gap * 0.5)), 5, False),
                ((X(corner + 1.0), Z(H + head_h * 0.6)), (R, Z(H + 9)), 6, False)]

    def pos_plan(Xp, Yp):
        return []
    P["pos_sec"], P["pos_plan"] = pos_sec, pos_plan
    vtxt = ", ".join(v[0][-3:] for v in variants)
    P["bom"] = [
        ["", "", "Документация", "", ""],
        ["", ant + "СБ", "Сборочный чертёж", "", ""],
        ["", "", "Детали", "", ""],
        ["1", cA, "Плата земли", "1", ""],
        ["2", nom_code, "Плата патча", "1", "исп. по п. 6"],
        ["3", "", "Перемычка: проволока медная ⌀1,0", "1", "L = %s мм" % f2(H + 1.5, 1)],
        ["", "", "Прочие изделия", "", ""],
        ["4", "", "Соединитель коаксиальный типа SMA", "1", "розетка, фланец"],
        ["5", "", "Стойка М2,5×%s полиамидная" % f2(gap, 0), "4", "резьба внутр."],
        ["6", "", "Винт М2,5×4 полиамидный", "8", ""],
        ["", "", "Материалы", "", ""],
        ["7", "", "Проволока медная ⌀1,2", "0,01 м", "см. п. 1"],
        ["8", "", "Припой ПОС 61 ГОСТ 21931-76", "", "по потребности"],
    ]
    P["tt"] = [
        "Фланец соединителя поз. 4 припаять к меди стороны 2 платы поз. 1 припоем поз. 8; жилу нарастить проволокой "
        "поз. 7 до высоты %s мм над медью платы поз. 1." % f2(tA + gap, 1),
        "Перемычку поз. 3 вставить в центральное отверстие платы поз. 1 со стороны 1 и припаять к меди стороны 2.",
        "Плату поз. 2 надеть на перемычку патчем вверх, совместив ключевые отверстия ⌀1,6 плат; жилу припаять к диску "
        "стороны 2 платы поз. 2 до установки платы на стойки.",
        "Платы закрепить на стойках поз. 5 винтами поз. 6; высота стоек %s ± 0,1 мм, зазоры между стойками и платами "
        "не допускаются. Перемычку пропаять со стороны 1 платы поз. 2." % f2(gap, 1),
        "Поворот платы поз. 2 относительно ключа не допускается (меняется направление вращения %s поляризации)." % polar,
        "Исполнение платы поз. 2 (%s) выбирают на первой антенне партии: центр рабочей полосы по КСВН - 2450 МГц; "
        "номинальное исполнение %s." % (vtxt, nom_code[-3:]),
        "* Размеры для справок.",
    ]
    return P, docs, [(cA, "Плата земли"), (cB, "Плата патча, исполнения -01…-%02d" % len(variants))], \
        dict(H=H, tA=tA, gap=gap, tB=tB, xf=xf, S=S)


PKGS = [
    ("air", "Патч_КП_правая_срезанные_углы_воздух_2платы_FR4_2.4-2.5ГГц_2.45ГГц", "МГТУ.464656.281",
     ("МГТУ.758754.281", "МГТУ.758754.282"), "final_air.json", "правой"),
    ("air", "Патч_КП_левая_срезанные_углы_воздух_2платы_FR4_2.4-2.5ГГц_2.45ГГц", "МГТУ.464656.282",
     ("МГТУ.758754.281", "МГТУ.758754.283"), "final_air_L.json", "левой"),
    ("stack", "Патч_КП_правая_срезанные_углы_пакет5плат_FR4_Резонит_2.4-2.5ГГц_2.45ГГц", "МГТУ.464656.283",
     (281, 282, 283, 284), "final_rezonit.json", "правой"),
    ("stack", "Патч_КП_правая_срезанные_углы_пакет_FR4_верх1.2_2.4-2.5ГГц_2.45ГГц", "МГТУ.464656.284",
     (285, 286, 287, 288), "final_narrow_td12.json", "правой"),
]


def readme(out_dir, ant, folder, sheets, extra):
    L = ["Чертежи ЕСКД - %s" % folder, "",
         "Комплект конструкторских документов (ЕСКД) антенны %s. Оформление: рамка ГОСТ 2.301 (A3), основная "
         "надпись ГОСТ 2.104 (форма 1), шрифт ГОСТ 2.304 тип Б, масштабы ГОСТ 2.302, изображения ГОСТ 2.305, "
         "штриховка ГОСТ 2.306 (медь - 45°, стеклотекстолит - в клетку), размеры ГОСТ 2.307, ТТ ГОСТ 2.316, "
         "сборочный чертёж ГОСТ 2.109 (позиции, таблица состава), платы печатные ГОСТ 2.417 (класс точности 4 по "
         "ГОСТ Р 53429-2009)." % ant,
         "Каждый документ - отдельный лист со своим обозначением (форма 1). Графы «Разраб.», «Пров.», «Т.контр.», "
         "«Н.контр.», «Утв.», литера и организация не заполнены - заполняются при оформлении. Код организации МГТУ "
         "условный.", "",
         "Листы (Чертежи_ЕСКД_%s.pdf - все листы; PNG 110 dpi и DXF каждого листа - в мм листа, слои "
         "CONTOUR/TEXT/HOLES):" % ant]
    L += ["  %s - %s" % s for s in sheets]
    L += ["", "Источник размеров: файлы фотошаблонов и сверловки 01_Gerber_Rezonit (координаты отверстий, контуры меди),",
          "толщины плат и высота пакета - ЗАКАЗ_README.txt / ПАСПОРТ.txt пакета.", "",
          "Допущения (уточнить при оформлении):"]
    L += ["  - " + s for s in extra]
    L += ["", "Наглядные чертежи (без рамки, не документы ЕСКД) - сохранены рядом без изменений:"]
    L += ["  %s" % p.name for p in sorted(out_dir.glob("Чертежи_*.pdf")) if "ЕСКД" not in p.name]
    L += ["  *.dxf без номера - контур и медь плат 1:1 для завода (из генератора пакета)."]
    (out_dir / "README.txt").write_text("\n".join(L) + "\n", encoding="utf-8")


def main():
    only = sys.argv[1:]
    for kind, folder, ant, nums, js, polar in PKGS:
        if only and not any(o in ant for o in only):
            continue
        out = LIB / folder / "03_Чертежи"
        if kind == "air":
            P, docs, blist, geo = air_pkg(folder, ant, nums[0], nums[1], js, polar)
        else:
            P, docs, blist, geo = stack_pkg(folder, ant, nums, js, polar)
        for old in list(out.glob("[0-9][0-9]_МГТУ.*")):
            old.unlink()
        sheets = []
        pdfp = out / ("Чертежи_ЕСКД_%s.pdf" % ant)
        with PdfPages(pdfp) as pdf:
            stem = "01_%sСБ_Антенна" % ant
            sb_sheet(pdf, out, stem, P)
            sheets.append((stem, "%sСБ «Антенна микрополосковая. Сборочный чертёж», A3, М 2:1" % ant))
            for i, d in enumerate(docs, 2):
                stem = "%02d_%s_%s" % (i, d["code"], d["short"])
                board_sheet(pdf, out, stem, d)
                ex = ", исполнения -01…-%02d" % len(d["variants"]) if d["variants"] else ""
                sheets.append((stem, "%s «%s»%s, A3, М 2:1" % (d["code"], d["title"], ex)))
        extra = [
            "соединитель SMA, винты, гайки, стойки показаны упрощённо, их габариты на разрезе условные "
            "(покупные изделия, размеры не задаются);",
            "плотность FR4 1,85 г/см³ для расчёта массы плат; масса антенны не указана (масса SMA неизвестна);",
            "класс точности 4 по ГОСТ Р 53429-2009 и общие ТУ ГОСТ 23752-79 - назначены (в пакете не заданы);",
            "предельные отклонения контура плат ±0,2 мм - назначены 14.11.2026 (в пакете не заданы; как у плат "
            "других пакетов того же изготовителя); толщина плат - справочная, по материалу;",
            "ферритовая защёлка на кабель в состав антенны не включена (относится к кабелю).",
        ]
        if kind == "air":
            extra += ["винт М2,5×4: плата 1,5 мм + ввинчивание не более половины стойки 5 мм (длина в пакете не задана);",
                      "плата земли МГТУ.758754.281 одна и та же для правой и левой поляризации (Gerber совпадают).",
                      "длина перемычки 9,5 мм - по паспорту (пакет 8,0 мм + по 0,75 мм на пайку)."]
        else:
            extra += ["винт М2,5×16 с гайкой - по паспорту варианта «верх 1,2» (для пакета Резонит длина не задана, "
                      "принята та же);",
                      "исполнения платы патча -01…-05 по возрастанию стороны a; номинал -03 (Dk 4,5)."]
        readme(out, ant, folder, sheets, extra)
        print(ant, "->", pdfp)
    log = Path(r"C:\WORK\gost_redo\patch24\check.log")
    log.write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print("\n".join(LOG))


if __name__ == "__main__":
    main()
