# -*- coding: utf-8 -*-
"""ЕСКД-библиотека чертежей (matplotlib, координаты - мм листа). Общая для всех пакетов «Антенны в продакшн».

Что даёт:
  Sheet(fmt, ...)      - лист с рамкой ГОСТ 2.301 (поля 20/5/5/5) и основной надписью ГОСТ 2.104-2006:
                         форма 1 (185×55) на первом листе документа, форма 2а (185×15) на последующих (form="2a");
                         доп. графы 19-23 (левое поле), графа 26 (обозначение, повёрнуто на 180°), «Копировал», «Формат».
                         Форматы: A4 (только книжный, 210×297), A3/A2/A1 альбомные, A3P (A3 книжный).
  шрифт                - ГОСТ 2.304 тип Б (GOST Type BU), размеры: S25/S35/S50/S70 = 2,5/3,5/5/7 мм.
  scale_str(k)         - строка масштаба, ТОЛЬКО ряд ГОСТ 2.302 (иначе ValueError): 1:1, 1:2, 1:2,5, 1:4, 1:5, 1:10,
                         1:15, 1:20, 1:25, 1:40, 1:50…; 2:1, 2,5:1, 4:1, 5:1, 10:1, 20:1, 40:1, 50:1, 100:1.
  V(sh, ox, oy, k)     - вид: модельные мм -> мм листа (poly/rect/circle/line/center/hidden/dim/leader).
  rough / gen_rough    - шероховатость ГОСТ 2.309 (знак со снятием материала; «Ra 3,2 (√)» в правом верхнем углу).
  fcf / datum          - допуски формы и расположения ГОСТ 2.308 (рамка, знаки ▱ ∥ ⊥ ⌖ ○ ◎ ≡, базы).
  cutmark / view_label - разрезы/сечения/выносные элементы ГОСТ 2.305 (А–А, «А (5:1)»).
  tnotes / tnotes2     - технические требования ГОСТ 2.316 (над основной надписью / в две колонки), перенос строк.
  table                - таблицы (исполнения, сверления и т.п.), шрифт 2,5.
  sh.check()           - наезды: текст/текст, текст/линия, всё, что залезло на основную надпись/графу 26/за рамку.
  sh.to_dxf(path), sh.save(pdf, png)

Правила (обязательные для всех чертежей пакетов):
  1. Масштаб только из ряда ГОСТ 2.302; на изображении-выноске - «А (5:1)».
  2. Размерные числа 3,5 мм (допустимо 2,5 при тесноте), ТТ и таблицы 2,5, обозначения видов 5, графа 2 - 7.
  3. Каждый лист - отрисовать в PNG и посмотреть глазами; check() должен вернуть пустой список.
  4. Графы «Разраб./Пров./…» и организацию оставлять пустыми (заполнит пользователь); масса - в кг.
  5. Печатные платы - ГОСТ 2.417 (ТТ: материал, класс точности ГОСТ Р 53429, покрытие, маска, маркировка);
     механика - шероховатость 2.309 + допуски 2.308; сборочные - ГОСТ 2.109 (позиции, спецификация/таблица).
"""
import math
import textwrap

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as _fm
from matplotlib.patches import Circle, Polygon, Arc
from matplotlib.backends.backend_pdf import PdfPages  # noqa: F401  (реэкспорт для удобства)

PT = 72 / 25.4
LW_S, LW_MAIN, LW_THIN = 0.7, 0.5, 0.25           # рамка/надпись, основная, тонкая (мм)
try:
    _fm.fontManager.addfont(r"C:\Windows\Fonts\GOST_BU.ttf")
    FONT = ["GOST Type BU", "DejaVu Sans"]          # недостающие ≤ ≥ √ ⊥ ∥ - из DejaVu
except Exception:
    FONT = ["DejaVu Sans"]
CAP = 1002 / 1460                                    # высота прописной / кегль (GOST Type BU)
ADV = 0.495                                          # средняя ширина знака / кегль
S25, S30, S35, S50, S70 = 2.5 / 3.5, 3.0 / 3.5, 1.0, 5.0 / 3.5, 7.0 / 3.5
LS_CENTER = (0, (12, 3, 2, 3))
LS_HIDDEN = (0, (4, 2))
LS_PHANTOM = (0, (10, 2, 1, 2, 1, 2))               # штрихпунктирная с двумя точками (смежные детали)

FORMATS = {"A4": (210, 297), "A3": (420, 297), "A3P": (297, 420), "A2": (594, 420), "A1": (841, 594)}
_SCALES_UP = [2, 2.5, 4, 5, 10, 20, 40, 50, 100]
_SCALES_DN = [1, 2, 2.5, 4, 5, 10, 15, 20, 25, 40, 50, 75, 100, 200, 400, 500, 800, 1000]


def cw(size=S35):
    """Средняя ширина знака, мм, для данного size."""
    return 3.5 / CAP * ADV * size


def num(x, nd=None):
    """Число с десятичной запятой: num(1.5) -> '1,5'; nd - знаков после запятой."""
    s = ("%g" % x) if nd is None else ("%.*f" % (nd, x))
    return s.replace(".", ",")


