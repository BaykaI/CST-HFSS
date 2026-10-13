# -*- coding: utf-8 -*-
"""Мини-библиотека чертежей (matplotlib, мм на листе): лист A3/A4, рамка и штамп, виды, размеры, разрезы,
таблицы, проверка наездов текста на линии и на другой текст. Чертёж строится параметрически, не из STEP."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle, Arc
from matplotlib.backends.backend_pdf import PdfPages

from matplotlib import font_manager as _fm

LW_MAIN, LW_THIN = 0.5, 0.25          # мм -> толщины линий в pt задаём ниже
PT = 72 / 25.4
PROJ = ""
# шрифт ГОСТ 2.304 тип Б (GOST Type BU, кириллица); недостающие знаки (≤ ≥ √ ⊥ ∥) - из DejaVu Sans
try:
    _fm.fontManager.addfont(r"C:\Windows\Fonts\GOST_BU.ttf")
    FONT = ["GOST Type BU", "DejaVu Sans"]
except Exception:          # нет шрифта ГОСТ - обычный
    FONT = ["DejaVu Sans"]
CAP = 1002 / 1460          # высота прописной / кегль (GOST Type BU)
ADV = 0.495                # средняя ширина знака / кегль


class Sheet:
    def __init__(self, fmt="A3", title="", code="", material="", scale="1:1", mass="", sheet="1", sheets="1",
                 notes=None):
        self.W, self.H = {"A3": (420, 297), "A4": (297, 210)}[fmt]
        self.fig = plt.figure(figsize=(self.W / 25.4, self.H / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, self.W)
        self.ax.set_ylim(0, self.H)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.texts, self.segs = [], []
        self.fs = 3.5 / CAP * PT      # size = 1.0 -> высота прописных 3,5 мм (ГОСТ 2.304)
        self.fmt = fmt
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
        s = str(s).replace("Ø", "⌀").replace("ø", "⌀")      # знак диаметра ГОСТ 2.307
        t = self.ax.text(x, y, s, ha=ha, va=va, fontsize=self.fs * size, rotation=rot,
                         family=FONT)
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
        Lt = 3.5 / CAP * ADV * len(s) * size + 2.0          # длина текста на листе, мм (оценка)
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
        w = 3.5 / CAP * ADV * len(s) + 2
        x2 = txt_pos[0] + (w if ha == "left" else -w)
        self.line(txt_pos, (x2, txt_pos[1]), LW_THIN)
        self.text((txt_pos[0] + x2) / 2, txt_pos[1] + 0.6, s, va="bottom")

    def label(self, x, y, s):
        """Обозначение вида/разреза."""
        self.text(x, y, s, size=1.3)

    # ---------------------------------------------------------------- рамка, штамп, таблицы, тексты
    def _frame(self, title, code, material, scale, mass, sheet, sheets):
        """Рамка ГОСТ 2.301 (поля 20/5/5/5) и основная надпись ГОСТ 2.104-2006 форма 1 (185×55),
        дополнительные графы 19-23 на левом поле, графа 26 (обозначение, повёрнуто на 180°), «Копировал», «Формат»."""
        W, H = self.W, self.H
        S, s_ = 0.7, LW_THIN
        L = lambda p, q, w=S: self.line(p, q, w, track=False)
        T = lambda x, y, t, sz=0.714, **kw: self.text(x, y, t, size=sz, track=False, **kw)
        self.poly([(20, 5), (W - 5, 5), (W - 5, H - 5), (20, H - 5)], S, track=False)
        x0, y0 = W - 5 - 185, 5
        X = lambda x: x0 + x
        Y = lambda y: y0 + y
        self.poly([(X(0), Y(0)), (X(185), Y(0)), (X(185), Y(55)), (X(0), Y(55))], S, track=False)
        # левая часть: изменения (5 строк по 5 мм сверху) и подписи (6 строк снизу)
        for xx in (17, 40, 55, 65):
            L((X(xx), Y(0)), (X(xx), Y(55)))
        L((X(7), Y(30)), (X(7), Y(55)))
        for yy in (5, 10, 15, 20, 25, 40, 45, 50):
            L((X(0), Y(yy)), (X(65), Y(yy)), s_)
        for yy in (30, 35):
            L((X(0), Y(yy)), (X(65), Y(yy)))
        for t, xa, xb in (("Изм.", 0, 7), ("Лист", 7, 17), ("№ докум.", 17, 40), ("Подп.", 40, 55), ("Дата", 55, 65)):
            T(X((xa + xb) / 2), Y(32.5), t, 0.6 if xb - xa < 8 else 0.714)
        for i, t in enumerate(("Разраб.", "Пров.", "Т.контр.", "", "Н.контр.", "Утв.")):
            if t:
                T(X(1), Y(27.5 - 5 * i), t, ha="left")
        # средняя и правая части
        L((X(65), Y(40)), (X(185), Y(40)))
        L((X(65), Y(15)), (X(185), Y(15)))
        L((X(135), Y(0)), (X(135), Y(40)))
        L((X(135), Y(20)), (X(185), Y(20)))
        L((X(135), Y(35)), (X(185), Y(35)))
        for xx in (150, 167):
            L((X(xx), Y(20)), (X(xx), Y(40)))
        for xx in (140, 145):
            L((X(xx), Y(20)), (X(xx), Y(35)), s_)
        L((X(155), Y(15)), (X(155), Y(20)), s_)
        T(X(142.5), Y(37.5), "Лит.")
        T(X(158.5), Y(37.5), "Масса")
        T(X(176), Y(37.5), "Масштаб")
        T(X(158.5), Y(27.5), mass, 1.0 if len(mass) <= 5 else 0.6)
        T(X(176), Y(27.5), scale, 1.0)
        T(X(145), Y(17.5), "Лист %s" % sheet)
        T(X(170), Y(17.5), "Листов %s" % sheets)
        T(X(125), Y(47.5), code, 2.0)                                   # графа 2
        tl = title.split(chr(10))                                       # графа 1
        sz1 = min(1.43, 64 / (3.5 / CAP * ADV * max(len(t) for t in tl)))   # 5 мм или мельче, чтобы влезть в 70
        for i, t in enumerate(tl):
            T(X(100), Y(27.5 + (len(tl) - 1) * 3.6 - 7.2 * i), t, sz1)
        T(X(100), Y(7.5), material, 1.0)                                # графа 3
        T(X(160), Y(7.5), PROJ, 0.714)                                  # графа 9
        # дополнительные графы 19-23 на левом поле
        yy = 5
        for h, t in ((25, "Инв. № подл."), (35, "Подп. и дата"), (25, "Взам. инв. №"), (25, "Инв. № дубл."),
                     (35, "Подп. и дата")):
            self.poly([(8, yy), (20, yy), (20, yy + h), (8, yy + h)], S, track=False)
            L((13, yy), (13, yy + h))
            T(10.5, yy + h / 2, t, 0.714, rot=90)
            yy += h
        # графа 26: обозначение, повёрнутое на 180°
        self.poly([(20, H - 5 - 14), (90, H - 5 - 14), (90, H - 5), (20, H - 5)], S, track=False)
        T(55, H - 12, code, 1.43, rot=180)
        # под рамкой
        T(X(95), 2.4, "Копировал")
        T(X(160), 2.4, "Формат %s" % self.fmt)

    def notes(self, lines, x=None, y=None, w=150):
        x = x if x is not None else self.W - 5 - 185
        y = y if y is not None else 52
        yy = y + 6 * (len(lines) - 1)
        for i, s in enumerate(lines, 1):
            self.text(x, yy, "%d. %s" % (i, s), ha="left", size=0.9)
            yy -= 6

    def table(self, x, y, cols, rows, widths, h=7, size=0.714):
        """Таблица: левый верхний угол (x, y); текст 2,5 мм."""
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
                self.text(xx + wcol / 2, y - r * h - h / 2, str(cell), size=size,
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
