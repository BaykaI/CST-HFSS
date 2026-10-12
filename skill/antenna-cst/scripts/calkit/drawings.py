# -*- coding: utf-8 -*-
"""Чертежи набора мер КНВ (A3, рамка и основная надпись ГОСТ 2.104 ф.1, шрифт ГОСТ 2.304 тип Б): PDF + PNG + DXF листа.
Геометрия и длины - из kit.json (kitcalc.py). python drawings.py -> C:\\WORK\\calkit\\out\\; печатает наезды текста."""
import json
import math
import sys
import textwrap
from pathlib import Path

import numpy as np
from matplotlib.patches import Circle, Polygon
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\WORK\calkit")
import drawlib as dl  # noqa: E402

ROOT = Path(r"C:\WORK\calkit")
OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
K = json.loads((ROOT / "kit.json").read_text(encoding="utf-8"))
for _k, _v in K.items():
    _v["key"] = _k
RHO = 8.94e-3                       # г/мм³, медь М1
MAT = "Медь М1 ГОСТ 859-2014"
NOTE_MAT = "лист М1 ГОСТ 1173-2006 толщиной 8"
S25, S30, S35, S50 = 0.714, 0.857, 1.0, 1.43          # высота шрифта 2,5 / 3 / 3,5 / 5 мм
CW25 = 2.5 / dl.CAP * dl.ADV                           # средняя ширина знака шрифта 2,5, мм


def f3(x, n=3):
    return ("%.*f" % (n, x)).replace(".", ",")


def g(x):
    return ("%g" % x).replace(".", ",")


# ============================================================================================ обозначения ЕСКД
def rough(sh, pos, s, tip=None):
    """Знак шероховатости ГОСТ 2.309 (со снятием материала), вершина в pos; tip - точка поверхности для выноски."""
    x, y = pos
    if tip is not None:
        sh.line(tip, pos, dl.LW_THIN)
        sh.arrow(tuple(tip), np.array(tip) - np.array(pos), L=2.5, Wd=0.8)
    h = 3.5
    t = math.tan(math.radians(30))
    sh.line((x, y), (x - h * t, y + h), dl.LW_THIN)
    sh.line((x, y), (x + 2 * h * t, y + 2 * h), dl.LW_THIN)
    sh.line((x - h * t, y + h), (x + h * t, y + h), dl.LW_THIN)
    w = 3.5 / dl.CAP * dl.ADV * len(s) + 2
    sh.line((x + 2 * h * t, y + 2 * h), (x + 2 * h * t + w, y + 2 * h), dl.LW_THIN)
    sh.text(x + 2 * h * t + w / 2, y + 2 * h + 0.8, s, va="bottom", size=S35)   # как размерные числа (ГОСТ 2.304: 3,5)


def _sym(sh, kind, cx, cy):
    L = lambda p, q: sh.line(p, q, dl.LW_THIN, track=False)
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
        sh.ax.add_patch(Circle((cx, cy), 1.3, fc="none", ec="k", lw=dl.LW_THIN * dl.PT))
        L((cx - 2.3, cy), (cx + 2.3, cy))
        L((cx, cy - 2.3), (cx, cy + 2.3))


def fcf(sh, x, y, cells, tip=None, side="left"):
    """Рамка допуска формы/расположения ГОСТ 2.308: левый нижний угол (x, y); cells - знак ('flat'|'par'|'perp'|'pos')
    или текст; текст с окончанием '(M)' получает обведённую M. tip - точка выноски."""
    h = 6.0
    xx = x
    for c in cells:
        if c in ("flat", "par", "perp", "pos"):
            w = 7.0
            _sym(sh, c, xx + w / 2, y + h / 2)
        else:
            m = c.endswith("(M)")
            s = c[:-3] if m else c
            w = CW25 * len(s) + 3 + (4 if m else 0)
            sh.text(xx + (w - (4 if m else 0)) / 2, y + h / 2, s, size=S25)
            if m:
                cx = xx + w - 3.2
                sh.ax.add_patch(Circle((cx, y + h / 2), 1.5, fc="none", ec="k", lw=dl.LW_THIN * dl.PT))
                sh.text(cx, y + h / 2, "M", size=0.5, track=False)
        sh.poly([(xx, y), (xx + w, y), (xx + w, y + h), (xx, y + h)], dl.LW_THIN, track=False)
        xx += w
    if tip is not None:
        p0 = (x, y + h / 2) if side == "left" else ((xx, y + h / 2) if side == "right" else (x + 3.5, y))
        sh.line(p0, tip, dl.LW_THIN)
        sh.arrow(tuple(tip), np.array(tip) - np.array(p0), L=2.5, Wd=0.8)
    return xx - x