def scale_str(k):
    """k = мм листа на мм модели. Только масштабы ГОСТ 2.302, иначе ValueError."""
    if k >= 1:
        for s in [1] + _SCALES_UP:
            if abs(k - s) < 1e-9:
                return "%s:1" % num(s)
    else:
        for s in _SCALES_DN:
            if abs(1 / k - s) < 1e-6:
                return "1:%s" % num(s)
    raise ValueError("масштаб %g не из ряда ГОСТ 2.302" % k)


def gost_scale(k_need):
    """Ближайший масштаб ГОСТ 2.302, не крупнее k_need."""
    allk = sorted([1 / s for s in _SCALES_DN] + _SCALES_UP)
    ok = [k for k in allk if k <= k_need + 1e-12]
    return ok[-1] if ok else allk[0]


class Sheet:
    def __init__(self, fmt="A3", title="", code="", material="", scale="1:1", mass="", sheet="1", sheets="1",
                 form="1", org="", liter=""):
        """fmt: A4 | A3 | A3P | A2 | A1. form: '1' (первый лист) или '2a' (последующие листы того же документа).
        title - наименование (можно с '\\n'), code - обозначение, material - графа 3 (форма 1)."""
        self.W, self.H = FORMATS[fmt]
        self.fmt = fmt.rstrip("P")
        self.form = form
        self.fig = plt.figure(figsize=(self.W / 25.4, self.H / 25.4))
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, self.W)
        self.ax.set_ylim(0, self.H)
        self.ax.set_aspect("equal")
        self.ax.axis("off")
        self.texts, self.segs, self.keepout = [], [], []
        self.fs = 3.5 / CAP * PT                  # size = 1.0 -> прописные 3,5 мм
        self.x0, self.y0 = self.W - 5 - 185, 5    # левый нижний угол основной надписи
        self.hstamp = 55 if form == "1" else 15
        self._frame(title, code, material, scale, mass, sheet, sheets, org, liter)

    # ------------------------------------------------------------------------------------------- примитивы
    def line(self, p, q, w=LW_MAIN, ls="-", c="k", track=True):
        self.ax.plot([p[0], q[0]], [p[1], q[1]], color=c, lw=w * PT, ls=ls, solid_capstyle="butt")
        if track:
            self.segs.append((tuple(p), tuple(q)))

    def poly(self, pts, w=LW_MAIN, closed=True, fill=None, hatch=None, track=True, ls="-"):
        pts = [tuple(p) for p in pts]
        if fill or hatch:
            self.ax.add_patch(Polygon(pts, closed=True, fc=fill or "none", ec="k" if hatch else "none", hatch=hatch,
                                      lw=0))
        seq = pts + ([pts[0]] if closed else [])
        for p, q in zip(seq[:-1], seq[1:]):
            self.line(p, q, w, ls=ls, track=track)

    def rect(self, x, y, w, h, lw=LW_MAIN, hatch=None, track=True):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], lw, hatch=hatch, track=track)

    def circle(self, c, r, lw=LW_MAIN, ls="-", track=True):
        self.ax.add_patch(Circle(c, r, fc="none", ec="k", lw=lw * PT, ls=ls))
        if track:
            n = 24
            a = np.linspace(0, 2 * np.pi, n + 1)
            for i in range(n):
                self.segs.append(((c[0] + r * np.cos(a[i]), c[1] + r * np.sin(a[i])),
                                  (c[0] + r * np.cos(a[i + 1]), c[1] + r * np.sin(a[i + 1]))))

    def arc(self, c, r, a0, a1, lw=LW_MAIN):
        self.ax.add_patch(Arc(c, 2 * r, 2 * r, theta1=a0, theta2=a1, ec="k", lw=lw * PT))

    def center(self, p, q):
        self.line(p, q, LW_THIN, ls=LS_CENTER, track=False)

    def cross(self, c, r, ext=2.5):
        self.center((c[0] - r - ext, c[1]), (c[0] + r + ext, c[1]))
        self.center((c[0], c[1] - r - ext), (c[0], c[1] + r + ext))

    def text(self, x, y, s, ha="center", va="center", size=1.0, rot=0, track=True, color="k", **_):
        s = str(s).replace("Ø", "⌀").replace("ø", "⌀")      # знак диаметра ГОСТ 2.307 (не перечёркнутый ноль)
        t = self.ax.text(x, y, s, ha=ha, va=va, fontsize=self.fs * size, rotation=rot, family=FONT, color=color)
        if track:
            self.texts.append(t)
        return t

    def arrow(self, tip, direction, L=3.0, Wd=0.9):
        d = np.array(direction, float)
        d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        b = np.array(tip) - d * L
        self.ax.add_patch(Polygon([tip, b + n * Wd / 2, b - n * Wd / 2], closed=True, fc="k", ec="k", lw=0))

    # ------------------------------------------------------------------------------------------- размеры
    def dim(self, p, q, off, s, orient="h", tpos=0.5, size=S35, tol=None):
        """Линейный размер ГОСТ 2.307 (tol - предельные отклонения мелким шрифтом: "+0,01" или ("+0,02", "-0,01");
        симметричные писать прямо в s: "7,2±0,005") между p и q (мм листа); off - вынос размерной линии от p (знак = сторона);
        orient 'h' | 'v' | 'a' (параллельно pq). Короткий размер - стрелки снаружи, текст за пределы."""
        p, q = np.array(p, float), np.array(q, float)
        if orient == "a":
            d = (q - p) / np.linalg.norm(q - p)
            nrm = np.array([-d[1], d[0]])
            a, b = p + nrm * off, q + nrm * off
            self.line(tuple(p), tuple(a + nrm * 1.5 * np.sign(off)), LW_THIN)
            self.line(tuple(q), tuple(b + nrm * 1.5 * np.sign(off)), LW_THIN)
            rot = math.degrees(math.atan2(d[1], d[0]))
            if rot > 90 or rot <= -90:
                rot += 180
            tnorm = nrm if nrm[1] >= 0 else -nrm
            tx = a + (b - a) * tpos + tnorm * 1.8
            ha, va = "center", "bottom"
        elif orient == "h":
            yl = (max(p[1], q[1]) if off > 0 else min(p[1], q[1])) + off
            a, b = np.array([p[0], yl]), np.array([q[0], yl])
            ext = 1.5 * np.sign(off) if off else 0
            self.line(tuple(p), (p[0], yl + ext), LW_THIN)
            self.line(tuple(q), (q[0], yl + ext), LW_THIN)
            d = np.array([1.0, 0])
            tx = a + (b - a) * tpos + np.array([0, 1.0])
            rot, ha, va = 0, "center", "bottom"
        else:
            xl = (max(p[0], q[0]) if off > 0 else min(p[0], q[0])) + off
            a, b = np.array([xl, p[1]]), np.array([xl, q[1]])
            ext = 1.5 * np.sign(off)
            self.line(tuple(p), (xl + ext, p[1]), LW_THIN)
            self.line(tuple(q), (xl + ext, q[1]), LW_THIN)
            d = np.array([0, 1.0])
            tx = a + (b - a) * tpos + np.array([-1.0, 0])
            rot, ha, va = 90, "right", "center"
        Ld = np.linalg.norm(b - a)
        dd = (b - a) / max(Ld, 1e-9)
        tl = None if tol is None else (tuple(tol) if isinstance(tol, (tuple, list)) else (tol, None))
        st = size * 0.7
        Wm = cw(size) * len(s)
        Wt = cw(st) * max(len(t) for t in tl if t) if tl else 0.0
        total = Wm + (0.6 + Wt if tl else 0.0)
        Lt = total + 2.0
        if Lt > Ld - 2 and tpos == 0.5:            # не влезает - текст на полке за стрелкой
            tpos = 1.0 + (Lt / 2 + 3.0) / max(Ld, 1e-6)
            off_t = (np.array([0, 1.0]) if orient == "h" else (np.array([-1.0, 0]) if orient == "v" else
                                                                (tnorm * 1.8)))
            tx = a + (b - a) * tpos + off_t
            self.line(tuple(b), tuple(a + (b - a) * (1.0 + (Lt + 3.0) / max(Ld, 1e-6))), LW_THIN)
        self.line(tuple(a), tuple(b), LW_THIN)
        if Ld > 8:
            self.arrow(tuple(a), -dd)
            self.arrow(tuple(b), dd)
        else:
            self.arrow(tuple(a), dd)
            self.arrow(tuple(b), -dd)
            self.line(tuple(a - dd * 5), tuple(b + dd * 5), LW_THIN)
        if not tl or orient == "a":
            self.text(tx[0], tx[1], s + ((" " + " ".join(t for t in tl if t)) if tl else ""), rot=rot, size=size, va=va, ha=ha)
        else:
            u = np.array([1.0, 0]) if orient == "h" else np.array([0, 1.0])
            nup = np.array([0, 1.0]) if orient == "h" else np.array([-1.0, 0])
            cm = tx + u * (-total / 2 + Wm / 2)
            ct = tx + u * (-total / 2 + Wm + 0.6 + Wt / 2)
            self.text(cm[0], cm[1], s, rot=rot, size=size, va=va, ha=ha)
            cap = 3.5 * size
            up = ct + nup * (cap * (0.45 if tl[1] else 0.5))
            if tl[0]:                                  # пустое верхнее - отклонение только нижнее (60 -0,1)
                self.text(up[0], up[1], tl[0], rot=rot, size=st, va=va, ha=ha)
            if tl[1]:
                self.text(ct[0], ct[1] - (0.3 if orient == "h" else 0), tl[1], rot=rot, size=st, va=va, ha=ha)

    def diam(self, c, r, ang_deg, s, size=S35, outside=True):
        """Диаметр по ГОСТ 2.307: размерная линия через центр под углом, текст на полке снаружи."""
        a = math.radians(ang_deg)
        u = np.array([math.cos(a), math.sin(a)])
        p1, p2 = np.array(c) - u * r, np.array(c) + u * r
        self.line(tuple(p1), tuple(p2), LW_THIN)
        self.arrow(tuple(p1), -u)
        self.arrow(tuple(p2), u)
        if outside:
            e = p2 + u * 6
            self.line(tuple(p2), tuple(e), LW_THIN)
            w = cw(size) * len(s) + 2
            sgn = 1 if u[0] >= 0 else -1
            self.line(tuple(e), (e[0] + sgn * w, e[1]), LW_THIN)
            self.text(e[0] + sgn * w / 2, e[1] + 0.8, s, va="bottom", size=size)

    def leader(self, tip, pos, s, ha="left", size=S35, arrow=True, dot=False):
        """Линия-выноска ГОСТ 2.316: от tip (стрелка/точка) к pos, полка с текстом (ha - в какую сторону полка)."""
        self.line(tip, pos, LW_THIN)
        if dot:
            self.ax.add_patch(Circle(tip, 0.5, fc="k", ec="k"))
        elif arrow:
            self.arrow(tuple(tip), np.array(tip) - np.array(pos), L=2.5, Wd=0.8)
        w = cw(size) * len(s) + 2
        x2 = pos[0] + (w if ha == "left" else -w)
        self.line(pos, (x2, pos[1]), LW_THIN)
        self.text((pos[0] + x2) / 2, pos[1] + 0.8, s, va="bottom", size=size)

    # ------------------------------------------------------------------------------------------- рамка
    def _frame(self, title, code, material, scale, mass, sheet, sheets, org, liter):
        W, H = self.W, self.H
        S, s_ = LW_S, LW_THIN
        L = lambda p, q, w=S: self.line(p, q, w, track=False)
        T = lambda x, y, t, sz=S25, **kw: self.text(x, y, t, size=sz, track=False, **kw)
        self.poly([(20, 5), (W - 5, 5), (W - 5, H - 5), (20, H - 5)], S, track=False)
        x0, y0 = self.x0, self.y0
        X = lambda x: x0 + x
        Y = lambda y: y0 + y
        hs = self.hstamp
        self.poly([(X(0), Y(0)), (X(185), Y(0)), (X(185), Y(hs)), (X(0), Y(hs))], S, track=False)
        self.keepout.append((X(0), Y(0), X(185), Y(hs)))
        if self.form == "1":
            for xx in (17, 40, 55, 65):
                L((X(xx), Y(0)), (X(xx), Y(55)))
            L((X(7), Y(30)), (X(7), Y(55)))
            for yy in (5, 10, 15, 20, 25, 40, 45, 50):
                L((X(0), Y(yy)), (X(65), Y(yy)), s_)
            for yy in (30, 35):
                L((X(0), Y(yy)), (X(65), Y(yy)))
            for t, xa, xb in (("Изм.", 0, 7), ("Лист", 7, 17), ("№ докум.", 17, 40), ("Подп.", 40, 55), ("Дата", 55, 65)):
                T(X((xa + xb) / 2), Y(32.5), t, 0.6 if xb - xa < 8 else S25)
            for i, t in enumerate(("Разраб.", "Пров.", "Т.контр.", "", "Н.контр.", "Утв.")):
                if t:
                    T(X(1), Y(27.5 - 5 * i), t, ha="left")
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
            for i, ch in enumerate(str(liter)[:3]):
                T(X(137.5 + 5 * i), Y(27.5), ch, S35)
            T(X(158.5), Y(27.5), mass, S35 if len(mass) <= 5 else min(S35, 15 / (cw(1.0) * len(mass) + 0.1)))
            T(X(176), Y(27.5), scale, S35 if len(scale) <= 6 else S25)
            T(X(145), Y(17.5), "Лист %s" % sheet)
            T(X(170), Y(17.5), "Листов %s" % sheets)
            T(X(125), Y(47.5), code, min(S70, 112 / (cw(1.0) * max(len(code), 1))))          # графа 2
            tl = title.split(chr(10))                                                          # графа 1
            sz1 = min(S50, 64 / (cw(1.0) * max(len(t) for t in tl)))
            for i, t in enumerate(tl):
                T(X(100), Y(27.5 + (len(tl) - 1) * 3.6 - 7.2 * i), t, sz1)
            T(X(100), Y(7.5), material, min(S35, 66 / (cw(1.0) * max(len(material), 1))))      # графа 3
            if org:
                T(X(160), Y(7.5), org, min(S35, 46 / (cw(1.0) * len(org))))                     # графа 9
        else:                                                                                  # форма 2а
            for xx in (7, 17, 40, 55, 65):
                L((X(xx), Y(0)), (X(xx), Y(15)))
            L((X(175), Y(0)), (X(175), Y(15)))
            L((X(0), Y(5)), (X(65), Y(5)), s_)
            L((X(0), Y(10)), (X(65), Y(10)), s_)
            L((X(175), Y(8)), (X(185), Y(8)), s_)
            for t, xa, xb in (("Изм.", 0, 7), ("Лист", 7, 17), ("№ докум.", 17, 40), ("Подп.", 40, 55), ("Дата", 55, 65)):
                T(X((xa + xb) / 2), Y(2.5), t, 0.6 if xb - xa < 8 else S25)
            T(X(180), Y(11.5), "Лист")
            T(X(180), Y(4), str(sheet), S35)
            T(X(120), Y(7.5), code, min(S50, 106 / (cw(1.0) * max(len(code), 1))))
        # доп. графы 19-23 на левом поле
        yy = 5
        for h, t in ((25, "Инв. № подл."), (35, "Подп. и дата"), (25, "Взам. инв. №"), (25, "Инв. № дубл."),
                     (35, "Подп. и дата")):
            self.poly([(8, yy), (20, yy), (20, yy + h), (8, yy + h)], S, track=False)
            L((13, yy), (13, yy + h))
            T(10.5, yy + h / 2, t, S25, rot=90)
            yy += h
        # графа 26 (обозначение, повёрнутое на 180°) - в левом верхнем углу рамки
        self.poly([(20, H - 19), (90, H - 19), (90, H - 5), (20, H - 5)], S, track=False)
        T(55, H - 12, code, min(S50, 66 / (cw(1.0) * max(len(code), 1))), rot=180)
        self.keepout.append((20, H - 19, 90, H - 5))
        T(X(95), 2.4, "Копировал")
        T(X(160), 2.4, "Формат %s" % self.fmt.replace("A", "А"))

    @property
    def stamp_top(self):
        return self.y0 + self.hstamp

    # ------------------------------------------------------------------------------------------- ТТ, таблицы
    def tnotes(self, items, x=None, y=None, width=185, title=None, size=S25, step=5.0):
        """ТТ ГОСТ 2.316: пункты с переносом по ширине; по умолчанию - над основной надписью (x0, stamp_top+5).
        Заголовок «Технические требования» по ГОСТ 2.316 пишут ТОЛЬКО при наличии «Технической характеристики» -
        тогда передать title="Технические требования"; по умолчанию без заголовка."""
        if x is None:
            x, width = self.x0 + 4, min(width, 180)
        y = self.stamp_top + 5 if y is None else y
        nch = max(20, int(width / cw(size) * 0.97))
        lines = []
        for i, s in enumerate(items, 1):
            lines += textwrap.wrap("%d. %s" % (i, s), nch, subsequent_indent="    ")
        yy = y + step * (len(lines) - 1)
        if title:
            self.text(x + width / 2, yy + 7.5, title, size=S35)
        for s in lines:
            self.text(x, yy, s, ha="left", size=size)
            yy -= step
        return y + step * len(lines) + (10 if title else 0)

    def table(self, x, y, cols, rows, widths, h=7, size=S25, title=None):
        """Таблица: левый верхний угол (x, y); title - заголовок над таблицей."""
        n = len(rows) + 1
        Wt = sum(widths)
        if title:
            self.text(x + Wt / 2, y + 4, title, size=S35)
        self.rect(x, y - n * h, Wt, n * h, LW_MAIN, track=False)
        for i in range(1, n):
            self.line((x, y - i * h), (x + Wt, y - i * h), LW_MAIN if i == 1 else LW_THIN, track=False)
        xx = x
        for wcol in widths[:-1]:
            xx += wcol
            self.line((xx, y), (xx, y - n * h), LW_THIN, track=False)
        for r, row in enumerate([cols] + rows):
            xx = x
            for wcol, cell in zip(widths, row):
                s = str(cell)
                sz = min(size, (wcol - 1.5) / (cw(1.0) * max(len(s), 1)))
                self.text(xx + wcol / 2, y - r * h - h / 2, s, size=sz, track=False)
                xx += wcol
        return y - n * h

    # ------------------------------------------------------------------------------------------- проверка
    def check(self):
        """Список проблем: текст/текст, текст/линия, залезание на основную надпись/графу 26, выход за рамку."""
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
                    bad.append("текст/текст: «%s» и «%s»" % (a[4][:40], b[4][:40]))
        for (x0, y0, x1, y1, s) in boxes:
            for p, q in self.segs:
                hit = False
                for t_ in np.linspace(0, 1, 9):
                    px, py = p[0] + (q[0] - p[0]) * t_, p[1] + (q[1] - p[1]) * t_
                    if x0 < px < x1 and y0 < py < y1:
                        bad.append("текст/линия: «%s» около (%.0f, %.0f)" % (s[:40], px, py))
                        hit = True
                        break
                if hit:
                    break
            for (kx0, ky0, kx1, ky1) in self.keepout:
                if x0 < kx1 and kx0 < x1 and y0 < ky1 and ky0 < y1:
                    bad.append("текст на основной надписи/графе 26: «%s»" % s[:40])
            if x0 < 20 or x1 > self.W - 5 or y0 < 5 or y1 > self.H - 5:
                bad.append("текст за рамкой: «%s»" % s[:40])
        for p, q in self.segs:
            for pt in (p, q):
                for (kx0, ky0, kx1, ky1) in self.keepout:
                    if kx0 + 0.5 < pt[0] < kx1 - 0.5 and ky0 + 0.5 < pt[1] < ky1 - 0.5:
                        bad.append("линия на основной надписи/графе 26 около (%.0f, %.0f)" % pt)
                        break
                if not (19.5 <= pt[0] <= self.W - 4.5 and 4.5 <= pt[1] <= self.H - 4.5):
                    bad.append("линия за рамкой около (%.0f, %.0f)" % pt)
        return sorted(set(bad))

    def to_dxf(self, path):
        """DXF листа целиком (мм листа): CONTOUR - линии, HOLES - окружности, TEXT - тексты."""
        import ezdxf
        doc = ezdxf.new("R2010")
        doc.header["$INSUNITS"] = 4
        doc.layers.add("CONTOUR", color=7)
        doc.layers.add("TEXT", color=3)
        doc.layers.add("HOLES", color=1)
        msp = doc.modelspace()
        for ln in self.ax.lines:
            xs, ys = ln.get_xdata(), ln.get_ydata()
            msp.add_line((xs[0], ys[0]), (xs[-1], ys[-1]), dxfattribs={"layer": "CONTOUR"})
        for patch in self.ax.patches:
            if isinstance(patch, Circle) and patch.get_facecolor()[3] == 0:
                msp.add_circle(patch.center, patch.radius, dxfattribs={"layer": "HOLES"})
        for t in self.ax.texts:
            x, y = t.get_position()
            hgt = t.get_fontsize() / PT * CAP
            msp.add_text(t.get_text(), dxfattribs={"layer": "TEXT", "height": hgt,
                                                   "rotation": t.get_rotation()}).set_placement((x, y))
        doc.saveas(str(path))

    def save(self, pdf=None, png=None, dpi=110):
        if pdf is not None:
            pdf.savefig(self.fig)
        if png:
            self.fig.savefig(png, dpi=dpi)
        plt.close(self.fig)


