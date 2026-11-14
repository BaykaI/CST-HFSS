# -*- coding: utf-8 -*-
"""Мини-библиотека чертежей (matplotlib, мм на листе): лист A3/A4, рамка и штамп, виды, размеры, разрезы,
таблицы, проверка наездов текста на линии и на другой текст. Чертёж строится параметрически, не из STEP."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle, Arc
from matplotlib.backends.backend_pdf import PdfPages

LW_MAIN, LW_THIN = 0.5, 0.25          # мм -> толщины линий в pt задаём ниже
PT = 72 / 25.4


class Sheet:
    def __init__(self, fmt="A3", title="", code="", material="", scale="1:1", mass="", sheet="1", sheets="1", product="",
                 notes=None):
        self.W, self.H = {"A3": (420, 297), "A4": (297, 210)}[fmt]
        self.fig = plt.figure(figsize=(self.W / 25.4, self.H / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, self.W)
        self.ax.set_ylim(0, self.H)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.texts, self.segs = [], []
        self.fs = 3.5 * PT * 0.82     # шрифт 3,5 мм
        self.product = product
        self._frame(title, code, material, scale, mass, sheet, sheets)
        if notes:
            self.notes(notes)

    # ---------------------------------------------------------------- примитивы
    def line(self, p, q, w=LW_MAIN, ls="-", c="k", track=True):
        self.ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=w * PT, ls=ls, solid_capstyle="butt")
        if track:
            self.segs.append((tuple(p), tuple(q)))

    def poly(self, pts, w=LW_MAIN, closed=True, fill=None, hatch=None, track=True):
        pts = list(pts)
        if fill or hatch:
            self.ax.add_patch(Polygon(pts, closed=True, fc=fill or "none", ec="k" if hatch else "none", hatch=hatch, lw=0))
        seq = pts + ([pts[0]] if closed else [])
        for p, q in zip(seq[:-1], seq[1:]):
            self.line(p, q, w, track=track)

    def rect(self, x, y, w, h, lw=LW_MAIN, hatch=None):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], lw, hatch=hatch)

    def circle(self, c, r, lw=LW_MAIN, ls="-"):
        self.ax.add_patch(Circle(c, r, fc="none", ec="k", lw=lw * PT, ls=ls))
        n = 24
        a = np.linspace(0, 2 * np.pi, n + 1)
        for i in range(n):
            self.segs.append(((c[0] + r * np.cos(a[i]), c[1] + r * np.sin(a[i])),
                              (c[0] + r * np.cos(a[i + 1]), c[1] + r * np.sin(a[i + 1]))))

    def center(self, p, q):
        self.line(p, q, LW_THIN, ls=(0, (12, 3, 2, 3)), track=False)

    def cross(self, c, r):
        self.center((c[0] - r - 2, c[1]), (c[0] + r + 2, c[1]))
        self.center((c[0], c[1] - r - 2), (c[0], c[1] + r + 2))

    def text(self, x, y, s, ha="center", va="center", size=1.0, rot=0, bold=False, track=True):
        t = self.ax.text(x, y, s, ha=ha, va=va, fontsize=self.fs * size, rotation=rot,
                         fontweight="bold" if bold else "normal", family="DejaVu Sans")
        if track:
            self.texts.append(t)
        return t

    def arrow(self, tip, direction, L=3.0, Wd=0.9):
        d = np.array(direction, float)
        d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        b = np.array(tip) - d * L
        self.ax.add_patch(Polygon([tip, b + n * Wd / 2, b - n * Wd / 2], closed=True, fc="k", ec="k", lw=0))

    # ---------------------------------------------------------------- размеры
    def dim(self, p, q, off, s, orient="h", tpos=0.5, size=1.0):
        """Линейный размер между p и q; off - вынос размерной линии (мм листа, знак = сторона)."""
        p, q = np.array(p, float), np.array(q, float)
        if orient == "h":
            y = p[1] + off if off else p[1]
            yl = max(p[1], q[1]) + off if off > 0 else min(p[1], q[1]) + off
            a, b = np.array([p[0], yl]), np.array([q[0], yl])
            ext = 1.5 * np.sign(off) if off else 0
            self.line(p, (p[0], yl + ext), LW_THIN)
            self.line(q, (q[0], yl + ext), LW_THIN)
            d = np.array([1.0, 0])
            tx = a + (b - a) * tpos + np.array([0, 1.8])
            rot = 0
        else:
            xl = max(p[0], q[0]) + off if off > 0 else min(p[0], q[0]) + off
            a, b = np.array([xl, p[1]]), np.array([xl, q[1]])
            ext = 1.5 * np.sign(off)
            self.line(p, (xl + ext, p[1]), LW_THIN)
            self.line(q, (xl + ext, q[1]), LW_THIN)
            d = np.array([0, 1.0])
            tx = a + (b - a) * tpos + np.array([-1.8, 0])
            rot = 90
        Ld = np.linalg.norm(b - a)
        Lt = 1.75 * len(s) * size + 2.0          # длина текста на листе, мм (оценка)
        if Lt > Ld and tpos == 0.5:              # не влезает между выносными - выносим за размер
            tpos = 1.0 + (Lt / 2 + 3.0) / max(Ld, 1e-6)
            tx = a + (b - a) * tpos + (np.array([0, 1.8]) if orient == "h" else np.array([-1.8, 0]))
            self.line(tuple(b), tuple(a + (b - a) * (1.0 + (Lt + 3.0) / max(Ld, 1e-6))), LW_THIN)
        self.line(a, b, LW_THIN)
        if Ld > 8:
            self.arrow(tuple(a), -d * np.sign((b - a) @ d))
            self.arrow(tuple(b), d * np.sign((b - a) @ d))
        else:      # короткий размер - стрелки снаружи
            sg = np.sign((b - a) @ d)
            self.arrow(tuple(a), d * sg)
            self.arrow(tuple(b), -d * sg)
            self.line(tuple(a - d * sg * 5), tuple(b + d * sg * 5), LW_THIN)
        self.text(tx[0], tx[1], s, rot=rot, size=size, va="bottom" if orient == "h" else "center",
                  ha="center" if orient == "h" else "right")

    def leader(self, tip, txt_pos, s, ha="left"):
        self.line(tip, txt_pos, LW_THIN)
        self.arrow(tuple(tip), np.array(tip) - np.array(txt_pos), L=2.5, Wd=0.8)
        w = 1.9 * len(s) * (self.fs / (3.5 * PT * 0.82)) + 1
        x2 = txt_pos[0] + (w if ha == "left" else -w)
        self.line(txt_pos, (x2, txt_pos[1]), LW_THIN)
        self.text((txt_pos[0] + x2) / 2, txt_pos[1] + 0.6, s, va="bottom")

    def label(self, x, y, s):
        """Обозначение вида/разреза."""
        self.text(x, y, s, size=1.3)

    # ---------------------------------------------------------------- рамка, штамп, таблицы, тексты
    def _frame(self, title, code, material, scale, mass, sheet, sheets):
        W, H = self.W, self.H
        self.rect(20, 5, W - 25, H - 10, 0.7)
        x0, y0 = W - 5 - 185, 5
        # штамп 185 x 40
        rows = [(0, 40), (185, 40)]
        self.rect(x0, y0, 185, 40, 0.7)
        for yy in (8, 16, 24, 32):
            self.line((x0, y0 + yy), (x0 + 65, y0 + yy), LW_THIN, track=False)
        self.line((x0 + 65, y0), (x0 + 65, y0 + 40), 0.7, track=False)
        self.line((x0 + 65, y0 + 25), (x0 + 185, y0 + 25), 0.7, track=False)
        self.line((x0 + 135, y0), (x0 + 135, y0 + 25), 0.7, track=False)
        self.line((x0 + 135, y0 + 15), (x0 + 185, y0 + 15), LW_THIN, track=False)
        self.line((x0 + 160, y0 + 15), (x0 + 160, y0 + 25), LW_THIN, track=False)
        self.line((x0 + 135, y0 + 20), (x0 + 185, y0 + 20), LW_THIN, track=False)
        for i, (k, v) in enumerate((("Разраб.", "Claude"), ("Пров.", ""), ("Т.контр.", ""), ("Утв.", ""))):
            yy = y0 + 28 - i * 8
            self.text(x0 + 2, yy, k, ha="left", size=0.8, track=False)
            self.text(x0 + 22, yy, v, ha="left", size=0.8, track=False)
        self.text(x0 + 125, y0 + 32.5, code, size=1.3, bold=True, track=False)
        self.text(x0 + 100, y0 + 15, title, size=1.25, track=False)
        self.text(x0 + 100, y0 + 6, material, size=0.9, track=False)
        self.text(x0 + 147.5, y0 + 22.5, "Масса", size=0.75, track=False)
        self.text(x0 + 172.5, y0 + 22.5, "Масштаб", size=0.75, track=False)
        self.text(x0 + 147.5, y0 + 17.5, mass, size=0.85, track=False)
        self.text(x0 + 172.5, y0 + 17.5, scale, size=0.85, track=False)
        self.text(x0 + 160, y0 + 9, "Лист %s   Листов %s" % (sheet, sheets), size=0.8, track=False)
        self.text(x0 + 160, y0 + 3, self.product, size=0.8, track=False)

    def notes(self, lines, x=None, y=None, w=150):
        x = x if x is not None else self.W - 5 - 185
        y = y if y is not None else 52
        yy = y + 6 * (len(lines) - 1)
        for i, s in enumerate(lines, 1):
            self.text(x, yy, "%d. %s" % (i, s), ha="left", size=0.9)
            yy -= 6

    def table(self, x, y, cols, rows, widths, h=7):
        """Таблица: левый верхний угол (x, y)."""
        n = len(rows) + 1
        W = sum(widths)
        self.rect(x, y - n * h, W, n * h, LW_MAIN)
        for i in range(1, n):
            self.line((x, y - i * h), (x + W, y - i * h), LW_THIN, track=False)
        xx = x
        for wcol in widths[:-1]:
            xx += wcol
            self.line((xx, y), (xx, y - n * h), LW_THIN, track=False)
        for r, row in enumerate([cols] + rows):
            xx = x
            for wcol, cell in zip(widths, row):
                self.text(xx + wcol / 2, y - r * h - h / 2, str(cell), size=0.85 if r else 0.85, bold=(r == 0),
                          track=False)
                xx += wcol

    # ---------------------------------------------------------------- проверка наездов
    def check(self):
        self.fig.canvas.draw()
        r = self.fig.canvas.get_renderer()
        inv = self.ax.transData.inverted()
        boxes = []
        for t in self.texts:
            bb = t.get_window_extent(r)
            (x0, y0), (x1, y1) = inv.transform([[bb.x0, bb.y0], [bb.x1, bb.y1]])
            boxes.append((min(x0, x1) + 0.3, min(y0, y1) + 0.3, max(x0, x1) - 0.3, max(y0, y1) - 0.3, t.get_text()))
        bad = []
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                a, b = boxes[i], boxes[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    bad.append("текст/текст: «%s» и «%s»" % (a[4], b[4]))
        for (x0, y0, x1, y1, s) in boxes:
            for p, q in self.segs:
                for t_ in np.linspace(0, 1, 9):
                    px, py = p[0] + (q[0] - p[0]) * t_, p[1] + (q[1] - p[1]) * t_
                    if x0 < px < x1 and y0 < py < y1:
                        bad.append("текст/линия: «%s» около (%.0f, %.0f)" % (s, px, py))
                        break
                else:
                    continue
                break
        return bad

    def to_dxf(self, path):
        """DXF листа: отрезки (слой CONTOUR), окружности (слой HOLES), тексты (слой TEXT). Мм листа."""
        import ezdxf
        doc = ezdxf.new("R2010")
        doc.layers.add("CONTOUR", color=7)
        doc.layers.add("TEXT", color=3)
        doc.layers.add("HOLES", color=1)
        msp = doc.modelspace()
        for p, q in self.segs:
            msp.add_line(p, q, dxfattribs={"layer": "CONTOUR"})
        for patch in self.ax.patches:
            if isinstance(patch, Circle):
                msp.add_circle(patch.center, patch.radius, dxfattribs={"layer": "HOLES"})
        for t in self.ax.texts:
            x, y = t.get_position()
            msp.add_text(t.get_text(), dxfattribs={"layer": "TEXT", "height": 2.5, "rotation": t.get_rotation()}).set_placement(
                (x, y))
        doc.saveas(str(path))

    def save(self, pdf=None, png=None):
        if pdf is not None:
            pdf.savefig(self.fig)
        if png:
            self.fig.savefig(png, dpi=110)
        plt.close(self.fig)