def datum(sh, base, d, letter, dist=7.0):
    """База ГОСТ 2.308: зачернённый треугольник на линии (base), d - направление от поверхности к рамке с буквой."""
    d = np.array(d, float) / np.linalg.norm(d)
    n = np.array([-d[1], d[0]])
    b = np.array(base, float)
    apex = b + d * 2.6
    sh.ax.add_patch(Polygon([b + n * 1.8, b - n * 1.8, apex], closed=True, fc="k", ec="k", lw=0))
    c = b + d * dist
    sh.line(tuple(apex), tuple(c - d * 3), dl.LW_THIN, track=False)
    sh.poly([(c[0] - 3, c[1] - 3), (c[0] + 3, c[1] - 3), (c[0] + 3, c[1] + 3), (c[0] - 3, c[1] + 3)], dl.LW_THIN,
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
    sh.line(tuple(q), tuple(q + a * 8), dl.LW_THIN)
    sh.arrow(tuple(q + a * 8), a, L=3.5, Wd=1.3)
    sh.text(*(q + a * 4.0 + d * 4.5), letter, size=S50)


def gen_rough(sh, s="Ra 3,2"):
    """Шероховатость остальных поверхностей в правом верхнем углу: «Ra 3,2 (√)»."""
    x, y = sh.W - 52, sh.H - 18
    rough(sh, (x, y), s)
    sh.text(x + 26, y + 3.8, "(", size=S50, track=False)
    xs, ys = x + 30.5, y + 1.8
    t = math.tan(math.radians(30))
    sh.line((xs, ys), (xs - 2.0 * t * 1.2, ys + 2.0), dl.LW_THIN, track=False)
    sh.line((xs, ys), (xs + 4.0 * t * 1.2, ys + 4.0), dl.LW_THIN, track=False)
    sh.text(xs + 5.0, y + 3.8, ")", size=S50, track=False)


def tnotes(sh, items, x, y, width=200, title=None):
    """ТТ снизу вверх от y, шрифт 2,5, межстрочный интервал 5 мм; пункты переносятся по ширине width (мм).
    title - заголовок раздела (на листе общих данных); «Технические требования» по ГОСТ 2.316 не пишут."""
    nch = int(width / CW25 * 0.97)
    lines = []
    for i, s in enumerate(items, 1):
        w = textwrap.wrap("%d. %s" % (i, s), nch, subsequent_indent="    ")
        lines += w
    yy = y + 5 * (len(lines) - 1)
    if title:
        sh.text(x + width / 2, yy + 7.5, title, size=S35)
    for s in lines:
        sh.text(x, yy, s, ha="left", size=S25)
        yy -= 5
    return y + 5 * len(lines) + 10


def tnotes2(sh, items, maxl=14):
    """ТТ в две колонки: слева снизу (x 25…228) до maxl строк, остаток - справа над основной надписью."""
    nch = int(200 / CW25 * 0.97)
    blocks = [textwrap.wrap("%d. %s" % (i, s), nch, subsequent_indent="    ") for i, s in enumerate(items, 1)]
    left, right, n = [], [], 0
    for b_ in blocks:
        if n + len(b_) <= maxl and not right:
            left += b_
            n += len(b_)
        else:
            right.append(b_)
    yy = 9 + 5 * (len(left) - 1)
    for s in left:                       # без заголовка «Технические требования» (ГОСТ 2.316 - нет техн. характеристики)
        sh.text(25, yy, s, ha="left", size=S25)
        yy -= 5
    nch2 = int(181 / CW25 * 0.97)
    lines = []
    for b_ in right:
        lines += textwrap.wrap(" ".join(x.strip() for x in b_), nch2, subsequent_indent="    ")
    yy = 63 + 5 * (len(lines) - 1)
    for s in lines:
        sh.text(232, yy, s, ha="left", size=S25)
        yy -= 5


class V:
    """Вид: модельные мм -> мм листа."""

    def __init__(self, sh, ox, oy, k):
        self.sh, self.ox, self.oy, self.k = sh, ox, oy, k

    def p(self, x, y):
        return (self.ox + self.k * x, self.oy + self.k * y)

    def poly(self, pts, w=dl.LW_MAIN, hatch=None):
        self.sh.poly([self.p(*q) for q in pts], w, hatch=hatch)

    def rect(self, x0, y0, x1, y1, w=dl.LW_MAIN, hatch=None):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w, hatch)

    def circle(self, x, y, r, w=dl.LW_MAIN, ls="-"):
        self.sh.circle(self.p(x, y), r * self.k, w, ls)

    def line(self, p, q, w=dl.LW_MAIN, ls="-"):
        self.sh.line(self.p(*p), self.p(*q), w, ls)

    def dim(self, p, q, off, s, orient="h", tpos=0.5, size=S35):
        self.sh.dim(self.p(*p), self.p(*q), off, s, orient, tpos, size)