# ============================================================================================= знаки ЕСКД
def rough(sh, pos, s, tip=None, removal=True, k=1.0, size=S35):
    """Шероховатость ГОСТ 2.309-73 (изм. 3): вершина знака в pos; ЗНАЧЕНИЕ ПАРАМЕТРА - ПОД ПОЛКОЙ знака (черт. 1),
    над полкой - только способ обработки; tip - точка поверхности (выноска со стрелкой); removal=False - знак без
    перекладины; k - масштаб знака (1,5 для знака в правом верхнем углу, п. 2.6). Возвращает правый край."""
    x, y = pos
    h = 3.5 * k
    t = math.tan(math.radians(30))
    if tip is not None:                       # линия-выноска со стрелкой и полкой; знак стоит на полке (ГОСТ 2.309 п. 2.1)
        w0 = cw(size) * len(s) + 2
        sh.line(tip, pos, LW_THIN)
        sh.arrow(tuple(tip), np.array(tip) - np.array(pos), L=2.5, Wd=0.8)
        sh.line(pos, (x + h * t + 2 * h * t + w0 + 1, y), LW_THIN)
        x = x + h * t + 1
    sh.line((x, y), (x - h * t, y + h), LW_THIN)
    sh.line((x, y), (x + 2 * h * t, y + 2 * h), LW_THIN)
    if removal:
        sh.line((x - h * t, y + h), (x + h * t, y + h), LW_THIN)
    x1 = x + 2 * h * t
    w = cw(size) * len(s) + 2
    sh.line((x1, y + 2 * h), (x1 + w, y + 2 * h), LW_THIN)
    sh.text(x1 + w / 2 + 0.5, y + 2 * h - 0.7, s, va="top", size=size)
    return x1 + w


