# -*- coding: utf-8 -*-
"""Чертежи деталей стенда v5 по ЕСКД (библиотека C:\\WORK\\gostlib\\eskd.py): рамка ГОСТ 2.301, основная надпись
ГОСТ 2.104 форма 1 (каждая деталь - отдельный документ), шрифт ГОСТ 2.304 тип Б, масштабы ГОСТ 2.302, размеры
ГОСТ 2.307, разрезы ГОСТ 2.305, штриховка ГОСТ 2.306, шероховатость ГОСТ 2.309, допуски формы и расположения
ГОСТ 2.308, резьба ГОСТ 2.311, ТТ ГОСТ 2.316. Геометрия - из параметров stand5 (те же числа, что в 3D/STEP).

python drawings5.py [папка] -> <папка>\\Чертежи_стенд_16x8_v5.pdf + PNG (110 dpi) и DXF каждого листа + README.txt;
по умолчанию папка C:\\WORK\\diel\\cst\\mech\\stand5\\drawings (оттуда make_package5.py берёт 03_Чертежи).
Печатает замечания sh.check() (наезды текста, залезание на основную надпись) - должно быть 0."""
import math
import sys
from pathlib import Path

import numpy as np
from matplotlib.backends.backend_pdf import PdfPages

sys.path.insert(0, r"C:\WORK\gostlib")
sys.path.insert(0, r"C:\WORK\diel\cst")
import eskd as E  # noqa: E402
import stand5  # noqa: E402,F401  (применяет параметры v5)
import stand2 as s2  # noqa: E402

P = {}
for n, v, _ in s2.PAR:
    try:
        P[n] = float(v)
    except (TypeError, ValueError):
        pass
a, b, Li, Ll2 = P["a"], P["b"], P["Li"], P["Ll2"]
IW, Iy0, Iy1, vr, vd, fw, rx, rd = P["IW"], P["Iy0"], P["Iy1"], P["vr"], P["vd"], P["fw"], P["rx"], P["rd"]
Lb, Tp, PW, yb, yt, Lr = P["Lb"], P["Tp"], P["PW"], P["yb"], P["yt"], P["Lr"]
cz, cy, cR, ce = P["cz"], P["cy"], P["cR"], P["ce"]
fx, fy, bx, by = P["fx"], P["fy"], P["bx"], P["by"]

LM, LT = E.LW_MAIN, E.LW_THIN
S25, S35, S50 = E.S25, E.S35, E.S50
num = E.num
RHO = {"PETG": 1.27e-3, "AlSi10Mg": 2.67e-3, "Д16Т": 2.78e-3, "ШХ15": 7.81e-3, "БрО10Ф1": 8.76e-3, "40Х": 7.82e-3}   # г/мм³
SHEETS_TOTAL = "1"            # каждая деталь - отдельный документ из одного листа (графа 7 не заполняется)


def kg(m_g):
    """Масса, г -> строка в кг (графа «Масса»)."""
    m = m_g / 1000.0
    return num(m, 2) if m >= 0.095 else num(m, 3)


def area(pts):
    x, y = np.array(pts, float).T
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


# ============================================================================================ дополнения к eskd
class VW:
    """Вид: модельные (u, v) -> мм листа: X = ox + k·su·(u - mu), Y = oy + k·sv·(v - mv); su/sv = ±1 - направление осей."""

    def __init__(self, sh, ox, oy, k, mu=0.0, mv=0.0, su=1, sv=1):
        self.sh, self.ox, self.oy, self.k, self.mu, self.mv, self.su, self.sv = sh, ox, oy, k, mu, mv, su, sv

    def p(self, u, v):
        return (self.ox + self.k * self.su * (u - self.mu), self.oy + self.k * self.sv * (v - self.mv))

    def X(self, u):
        return self.p(u, self.mv)[0]

    def Y(self, v):
        return self.p(self.mu, v)[1]

    def poly(self, pts, w=LM, hatch=None, closed=True, ls="-", track=True):
        self.sh.poly([self.p(*q) for q in pts], w, closed=closed, hatch=hatch, track=track, ls=ls)

    def rect(self, u0, v0, u1, v1, w=LM, hatch=None, ls="-", track=True):
        self.poly([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], w, hatch, ls=ls, track=track)

    def circle(self, u, v, r, w=LM, ls="-", track=True):
        self.sh.circle(self.p(u, v), r * self.k, w, ls, track)

    def line(self, p, q, w=LM, ls="-", track=True):
        self.sh.line(self.p(*p), self.p(*q), w, ls=ls, track=track)

    def hidden(self, p, q):
        self.line(p, q, LT, ls=E.LS_HIDDEN, track=False)

    def phantom(self, p, q):
        self.line(p, q, LT, ls=E.LS_PHANTOM, track=False)

    def center(self, p, q):
        self.sh.center(self.p(*p), self.p(*q))

    def cross(self, u, v, r, ext=2.5):
        self.sh.cross(self.p(u, v), r * self.k, ext)

    def dim(self, p, q, off, s, orient="h", tpos=0.5, size=S35):
        self.sh.dim(self.p(*p), self.p(*q), off, s, orient, tpos, size)


def _sym2(sh, kind, cx, cy_):
    L = lambda p, q: sh.line(p, q, LT, track=False)  # noqa: E731
    if kind == "straight":                     # прямолинейность
        L((cx - 2.4, cy_), (cx + 2.4, cy_))
    elif kind == "runout":                     # биение (радиальное/торцевое)
        L((cx - 2.0, cy_ - 2.0), (cx + 1.2, cy_ + 1.2))
        sh.arrow((cx + 2.2, cy_ + 2.2), (1, 1), L=1.8, Wd=1.0)
    else:
        E._sym(sh, kind, cx, cy_)


_SYMS = ("flat", "par", "perp", "pos", "round", "conc", "sym", "straight", "runout")


def fcf(sh, x, y, cells, tip=None, side="left", tip2=None, knee=None):
    """Рамка допуска ГОСТ 2.308 (как eskd.fcf + знаки 'straight' прямолинейность и 'runout' биение).
    tip2 - вторая выноска (одно требование к двум поверхностям).
    knee - точка излома соединительной линии (мм листа): линия ломаная, и её последний отрезок со стрелкой
    (knee -> tip) задаётся по направлению измерения отклонения - по нормали к поверхности (ГОСТ 2.308)."""
    h = 6.0
    xx = x
    for c in cells:
        if c in _SYMS:
            w = 7.0
            _sym2(sh, c, xx + w / 2, y + h / 2)
        else:
            m = c.endswith("(M)")
            s = c[:-3] if m else c
            w = E.cw(S25) * len(s) + 3 + (4 if m else 0)
            sh.text(xx + (w - (4 if m else 0)) / 2, y + h / 2, s, size=S25)
        sh.poly([(xx, y), (xx + w, y), (xx + w, y + h), (xx, y + h)], LT, track=False)
        xx += w
    for t in (tip, tip2):
        if t is not None:
            p0 = {"left": (x, y + h / 2), "right": (xx, y + h / 2), "bottom": (x + 3.5, y), "top": (x + 3.5, y + h),
                  "bottomr": (xx - 3.5, y), "topr": (xx - 3.5, y + h)}[side]
            if knee is not None and t is tip:
                sh.line(p0, knee, LT)
                p0 = knee
            sh.line(p0, t, LT)
            sh.arrow(tuple(t), np.array(t) - np.array(p0), L=2.5, Wd=0.8)
    return xx - x


def gen_rough(sh, s):
    """Шероховатость остальных поверхностей «Ra … (√)» в правом верхнем углу - знак общей библиотеки eskd.gen_rough
    (ГОСТ 2.309 черт. 13: знак ×1,5, значение под полкой, полка накрывает «(√)»; замечание рецензента 13.11.2026, п. 1)."""
    E.gen_rough(sh, s)


def rough_contour(sh, pos, s, tip):
    """Шероховатость «по контуру» (ГОСТ 2.309, п. 2.11): одинаковая для всех поверхностей, образующих контур
    (стенки канала на виде с торца). Знак со снятием материала, вспомогательный знак ○ Ø4 в месте соединения
    знака с полкой; выноска со стрелкой от tip (точка контура) к вершине знака pos."""
    x, y = pos
    sh.line(tip, pos, LT)
    sh.arrow(tuple(tip), np.array(tip) - np.array(pos), L=2.5, Wd=0.8)
    h = 3.5
    t = math.tan(math.radians(30))
    jx, jy = x + 2 * h * t, y + 2 * h                                  # место соединения знака с полкой
    sh.line((x, y), (x - h * t, y + h), LT)
    sh.line((x, y), (jx, jy), LT)
    sh.line((x - h * t, y + h), (x + h * t, y + h), LT)
    sh.circle((jx, jy), 2.0, LT, track=False)
    w = E.cw(E.S35) * len(s) + 2
    sh.line((jx + 2.0, jy), (jx + 2.5 + w, jy), LT)
    sh.text(jx + 2.5 + w / 2, jy + 0.8, s, va="bottom", size=E.S35)


def angdim(sh, c, r, a0, a1, s, size=S35, gap=1.0):
    """Угловой размер: дуга радиуса r (мм листа) с центром c от a0 до a1 (град, против часовой), текст снаружи дуги."""
    sh.arc(c, r, a0, a1, LT)
    for ang, sg in ((a0, -1), (a1, 1)):
        t = math.radians(ang)
        tip = (c[0] + r * math.cos(t), c[1] + r * math.sin(t))
        sh.arrow(tip, (-math.sin(t) * sg, math.cos(t) * sg), L=2.5, Wd=0.8)
    am = math.radians((a0 + a1) / 2)
    u = (math.cos(am), math.sin(am))
    rot = math.degrees(am) - 90
    while rot > 90:
        rot -= 180
    while rot <= -90:
        rot += 180
    down = u[1] < -0.3
    pos = (c[0] + (r + gap) * u[0], c[1] + (r + gap) * u[1])
    sh.text(pos[0], pos[1], s, size=size, rot=rot, va="top" if down else "bottom")