def outline(W, ch):
    h = W / 2
    return [(-h + ch, -h), (h - ch, -h), (h, -h + ch), (h, h - ch), (h - ch, h), (-h + ch, h), (-h, h - ch), (-h, -h + ch)]


def mass(k, L, window):
    A = k["W"] ** 2 - 2 * k["ch"] ** 2 - 4 * math.pi * (k["d"] / 2) ** 2 - (k["a"] * k["b"] if window else 0)
    return A * L * RHO


def tag(k):
    return "16×8" if k["key"] == "16x8" else "7,2×3,4"


def code(k):
    return "КНВ16" if k["key"] == "16x8" else "КНВ7"


def scale(k):
    return 2.5 if k["key"] == "16x8" else 4


def stext(k):
    return ("%g:1" % scale(k)).replace(".", ",")


CX, CY = 118, 190          # центр главного вида
SX, SCY = 285, 165         # торец Б и ось окна на разрезе А-А (вне проекционной связи, с обозначением)


# ============================================================================================ главный вид фланца
def front(sh, k, window):
    kk = scale(k)
    v = V(sh, CX, CY, kk)
    W, ch, a, b, A, A1, d = k["W"], k["ch"], k["a"], k["b"], k["A"], k["A1"], k["d"]
    hs = W * kk / 2
    xl, xr, yb, yt = CX - hs, CX + hs, CY - hs, CY + hs
    v.poly(outline(W, ch))
    if window:
        v.rect(-a / 2, -b / 2, a / 2, b / 2)
    else:                  # контур окна смежной детали - тонкая штрихпунктирная с двумя точками (ГОСТ 2.303)
        for p_, q_ in (((-a / 2, -b / 2), (a / 2, -b / 2)), ((a / 2, -b / 2), (a / 2, b / 2)),
                       ((a / 2, b / 2), (-a / 2, b / 2)), ((-a / 2, b / 2), (-a / 2, -b / 2))):
            sh.line(v.p(*p_), v.p(*q_), dl.LW_THIN, ls=(0, (10, 2, 1, 2, 1, 2)))
    holes = [(sx * A / 2, sy * A1 / 2) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for x, y in holes:
        v.circle(x, y, d / 2)
        sh.cross(v.p(x, y), d / 2 * kk)
    sh.center((xl - 3, CY), (xr + 3, CY))
    sh.center((CX, yb - 3), (CX, yt + 3))
    yy = W / 2 - ch - 1
    v.dim((-W / 2, yy), (W / 2, yy), (yt + 24) - v.p(0, yy)[1], g(W), tpos=0.3)
    v.dim((-A / 2, A1 / 2), (A / 2, A1 / 2), (yt + 12) - v.p(0, A1 / 2)[1], "%s±0,05" % g(A))
    xx = -W / 2 + ch + 1
    v.dim((xx, -W / 2), (xx, W / 2), (xl - 24) - v.p(xx, 0)[0], g(W), "v")
    v.dim((-A / 2, -A1 / 2), (-A / 2, A1 / 2), (xl - 12) - v.p(-A / 2, 0)[0], "%s±0,05" % g(A1), "v")
    tol = k["wnd_tol"]
    yd, xd = yb - 13, xr + 13
    if window:
        v.dim((-a / 2, -b / 2), (a / 2, -b / 2), yd - v.p(0, -b / 2)[1], "%s %s" % (f3(a), tol), size=S25)
        v.dim((a / 2, -b / 2), (a / 2, b / 2), xd - v.p(a / 2, 0)[0], "%s %s" % (f3(b), tol), "v", size=S25)
        # базы В, Г - плоскости симметрии окна (треугольник на продолжении размерной линии)
        xa = v.p(a / 2, 0)[0]
        sh.line((xa, yd), (xa + 10, yd), dl.LW_THIN, track=False)
        datum(sh, (xa + 7, yd), (0, -1), "Г", 9)
        ya = v.p(0, b / 2)[1]
        sh.line((xd, ya), (xd, ya + 10), dl.LW_THIN, track=False)
        datum(sh, (xd, ya + 7), (1, 0), "В", 9)
    else:
        sh.leader(v.p(a / 2 * 0.6, -b / 2), (CX + 8, yb - 16), "контур окна %s (справочно)" % tag(k))
    hx, hy = holes[0]
    tip = v.p(hx + d / 2 * 0.707, hy + d / 2 * 0.707)
    pos = (xr + 8, yt + 36)
    sh.leader(tip, pos, "4 отв. Ø%sH9" % g(d))
    fcf(sh, pos[0], pos[1] - 9, ["pos", "Ø0,02(M)", "Б", "В", "Г"] if window else ["pos", "Ø0,05(M)", "Б"])
    sh.leader(v.p(-W / 2 + ch / 2, -W / 2 + ch / 2), (xl + 4, yb - 30), "%s×45°, 4 фаски" % g(ch))
    cutmark(sh, (CX, yt + 30), (0, 1), "А", (1, 0), inner=True)
    cutmark(sh, (CX, yb - 38), (0, -1), "А", (1, 0), inner=True)
    return v, (xl, xr, yb, yt)


def section(sh, k, L, window, ylab):
    """Разрез А-А (плоскость x = 0): z вправо, y вверх; торец Б - z = 0."""
    kk = scale(k)
    w = V(sh, SX, SCY, kk)
    W, b = k["W"], k["b"]
    if window:
        w.rect(0, b / 2, L, W / 2, hatch="////")
        w.rect(0, -W / 2, L, -b / 2, hatch="////")
    else:
        w.rect(0, -W / 2, L, W / 2, hatch="////")
    sh.center(w.p(-2, 0), w.p(L + 2, 0))
    Lk = L * kk
    sh.text(SX + Lk / 2, ylab, "А–А", size=S50)
    datum(sh, w.p(0, -W / 2 + 4), (-1, 0), "Б", 9)
    return w, Lk


# ============================================================================================ лист: секции (групповой)
def sheet_sections(k, nsheet, nsheets):
    secs = k["sec"]
    sh = dl.Sheet("A3", "Секция\nволноводная %s" % tag(k), code(k) + ".01", MAT, stext(k),
                  "см. табл.", str(nsheet), str(nsheets))
    gen_rough(sh)
    v, (xl, xr, yb, yt) = front(sh, k, True)
    L = [s for s in secs if s["lab"] == "λ/4"][0]["L"]
    W, b = k["W"], k["b"]
    hs = W * scale(k) / 2
    st, sb = SCY + hs, SCY - hs
    w, Lk = section(sh, k, L, True, st + 9)
    w.dim((0, -W / 2), (L, -W / 2), -10, "L±0,005")
    fcf(sh, SX - 38, st - 6, ["flat", "0,002"], tip=w.p(0, W / 2 - 3), side="right")
    x2 = SX + Lk
    fcf(sh, x2 + 14, st - 1, ["flat", "0,002"], tip=w.p(L, W / 2 - 3), side="left")
    fcf(sh, x2 + 14, st - 7, ["par", "0,002", "Б"])
    rough(sh, (SX - 30, SCY - 16), "Ra 0,2", tip=w.p(0, -b / 2 - 3))
    rough(sh, (x2 + 20, sb + 14), "Ra 0,2", tip=w.p(L, -W / 2 + 8))
    fcf(sh, x2 + 24, SCY + 5, ["perp", "0,005" if k["key"] == "16x8" else "0,003", "Б"], tip=w.p(L * 0.35, b / 2))
    rough(sh, (x2 + 26, SCY - 10), "Ra 0,4", tip=w.p(L * 0.55, -b / 2))
    # таблица исполнений
    rows = []
    for s in secs:
        rows.append([code(k) + ".01" + s["suf"], s["lab"], f3(s["L"]), f3(s["delay_ps"]),
                     "%.0f / %.0f / %.0f" % tuple(s["refl"]), f3(mass(k, s["L"], True), 1),
                     "лист 8" if s["L"] < 7.6 else "плита ≥ 15"])
    sh.table(232, 274, ["Обозначение", "Мера", "L, мм", "L/c, пс", "Δφ отр. f1/f0/f2, °", "Масса, г", "Заготовка"],
             rows, [30, 13, 18, 17, 38, 17, 23])
    big = [s for s in secs if s["L"] >= 7.6]
    notes = [
        "Окно %s×%s и 4 отв. Ø%sH9 - электроэрозионная вырезка проволокой Ø0,10…0,15 за одну установку от торца Б: "
        "1 черновой и не менее 3 чистовых проходов; радиусы в углах окна не более %s; конусность стенок не более 0,003."
        % (g(k["a"]), g(k["b"]), g(k["d"]), f3(k["R"], 2)),
        "Торцы - притирка или алмазное фрезерование (точение) после ЭЭО в размер L. Кромки окна острые, без фасок; "
        "заусенец удалить притиркой, завал кромки не более 0,01. Риски и забоины на торцах в зоне окна не допускаются.",
        "Фактические L (4 точки вокруг окна, погрешность 0,001), a и b (КИМ или калибры-пробки ПР/НЕ) записать в паспорт "
        "и в описание набора мер ВАЦ. L/c - задержка смещения для описания меры (среда - волновод, Z0 = 1).",
        "Δφ отр. - сдвиг фазы отражения КЗ, смещённого секцией, на f1/f0/f2 = %s/%s/%s ГГц; λg0 = %s мм "
        "(среднее 1/λg по полосе ГОСТ %s…%s ГГц)." % (f3(k["f1"], 2), f3(k["f0"], 2), f3(k["f2"], 2), f3(k["lg0"]),
                                                    f3(k["f1"], 2), f3(k["f2"], 2)),
        "Перед чистовой обработкой - отжиг для снятия напряжений 200…250 °C, 1 ч, вакуум или аргон, охлаждение с печью.",
        "Без покрытия. Маркировка лазером на боковой грани: обозначение, мера, №, L факт. Ударная маркировка запрещена.",
        "На разрезе А–А показано исп. %s; L - по таблице исполнений." % (code(k) + ".01-02"),
        "Наружные кромки притупить 0,2…0,3×45°. Неуказанные предельные отклонения размеров ±0,1.",
        "Присоединительные размеры - ГОСТ 13317-89, %s; окно - с допуском строже ГОСТ." % k["gost"],
    ]
    if big:
        notes.append("Исп. %s (L = %s) из листа 8 не выполняется: заготовка - плита или пруток М1 толщиной не менее 15."
                     % (code(k) + ".01" + big[0]["suf"], f3(big[0]["L"])))
    tnotes2(sh, notes)
    return sh


# ============================================================================================ лист: КЗ
def sheet_short(k, nsheet, nsheets):
    Ls = k["Lsc"]
    sh = dl.Sheet("A3", "Короткозамыкатель\n%s" % tag(k), code(k) + ".02", MAT, stext(k),
                  f3(mass(k, Ls, False) / 1000, 3), str(nsheet), str(nsheets))
    gen_rough(sh)
    v, (xl, xr, yb, yt) = front(sh, k, False)
    W = k["W"]
    hs = W * scale(k) / 2
    st, sb = SCY + hs, SCY - hs
    w, Lk = section(sh, k, Ls, False, st + 9)
    w.dim((0, -W / 2), (Ls, -W / 2), -10, "%s±0,1" % g(Ls))
    fcf(sh, SX - 38, st - 6, ["flat", "0,002"], tip=w.p(0, W / 2 - 3), side="right")
    x2 = SX + Lk
    fcf(sh, x2 + 14, st - 7, ["par", "0,01", "Б"], tip=w.p(Ls, W / 2 - 3), side="left")
    rough(sh, (SX - 30, SCY - 16), "Ra 0,1", tip=w.p(0, -3))
    rough(sh, (x2 + 20, sb + 14), "Ra 1,6", tip=w.p(Ls, -W / 2 + 8))
    notes = [
        "Б - рабочая (закорачивающая) поверхность: притирка или алмазное фрезерование (точение) после обработки "
        "отверстий; плоскостность 0,002, Ra 0,1. В зоне %s мм вокруг контура окна риски, раковины и поры не допускаются "
        "(контроль лупой ×10); поверхность Б не маркировать и руками не касаться." % ("%g×%g" % (k["a"] + 4, k["b"] + 4)).replace(".", ","),
        "4 отв. Ø%sH9 - ЭЭО или координатное растачивание; позиционный допуск Ø0,05 (ГОСТ 13317-89 допускает %s)."
        % (g(k["d"]), f3(k["pos_gost"], 2)),
        "Перед чистовой обработкой - отжиг для снятия напряжений 200…250 °C, 1 ч, вакуум или аргон, охлаждение с печью.",
        "Без покрытия. Маркировка лазером на боковой грани: обозначение, №. Ударная маркировка запрещена.",
        "Наружные кромки притупить 0,2…0,3×45°, кромки поверхности Б - не более 0,2. Неуказанные отклонения ±0,1.",
        "Присоединительные размеры - ГОСТ 13317-89, %s. Заготовка - %s." % (k["gost"].split(" (")[0], NOTE_MAT),
    ]
    tnotes2(sh, notes)
    return sh


# ============================================================================================ лист: общие данные
def sheet_general(nsheet, nsheets):
    sh = dl.Sheet("A3", "Набор мер калибровочный\nволноводный", "КНВ.00", "16×8 и 7,2×3,4", "-", "-",
                  str(nsheet), str(nsheets))
    k1, k2 = K["16x8"], K["72x34"]
    T = lambda x, y, s, sz=S25: sh.text(x, y, s, ha="left", size=sz)
    T(25, 268, "Таблица 1. Состав набора (на каждое сечение; согласованная нагрузка - имеющаяся)", S35)
    rows = []
    for k in (k1, k2):
        for s in k["sec"]:
            rows.append([code(k) + ".01" + s["suf"], "Секция %s %s" % (tag(k), s["lab"]), f3(s["L"]), "1",
                         "рабочая мера" if s["lab"] != "λ/2" else "контрольная"])
        rows.append([code(k) + ".02", "Короткозамыкатель %s" % tag(k), f3(k["Lsc"], 1), "1 (2*)", "рабочая мера"])
    sh.table(25, 262, ["Обозначение", "Наименование", "L, мм", "Кол.", "Назначение"], rows, [32, 58, 18, 16, 30])
    yy = 262 - 7 * (len(rows) + 1) - 5
    T(25, yy, "* второй КЗ - для одновременной калибровки двух портов (по желанию)")
    y2 = yy - 12
    T(25, y2 + 5, "Таблица 2. Описание мер для ВАЦ (S2VNA/S4VNA)", S35)
    rows2 = []
    for k in (k1, k2):
        d = {s["lab"]: s["delay_ps"] for s in k["sec"]}
        rng = "%s–%s" % (f3(k["f1"], 2), f3(k["f2"], 2))
        rows2 += [[tag(k), "КЗ", "Short", "0", rng], [tag(k), "КЗ+λ/8", "Short со смещ.", f3(d["λ/8"]), rng],
                  [tag(k), "КЗ+λ/4", "Short со смещ.", f3(d["λ/4"]), rng],
                  [tag(k), "КЗ+λ/8+λ/4", "Short со смещ.", f3(d["λ/8"] + d["λ/4"]), rng],
                  [tag(k), "λ/4 (TRL Line)", "Line", f3(d["λ/4"]), rng]]
    sh.table(25, y2, ["Сечение", "Мера", "Тип", "Задержка, пс", "Полоса, ГГц"], rows2, [20, 32, 32, 28, 30], h=6)
    T(25, y2 - 6 * (len(rows2) + 1) - 12, "Среда - волновод, Z0 = 1 (нормировка), потери смещения 0.")
    yb = y2 - 6 * (len(rows2) + 1) - 17
    T(25, yb, "fc = %s ГГц (16×8) и %s ГГц (7,2×3,4) - вводить по фактическому a: fc = c/(2a);"
          % (f3(k1["fc"]), f3(k2["fc"])))
    T(25, yb - 5, "задержки - по фактическим L: τ = L/c (c = 299,792 мм/нс).")
    # правая колонка
    X, wcol = 205, 205
    yr = tnotes(sh, [
        "SOL (как набор РДСТ.411914.016): КЗ - Short; КЗ+λ/4 - Open (180° в центре полосы); нагрузка - Load.",
        "SSL (принято для волноводных наборов): КЗ+λ/8 и КЗ+λ/8+λ/4 (= 3λ/8) - классы Short и Open, нагрузка - Load; "
        "фазы ±90° от центра дают лучшую обусловленность во всей полосе.",
        "TRL (два порта): Thru - прямой стык фланцев КВП; Reflect - КЗ поочерёдно на каждый порт; Line - секция λ/4 "
        "(электрическая длина 61…119° в полосе при допустимых 20…160°).",
        "Секция λ/2 - контрольная мера (проверка калибровки): на f0 КЗ+λ/2 совпадает с КЗ, линия λ/2 даёт 180°, "
        "поэтому как мера SOL/TRL она вырождена. λ/8 как Line TRL - на пределе (30…60°).",
    ], X, 226, wcol, "Схемы калибровки")
    # эскизы сборок
    ys = 210
    T(X, ys + 5, "Сборка мер: фланец КВП - секция(и) - КЗ, винты с установочным пояском")
    xx = X + 10
    for lab, parts in (("КЗ", ["kz"]), ("КЗ+λ/8", ["s8", "kz"]), ("КЗ+λ/4", ["s4", "kz"]),
                       ("КЗ+λ/8+λ/4", ["s8", "s4", "kz"]), ("Line λ/4", ["s4", "kvp2"])):
        x = xx
        sh.rect(x, ys - 28, 6, 24, 0.5)
        sh.line((x - 6, ys - 20), (x, ys - 20), dl.LW_THIN, track=False)
        sh.line((x - 6, ys - 12), (x, ys - 12), dl.LW_THIN, track=False)
        x += 6
        for p in parts:
            wdt = {"s8": 2.5, "s4": 5, "kz": 7, "kvp2": 6}[p]
            if p == "kz":
                sh.rect(x, ys - 28, wdt, 24, 0.5, hatch="////")
            elif p == "kvp2":
                sh.rect(x, ys - 28, wdt, 24, 0.5)
                sh.line((x + wdt, ys - 20), (x + wdt + 6, ys - 20), dl.LW_THIN, track=False)
                sh.line((x + wdt, ys - 12), (x + wdt + 6, ys - 12), dl.LW_THIN, track=False)
            else:
                sh.rect(x, ys - 28, wdt, 8, 0.5, hatch="////")
                sh.rect(x, ys - 12, wdt, 8, 0.5, hatch="////")
            x += wdt
        sh.text(xx + 7, ys - 33, lab, size=S25)
        xx += 40
    yr2 = tnotes(sh, [
        "Раскрой листа (гидроабразив, пила) с припуском 2 мм на сторону; правка листа не допускается.",
        "Черновое фрезерование контура и торцов с припуском 0,3 на торец; стартовые отверстия под ЭЭО.",
        "Отжиг для снятия напряжений 200…250 °C, 1 ч, вакуум или аргон, охлаждение с печью.",
        "Чистовое фрезерование торцов в размер L+0,02 (секции), L+0,05 (КЗ); контур, фаски.",
        "ЭЭО: окно и 4 отверстия за одну установку от торца Б; 1 + 3…4 прохода, проволока Ø0,10…0,15.",
        "Притирка (алмазная паста 3/1 мкм, чугунная плита) или алмазное фрезерование торцов в размер L: плоскостность 0,002, "
        "параллельность 0,002, Ra 0,2 (КЗ - Ra 0,1). Тонкие секции - в кольце-сепараторе.",
        "Промывка в ультразвуке (изопропанол) от абразива, сушка; окно не травить и не полировать.",
        "Контроль: L - микрометр/длинномер 0,001 (4 точки); a, b - КИМ или калибры ПР/НЕ; плоскостность - "
        "интерференционная пластина (не более 7 полос); R углов - микроскоп; протокол обмера - в паспорт.",
        "Маркировка лазером на боковой грани; хранение в футляре с силикагелем, торцами не касаться ложемента.",
    ], X, 100, wcol, "Технологический маршрут (медь М1, лист 8)")
    tnotes(sh, [
        "Стык мер - на установочных болтах ГОСТ 13317-89 (16×8: Ø4,4−0,03; 7,2×3,4: Ø3,4) - центрирование окна.",
        "Момент затяжки одинаковый при калибровке и измерении (М4 - 0,6…0,8 Н·м, М3 - 0,3…0,4 Н·м), крест-накрест.",
        "Перед стыковкой протереть торцы безворсовой салфеткой со спиртом; медь окисляется - не хранить открытой.",
    ], 25, 12, 170, "Эксплуатация")
    return sh


def main():
    n = 5
    sheets = [("00_КНВ.00_Общие_данные", sheet_general(1, n)),
              ("01_КНВ16.01_Секции_16x8", sheet_sections(K["16x8"], 2, n)),
              ("02_КНВ16.02_КЗ_16x8", sheet_short(K["16x8"], 3, n)),
              ("03_КНВ7.01_Секции_7.2x3.4", sheet_sections(K["72x34"], 4, n)),
              ("04_КНВ7.02_КЗ_7.2x3.4", sheet_short(K["72x34"], 5, n))]
    bad_all = 0
    with PdfPages(OUT / "Чертежи_набор_мер_КНВ.pdf") as pdf:
        for name, sh in sheets:
            bad = sh.check()
            bad_all += len(bad)
            for b_ in bad:
                print(name, ":", b_)
            sh.to_dxf(OUT / (name + ".dxf"))
            sh.save(pdf, OUT / (name + ".png"))
    print("листов %d, наездов %d" % (len(sheets), bad_all))


if __name__ == "__main__":
    main()