def gen_rough(sh, s="Ra 3,2"):
    """Шероховатость остальных поверхностей в правом верхнем углу (ГОСТ 2.309 п. 2.7, черт. 12-13): «√Ra 3,2 (√)»,
    основной знак в 1,5 раза крупнее (п. 2.6), значение под полкой, знак в скобках - обычного размера, без своей полки;
    полка основного знака продолжается над скобками до конца записи;
    5-10 мм от верхней и правой линий рамки."""
    k = 1.5
    h = 3.5 * k
    t = math.tan(math.radians(30))
    wv = cw(S50) * len(s) + 2
    total = 2 * h * t + wv + 3 + 12
    x = sh.W - 5 - 11 - total + h * t        # конец полки не ближе 7 мм к рамке (ГОСТ: 5-10 мм)
    y = sh.H - 5 - 8 - 2 * h
    xe = rough(sh, (x, y), s, k=k, size=S50)
    yc = y + h * 0.9
    sh.text(xe + 3.5, yc, "(", size=S50, track=False)
    xs, ys = xe + 7.5, yc - 1.8
    sh.line((xs, ys), (xs - 3.5 * t, ys + 3.5), LW_THIN, track=False)
    sh.line((xs, ys), (xs + 7.0 * t, ys + 5.5), LW_THIN, track=False)
    sh.text(xs + 6.0, yc, ")", size=S50, track=False)
    sh.line((xe, y + 2 * h), (xs + 7.5, y + 2 * h), LW_THIN, track=False)   # полка основного знака - над всей записью, включая (√): ГОСТ 2.309 черт. 13