def view_arrow(sh, tip, d, letter, L=10.0, side=1):
    """Стрелка направления взгляда ГОСТ 2.305 с буквой (side: +1 - буква слева от стрелки, -1 - справа)."""
    d = np.array(d, float) / np.linalg.norm(d)
    tip = np.array(tip, float)
    tail = tip - d * L
    sh.line(tuple(tail), tuple(tip), LT, track=False)
    sh.arrow(tuple(tip), d, L=3.5, Wd=1.3)
    n = np.array([-d[1], d[0]]) * side
    c = tail + d * (L * 0.45) + n * 4.0
    sh.text(c[0], c[1], letter, size=S50)


def thread_end(sh, c, R, r):
    """Резьбовое отверстие на виде вдоль оси (ГОСТ 2.311): отверстие - основная, наружный диаметр - тонкая дуга 3/4."""
    sh.circle(c, r, LM)
    sh.arc(c, R, 100, 370, LT)


def hidden_thread_end(sh, c, R, r):
    """Невидимое резьбовое отверстие на виде вдоль оси (ГОСТ 2.311): штриховые окружности по наружному R и
    внутреннему r диаметрам резьбы (мм листа)."""
    for rr in (R, r):
        sh.circle(c, rr, LT, ls=E.LS_HIDDEN, track=False)


def axis_datum(sh, end, d, letter, dist=9.0):
    """База - ось или плоскость симметрии (ГОСТ 2.308, п. 5.3): треугольник в конце размерной линии, основанием
    на выносной линии; end - конец размерной линии (стрелка), d - направление вдоль размерной линии наружу."""
    E.datum(sh, end, d, letter, dist)


def zone_line(sh, p, q):
    """Утолщённая штрихпунктирная (ГОСТ 2.303) - участок поверхности с особыми требованиями."""
    sh.line(p, q, LM, ls=E.LS_CENTER, track=False)


def label(sh, x, y, s, size=S25):
    sh.text(x, y, s, size=size)


# ============================================================================================ 01 ВСТАВКА-ПЛАСТИНА
def plate_pts():
    return [(-IW, Iy0), (-rx - vd, Iy0), (-rx - vd, vr - vd), (-rx, vr), (-rx + vd, vr - vd), (-rx + vd, Iy0),
            (rx - fw, Iy0), (rx - fw, rd / 2), (rx + fw, rd / 2), (rx + fw, Iy0), (IW, Iy0), (IW, Iy1 + 8),
            (IW - 14, Iy1 + 8), (IW - 14, Iy1), (-IW + 14, Iy1), (-IW + 14, Iy1 + 8), (-IW, Iy1 + 8)]


def plate_mass(L, channel=True):
    A = area(plate_pts()) - (a * b if channel else 0)
    return (A * L - 4 * 4 * 3) * RHO["Д16Т"]