def gen_rough_none(sh):
    """Все поверхности детали не обрабатываются по этому чертежу (литьё, печать): знак без удаления материала
    (с окружностью) в правом верхнем углу без параметра и без скобок (ГОСТ 2.309 п. 2.7, черт. 11), знак ×1,5."""
    k = 1.5
    h = 3.5 * k
    t = math.tan(math.radians(30))
    x = sh.W - 5 - 12 - 3 * h * t
    y = sh.H - 5 - 8 - 2 * h
    sh.line((x, y), (x - h * t, y + h), LW_THIN, track=False)
    sh.line((x, y), (x + 2 * h * t, y + 2 * h), LW_THIN, track=False)
    r = h / 3                                 # окружность вписана в угол 60° знака, касается сторон
    sh.circle((x, y + 2 * r), r, LW_THIN, track=False)


def _sym(sh, kind, cx, cy):
    L = lambda p, q: sh.line(p, q, LW_THIN, track=False)
    if kind == "flat":
        pts = [(cx - 2.2, cy - 1.1), (cx + 1.1, cy - 1.1), (cx + 2.2, cy + 1.1), (cx - 1.1, cy + 1.1)]
        for p, q in zip(pts, pts[1:] + pts[:1]):
            L(p, q)
    elif kind == "par":
        L((cx - 2.0, cy - 1.7), (cx - 0.4, cy + 1.7))
        L((cx + 0.4, cy - 1.7), (cx + 2.0, cy + 1.7))
    elif kind == "perp":
        L((cx - 2.2, cy - 1.6), (cx + 2.2, cy - 1.6))
        L((cx, cy - 1.6), (cx, cy + 2.0))
    elif kind == "pos":
        sh.ax.add_patch(Circle((cx, cy), 1.3, fc="none", ec="k", lw=LW_THIN * PT))
        L((cx - 2.3, cy), (cx + 2.3, cy))
        L((cx, cy - 2.3), (cx, cy + 2.3))
    elif kind == "round":
        sh.ax.add_patch(Circle((cx, cy), 1.7, fc="none", ec="k", lw=LW_THIN * PT))
    elif kind == "conc":
        sh.ax.add_patch(Circle((cx, cy), 1.0, fc="none", ec="k", lw=LW_THIN * PT))
        sh.ax.add_patch(Circle((cx, cy), 2.0, fc="none", ec="k", lw=LW_THIN * PT))
    elif kind == "sym":
        for dy in (-1.2, 0, 1.2):
            L((cx - (1.4 if dy else 2.2), cy + dy), (cx + (1.4 if dy else 2.2), cy + dy))


def fcf(sh, x, y, cells, tip=None, side="left"):
    """Рамка допуска ГОСТ 2.308: левый нижний угол (x, y). cells: знак ('flat' плоскостность, 'par' параллельность,
    'perp' перпендикулярность, 'pos' позиционный, 'round' круглость, 'conc' соосность, 'sym' симметричность)
    или текст ('0,002', 'Ø0,02(M)' - с обведённой M, буквы баз). tip - точка выноски; side - откуда выноска."""
    h = 6.0
    xx = x
    for c in cells:
        if c in ("flat", "par", "perp", "pos", "round", "conc", "sym"):
            w = 7.0
            _sym(sh, c, xx + w / 2, y + h / 2)
        else:
            m = c.endswith("(M)")
            s = c[:-3] if m else c
            w = cw(S25) * len(s) + 3 + (4 if m else 0)
            sh.text(xx + (w - (4 if m else 0)) / 2, y + h / 2, s, size=S25)
            if m:
                cx = xx + w - 3.2
                sh.ax.add_patch(Circle((cx, y + h / 2), 1.5, fc="none", ec="k", lw=LW_THIN * PT))
                sh.text(cx, y + h / 2, "M", size=0.5, track=False)
        sh.poly([(xx, y), (xx + w, y), (xx + w, y + h), (xx, y + h)], LW_THIN, track=False)
        xx += w
    if tip is not None:
        p0 = {"left": (x, y + h / 2), "right": (xx, y + h / 2), "bottom": (x + 3.5, y), "top": (x + 3.5, y + h)}[side]
        sh.line(p0, tip, LW_THIN)
        sh.arrow(tuple(tip), np.array(tip) - np.array(p0), L=2.5, Wd=0.8)
    return xx - x