def sheet_plate():
    k = 2.0
    sh = E.Sheet("A3", "Вставка-пластина", "МГТУ.468541.172", "Д16Т ГОСТ 4784-2019", E.scale_str(k), "см. табл.",
                 "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    OX, OY = 145, 175
    v = VW(sh, OX, OY, k)
    v.poly(plate_pts())
    v.rect(-a / 2, -b / 2, a / 2, b / 2)
    for p_, q_ in (((-13, -9), (13, -9)), ((13, -9), (13, 9)), ((13, 9), (-13, 9)), ((-13, 9), (-13, -9))):
        zone_line(sh, v.p(*p_), v.p(*q_))
    for sx in (-rx, rx):                                     # направляющие - смежные детали
        v.circle(sx, 0, rd / 2, LT, ls=E.LS_PHANTOM, track=False)
    v.hidden((-IW + 4, Iy1 + 4), (-IW + 4, Iy1 + 8))         # паз-метка П1 (на дальнем торце)
    v.hidden((-IW, Iy1 + 4), (-IW + 4, Iy1 + 4))
    v.center((-IW - 3, 0), (IW + 3, 0))
    v.center((0, Iy0 - 3), (0, Iy1 + 1.5))
    v.center((-rx, Iy0 - 3), (-rx, 0.5))
    rough_contour(sh, (178, 150), "Ra 0,8", v.p(4, -b / 2))           # стенки канала - по контуру
    # размеры сверху
    v.dim((-IW, Iy1 + 8), (IW, Iy1 + 8), 20, "96±0,1", tpos=0.35)
    v.dim((IW - 14, Iy1 + 8), (IW, Iy1 + 8), 9, "14")
    v.dim((-a / 2, b / 2), (a / 2, b / 2), (OY + 2 * Iy1 + 7) - v.Y(b / 2), "16,000±0,005", size=S25)
    v.dim((-13, 9), (13, 9), (OY + 2 * Iy1 + 15) - v.Y(9), "26")
    # справа (6,000 - ближе к контуру, 41 и 8 - дальше: выносные не пересекают размерные линии)
    v.dim((IW, Iy0), (IW, Iy1), 24, "41±0,1", "v", tpos=0.3)
    v.dim((IW, Iy1), (IW, Iy1 + 8), 24, "8±0,1", "v")
    v.dim((rx + fw, 0), (rx + fw, rd / 2), (OX + 2 * IW + 10) - v.X(rx + fw), "6,000±0,01", "v")
    # слева
    v.dim((-rx, 0), (-rx, vr), 40 - v.X(-rx), "8,485±0,005", "v")
    v.dim((-IW, Iy0), (-IW, 0), 40 - v.X(-IW), "15", "v")
    v.dim((-13, -9), (-13, 9), v.X(-23) - v.X(-13), "18", "v", tpos=0.78)
    # снизу
    yb1 = OY + 2 * Iy0 - 13
    v.dim((-rx - vd, Iy0), (-rx + vd, Iy0), yb1 - v.Y(Iy0), "12,6", tpos=0.27)
    v.dim((rx - fw, Iy0), (rx + fw, Iy0), yb1 - v.Y(Iy0), "12,6±0,05", size=S25)
    yb2 = yb1 - 14
    v.dim((-rx, Iy0), (0, Iy0), yb2 - v.Y(Iy0), "36,000±0,005")
    v.dim((0, Iy0), (rx - fw, Iy0), yb2 - v.Y(Iy0), "29,7")
    angdim(sh, v.p(-rx, vr), 2 * 5.0, -135, -45, "90°±5′")
    # разрез Б-Б (x = 0, взгляд в сторону -x): z влево, P1-торец (z = 0) справа
    SX = 352
    w = VW(sh, SX, OY, k, su=-1)
    w.poly([(0, Iy0), (Li, Iy0), (Li, -b / 2), (0, -b / 2)], hatch="////")
    w.poly([(0, b / 2), (Li, b / 2), (Li, Iy1), (0, Iy1)], hatch="////")
    w.line((0, -b / 2), (0, b / 2))                          # видимые рёбра стенок канала за секущей плоскостью
    w.line((Li, -b / 2), (Li, b / 2))                        # (замечание рецензента 13.11.2026, п. 7)
    # левое ушко за секущей плоскостью: видна его внутренняя грань (x = -IW + 14); паз-метка 4×4×3 лежит на внешней
    # стороне ушка (x = -IW…-IW + 4) - за этой гранью, поэтому контур ушка полный, паз - невидимыми линиями
    w.poly([(Li, Iy1), (Li, Iy1 + 8), (0, Iy1 + 8), (0, Iy1)], closed=False)
    w.hidden((3, Iy1 + 4), (3, Iy1 + 8))
    w.hidden((0, Iy1 + 4), (3, Iy1 + 4))
    w.center((-3, 0), (Li + 3, 0))
    w.dim((0, Iy0), (Li, Iy0), -10, "L")
    w.dim((0, -b / 2), (0, b / 2), 12, "8,000±0,005", "v", size=S25)
    E.view_label(sh, w.X(Li / 2), OY + 2 * (Iy1 + 8) + 17, "Б–Б")
    # местный вид В (ГОСТ 2.305): левое ушко снаружи (взгляд вдоль +x), z вправо - торец А (z = 0) слева;
    # паз-метка 4×4×3 видна, её размеры 3 и 4 - здесь (на невидимом контуре размеры не ставим)
    view_arrow(sh, (v.X(-IW) - 1.5, v.Y(Iy1 + 6)), (1, 0), "В", side=1)
    yw = Iy1 + 0.5                                           # линия обрыва местного вида
    lv = VW(sh, 36, 88, k, mv=yw)
    lv.poly([(0, yw), (0, Iy1 + 8), (Li, Iy1 + 8), (Li, yw)], closed=False)
    lv.line((3, Iy1 + 4), (3, Iy1 + 8))
    lv.line((0, Iy1 + 4), (3, Iy1 + 4))
    zz = np.linspace(0, Li, 40)
    wv = [lv.p(z_, yw + 0.25 * math.sin(z_ * 1.6)) for z_ in zz]
    for p_, q_ in zip(wv[:-1], wv[1:]):
        sh.line(p_, q_, LT, track=False)
    lv.dim((0, Iy1 + 8), (3, Iy1 + 8), 7, "3")
    lv.dim((0, Iy1 + 4), (0, Iy1 + 8), -7, "4", "v")
    E.view_label(sh, lv.X(Li / 2), lv.Y(Iy1 + 8) + 17, "В")
    E.datum(sh, w.p(0, Iy0 + 4), (1, 0), "А", 9)
    xr_, xl_ = w.X(0), w.X(Li)
    # выше полки размера 8,000±0,005 - выноска не пересекает размерную линию
    fcf(sh, xr_ + 14, v.Y(21) - 3, ["flat", "0,002"], tip=w.p(0, 21), side="left")
    fcf(sh, xl_ - 48, v.Y(16), ["flat", "0,002"], tip=w.p(Li, 17.5), side="right")   # по нормали к торцу
    fcf(sh, xl_ - 48, v.Y(16) - 6, ["par", "0,003", "А"])
    E.rough(sh, (xr_ + 20, v.Y(-7)), "Ra 0,2", tip=w.p(0, -6))
    E.rough(sh, (xl_ - 30, v.Y(-10)), "Ra 0,2", tip=w.p(Li, -9))
    # секущая плоскость Б-Б
    E.cutmark(sh, (OX, OY + 2 * (Iy1 + 8) + 28), (0, 1), "Б", (-1, 0), inner=True)
    E.cutmark(sh, (OX, yb2 - 7), (0, -1), "Б", (-1, 0), inner=True)
    # таблица исполнений
    rows = [["МГТУ.468541.172", "держатель", "15,000±0,01", "16×8", kg(plate_mass(Li))],
            ["МГТУ.468541.172-01", "линия", "21,700±0,01", "16×8", kg(plate_mass(Ll2))],
            ["МГТУ.468541.172-02", "отражающая мера", "15,000±0,01", "нет", kg(plate_mass(Li, False))]]
    sh.table(256, 120, ["Обозначение", "Исполнение", "L, мм", "Канал", "Масса, кг"], rows, [40, 33, 25, 14, 18])
    notes = [
        "Канал 16×8, призму и плоский паз выполнить электроэрозионной обработкой в одной установке; радиусы в углах "
        "канала не более 0,15. Шероховатость граней призмы и опорной плоскости паза (размер 6,000±0,01) - Ra 0,8.",
        "Плоскостность, параллельность и шероховатость торцов обеспечить в зоне контакта 26×18; торцы - шлифование "
        "или алмазное фрезерование.",
        "Торцы плоские, без занижений и покрытий; в зоне 26×18 риски и забоины не допускаются.",
        "Кромки канала - без фасок, заусенец не более 0,03. Анодировать только ушки.",
        "Паз-метка 4×4×3 (вид В) - на левом ушке со стороны торца А (к порту 1). Маркировать лазером на левом ушке: №, "
        "L факт. (до 0,001), a×b факт., стрелка «П1».",
        "На разрезе Б–Б показано исп. МГТУ.468541.172; L - по таблице исполнений; исп. МГТУ.468541.172-02 - без канала.",
        "Заготовка - плита Д16Т (допускается 6061-T651); все пластины партии - из одной плиты, одной установкой ЭЭО.",
        "Направляющие Ø12 (смежные детали) показаны штрихпунктирной линией с двумя точками.",
        "Неуказанные предельные отклонения размеров ±0,1.",
    ]
    sh.tnotes(notes, x=25, y=10, width=200)
    return sh


def sheet_oshort():
    k = 2.0
    sh = E.Sheet("A3", "Мера КЗ двойная", "МГТУ.468517.181", "Д16Т ГОСТ 4784-2019", E.scale_str(k), "см. табл.",
                 "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    OX, OY = 145, 175
    v = VW(sh, OX, OY, k)
    v.poly(plate_pts())
    v.rect(-a / 2, -b / 2, a / 2, b / 2)
    for p_, q_ in (((-13, -9), (13, -9)), ((13, -9), (13, 9)), ((13, 9), (-13, 9)), ((-13, 9), (-13, -9))):
        zone_line(sh, v.p(*p_), v.p(*q_))
    for sx in (-rx, rx):                                     # направляющие - смежные детали
        v.circle(sx, 0, rd / 2, LT, ls=E.LS_PHANTOM, track=False)
    v.hidden((-IW + 4, Iy1 + 4), (-IW + 4, Iy1 + 8))         # паз-метка П1 (на дальнем торце)
    v.hidden((-IW, Iy1 + 4), (-IW + 4, Iy1 + 4))
    v.center((-IW - 3, 0), (IW + 3, 0))
    v.center((0, Iy0 - 3), (0, Iy1 + 1.5))
    v.center((-rx, Iy0 - 3), (-rx, 0.5))
    rough_contour(sh, (178, 150), "Ra 0,8", v.p(4, -b / 2))           # стенки канала - по контуру
    # размеры сверху
    v.dim((-IW, Iy1 + 8), (IW, Iy1 + 8), 20, "96±0,1", tpos=0.35)
    v.dim((IW - 14, Iy1 + 8), (IW, Iy1 + 8), 9, "14")
    v.dim((-a / 2, b / 2), (a / 2, b / 2), (OY + 2 * Iy1 + 7) - v.Y(b / 2), "16,00±0,02", size=S25)
    v.dim((-13, 9), (13, 9), (OY + 2 * Iy1 + 15) - v.Y(9), "26")
    # справа (6,000 - ближе к контуру, 41 и 8 - дальше: выносные не пересекают размерные линии)
    v.dim((IW, Iy0), (IW, Iy1), 24, "41±0,1", "v", tpos=0.3)
    v.dim((IW, Iy1), (IW, Iy1 + 8), 24, "8±0,1", "v")
    v.dim((rx + fw, 0), (rx + fw, rd / 2), (OX + 2 * IW + 10) - v.X(rx + fw), "6,000±0,01", "v")
    # слева
    v.dim((-rx, 0), (-rx, vr), 40 - v.X(-rx), "8,485±0,005", "v")
    v.dim((-IW, Iy0), (-IW, 0), 40 - v.X(-IW), "15", "v")
    v.dim((-13, -9), (-13, 9), v.X(-23) - v.X(-13), "18", "v", tpos=0.78)
    # снизу
    yb1 = OY + 2 * Iy0 - 13
    v.dim((-rx - vd, Iy0), (-rx + vd, Iy0), yb1 - v.Y(Iy0), "12,6", tpos=0.27)
    v.dim((rx - fw, Iy0), (rx + fw, Iy0), yb1 - v.Y(Iy0), "12,6±0,05", size=S25)
    yb2 = yb1 - 14
    v.dim((-rx, Iy0), (0, Iy0), yb2 - v.Y(Iy0), "36,000±0,005")
    v.dim((0, Iy0), (rx - fw, Iy0), yb2 - v.Y(Iy0), "29,7")
    angdim(sh, v.p(-rx, vr), 2 * 5.0, -135, -45, "90°±5′")
    # разрез Б-Б (x = 0, взгляд в сторону -x): z влево, P1-торец (z = 0) справа
    SX = 352
    w = VW(sh, SX, OY, k, su=-1)
    HD = 6.725                                               # показано исп. -01 (λ/4)
    w.poly([(0, Iy0), (Li, Iy0), (Li, -b / 2), (Li - HD, -b / 2), (Li - HD, b / 2), (Li, b / 2), (Li, Iy1), (0, Iy1),
            (0, b / 2), (HD, b / 2), (HD, -b / 2), (0, -b / 2)], hatch="////")
    w.line((0, -b / 2), (0, b / 2))                          # видимые рёбра стенок карманов за секущей плоскостью
    w.line((Li, -b / 2), (Li, b / 2))                        # (замечание рецензента 13.11.2026, п. 7)
    # глубина карманов - размером внутри кармана (выносные линии не идут через штриховку)
    w.dim((0, 1.0), (HD, 1.0), 1e-6, "h")
    w.dim((Li - HD, 1.0), (Li, 1.0), 1e-6, "h")
    # левое ушко за секущей плоскостью: видна его внутренняя грань (x = -IW + 14); паз-метка 4×4×3 лежит на внешней
    # стороне ушка (x = -IW…-IW + 4) - за этой гранью, поэтому контур ушка полный, паз - невидимыми линиями
    w.poly([(Li, Iy1), (Li, Iy1 + 8), (0, Iy1 + 8), (0, Iy1)], closed=False)
    w.hidden((3, Iy1 + 4), (3, Iy1 + 8))
    w.hidden((0, Iy1 + 4), (3, Iy1 + 4))
    w.center((-3, 0), (Li + 3, 0))
    w.dim((0, Iy0), (Li, Iy0), -10, "L")
    w.dim((0, -b / 2), (0, b / 2), 12, "8,00±0,02", "v", size=S25)
    E.view_label(sh, w.X(Li / 2), OY + 2 * (Iy1 + 8) + 17, "Б–Б")
    # местный вид В (ГОСТ 2.305): левое ушко снаружи (взгляд вдоль +x), z вправо - торец А (z = 0) слева;
    # паз-метка 4×4×3 видна, её размеры 3 и 4 - здесь (на невидимом контуре размеры не ставим)
    view_arrow(sh, (v.X(-IW) - 1.5, v.Y(Iy1 + 6)), (1, 0), "В", side=1)
    yw = Iy1 + 0.5                                           # линия обрыва местного вида
    lv = VW(sh, 36, 88, k, mv=yw)
    lv.poly([(0, yw), (0, Iy1 + 8), (Li, Iy1 + 8), (Li, yw)], closed=False)
    lv.line((3, Iy1 + 4), (3, Iy1 + 8))
    lv.line((0, Iy1 + 4), (3, Iy1 + 4))
    zz = np.linspace(0, Li, 40)
    wv = [lv.p(z_, yw + 0.25 * math.sin(z_ * 1.6)) for z_ in zz]
    for p_, q_ in zip(wv[:-1], wv[1:]):
        sh.line(p_, q_, LT, track=False)
    lv.dim((0, Iy1 + 8), (3, Iy1 + 8), 7, "3")
    lv.dim((0, Iy1 + 4), (0, Iy1 + 8), -7, "4", "v")
    E.view_label(sh, lv.X(Li / 2), lv.Y(Iy1 + 8) + 17, "В")
    E.datum(sh, w.p(0, Iy0 + 4), (1, 0), "А", 9)
    xr_, xl_ = w.X(0), w.X(Li)
    # выше полки размера 8,000±0,005 - выноска не пересекает размерную линию
    fcf(sh, xr_ + 14, v.Y(21) - 3, ["flat", "0,002"], tip=w.p(0, 21), side="left")
    fcf(sh, xl_ - 48, v.Y(16), ["flat", "0,002"], tip=w.p(Li, 17.5), side="right")   # по нормали к торцу
    fcf(sh, xl_ - 48, v.Y(16) - 6, ["par", "0,003", "А"])
    E.rough(sh, (xr_ + 20, v.Y(-7)), "Ra 0,2", tip=w.p(0, -6))
    E.rough(sh, (xl_ - 30, v.Y(-10)), "Ra 0,2", tip=w.p(Li, -9))
    # секущая плоскость Б-Б
    E.cutmark(sh, (OX, OY + 2 * (Iy1 + 8) + 28), (0, 1), "Б", (-1, 0), inner=True)
    E.cutmark(sh, (OX, yb2 - 7), (0, -1), "Б", (-1, 0), inner=True)
    # таблица исполнений
    def m_(h):
        return kg((area(plate_pts()) * Li - 2 * a * b * h - 4 * 4 * 3) * RHO["Д16Т"])
    rows = [["МГТУ.468517.181", "КЗ λ/8", "3,363±0,005", "15,000±0,01", m_(3.363)],
            ["МГТУ.468517.181-01", "КЗ λ/4 («ХХ»)", "6,725±0,005", "15,000±0,01", m_(6.725)]]
    sh.table(256, 120, ["Обозначение", "Мера", "h, мм", "L, мм", "Масса, кг"], rows, [40, 33, 25, 25, 18])
    notes = [
        "Карманы 16×8 с обеих сторон - фрезеровка с ЧПУ; радиус вертикальных рёбер кармана не более 1, дно плоское, "
        "Ra 0,8, перпендикулярно торцу. Фактическую глубину h каждого кармана измерить (до 0,001) и внести в описание "
        "меры в ВАЦ (задержка смещения = h / c).",
        "Призму и плоский паз выполнить электроэрозионной обработкой; позиция карманов относительно призмы и паза - "
        "в пределах 0,02. Шероховатость граней призмы и опорной плоскости паза - Ra 0,8.",
        "Плоскостность, параллельность и шероховатость торцов обеспечить в зоне контакта 26×18; торцы - шлифование "
        "или алмазное фрезерование. Торцы плоские, без покрытий; риски и забоины в зоне 26×18 не допускаются.",
        "Кромки карманов - без фасок, заусенец не более 0,03. Анодировать только ушки.",
        "Паз-метка 4×4×3 (вид В) - на левом ушке со стороны торца А. Маркировать лазером на левом ушке: обозначение, "
        "h факт. обоих карманов, стрелка «П1».",
        "На разрезе Б–Б показано исп. МГТУ.468517.181-01; h - по таблице исполнений.",
        "Заготовка - плита Д16Т из той же партии, что пластины МГТУ.468541.172.",
        "Направляющие Ø12 (смежные детали) показаны штрихпунктирной линией с двумя точками.",
        "Неуказанные предельные отклонения размеров ±0,1.",
    ]
    sh.tnotes(notes, x=25, y=10, width=200)
    return sh




# ============================================================================================ 02/03 ПОРТЫ
def port_mass(p1):
    y0 = yb if p1 else yb + 5
    V = 2 * bx * 2 * by * Lb + 2 * PW * (yt - y0) * Tp - a * b * (Lb + Tp)
    V -= 4 * math.pi * 1.65 ** 2 * 8                                    # М4 ×4 (сверло 3,3)
    if p1:
        V -= 2 * math.pi * 5 ** 2 * Tp + 4 * math.pi * 2.1 ** 2 * 10 + 2 * math.pi * 2.5 ** 2 * 8
    else:
        V -= 2 * math.pi * 8 ** 2 * Tp
        V += 10 * 8 * 6                                                 # зуб (без стальной вставки)
    return V * RHO["Д16Т"]


def sheet_port(n):
    p1 = n == 1
    k = 2.0
    code = "МГТУ.468561.173" if p1 else "МГТУ.468561.174"
    sh = E.Sheet("A3", "Порт %d %s" % (n, "неподвижный" if p1 else "подвижный"), code, "Д16Т ГОСТ 4784-2019",
                 E.scale_str(k), kg(port_mass(p1)), "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    y0 = yb if p1 else yb + 5
    ylow = y0 if p1 else -40
    OX, OY = 150, 196                 # 196: верхние размеры и линия сечения Г - с запасом от графы 26 и рамки
    DY = OY - 200                     # выноски ниже заданы для OY = 200
    v = VW(sh, OX, OY, k)
    hr = 6 if p1 else 8
    # ---------------------------------------------------------------- главный вид (со стороны торца А)
    v.rect(-PW, y0, PW, yt)
    v.rect(-bx, -by, bx, by)
    v.rect(-a / 2, -b / 2, a / 2, b / 2)
    for sx in (-rx, rx):
        v.circle(sx, 0, hr)
        v.cross(sx, 0, hr)
    for sx in (-fx, fx):
        for sy in (-fy, fy):
            hidden_thread_end(sh, v.p(sx, sy), 2.0 * k, 2.0 * k - 0.8)    # М4: d = 4; линии d/d1 - не ближе 0,8 мм (ГОСТ 2.311)
            v.cross(sx, sy, 2.0, 1.5)
    if not p1:
        v.rect(-5, -40, 5, y0)
    v.center((-PW - 2, 0), (PW + 2, 0))
    v.center((0, ylow - 1.5), (0, yt + 2))                         # 3 мм за контур - не доходит до размерных чисел
    ytop, xr, xl = v.Y(yt), v.X(PW), v.X(-PW)
    v.dim((-fx, fy), (fx, fy), ytop + 10 - v.Y(fy), "25")
    v.dim((-rx, 0), (rx, 0), ytop + 18 - OY, "72,000±0,01" if p1 else "72,00±0,02")
    v.dim((-PW, yt), (PW, yt), 26, "100±0,1", tpos=0.3)
    v.dim((bx, -by), (bx, by), xr + 8 - v.X(bx), "18", "v", tpos=0.76)
    v.dim((fx, -fy), (fx, fy), xr + 18 - v.X(fx), "26", "v")
    v.dim((-PW, y0), (-PW, 0), -8, "%g" % -y0, "v")
    v.dim((-PW, y0), (-PW, yt), -18, "%g±0,1" % (yt - y0), "v")
    ybot = v.Y(ylow)
    yd = ybot - 10
    if not p1:
        v.dim((-5, -40), (5, -40), yd - v.Y(-40), "10")
        yd -= 10
    v.dim((-a / 2, -b / 2), (a / 2, -b / 2), yd - v.Y(-b / 2), "16,000±0,005", size=S25)
    axis_datum(sh, (v.X(a / 2), yd), (1, 0), "Б", 5.6)            # Б - средняя плоскость канала по ширине
    v.dim((-bx, -by), (bx, -by), (yd - 10) - v.Y(-by), "26")
    ylast = yd - 10
    # выноски отверстий
    t_ = math.radians(-60)
    tip = v.p(-rx + hr * math.cos(t_), hr * math.sin(t_))
    pos = (86, 172 + DY) if p1 else (88, 166 + DY)
    sh.leader(tip, pos, "2 отв. Ø12P7" if p1 else "2 отв. Ø16H7")
    t_ = math.radians(135)
    E.rough(sh, (47.0, 222.0 + DY) if p1 else (51.0, 226.0 + DY), "Ra 1,6",
            tip=v.p(-rx + hr * math.cos(t_), hr * math.sin(t_)))
    rough_contour(sh, (181, OY + 3.5), "Ra 0,8", v.p(a / 2, 1.0))    # стенки канала - по контуру (справа от бобышки)
    if p1:
        fcf(sh, pos[0], pos[1] - 6, ["pos", "Ø0,01", "Б", "В"])     # под полкой
        fcf(sh, pos[0], pos[1] - 12, ["perp", "0,005", "А"])
    tip = v.p(fx + 2.0 * 0.707, -fy - 2.0 * 0.707)
    pos = (186, 150 + DY)
    sh.leader(tip, pos, "4 отв. М4-6H гл. 8")
    fcf(sh, pos[0], pos[1] - 6, ["pos", "Ø0,1", "Б", "В"])
    # ---------------------------------------------------------------- разрез Г-Г (x = 0): z вправо
    zA = 0.0 if p1 else Li
    sf = 1 if p1 else -1                        # торец А на листе: +1 справа, -1 слева
    SX = 345 if p1 else 320
    OYs = OY if p1 else OY + 10
    w = VW(sh, SX, OYs, k, mu=zA)
    if p1:
        zb0, zb1, zp0, zp1 = -Lb, 0.0, -Lb - Tp, -Lb
        up = [(zp0, b / 2), (zb1, b / 2), (zb1, by), (zb0, by), (zb0, yt), (zp0, yt)]
        dn = [(zp0, y0), (zp1, y0), (zp1, -by), (zb1, -by), (zb1, -b / 2), (zp0, -b / 2)]
        zback = zp0
    else:
        zb0, zb1, zp0, zp1 = Li, Li + Lb, Li + Lb, Li + Lb + Tp
        up = [(zb0, b / 2), (zp1, b / 2), (zp1, yt), (zp0, yt), (zp0, by), (zb0, by)]
        dn = [(zb0, -b / 2), (zp1, -b / 2), (zp1, y0), (zp0 + 9, y0), (zp0 + 9, -40), (zp0 + 3, -40), (zp0 + 3, y0),
              (zp0, y0), (zp0, -by), (zb0, -by)]
        zback = zp1
    w.poly(up, hatch="////")
    w.poly(dn, hatch="////")
    zc0, zc1 = (zp0, zb1) if p1 else (zb0, zp1)                # видимые рёбра стенок канала за секущей плоскостью
    w.line((zc0, -b / 2), (zc0, b / 2))                       # (замечание рецензента 13.11.2026, п. 7)
    w.line((zc1, -b / 2), (zc1, b / 2))
    if not p1:                                                        # стальная вставка зуба - смежная деталь
        w.phantom((zp0, y0), (zp0, -40))
        w.phantom((zp0, -40), (zp0 + 3, -40))
    zl, zr = min(zp0, zb0), max(zp1, zb1)
    w.center((zl - 3, 0), (zr + 3, 0))
    if p1:
        w.dim((zb0, by), (zb1, by), w.Y(yt) + 8 - w.Y(by), "8±0,1")
    else:                                                             # полка числа - влево, над свободным полем
        w.dim((zb1, by), (zb0, by), w.Y(yt) + 8 - w.Y(by), "8±0,1")
    w.dim((zp0, yt), (zp1, yt), 8, "12±0,1")
    if not p1:
        w.dim((zp0 + 3, -40), (zp0, -40), -10, "3")                    # выносная - от низа вставки, контур вставки виден
        w.dim((zp0 + 3, -40), (zp0 + 9, -40), -10, "6")
        w.dim((zp0 + 9, y0), (zp0 + 9, -40), 12, "8±0,1", "v")        # полка числа - вниз, под зуб
    xf, xb = w.X(zA), w.X(zback)
    # канал 8,000 и база В - со стороны заднего торца
    w.dim((zback, -b / 2), (zback, b / 2), -sf * 10, "8,000±0,005", "v", size=S25)
    xd = xb - sf * 10
    axis_datum(sh, (xd, w.Y(-b / 2)), (0, -1), "В", 9)               # В - средняя плоскость канала по высоте
    # торец А: база А, плоскостность, шероховатость; перпендикулярность канала
    E.datum(sh, (xf, w.Y(6.5)), (sf, 0), "А", 9)
    wp = E.cw(S25) * 8 + 3 + 7 + E.cw(S25) + 3
    # соединительные линии ломаные: отрезок со стрелкой - по нормали к поверхности (направление измерения, ГОСТ 2.308)
    xq = xf + 11 if p1 else xf - 11 - wp
    zt = zA - sf * 3                                                   # стенка канала в 3 мм от торца А
    fcf(sh, xq, w.Y(2) - 3, ["perp", "0,005/20", "А"], tip=w.p(zt, b / 2), knee=w.p(zt, 2),
        side="left" if p1 else "right")
    wf = 7 + E.cw(S25) * 5 + 3
    xq = xf + 13 if p1 else xf - 13 - wf
    xk = xf + sf * 16.5                                                # верх рамки: 3,5 мм от её края у торца
    fcf(sh, xq, w.Y(-14), ["flat", "0,002"], tip=(xf + sf * 0.3, w.Y(-5.5)), knee=(xk, w.Y(-5.5)),
        side="top" if p1 else "topr")
    if p1:
        E.rough(sh, (xf + 17, w.Y(-25)), "Ra 0,2", tip=(xf + 0.3, w.Y(-8)))
    else:
        E.rough(sh, (xf - 30, w.Y(yt) - 10), "Ra 0,2", tip=(xf - 0.3, w.Y(8.3)))
    if p1:
        fcf(sh, w.X(zp0) - 40, w.Y(y0) - 8, ["perp", "0,02", "А"], tip=w.p(zp0 + 3, y0),
            knee=(w.X(zp0 + 3), w.Y(y0) - 5), side="right")
    E.view_label(sh, w.X((zl + zr) / 2), w.Y(yt) + 24, "Г–Г")
    E.cutmark(sh, (OX, ytop + 30), (0, 1), "Г", (1, 0), inner=True)
    E.cutmark(sh, (OX, ylast - 8), (0, -1), "Г", (1, 0), inner=True)
    # ---------------------------------------------------------------- вид Д (снизу) для порта 1, 1:1
    if p1:
        view_arrow(sh, (v.X(-rx - 8), v.Y(y0) - 1), (0, 1), "Д", side=1)
        ob = VW(sh, 90, 46, 1.0)                                         # x вправо, z вверх (торец А сверху)
        ob.rect(-PW, -Lb - Tp, PW, -Lb)
        ob.rect(-bx, -Lb, bx, 0)
        zh = -Lb - Tp / 2
        for sx in (-42, -22, 22, 42):
            thread_end(sh, ob.p(sx, zh), 2.1 + 0.8, 2.1)                 # М5 в 1:1: тонкая дуга - на 0,8 мм от отверстия (ГОСТ 2.311)
            ob.center((sx, zh - 4), (sx, zh + 4))
        for sx in (-32, 32):
            ob.circle(sx, zh, 2.5)
            ob.center((sx, zh - 4), (sx, zh + 4))
        ob.center((-PW - 3, zh), (PW + 3, zh))
        ob.center((0, -Lb - Tp - 3), (0, 3))
        E.view_label(sh, ob.X(0), ob.Y(0) + 33, "Д", scale="1:1")
        ob.dim((-22, zh), (22, zh), ob.Y(0) + 6 - ob.Y(zh), "44")
        ob.dim((-32, zh), (32, zh), ob.Y(0) + 14 - ob.Y(zh), "64")
        ob.dim((-42, zh), (42, zh), ob.Y(0) + 22 - ob.Y(zh), "84")
        sh.line(ob.p(-bx, 0), ob.p(-PW - 9.5, 0), LT)
        ob.dim((-PW - 3, 0), (-PW - 3, zh), -5, "14", "v")
        sh.leader(ob.p(42 + 1.8, zh - 1.8), (ob.X(PW) + 6, ob.Y(zh) - 12), "4 отв. М5-6H гл. 10")
        sh.leader(ob.p(32 + 1.8, zh - 1.8), (ob.X(PW) + 6, ob.Y(zh) - 22), "2 отв. Ø5H7 гл. 8")
        E.rough(sh, (66.0, 11.0), "Ra 1,6", tip=ob.p(-32 + 1.77, zh - 1.77))
    notes = ["Канал 16×8 - электроэрозионная обработка; кромки канала без фасок.",
             "Торец А (бобышка 26×18) без покрытий; риски и забоины на торце А не допускаются.",
             ("Отверстия Ø12P7 сквозные - под направляющие (вал линейный Ø12 g6) с натягом 0,005…0,015: электроэрозией "
              "в одной установке с каналом, по фактическому диаметру валов." if p1 else
              "Отверстия Ø16H7 сквозные - под покупные втулки бронзографитовые 12×16×12; отверстия втулок Ø12F7 / овал 12,4 - "
              "электроэрозией после запрессовки (в одной установке с каналом)."),
             "Резьба М4-6H (4 отв. гл. 8, с тыльного торца) - под фланец КВП по ГОСТ 13317-89 (25×26).",
             ("Отверстия на нижней грани - по виду Д; отверстия Ø5H7 - под штифты." if p1 else
              "Зуб: стальная вставка 10×8×3 (45…50 HRC, смежная деталь) на клею или винтах; ось канала - на 0,015 "
              "выше оси втулок."),
             "Под канал - стартовое отверстие Ø3 для ЭЭО; торец А шлифовать после ЭЭО.",
             "Неуказанные предельные отклонения размеров ±0,1."]
    sh.tnotes(notes)
    return sh


# ============================================================================================ 04 ЗАДНЯЯ СТОЙКА
def rear_mass():
    V = 2 * PW * (20 - yb) * 12 - 2 * math.pi * 6.25 ** 2 * 12 - 2 * math.pi * 2.1 ** 2 * 10
    return V * RHO["Д16Т"]


def sheet_rear():
    k = 2.0
    sh = E.Sheet("A3", "Задняя стойка", "МГТУ.741124.176", "Д16Т ГОСТ 4784-2019", E.scale_str(k), kg(rear_mass()),
                 "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    OX, OY = 140, 185
    v = VW(sh, OX, OY, k)
    v.rect(-PW, yb, PW, 20)
    for sx in (-rx, rx):
        v.circle(sx, 0, 6.25)
        v.cross(sx, 0, 6.25)
    for sx in (-40, 40):                                     # М5 гл. 10 - невидимая резьба: d = 5 и d1 = 4,134
        for dx in (-2.5, 2.5, -2.067, 2.067):
            v.hidden((sx + dx, yb), (sx + dx, yb + 10))
        v.hidden((sx - 2.5, yb + 10), (sx + 2.5, yb + 10))
        v.center((sx, yb - 3), (sx, yb + 13))
    v.center((-PW - 3, 0), (PW + 3, 0))
    v.center((0, yb - 3), (0, 23))
    v.dim((-rx, 0), (rx, 0), (OY + 40 + 8) - OY, "72±0,05")
    v.dim((-PW, 20), (PW, 20), 18, "100±0,1")
    v.dim((PW, yb), (PW, 0), 10, "37", "v")
    v.dim((PW, yb), (PW, 20), 20, "57±0,1", "v")
    v.dim((-40, yb - 3), (40, yb - 3), -10, "80")
    tip = v.p(-rx + 6.25 * 0.6, -6.25 * 0.8)
    pos = (v.X(-rx) + 22, v.Y(-22))
    sh.leader(tip, pos, "2 отв. Ø12,5")
    fcf(sh, pos[0], pos[1] - 6, ["pos", "Ø0,05"])           # взаимное положение двух отверстий (без баз)
    sh.leader(v.p(40 + 2.5, yb + 6), (v.X(40) - 20, v.Y(-20)), "2 отв. М5-6H гл. 10", ha="right")
    # вид слева: z вправо (торец под пружины слева, задний торец справа)
    w = VW(sh, 320, OY, k)
    w.rect(0, yb, 12, 20)
    w.hidden((0, -6.25), (12, -6.25))
    w.hidden((0, 6.25), (12, 6.25))
    for dx in (-2.5, 2.5, -2.067, 2.067):
        w.hidden((6 + dx, yb), (6 + dx, yb + 10))
    w.hidden((6 - 2.5, yb + 10), (6 + 2.5, yb + 10))
    w.center((-3, 0), (15, 0))
    w.center((6, yb - 1.5), (6, yb + 13))                       # не пересекает размерное число «12»
    w.dim((0, yb), (12, yb), -10, "12±0,1")
    E.datum(sh, w.p(12, -20), (1, 0), "А", 9)
    fcf(sh, w.X(0) - 40, w.Y(12), ["par", "0,05", "А"], tip=w.p(0, 13.5), side="right")   # по нормали к торцу
    notes = ["Отв. Ø12,5 - свободно на направляющих; вдоль оси стойку держат гайки М10.",
             "Резьба М5-6H (2 отв. гл. 10, снизу) - крепление к основанию МГТУ.741124.175.",
             "Торец А - задний (под гайки М10).",
             "Неуказанные предельные отклонения размеров ±0,1."]
    sh.tnotes(notes)
    return sh


# ============================================================================================ 05 ОСНОВАНИЕ
L0 = -66.0
L1 = Li + Lb + Tp + Lr + 12
ZP = -Lb - Tp / 2                       # ось отверстий порта 1
ZS = Li + Lb + Tp + Lr - 6              # ось отверстий задней стойки


def base_mass():
    V = (L1 - L0) * 110 * 12 - 14 * (44 - (cz - 16)) * 12
    V += 2 * (8 * 14 * 14 - math.pi * 4 ** 2 * 8)
    V -= 6 * (math.pi * 2.75 ** 2 * 6.5 + math.pi * 5 ** 2 * 5.5) + 2 * math.pi * 2.5 ** 2 * 12
    return V * RHO["Д16Т"]


def sheet_base():
    k = 1.0
    sh = E.Sheet("A3", "Основание", "МГТУ.741124.175", "Д16Т ГОСТ 4784-2019", E.scale_str(k), kg(base_mass()), "",
                 SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    XL = 33
    # ---------------------------------------------------------------- главный вид (взгляд вдоль +x): z вправо, y вверх
    ytop = 231.0
    m = VW(sh, XL, ytop, k, mu=L0, mv=yb)
    m.rect(L0, yb - 12, L1, yb)
    m.rect(cz - 10, yb, cz + 4, cy + 9)
    m.circle(cz, cy, 4)
    m.cross(cz, cy, 4)
    m.hidden((cz - 16, yb - 12), (cz - 16, yb))                    # паз под кулачок (сквозной)
    m.hidden((44, yb - 12), (44, yb))
    for zc_ in (ZP, ZS):                                           # оси рядов отверстий
        m.center((zc_, yb - 14), (zc_, yb + 3))
    m.dim((L0, yb - 12), (L0, yb), -6, "12±0,1", "v")
    m.dim((L0, yb), (cz, cy + 9), 262 - m.Y(cy + 9), "84,5")
    E.detail_circle(sh, m.p(cz - 3, cy + 1), 13.5, "Б", (m.X(cz) + 13, 256))
    # ---------------------------------------------------------------- выносной элемент Б (2:1): опора вала
    kd = 2.0
    d = VW(sh, 322, 214, kd, mu=cz, mv=yb)
    d.rect(cz - 10, yb, cz + 4, cy + 9)
    d.circle(cz, cy, 4)
    d.cross(cz, cy, 4, 2.0)
    d.line((cz - 14, yb), (cz - 10, yb))
    d.line((cz + 4, yb), (cz + 8, yb))
    zz = np.linspace(cz - 14, cz + 8, 60)                          # линия обрыва (волнистая)
    for z0_, z1_ in ((cz - 14, cz - 14), (cz + 8, cz + 8)):
        d.line((z0_, yb), (z1_, yb - 4), LT, track=False)
    wv = [d.p(z_, yb - 4 + 0.5 * math.sin((z_ - zz[0]) * 1.3)) for z_ in zz]
    for p_, q_ in zip(wv[:-1], wv[1:]):
        sh.line(p_, q_, LT, track=False)
    yt_d = d.Y(cy + 9)
    d.dim((cz - 10, cy + 9), (cz, cy + 9), yt_d + 9 - yt_d, "10")
    d.dim((cz - 10, cy + 9), (cz + 4, cy + 9), yt_d + 18 - yt_d, "14")
    xl_d = d.X(cz - 10)
    d.dim((cz - 10, yb), (cz - 10, cy), (xl_d - 14) - xl_d, "5", "v")
    d.dim((cz - 10, yb), (cz - 10, cy + 9), (xl_d - 23) - xl_d, "14±0,1", "v")
    t_ = math.radians(45)
    pos = (d.X(cz) + 22, d.Y(cy) + 26)
    sh.leader(d.p(cz + 4 * math.cos(t_), cy + 4 * math.sin(t_)), pos, "2 отв. Ø8H8")
    fcf(sh, pos[0], pos[1] - 6, ["conc", "Ø0,05", "А"])
    t_ = math.radians(-20)
    E.rough(sh, (d.X(cz) + 24, d.Y(cy)), "Ra 1,6", tip=d.p(cz + 4 * math.cos(t_), cy + 4 * math.sin(t_)))
    E.view_label(sh, d.X(cz - 3), yt_d + 30, "Б", scale="2:1")
    # ---------------------------------------------------------------- вид сверху: z вправо, x вверх
    Yt = 135.0
    t = VW(sh, XL, Yt, k, mu=L0)
    t.rect(L0, -55, L1, 55)
    t.rect(cz - 16, -7, 44, 7)
    t.rect(cz - 10, -17, cz + 4, -9)
    t.rect(cz - 10, 9, cz + 4, 17)
    for s_ in (-1, 1):                                              # отверстия Ø8H8 в опорах (невидимые)
        t.hidden((cz - 4, s_ * 9), (cz - 4, s_ * 17))
        t.hidden((cz + 4, s_ * 9), (cz + 4, s_ * 17))
    for z_, xs_ in ((36, -1), (44, -1), (-2, 1), (39, 1)):          # отверстия под вставки в боковых гранях
        rr = 1.5 if xs_ < 0 else 2.0
        L_ = 8.0 if xs_ < 0 else 10.0
        t.hidden((z_ - rr, xs_ * 55), (z_ - rr, xs_ * (55 - L_)))
        t.hidden((z_ + rr, xs_ * 55), (z_ + rr, xs_ * (55 - L_)))
        t.hidden((z_ - rr, xs_ * (55 - L_)), (z_ + rr, xs_ * (55 - L_)))
    for x in (-42, -22, 22, 42):
        t.circle(ZP, x, 2.75)
        t.circle(ZP, x, 5, LT, ls=E.LS_HIDDEN, track=False)
        t.cross(ZP, x, 2.75, 2.0)
    for x in (-32, 32):
        t.circle(ZP, x, 2.5)
        t.cross(ZP, x, 2.5, 2.0)
    t_ = math.radians(160)                                          # Ø5H7 (отв. 5, 6) - Ra 1,6
    E.rough(sh, (t.X(ZP) - 32, t.Y(32) + 14), "Ra 1,6", tip=t.p(ZP + 2.5 * math.cos(t_), 32 + 2.5 * math.sin(t_)))
    for x in (-40, 40):
        t.circle(ZS, x, 2.75)
        t.circle(ZS, x, 5, LT, ls=E.LS_HIDDEN, track=False)
        t.cross(ZS, x, 2.75, 2.0)
    for i, (z_, x_) in enumerate([(ZP, 42), (ZP, 22), (ZP, -22), (ZP, -42), (ZP, 32), (ZP, -32), (ZS, 40), (ZS, -40)], 1):
        label(sh, t.X(z_) + 8.5, t.Y(x_) + (3.5 if x_ > 0 else -3.5), str(i))
    for i, (z_, x_) in enumerate([(36, -49), (44, -49), (-2, 48), (39, 48)], 9):
        label(sh, t.X(z_) + {9: -5, 10: 5, 11: 7.5, 12: 8}[i], t.Y(x_), str(i))      # 11, 12 - правее выносных паза
    t.center((L0 - 3, 0), (L1 + 3, 0))
    t.center((cz, -20), (cz, 20))
    E.datum(sh, t.p(cz, 20.3), (0, 1), "А", 7)
    t.dim((L0, -55), (L1, -55), -24, "%g±0,1" % (L1 - L0))
    t.dim((L0, -55), (ZP, -55), -12, "%g" % (ZP - L0))
    t.dim((ZP, -55), (ZS, -55), -12, "%g" % (ZS - ZP))
    t.dim((L1, -55), (L1, 55), 10, "110±0,1", "v")
    t.dim((cz - 16, 7), (44, 7), 198 - t.Y(7), num(44 - cz + 16))
    t.dim((cz - 10, -9), (cz - 10, 9), 100 - t.X(cz - 10), "18", "v", tpos=0.7)
    t.dim((cz - 10, -17), (cz - 10, 17), 92 - t.X(cz - 10), "34", "v", tpos=0.7)
    rows = [["1-4", "%g" % (ZP - L0), "±22; ±42", "Ø5,5, цек. Ø10×5,5 снизу; М5 - порт 1"],
            ["5-6", "%g" % (ZP - L0), "±32", "Ø5H7 сквозное; штифт - порт 1"],
            ["7-8", "%g" % (ZS - L0), "±40", "Ø5,5, цек. Ø10×5,5 снизу; М5 - задн. стойка"],
            ["паз", "%s…%g" % (num(cz - 16 - L0), 44 - L0), "±7", "сквозной, под кулачок"],
            ["9-10", "%g; %g" % (36 - L0, 44 - L0), "−55 (грань)", "М3-6H гл. 8; ось на 6 от низа"],
            ["11-12", "%g; %g" % (-2 - L0, 39 - L0), "+55 (грань)", "М4-6H гл. 10; ось на 6 от низа"]]
    sh.table(252, 168, ["Элемент", "от торца, мм", "x от оси, мм", "Исполнение"], rows, [16, 26, 26, 92],
             title="Таблица отверстий и пазов")
    notes = ["Заготовка - плита Д16Т толщиной 26; опоры вала - заодно с основанием.",
             "Отверстия Ø5H7 под штифты обрабатывать совместно с портом 1 (МГТУ.468561.173). Вал вращается прямо в "
             "отверстиях Ø8H8 опор, со смазкой.",
             "Паз 14 - под кулачок и зуб порта 2.",
             "Резьбы 9-12 на боковых гранях - под держатель датчиков и кронштейн мотора. Координаты отверстий - по таблице, "
             "от левого торца и от оси.",
             "Неуказанные предельные отклонения размеров ±0,1."]
    sh.tnotes(notes, x=252, width=160)
    return sh


# ============================================================================================ 06 НАПРАВЛЯЮЩАЯ
RAIL = [(-29, -19.5, 4.0), (-19.5, -8, 5.0), (-8, 115, 6.0), (115, 133, 5.0)]


def dcall(sh, c, r, s, ang=90, ext=6.0, size=S35):
    """Диаметр ГОСТ 2.307: размерная линия через центр, текст на полке (как eskd.diam, вынос ext задаётся);
    возвращает конец полки (x, y)."""
    a_ = math.radians(ang)
    u = np.array([math.cos(a_), math.sin(a_)])
    p1, p2 = np.array(c, float) - u * r, np.array(c, float) + u * r
    sh.line(tuple(p1), tuple(p2), LT)
    sh.arrow(tuple(p1), -u)
    sh.arrow(tuple(p2), u)
    e = p2 + u * ext
    sh.line(tuple(p2), tuple(e), LT)
    wdt = E.cw(size) * len(s) + 2
    sgn = 1 if u[0] >= -1e-9 else -1
    sh.line(tuple(e), (e[0] + sgn * wdt, e[1]), LT)
    sh.text(e[0] + sgn * wdt / 2, e[1] + 0.8, s, va="bottom", size=size)
    return e[0] + sgn * wdt, e[1]


def sheet_rail():
    k = 2.0
    m_ = sum(math.pi * r * r * (z1 - z0) for z0, z1, r in RAIL) * RHO["ШХ15"]
    sh = E.Sheet("A3", "Направляющая", "МГТУ.715111.177", "Сталь ШХ15 ГОСТ 801-78", E.scale_str(k), kg(m_), "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    OY = 185
    v = VW(sh, 210, OY, k, mu=52)
    top = []
    for z0, z1, r in RAIL:
        top += [(z0, r), (z1, r)]
    bot = [(z, -r) for z, r in top[::-1]]
    v.poly(top + bot)
    for z_, r_ in ((-19.5, 4.0), (-8, 5.0), (115, 5.0)):
        v.line((z_, -r_), (z_, r_))
    for z0, z1, r1 in ((-29, -19.5, 6.647 / 2), (115, 133, 8.376 / 2)):  # резьба: внутренний диаметр - тонкая
        v.line((z0, r1), (z1, r1), LT, track=False)
        v.line((z0, -r1), (z1, -r1), LT, track=False)
    v.center((-33, 0), (137, 0))
    v.dim((-29, 4), (133, 4), (OY + 12 + 38) - v.Y(4), "162")
    yrow = OY - 12 - 22
    v.dim((-19.5, -5), (-8, -5), yrow - v.Y(-5), "11,5")
    v.dim((-8, -6), (115, -6), yrow - v.Y(-6), "123")
    v.dim((115, -5), (133, -5), yrow - v.Y(-5), "18")
    dcall(sh, v.p(-24.25, 0), 4 * k, "М8")
    dcall(sh, v.p(124, 0), 5 * k, "М10")
    xe, ye = dcall(sh, v.p(-13.75, 0), 5 * k, "Ø10k6", ext=14)
    fcf(sh, xe, ye - 3, ["conc", "Ø0,005", "А"])
    xe, ye = dcall(sh, v.p(30, 0), 6 * k, "Ø12h6", ext=8)
    fcf(sh, xe, ye - 3, ["straight", "0,005/100"])
    axis_datum(sh, (v.X(30), v.Y(-6)), (0, -1), "А", 9)          # А - ось Ø12h6: в конце размерной линии
    # торцевое биение бурта: стрелка вдоль оси - на выносную линию торца z = -8 (ГОСТ 2.308)
    fcf(sh, v.X(-8) + 10, yrow + 9, ["runout", "0,003", "А"], tip=(v.X(-8), yrow + 12), side="left")
    E.rough(sh, v.p(80, 6), "Ra 0,2")
    E.rough(sh, (v.X(-17.5), v.Y(5) + 27), "Ra 0,8", tip=v.p(-18, 5))         # Ø10k6 (над полкой «Ø10k6»)
    notes = ["Твёрдость 58 HRC. Покрытие - хромирование.",
             "Поясок Ø10k6 - под отверстие Ø10H7 порта 1 (МГТУ.468561.173); бурт упирается в порт 1.",
             "На стенд - 2 шт.",
             "Неуказанные предельные отклонения размеров ±0,1."]
    sh.tnotes(notes)
    return sh


# ============================================================================================ 07 ВТУЛКА
def sheet_bush():
    k = 4.0
    m_ = (math.pi * 10 ** 2 * 2 + math.pi * 8 ** 2 * 12 - math.pi * 6.0 ** 2 * 14) * RHO["БрО10Ф1"]
    sh = E.Sheet("A4", "Втулка", "МГТУ.713141.178", "БрО10Ф1 ГОСТ 613-79", E.scale_str(k), kg(m_), "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    OX, OY = 82, 205
    v = VW(sh, OX, OY, k)
    up = [(0, 6), (14, 6), (14, 8), (2, 8), (2, 10), (0, 10)]
    v.poly(up, hatch="////")
    v.poly([(u, -y) for u, y in up], hatch="////")
    v.center((-2, 0), (15, 0))
    v.dim((0, 10), (14, 8), 18, "14")
    v.dim((0, 10), (2, 10), 10, "2")
    v.dim((0, -10), (0, 10), -24, "Ø20", "v")
    v.dim((0, -6), (0, 6), -10, "Ø12F7", "v")
    v.dim((14, -8), (14, 8), 10, "Ø16r6", "v")
    axis_datum(sh, (v.X(0) - 10, v.Y(-6)), (0, -1), "А", 9)       # А - ось отверстия Ø12F7
    E.rough(sh, v.p(6, 8), "Ra 0,8")                                 # Ø16r6
    E.rough(sh, v.p(8, -6), "Ra 1,6")                                # Ø12F7 (знак со стороны отверстия)
    fcf(sh, v.X(2) + 18, v.Y(-10) - 18, ["perp", "0,02", "А"], tip=(v.X(2), v.Y(-9)),
        knee=(v.X(2) + 21.5, v.Y(-9)), side="top")                  # отрезок со стрелкой - по нормали к торцу бурта
    sh.table(30, 128, ["Втулка", "Отверстие", "Кол."],
             [["левая (x = -36)", "Ø12F7", "1"], ["правая (x = +36)", "овал 12,4×12F7", "1"]], [42, 42, 14],
             title="Исполнение отверстия")
    notes = ["Посадка в порт 2 (МГТУ.468561.174): Ø16H7/r6.",
             "Отверстие (Ø12F7 или овал 12,4 по x × 12F7 по y - по таблице) выполнять электроэрозией в сборе "
             "с портом 2 после запрессовки, в одной установке с каналом порта.",
             "На стенд - 2 шт.",
             "Неуказанные предельные отклонения размеров ±0,1."]
    sh.tnotes(notes)
    return sh


# ============================================================================================ 08 ВАЛ С КУЛАЧКОМ
def cam_outline(n=180):
    """Сечение по кулачку: объединение кулачка (центр (0, -ce), R) и вала (центр (0, 0), r 4)."""
    R, r = cR, 4.0
    yi = (R * R - r * r - ce * ce) / (2 * ce)
    xi = math.sqrt(r * r - yi * yi)
    a1 = math.degrees(math.atan2(yi + ce, xi))           # точка пересечения относительно центра кулачка
    a2 = 180 - a1
    pts = []
    for t in np.linspace(a2, a1 + 360, n):
        pts.append((R * math.cos(math.radians(t)), -ce + R * math.sin(math.radians(t))))
    b1 = math.degrees(math.atan2(yi, xi))
    for t in np.linspace(b1, 180 - b1, 30)[1:-1]:
        pts.append((r * math.cos(math.radians(t)), r * math.sin(math.radians(t))))
    return pts


def sheet_shaft():
    k = 2.0
    V = math.pi * 16 * 136 + area(cam_outline()) * 8 - math.pi * 16 * 8
    sh = E.Sheet("A3", "Вал с кулачком", "МГТУ.715111.179", "Сталь 40Х ГОСТ 4543-2016", E.scale_str(k), kg(V * RHO["40Х"]),
                 "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    OY = 200
    v = VW(sh, 210, OY, k, mu=2.0)
    out = [(-66, 4), (70, 4), (70, -4), (4, -4), (4, -cR - ce), (-4, -cR - ce), (-4, -4), (-66, -4)]
    v.poly(out)
    v.line((-4, -4), (-4, cR - ce))
    v.line((4, -4), (4, cR - ce))
    v.center((-70, 0), (74, 0))
    v.center((0, -cR - ce - 1.5), (0, 7))                        # не доходит до размерного числа «8»
    E.rough(sh, v.p(12, 4), "Ra 0,8")                               # Ø8h6 - шейки во втулках (обе стороны кулачка)
    E.rough(sh, v.p(-16, 4), "Ra 0,8")
    v.dim((-66, 4), (70, 4), 22, "136")
    ydn = v.Y(-cR - ce) - 10
    v.dim((-66, -4), (-4, -cR - ce), ydn - v.Y(-cR - ce), "62")
    v.dim((-4, -cR - ce), (4, -cR - ce), -10, "8")
    dcall(sh, v.p(30, 0), 4 * k, "Ø8h6")
    # сечение А-А по кулачку
    w = VW(sh, 110, 100, k)
    w.poly(cam_outline(), hatch="////")
    # эксцентриситет: выносными линиями служат продолженные осевые вала и кулачка (ГОСТ 2.307), без сплошных
    # выносных поперёк штриховки
    ud = -(cR + 6.0)                                                # размерная линия - 12 мм левее кулачка
    ue = ud - 1.5 / k                                               # осевые выходят за размерную на 1,5 мм
    w.center((ue, 0), (6.0, 0))                                     # ось вала (горизонтальная)
    w.center((0, -6.0), (0, 6.0))                                   # ось вала (вертикальная)
    w.center((ue, -ce), (cR + 2, -ce))                              # ось кулачка
    w.center((0, -ce - cR - 2), (0, -ce - 3))
    sh.dim(w.p(ud, -ce), w.p(ud, 0), -1e-6, "5,5±0,05", "v", size=S35)
    sh.diam(w.p(0, -ce), cR * k, 300, "Ø18")
    E.view_label(sh, w.X(0), w.Y(4) + 16, "А–А")
    E.cutmark(sh, (v.X(0), v.Y(4) + 32), (0, 1), "А", (1, 0), inner=True)
    E.cutmark(sh, (v.X(0), ydn - 12), (0, -1), "А", (1, 0), inner=True)
    notes = ["Твёрдость кулачка 45…50 HRC.",
             "Эксцентриситет кулачка 5,5±0,05 (сечение А–А); вал Ø8h6 - в отверстиях Ø8H8 опор основания МГТУ.741124.175 (со смазкой).",
             "Левый конец - под флажок датчиков положения, правый - в муфту 8-8 (крепление винтами муфты).",
             "Неуказанные предельные отклонения размеров ±0,1."]
    sh.tnotes(notes)
    return sh



# ============================================================================================ 06 КУЛАЧОК (v5.2)
def sheet_cam():
    """Кулачок МГТУ.741314.180: диск Ø18×8 из стали, отверстие Ø8H8 со смещением 5,5, резьба М4 к лыске вала."""
    k = 4.0
    V = (math.pi * cR ** 2 - math.pi * 16) * 8 - math.pi * 1.65 ** 2 * 10
    sh = E.Sheet("A4", "Кулачок", "МГТУ.741314.180", "Сталь 45 ГОСТ 1050-2013", E.scale_str(k), kg(V * RHO["40Х"]),
                 "", SHEETS_TOTAL)
    gen_rough(sh, "Ra 3,2")
    # главный вид: вдоль оси вала; центр отверстия (ось вала) - начало, центр диска на -ce по вертикали
    v = VW(sh, 72, 205, k)
    yf = 2.0                                                         # лыска: срез тонких «рогов» (стенка 1,5)
    xd, xb = math.sqrt(cR ** 2 - (yf + ce) ** 2), math.sqrt(16 - yf ** 2)
    a_d = math.degrees(math.atan2(yf + ce, xd))
    a_b = math.degrees(math.atan2(yf, xb))
    pts = [(cR * math.cos(math.radians(t)), -ce + cR * math.sin(math.radians(t))) for t in np.linspace(180 - a_d, 360 + a_d, 160)]
    pts += [(4 * math.cos(math.radians(t)), 4 * math.sin(math.radians(t))) for t in np.linspace(a_b, a_b - 360 + 2 * (90 - a_b), 120)]
    v.poly(pts)
    v.dim((-xd, yf), (xd, yf), 10, num(2 * xd, 1))
    v.cross(0, 0, 4.0, 2.0)
    v.cross(0, -ce, cR, 2.0)
    v.center((-cR - 3, -ce), (cR + 3, -ce))
    v.center((0, -ce - cR - 3), (0, yf + 0.75))                       # ось не пересекает размерное число 9,9
    for dx in (-2.0, 2.0, -1.65, 1.65):                                # М4 вниз от отверстия к контуру (невидимая)
        v.hidden((dx, -4.0), (dx, -ce - cR))
    sh.diam(v.p(0, -ce), cR * k, -45, "Ø18±0,1")      # в стороне от выноски шероховатости
    dcall(sh, v.p(0, 0), 4 * k, "Ø8H8", ang=20, ext=12)
    v.dim((cR + 1, -ce), (cR + 1, 0), 14, "5,5±0,05", "v")
    E.rough(sh, (30.0, 250.0), "Ra 1,6", tip=v.p(-cR * 0.866, -ce + cR * 0.5))
    # вид слева: толщина 8
    w = VW(sh, 150, 205, k)
    w.rect(-4, -ce - cR, 4, 2.0)                                      # верх - лыска (отверстие на неё выходит)
    w.hidden((-4, -4.0), (4, -4.0))
    for dy in (-2.0, 2.0):
        w.hidden((dy, -4.0), (dy, -ce - cR))
    w.center((-6, 0), (6, 0))
    w.dim((-4, -ce - cR), (4, -ce - cR), -10, "8±0,1")
    sh.leader(w.p(2.0, -ce - cR + 1.0), (w.X(4) + 8, w.Y(-ce - cR) - 6), "М4-6H")
    notes = ["Профиль - контур Ø18 и отверстие Ø8H8 в одной установке (ЭЭО или фрезеровка с ЧПУ); "
             "отверстие выходит на лыску (охват вала 240°) - кулачок надевается на вал с торца; кромки притупить 0,3.",
             "Резьба М4 - сквозная до отверстия, по линии наибольшей толщины; установочный винт М4×8 ISO 4026 - на лыску "
             "вала D Ø8 (покупной).",
             "Допускается закалка рабочей поверхности Ø18 до 40…45 HRC. Заготовка - плита стальная 8…10.",
             "Неуказанные предельные отклонения размеров ±0,1."]
    sh.tnotes(notes)
    return sh

SHEETS = [("01_МГТУ.468541.172_Вставка_пластина", sheet_plate), ("02_МГТУ.468561.173_Порт1", lambda: sheet_port(1)),
          ("03_МГТУ.468561.174_Порт2", lambda: sheet_port(2)),
          ("04_МГТУ.741124.176_Задняя_стойка", sheet_rear), ("05_МГТУ.741124.175_Основание", sheet_base),
          ("06_МГТУ.741314.180_Кулачок", sheet_cam), ("07_МГТУ.468517.181_Мера_КЗ_двойная", sheet_oshort)]

README = """Чертежи деталей стенда смены образца 16x8, версия 5 (обозначения по ГОСТ 2.201 - 13.10.2026).
Два комплекта: ЕСКД (листы 01-06, Чертежи_стенд_16x8_v5.pdf) и наглядный (Наглядный_чертёж.pdf, Наглядный_лист1.png).

Оформлено по ЕСКД: рамка ГОСТ 2.301, основная надпись ГОСТ 2.104 (форма 1; каждая деталь - отдельный документ
из одного листа), масштабы ГОСТ 2.302, шрифт ГОСТ 2.304 тип Б, линии ГОСТ 2.303, виды/разрезы ГОСТ 2.305,
штриховка ГОСТ 2.306, размеры ГОСТ 2.307, допуски формы и расположения ГОСТ 2.308, шероховатость ГОСТ 2.309,
резьба ГОСТ 2.311, ТТ ГОСТ 2.316 (без заголовка - технической характеристики на листах нет).

Обозначения: КККК.ХХХХХХ.ХХХ - код организации МГТУ (условный), код классификационной характеристики по
Классификатору ЕСКД (ОК 012-93), регистрационный номер из блока семейства «стенд ε» 171-199.
  МГТУ.ХХХХХХ.171       Стенд смены образца 16x8 (сборочная единица) - номер зарезервирован под СБ и спецификацию
  01  МГТУ.468541.172      Вставка-пластина (секция волноводная), исп. -01 линия 21,7, исп. -02 отражающая мера   A3 2:1
  02  МГТУ.468561.173      Порт 1 неподвижный (переход волноводный)                                    A3 2:1
  03  МГТУ.468561.174      Порт 2 подвижный (переход волноводный)                                      A3 2:1
  04  МГТУ.741124.176      Задняя стойка                                                              A3 2:1
  05  МГТУ.741124.175      Основание                                                                  A3 1:1
  06  МГТУ.741314.180      Кулачок (С-образный, на покупной вал D Ø8)                                A4 4:1
  07  МГТУ.468517.181      Мера КЗ двойная (смещённое КЗ с обеих сторон), исп. λ/8 и -01 λ/4        A3 2:1
v5.2: направляющие (вал линейный Ø12), втулки (бронзографит 12×16×12) и вал D Ø8 - покупные, их чертежи сняты;
вставка зуба порта 2 - отрезок шпонки 10×8 ГОСТ 23360.

Графы «Разраб./Пров./Т.контр./Н.контр./Утв.», литера и организация не заполнены - заполнить при согласовании.
Массы - расчётные по геометрии (Д16Т 2,78; сталь 7,8; бронза 8,76 г/см³).
Шероховатость: общая - знак «Ra 3,2 (√)» в правом верхнем углу (фрезеровка); торцы канала Ra 0,2 и посадочные поверхности - знаками на поверхностях.
Посадочные поверхности назначены по типовым рекомендациям (валы h6/k6/r6 Ra 0,8, отверстия H7/F7 Ra 1,6).
14.11.2026 - замечания рецензента 13.11 (набор мер КНВ) применены ко всем листам: знак «Ra 3,2 (√)» общей библиотеки
(полка над скобками), габариты с отклонениями ±0,1 (по ТТ «неуказанные ±0,1»), рамки допусков сразу под полкой выноски,
видимые рёбра стенок канала/карманов за секущей плоскостью на разрезах Б–Б и Г–Г, глубина карманов h меры КЗ - размером
внутри кармана (выносные не идут через штриховку), из ТТ убраны дубли поля чертежа.

Генераторы: C:\\WORK\\diel\\cst\\drawings5.py (ЕСКД, библиотека C:\\WORK\\gostlib\\eskd.py),
C:\\WORK\\diel\\cst\\drawings5_simple.py (наглядный, C:\\WORK\\gostlib\\simple.py).
"""


def build(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    total = 0
    with PdfPages(out / "Чертежи_стенд_16x8_v5.pdf") as pdf:
        for nm, fn in SHEETS:
            sh = fn()
            bad = sh.check()
            total += len(bad)
            for s in bad:
                print("[%s] %s" % (nm, s))
            sh.to_dxf(out / ("%s.dxf" % nm))
            sh.save(pdf, out / ("%s.png" % nm))
    (out / "README.txt").write_text(README, encoding="utf-8")
    print("листов %d, замечаний check(): %d" % (len(SHEETS), total))
    return total


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\diel\cst\mech\stand5\drawings")