def datum(sh, base, d, letter, dist=7.0):
    """База ГОСТ 2.308: зачернённый треугольник основанием на линии (base); d - направление к рамке с буквой.
    Для оси/плоскости симметрии - ставить на продолжении размерной линии."""
    d = np.array(d, float) / np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    b = np.array(base, float)
    apex = b + d * 2.6
    sh.ax.add_patch(Polygon([b + n * 1.8, b - n * 1.8, apex], closed=True, fc="k", ec="k", lw=0))
    c = b + d * dist
    sh.line(tuple(apex), tuple(c - d * 3), LW_THIN, track=False)
    sh.poly([(c[0] - 3, c[1] - 3), (c[0] + 3, c[1] - 3), (c[0] + 3, c[1] + 3), (c[0] - 3, c[1] + 3)], LW_THIN,
            track=False)
    sh.text(c[0], c[1], letter, size=S35)


def cutmark(sh, p, d, letter, arrow_dir, inner=False):
    """Положение секущей плоскости ГОСТ 2.305: штрих разомкнутой линии 8 мм, стрелка взгляда в 2 мм от ВНЕШНЕГО конца
    штриха, буква у стрелки. p - ВНЕШНИЙ конец штриха (дальний от изображения), d - направление от него к изображению.
    inner=True - если p задан внутренним концом, а d направлен наружу (так вызывают calkit/viv12kv/diel)."""
    p, d = np.array(p, float), np.array(d, float)
    if inner:
        p, d = p + d * 8, -d
    sh.line(tuple(p), tuple(p + d * 8), 1.0)
    a = np.array(arrow_dir, float)
    q = p + d * 2.0
    sh.line(tuple(q - a * 9), tuple(q), LW_THIN)              # стрелка указывает на штрих (направление взгляда a)
    sh.arrow(tuple(q), a, L=3.5, Wd=1.3)
    off = 14.5 if abs(a[1]) > abs(a[0]) else 12.5             # у вертикальной стрелки буква выше/ниже хвоста: высота 5 мм
    sh.text(*(q - a * off), letter, size=S50)                  # буква у хвоста стрелки (с зазором, замечание 14.11)


def rough_on_ext(sh, x, ytop, ya, s, size=S35):
    """Шероховатость на выносной линии вертикальной поверхности x (ГОСТ 2.309 п. 2.1, черт. 7, 14): выносная линия от ytop
    вниз до знака, вершина знака в (x, ya), знак со стороны обработки (слева), повёрнут на 90°, значение под полкой.
    Для торцов в разрезе, когда наклонная выноска пересекала бы штриховку. Замечание рецензента 13.11.2026."""
    h = 3.5
    t = math.tan(math.radians(30))
    w = cw(size) * len(s) + 2
    sh.line((x, ytop), (x, ya - 2), LW_THIN)
    sh.line((x, ya), (x - h, ya - h * t), LW_THIN)
    sh.line((x, ya), (x - 2 * h, ya + 2 * h * t), LW_THIN)
    sh.line((x - h, ya - h * t), (x - h, ya + h * t), LW_THIN)
    sh.line((x - 2 * h, ya + 2 * h * t), (x - 2 * h, ya + 2 * h * t + w), LW_THIN)
    sh.text(x - 2 * h + 0.7, ya + 2 * h * t + w / 2 + 0.5, s, ha="left", va="center", rot=90, size=size)


def chamfer_dim(sh, xl, yb, c, s1, count="4 фаски", drop=8.0, shelf=26.0):
    """Размер фаски 45° (ГОСТ 2.307 п. 7.6): катет c (мм листа) у левого нижнего угла (xl, yb) между выносными линиями,
    стрелки снаружи, надпись «c×45°» на полке выноски, под полкой - количество. Вместо выноски от кромки (замечание 13.11)."""
    yd = yb - drop
    sh.line((xl, yb + c), (xl, yd - 1.5), LW_THIN)
    sh.line((xl + c, yb), (xl + c, yd - 1.5), LW_THIN)
    sh.line((xl - 6, yd), (xl + c + 6, yd), LW_THIN)
    sh.arrow((xl, yd), (1, 0))
    sh.arrow((xl + c, yd), (-1, 0))
    pos = (xl + c + 4, yb - shelf)
    sh.leader((xl + c / 2, yd), pos, s1, arrow=False)
    if count:
        wsh = cw(S35) * len(s1) + 2
        sh.text(pos[0] + wsh / 2, pos[1] - 0.8, count, va="top")


def view_label(sh, x, y, s, scale=None):
    """Обозначение изображения: «А–А», «Б», «А (5:1)» (масштаб в скобках, если отличается от основного)."""
    sh.text(x, y, s + ("" if scale is None else " (%s)" % scale), size=S50)


def detail_circle(sh, c, r, letter, pos):
    """Выносной элемент ГОСТ 2.305: тонкая окружность на месте, полка с буквой."""
    sh.circle(c, r, LW_THIN, track=False)
    sh.line((c[0] + r * 0.71, c[1] + r * 0.71), pos, LW_THIN)
    sh.line(pos, (pos[0] + 6, pos[1]), LW_THIN)
    sh.text(pos[0] + 3, pos[1] + 0.8, letter, va="bottom", size=S50)


class V:
    """Вид: модельные мм -> мм листа: p = (ox + k·x, oy + k·y). k - масштаб (проверять scale_str(k))."""

    def __init__(self, sh, ox, oy, k):
        self.sh, self.ox, self.oy, self.k = sh, ox, oy, k

    def p(self, x, y):
        return (self.ox + self.k * x, self.oy + self.k * y)

    def poly(self, pts, w=LW_MAIN, hatch=None, closed=True, ls="-"):
        self.sh.poly([self.p(*q) for q in pts], w, hatch=hatch, closed=closed, ls=ls)

    def rect(self, x0, y0, x1, y1, w=LW_MAIN, hatch=None):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, hatch)

    def circle(self, x, y, r, w=LW_MAIN, ls="-"):
        self.sh.circle(self.p(x, y), r * self.k, w, ls)

    def line(self, p, q, w=LW_MAIN, ls="-"):
        self.sh.line(self.p(*p), self.p(*q), w, ls)

    def hidden(self, p, q):
        self.sh.line(self.p(*p), self.p(*q), LW_THIN, ls=LS_HIDDEN, track=False)

    def center(self, p, q):
        self.sh.center(self.p(*p), self.p(*q))

    def dim(self, p, q, off, s, orient="h", tpos=0.5, size=S35, tol=None):
        self.sh.dim(self.p(*p), self.p(*q), off, s, orient, tpos, size, tol)

    def leader(self, tip, pos, s, ha="left", size=S35):
        self.sh.leader(self.p(*tip), pos, s, ha, size)
