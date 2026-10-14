# -*- coding: utf-8 -*-
"""Простой чертёж-пояснение (НЕ ГОСТ) ВВ-антенны Вивальди 12 кВ, итоговый вариант G8 (0,3-4,5 ГГц).

Геометрия - та же, что в КД МГТУ.464656.101 (импорт drawings_gost.py -> vivlib.py / vivfeed.py / g8.json), без CST.
Числа характеристик - из выверенного отчёта report\\Технический_отчёт_Вивальди_12кВ_сравнение.docx и файлов
расчёта runs\\G8_fillet (КСВН, усиление); кривая измерения прототипа - журнальная версия, рис. 16 (данные\\).
Выход: C:\\WORK\\viv12kv\\Чертёж_простой\\Вивальди_12кВ_простой_чертёж.pdf + PNG каждого листа (150 dpi).
Запуск: "C:\\Program Files\\CST Studio Suite 2026\\Python\\python.exe" drawings_simple.py
"""
import json
import math
import sys
import textwrap
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
import matplotlib.image as mpimg                     # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.colors import to_rgba                # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle, FancyArrowPatch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

sys.path.insert(0, r"C:\WORK\viv12kv")
import drawings_gost as D                            # noqa: E402  геометрия G8 как в КД

ROOT = Path(r"C:\WORK\viv12kv")
OUT = ROOT / "Чертёж_простой"
DATA = OUT / "данные"
PDF_NAME = "Вивальди_12кВ_простой_чертёж.pdf"
DPI = 150                           # PNG: 150 dpi - мелкие подписи и вставной рисунок читаются на экране
plt.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans", "axes.unicode_minus": True})

W, H = 420.0, 297.0                 # A3 альбомный, мм
NS = 4
HEAD = "Антенна Вивальди 12 кВ (вариант G8), 0,3-4,5 ГГц, импульсы до 12 кВ  -  простой чертёж-пояснение (не ГОСТ)"
FOOT = ("Размеры в мм. Начало координат О - середина щели в плоскости питания (нижний торец лап); ось y - к раскрыву "
        "(направление излучения), x - поперёк щели, z - по толщине (к крышке изолятора). Полная КД - МГТУ.464656.101 (Чертежи_ГОСТ).")

# ------------------------------------------------------------------------------------------------ цвета материалов
AL_F, AL_E = "#c4cdd5", "#4f5b66"         # алюминий АМг3 (лапы)
CU_F, CU_E = "#c8792e", "#7a4512"         # латунь / медь (трубка, жила)
PE_F, PE_E = "#efe6cc", "#857a66"         # ПЭ-500 молочный (корпус)
PE_LID = "#f8f3e5"                        # крышка (тоже ПЭ, светлее для различения)
PE_POCK = "#e3dac0"                       # дно гнёзд/пазов корпуса
KANT_F = "#f1d488"                        # кант (ПЭ)
CMP_F, CMP_E = "#cfb8e8", "#7b5ea7"       # компаунд силиконовый
PC_F, PC_E = "#8cc8f0", "#2f7fbf"         # поликарбонат (обтекатель)
FER_F = "#4a4a4a"                         # феррит
CAB_F = "#1e1e1e"                         # оболочка кабеля
DIEL_F = "#dcdcdc"                        # изоляция кабеля (ПЭ кабеля)
STEF_F, STEF_E = "#d3da9e", "#6f7a3a"     # стеклотекстолит (кронштейн)
NYL_F, NYL_E = "#ffffff", "#404040"       # нейлон ПА66 (крепёж) - белый, отличается от крышки ПЭ
SOLD_F = "#9a9a9a"                        # припой
HV = "#d62728"                            # высокое напряжение / опасно
OK_C = "#2e8b3a"

# ------------------------------------------------------------------------------------------------ геометрия G8 (из КД)
P = D.P
XE, RB, R0, T = D.XE, D.RB, D.R0, D.T
WB, TB, LB, LBK = D.WB, D.TB, D.LB, D.LBK               # блок |x|<=20, |z|<=8, y = -110...380
RO_T = D.TB_OD / 2                                     # 3,9 - наружный радиус трубки
RI_T = D.TB_ID / 2                                     # 3,65
RCAB = 5.15                                            # оболочка RG-213 Ø10,3 (как в СБ)
RFER = D.RO + 1.0 + D.TFER                             # сердечник в модели Ø21,84
FERS = [(-D.FER_Y0 - k * (D.LFER + D.FER_GAP) - D.LFER, -D.FER_Y0 - k * (D.LFER + D.FER_GAP)) for k in range(D.NFER)]
ARM_R = D.arm_outline("00", 1.0)
_al = D.arm_outline("01", 1.0)
ARM_L = np.column_stack([-_al[:, 0], _al[:, 1]])
TIP = ARM_R[np.argmax(ARM_R[:, 0])]                    # самая широкая точка лапы
TOP = ARM_R[np.argmax(ARM_R[:, 1])]                    # верх лапы
RAD = (-(D.RX + D.RT), D.RY0, D.RX + D.RT, D.RY1 + D.RT)   # обтекатель снаружи 726 x 637 (дно открыто), как МГТУ.468584.108
RAD_Z = D.RZ + D.RT                                    # 50
Y_CUT0 = D.tube_cut_start()                            # -71,8: начало выреза трубки
MASS = dict(arm=D.arm_mass("00"), blk=D.block_masses(), br=D.bracket_mass(), rad=D.radome_mass())


def fm(v, n=1):
    s = ("%." + str(n) + "f") % v
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace(".", ",")


def rect(x0, y0, x1, y1):
    return np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)


def mirror(p):
    p = np.asarray(p, float)
    return np.column_stack([-p[:, 0], p[:, 1]])


def kant_band():
    yy = np.linspace(D.YK0, D.YSL, 120)
    kin = D.edge_off(yy, D.RSL - R0)
    kout = D.edge_off(yy, -(R0 + math.sqrt(D.RSL ** 2 - R0 ** 2)))
    return np.vstack([kin, kout[::-1]])


def tube_plan(y0=D.TB_Y0, y1=D.TB_Y1, n=300):
    """Трубка балуна в плане (вид со стороны крышки): остаётся x >= xcut(y)."""
    ys = np.linspace(y0, y1, n)
    xl = np.maximum(D.xcut(ys), -RO_T)
    return np.vstack([np.column_stack([xl, ys]), np.array([(RO_T, y1), (RO_T, y0)])])


# ------------------------------------------------------------------------------------------------ вид (модель -> лист)
class View:
    """rot=False: x вправо, y вверх; rot=True: y модели вправо, x модели вниз (поворот по часовой)."""

    def __init__(self, ox, oy, k, rot=False):
        self.ox, self.oy, self.k, self.rot = ox, oy, k, rot

    def p(self, x, y):
        if self.rot:
            return (self.ox + self.k * y, self.oy - self.k * x)
        return (self.ox + self.k * x, self.oy + self.k * y)

    def pts(self, a):
        a = np.asarray(a, float)
        if self.rot:
            return np.column_stack([self.ox + self.k * a[:, 1], self.oy - self.k * a[:, 0]])
        return np.column_stack([self.ox + self.k * a[:, 0], self.oy + self.k * a[:, 1]])


# ------------------------------------------------------------------------------------------------ примитивы
def fill(ax, pts, fc, ec="k", lw=0.6, z=2.0, alpha=1.0, ls="-", hatch=None):
    fcc = to_rgba(fc, alpha) if fc not in (None, "none") else "none"
    ax.add_patch(Polygon(np.asarray(pts, float), closed=True, fc=fcc, ec=ec, lw=lw, zorder=z, ls=ls, hatch=hatch))


def line(ax, pts, color="k", lw=0.6, ls="-", z=6.0):
    a = np.asarray(pts, float)
    ax.plot(a[:, 0], a[:, 1], color=color, lw=lw, ls=ls, zorder=z, solid_capstyle="butt")


def axis_line(ax, p, q, z=7.0):
    line(ax, [p, q], color="#555555", lw=0.4, ls=(0, (9, 2, 1.5, 2)), z=z)


def wavy(ax, p, q, amp=0.8, waves=None, color="k", lw=0.6, z=8.0):
    p, q = np.asarray(p, float), np.asarray(q, float)
    L = float(np.linalg.norm(q - p))
    if L < 1e-6:
        return
    n = waves or max(1, int(L / 6))
    t = np.linspace(0, 1, 80)
    u = (q - p) / L
    nr = np.array([-u[1], u[0]])
    a = p[None, :] + np.outer(t * L, u) + np.outer(amp * np.sin(2 * np.pi * n * t), nr)
    ax.plot(a[:, 0], a[:, 1], color=color, lw=lw, zorder=z)


def txt(ax, x, y, s, fs=8.0, ha="left", va="center", z=20, box=False, color="k", **kw):
    bb = dict(fc="white", ec="none", pad=0.6, alpha=0.92) if box else None
    return ax.text(x, y, s, fontsize=fs, ha=ha, va=va, zorder=z, color=color, bbox=bb, **kw)


def lead(ax, tip, at, s, fs=7.5, ha="left", va="center", color="k", box=True, z=20):
    """Выноска: текст в точке at, стрелка к tip."""
    ax.annotate(s, xy=tip, xytext=at, fontsize=fs, ha=ha, va=va, color=color, zorder=z,
                bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.92) if box else None,
                arrowprops=dict(arrowstyle="-|>", lw=0.5, color=color, shrinkA=1.5, shrinkB=0.3, mutation_scale=6))


def ball(ax, tip, c, n, r=3.0, color="k", fs=8.0):
    """Номер позиции в кружке с линией-выноской к точке tip."""
    line(ax, [tip, c], color=color, lw=0.5, z=18)
    ax.add_patch(Circle(c, r, fc="white", ec=color, lw=0.8, zorder=19))
    ax.text(c[0], c[1], str(n), fontsize=fs if len(str(n)) < 3 else fs - 1.5, ha="center", va="center",
            weight="bold", zorder=20, color=color)
    ax.plot(*tip, "o", ms=2.0, color=color, zorder=19)


def hdim(ax, x1, x2, y, s, yf=(None, None), fs=7.5, tx=None, above=True, small=False, color="k", z=15):
    """Горизонтальный размер на уровне y (лист); yf - откуда выносные линии."""
    if small:
        for xx, d in ((x1, -1), (x2, 1)):
            ax.annotate("", (xx, y), (xx + d * 4.5, y), zorder=z,
                        arrowprops=dict(arrowstyle="-|>", lw=0.5, color=color, shrinkA=0, shrinkB=0, mutation_scale=6))
        line(ax, [(x1, y), (x2, y)], color=color, lw=0.5, z=z)
    else:
        ax.annotate("", (x1, y), (x2, y), zorder=z,
                    arrowprops=dict(arrowstyle="<|-|>", lw=0.5, color=color, shrinkA=0, shrinkB=0, mutation_scale=6))
    for xx, yy in ((x1, yf[0]), (x2, yf[1])):
        if yy is not None:
            line(ax, [(xx, yy), (xx, y + (1.2 if y > yy else -1.2))], color=color, lw=0.35, z=z)
    if s:
        ax.text((x1 + x2) / 2 if tx is None else tx, y + (0.7 if above else -0.7), s, fontsize=fs, ha="center",
                va="bottom" if above else "top", zorder=z + 1, color=color,
                bbox=dict(fc="white", ec="none", pad=0.25, alpha=0.9))


def vdim(ax, y1, y2, x, s, xf=(None, None), fs=7.5, ty=None, left=True, small=False, color="k", z=15):
    """Вертикальный размер на уровне x (лист); xf - откуда выносные линии."""
    if small:
        for yy, d in ((y1, -1), (y2, 1)):
            ax.annotate("", (x, yy), (x, yy + d * 4.5), zorder=z,
                        arrowprops=dict(arrowstyle="-|>", lw=0.5, color=color, shrinkA=0, shrinkB=0, mutation_scale=6))
        line(ax, [(x, y1), (x, y2)], color=color, lw=0.5, z=z)
    else:
        ax.annotate("", (x, y1), (x, y2), zorder=z,
                    arrowprops=dict(arrowstyle="<|-|>", lw=0.5, color=color, shrinkA=0, shrinkB=0, mutation_scale=6))
    for yy, xx in ((y1, xf[0]), (y2, xf[1])):
        if xx is not None:
            line(ax, [(xx, yy), (x + (1.2 if x > xx else -1.2), yy)], color=color, lw=0.35, z=z)
    if s:
        ax.text(x + (-0.7 if left else 0.7), (y1 + y2) / 2 if ty is None else ty, s, fontsize=fs, rotation=90,
                ha="right" if left else "left", va="center", zorder=z + 1, color=color,
                bbox=dict(fc="white", ec="none", pad=0.25, alpha=0.9))


def wrap(s, width_mm, fs, indent=""):
    n = max(10, int(width_mm / (0.61 * fs * 0.3528)))
    out = []
    for para in s.split("\n"):
        out.append(textwrap.fill(para, n, subsequent_indent=indent, break_long_words=False))
    return "\n".join(out)


def block(ax, x, y, items, width_mm, fs=8.0, gap=1.2, title=None, tfs=9.0, num=None, color="k", hang=False):
    """Список/абзацы: items - строки; num - "1." / "-" / None. Возвращает нижнюю координату."""
    lh = fs * 0.3528 * 1.22
    if title:
        ax.text(x, y, title, fontsize=tfs, weight="bold", va="top", zorder=20)
        y -= tfs * 0.3528 * 1.6
    for i, s in enumerate(items):
        pre = ""
        if num == "1.":
            pre = "%d. " % (i + 1)
        elif num:
            pre = num + " "
        body = wrap(pre + s, width_mm, fs, indent="    " if (pre or hang) else "")
        nl = body.count("\n") + 1
        ax.text(x, y, body, fontsize=fs, va="top", ha="left", zorder=20, linespacing=1.22, color=color)
        y -= nl * lh + gap
    return y


def table(ax, x0, ytop, widths, rows, fs=7.5, pad=0.9, head_fc="#ececec", aligns=None, bold_first_col=False):
    lh = fs * 0.3528 * 1.22
    aligns = aligns or ["left"] * len(widths)
    y = ytop
    for i, row in enumerate(rows):
        cells = [wrap(str(c), w - 2 * pad, fs) if c else "" for c, w in zip(row, widths)]
        nl = max(c.count("\n") + 1 for c in cells)
        h = nl * lh + 2 * pad
        x = x0
        for j, (c, w) in enumerate(zip(cells, widths)):
            ax.add_patch(Rectangle((x, y - h), w, h, fc=head_fc if i == 0 else "white", ec="#333333", lw=0.5, zorder=12))
            ha = aligns[j]
            tx = x + pad if ha == "left" else x + w / 2
            ax.text(tx, y - pad - 0.1, c, fontsize=fs, ha=ha, va="top", zorder=13, linespacing=1.22,
                    weight="bold" if (i == 0 or (bold_first_col and j == 0)) else "normal")
            x += w
        y -= h
    return y


def swatch_legend(ax, x, y, items, fs=7.5, step=None):
    """Строка образцов цвета: items - (fc, ec, подпись, alpha)."""
    cx = x
    for it in items:
        fc, ec, s = it[:3]
        a = it[3] if len(it) > 3 else 1.0
        ax.add_patch(Rectangle((cx, y - 1.8), 7, 3.6, fc=to_rgba(fc, a), ec=ec, lw=0.6, zorder=12))
        t = ax.text(cx + 8.5, y, s, fontsize=fs, va="center", zorder=12)
        cx += 8.5 + (step or (len(s) * 0.56 * fs * 0.3528 + 5))
    return cx


def swatch_grid(ax, x, y, items, fs=7.0, ncol=3, colw=41.0, dy=5.0):
    """Образцы цвета сеткой (ncol столбцов)."""
    for i, it in enumerate(items):
        fc, ec, s = it[:3]
        a = it[3] if len(it) > 3 else 1.0
        cx, cy = x + (i % ncol) * colw, y - (i // ncol) * dy
        ax.add_patch(Rectangle((cx, cy - 1.7), 6.5, 3.4, fc=to_rgba(fc, a), ec=ec, lw=0.6, zorder=12))
        ax.text(cx + 8.0, cy, s, fontsize=fs, va="center", zorder=12)
    return y - ((len(items) - 1) // ncol + 1) * dy


def new_sheet(n, title, foot=None):
    fig = plt.figure(figsize=(W / 25.4, H / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((4, 4), W - 8, H - 8, fill=False, lw=0.9, ec="k", zorder=30))
    line(ax, [(4, 285), (W - 4, 285)], lw=0.5, z=30)
    line(ax, [(4, 12.5), (W - 4, 12.5)], lw=0.5, z=30)
    ax.text(8, 289.2, HEAD, fontsize=9.5, va="center", zorder=30)
    ax.text(W - 8, 289.2, "Лист %d из %d" % (n, NS), fontsize=9.5, ha="right", va="center", zorder=30)
    ax.text(W / 2, 279.0, title, fontsize=15, weight="bold", ha="center", va="center", zorder=30)
    ax.text(8, 8.3, foot or FOOT, fontsize=7.3, va="center", zorder=30)
    return fig, ax


def axes_mm(fig, x, y, w, h):
    return fig.add_axes([x / W, y / H, w / W, h / H])


def check(fig, ax, name):
    """Проверка: пересечения подписей между собой и выход за рамку."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    items = []
    for t in ax.texts:
        s = t.get_text().strip()
        if not s or not t.get_visible():
            continue
        bb = matplotlib.text.Text.get_window_extent(t, r)       # только текст (без стрелки выноски)
        (x0, y0), (x1, y1) = inv.transform([(bb.x0, bb.y0), (bb.x1, bb.y1)])
        items.append((s.replace("\n", " ")[:38], x0, y0, x1, y1))
    bad = 0
    for i in range(len(items)):
        a = items[i]
        if a[1] < 4.5 or a[3] > W - 4.5 or a[2] < 4.5 or a[4] > H - 4.5:
            print("  [%s] за рамкой: %s" % (name, a[0]))
            bad += 1
        for j in range(i + 1, len(items)):
            b = items[j]
            ox = min(a[3], b[3]) - max(a[1], b[1])
            oy = min(a[4], b[4]) - max(a[2], b[2])
            if ox > 0.3 and oy > 0.3:
                print("  [%s] наезд: «%s» / «%s» (%.1f x %.1f мм)" % (name, a[0], b[0], ox, oy))
                bad += 1
    return bad


def commas(axp, x=True, y=True):
    f = FuncFormatter(lambda v, p=None: fm(v, 2).rstrip("0").rstrip(","))
    if x:
        axp.xaxis.set_major_formatter(f)
    if y:
        axp.yaxis.set_major_formatter(f)


# ================================================================================================ ЛИСТ 1
def draw_front(ax, v, radome=True, labels=True, alpha_blk=0.78, nuts=True):
    """Вид спереди (со стороны крышки изолятора), цветом по материалам."""
    if radome:
        fill(ax, v.pts(rect(*RAD)), PC_F, ec=PC_E, lw=0.8, z=0.5, alpha=0.13, ls=(0, (6, 2)))
    # кронштейн с окном и отверстиями
    fill(ax, v.pts(D.bracket_outline()), STEF_F, ec=STEF_E, lw=0.6, z=1.0)
    fill(ax, v.pts(D.bracket_window()), "white", ec=STEF_E, lw=0.5, z=1.1)
    for (hx, hy) in D.BR_MNT:
        for s_ in (1, -1):
            c = v.p(s_ * hx, hy)
            ax.add_patch(Circle(c, 3.3 * v.k, fc="white", ec=STEF_E, lw=0.5, zorder=1.2))
    for (sx_, sy_) in D.BR_SLOTS:
        for s_ in (1, -1):
            fill(ax, v.pts(rect(s_ * sx_ - 1, sy_ - 2.5, s_ * sx_ + 1, sy_ + 2.5)), "white", ec=STEF_E, lw=0.4, z=1.2)
    # лапы
    fill(ax, v.pts(ARM_R), AL_F, ec=AL_E, lw=0.7, z=2.0)
    fill(ax, v.pts(ARM_L), AL_F, ec=AL_E, lw=0.7, z=2.0)
    # канты
    kb = kant_band()
    fill(ax, v.pts(kb), KANT_F, ec=PE_E, lw=0.5, z=2.6)
    fill(ax, v.pts(mirror(kb)), KANT_F, ec=PE_E, lw=0.5, z=2.6)
    return kb


def sheet1(pdf, results):
    fig, ax = new_sheet(1, "Общий вид и состав")
    k = 0.25
    ox, oy = 125.0, 120.0
    v = View(ox, oy, k)
    draw_front(ax, v)
    # кабель, трубка, ферриты, стяжки
    ycab = -335.0
    fill(ax, v.pts(rect(-RCAB, ycab, RCAB, D.TB_Y0)), CAB_F, ec="k", lw=0.4, z=2.4)
    fill(ax, v.pts(tube_plan()), CU_F, ec=CU_E, lw=0.4, z=2.5)
    for (ya, yb) in FERS:
        fill(ax, v.pts(rect(-RFER, ya, RFER, yb)), FER_F, ec="k", lw=0.4, z=3.0)
    for ty in (-230.0, -255.0):
        fill(ax, v.pts(rect(-9.5, ty - 1.8, 9.5, ty + 1.8)), "#777777", ec="k", lw=0.3, z=3.1)
    wavy(ax, v.p(-RCAB - 2, ycab), v.p(RCAB + 2, ycab), amp=0.6, waves=1, lw=0.7)
    # блок ПЭ (крышка сверху) - полупрозрачно, чтобы было видно лапы и кабель внутри
    fill(ax, v.pts(rect(-WB, -LBK, WB, LB)), PE_LID, ec=PE_E, lw=0.7, z=4.0, alpha=0.6)
    for (x, y) in [(h[0], h[1]) for h in D.HOLES_ARM] + D.HOLES_CAB + D.HOLES_TNG:
        for s_ in (1, -1):
            ax.add_patch(Circle(v.p(s_ * x, y), 4.5 * k, fc=NYL_F, ec=NYL_E, lw=0.4, zorder=4.5))
    axis_line(ax, v.p(0, -345), v.p(0, 530))
    txt(ax, v.p(0, 0)[0] + 1.3, v.p(0, 0)[1] - 2.2, "О", fs=7, z=6)
    ax.plot(*v.p(0, 0), "o", ms=2.2, color="k", zorder=6)
    # направление излучения
    a0, a1 = v.p(0, RAD[3] + 30), v.p(0, RAD[3] + 80)     # над размерной линией 726 (не пересекает её)
    ax.add_patch(FancyArrowPatch(a0, a1, arrowstyle="-|>", mutation_scale=14, lw=1.6, color=HV, zorder=10))
    txt(ax, a1[0] + 2.5, a1[1] - 4.0, "направление излучения (+y)", fs=8.5, color=HV)
    txt(ax, 10, 271.5, "Вид спереди (со стороны крышки изолятора), 1:4", fs=8.5, weight="bold")
    # подключение кабеля
    hb = v.p(0, ycab)
    yh = hb[1] - 3.0
    wavy(ax, (hb[0] - RCAB * k - 0.5, yh), (hb[0] + RCAB * k + 0.5, yh), amp=0.6, waves=1, lw=0.7)
    fill(ax, rect(hb[0] - RCAB * k, yh - 3.5, hb[0] + RCAB * k, yh), CAB_F, ec="k", lw=0.3, z=3)
    fill(ax, rect(hb[0] - 2.6, yh - 12.5, hb[0] + 2.6, yh - 3.5), "#b0b0b0", ec="k", lw=0.5, z=3)
    fill(ax, rect(hb[0] - 3.0, yh - 15.5, hb[0] + 3.0, yh - 12.5), "#8a8a8a", ec="k", lw=0.5, z=3)
    txt(ax, hb[0] + 13, yh - 3.0, "к генератору: кабель RG-213 (РК 50-7-11) ~1,5 м,", fs=7.5)
    txt(ax, hb[0] + 13, yh - 6.6, "на конце - вилка HN или штатный ВВ-разъём генератора", fs=7.5)
    txt(ax, hb[0] + 13, yh - 10.2, "(на антенне разъёма нет - кабель впаян в узел ввода)", fs=7.5)
    # ---------------------------------------------------------------- размеры вида спереди
    yd = v.p(0, 497)[1]
    hdim(ax, v.p(-TIP[0], 0)[0], v.p(TIP[0], 0)[0], yd, fm(2 * TIP[0]) + " (лапы)",
         yf=(v.p(0, TIP[1])[1], v.p(0, TIP[1])[1]), tx=v.p(-150, 0)[0])
    yr = v.p(0, RAD[3])[1] + 5.5
    hdim(ax, v.p(RAD[0], 0)[0], v.p(RAD[2], 0)[0], yr, "%s (обтекатель)" % fm(RAD[2] - RAD[0], 0),
         yf=(v.p(0, RAD[3])[1], v.p(0, RAD[3])[1]), tx=v.p(185, 0)[0])
    xd1 = v.p(RAD[0], 0)[0] - 6.0
    vdim(ax, v.p(0, 0)[1], v.p(0, TOP[1])[1], xd1, fm(TOP[1]),
         xf=(v.p(-P["xa"], 0)[0], v.p(-TOP[0], 0)[0]))
    vdim(ax, v.p(0, D.BR_Y0)[1], v.p(0, 0)[1], xd1, "300", xf=(v.p(-D.BR_X, 0)[0], None))
    xd2 = xd1 - 8.0
    vdim(ax, v.p(0, D.BR_Y0)[1], v.p(0, TOP[1])[1], xd2, "всего " + fm(TOP[1] - D.BR_Y0), xf=(xd1 - 1, xd1 - 1))
    xr = v.p(RAD[2], 0)[0] + 6.0
    vdim(ax, v.p(0, RAD[1])[1], v.p(0, RAD[3])[1], xr, "%s (обтекатель)" % fm(RAD[3] - RAD[1], 0),
         xf=(v.p(RAD[2], 0)[0], v.p(RAD[2], 0)[0]), left=True)
    # ---------------------------------------------------------------- номера позиций (вид спереди)
    ball(ax, v.p(170, 330), v.p(255, 160), 1)
    ball(ax, v.p(-170, 330), v.p(-255, 160), 2)
    kb = kant_band()
    kp = kb[60]
    ball(ax, v.p(kp[0] + 1.5, kp[1]), v.p(140, 420), 5)
    ball(ax, v.p(2.0, -45), v.p(-95, -55), 6)
    ball(ax, v.p(-28, -265), v.p(-110, -270), 7)
    ball(ax, v.p(RAD[2], -60), v.p(RAD[2] - 40, -60), 8)     # внутри контура обтекателя, справа внизу (свободно)
    ball(ax, v.p(-3, -315), v.p(-70, -320), 9)
    ball(ax, (hb[0] - 2.6, yh - 8), (hb[0] - 13, yh - 8), 10)
    ball(ax, v.p(RFER, -160), v.p(80, -175), 11)
    ball(ax, v.p(15 + 3, 140), v.p(75, 95), "12")
    ball(ax, v.p(9.5, -230), v.p(80, -245), 16)
    txt(ax, v.p(75, 95)[0] + 4, v.p(75, 95)[1], "12-15", fs=6.5)
    # ---------------------------------------------------------------- вид сбоку
    sx = 250.0
    s = View(sx, oy, k)                                  # здесь "x" модели = z (к крышке - вправо)
    fill(ax, s.pts(rect(-RAD_Z, RAD[1], RAD_Z, RAD[3])), PC_F, ec=PC_E, lw=0.8, z=0.5, alpha=0.13, ls=(0, (6, 2)))
    fill(ax, s.pts(rect(-18, D.BR_Y0, -8, D.BR_Y1)), STEF_F, ec=STEF_E, lw=0.6, z=1)
    # лапа и кант вне блока (|x| > 20) стоят перед блоком - рисуются поверх него
    fill(ax, s.pts(rect(-R0, D.Y_BX, R0, TOP[1])), AL_F, ec=AL_E, lw=0.6, z=4.6)
    fill(ax, s.pts(rect(-D.RSL, D.Y_KX, D.RSL, D.YSL)), KANT_F, ec=PE_E, lw=0.5, z=4.7)
    fill(ax, s.pts(rect(-RCAB, ycab, RCAB, -LBK)), CAB_F, ec="k", lw=0.4, z=2.4)
    for (ya, yb) in FERS:
        fill(ax, s.pts(rect(-RFER, ya, RFER, yb)), FER_F, ec="k", lw=0.4, z=3)
    fill(ax, s.pts(rect(-TB, -LBK, D.ZJ, LB)), PE_F, ec=PE_E, lw=0.6, z=4)
    fill(ax, s.pts(rect(D.ZJ, -LBK, TB, LB)), PE_LID, ec=PE_E, lw=0.6, z=4.1)
    for (x, y) in [(h[0], h[1]) for h in D.HOLES_ARM] + D.HOLES_CAB + D.HOLES_TNG:
        zb = -18.0 if (x, y) in [(13.0, -55.0), (13.0, -95.0)] else -TB
        fill(ax, s.pts(rect(zb - 3.4, y - 3.5, zb, y + 3.5)), NYL_F, ec=NYL_E, lw=0.4, z=4.5)
        fill(ax, s.pts(rect(TB, y - 3.5, TB + 4.0, y + 3.5)), NYL_F, ec=NYL_E, lw=0.4, z=4.5)
    wavy(ax, s.p(-RCAB - 2, ycab), s.p(RCAB + 2, ycab), amp=0.6, waves=1, lw=0.7)
    axis_line(ax, s.p(0, -345), s.p(0, 530))
    txt(ax, sx, 271.5, "Вид сбоку", fs=8.5, weight="bold", ha="center")
    hdim(ax, s.p(-RAD_Z, 0)[0], s.p(RAD_Z, 0)[0], v.p(0, RAD[3])[1] + 5.5, "100",
         yf=(s.p(0, RAD[3])[1], s.p(0, RAD[3])[1]))
    ball(ax, s.p(-3, 120), s.p(-48, 150), 3)
    ball(ax, s.p(6.5, 200), s.p(62, 230), 4)
    lead(ax, s.p(-19.5, -75), (s.p(0, -75)[0] + 15, s.p(0, -25)[1]),
         "толщина с\nкрепежом 33,4\n(блок 16 +\nкронштейн 10 +\nвинты и гайки)", fs=7, ha="left")
    lead(ax, s.p(-D.RSL, 340), (s.p(0, 0)[0] + 15, s.p(0, 330)[1]), "кант Ø7", fs=7)
    lead(ax, s.p(R0, 430), (s.p(0, 0)[0] + 15, s.p(0, 440)[1]), "лапа 3 мм", fs=7)
    # ---------------------------------------------------------------- состав
    tx0 = 298.0
    txt(ax, tx0, 271.5, "Состав (номера - позиции спецификации МГТУ.464656.101)", fs=8.5, weight="bold")
    rows = [["№", "Что", "Из чего", "Кол."],
            ["1", "Лапа правая (с выступом под трубку-балун)", "алюминий АМг3, фрезеровка из листа 6 мм, полотно 3 мм", "1"],
            ["2", "Лапа левая (с перемычкой под жилу кабеля)", "то же", "1"],
            ["3", "Корпус изолятора 490 × 40 × 13", "полиэтилен ПЭ-500 белый", "1"],
            ["4", "Крышка изолятора 490 × 40 × 3 (с выступами)", "полиэтилен ПЭ-500 белый", "1"],
            ["5", "Кант на кромку щели Ø7, длина 155", "полиэтилен ПЭ-500, пруток", "2"],
            ["6", "Трубка-балун Ø7,8/7,3 × 92 с прямым вырезом", "латунь Л63", "1"],
            ["7", "Кронштейн 265 × 70 × 10", "стеклотекстолит СТЭФ-1", "1"],
            ["8", "Обтекатель 726 × 637 × 100 (только для улицы)", "поликарбонат 2 мм", "1"],
            ["9", "Кабель RG-213 (РК 50-7-11), 1,5 м*", "покупной", "1"],
            ["10", "Вилка HN кабельная (на генератор)*", "покупная", "1"],
            ["11", "Сердечник ферритовый разъёмный*", "феррит, мат. 61", "3"],
            ["12-15", "Винты М4 (16), гайки М4 (16), шайбы (32)", "нейлон ПА66", "-"],
            ["16", "Хомут-стяжка 3,6 × 200", "нейлон", "2"],
            ["17", "Компаунд для стыков и камеры", "силикон Виксинт ПК-68 (Sylgard 184)", "0,05 кг"],
            ["18-19", "Припой ПОС-61, флюс ФКСп", "-", "-"]]
    yb = table(ax, tx0, 268.5, [10, 46, 44, 14], rows, fs=6.9, aligns=["center", "left", "left", "center"])
    yb = block(ax, tx0, yb - 1.5, ["* уточнить при заказе (длина кабеля, разъём генератора, тип феррита).",
                                   "Чертежи деталей: 1, 2 - МГТУ.741314.102 и -01; 3 - МГТУ.731146.103; 4 - МГТУ.741124.104; "
                                   "5 - МГТУ.715111.105; 6 - МГТУ.715141.106; 7 - МГТУ.741124.107; 8 - МГТУ.468584.108; "
                                   "сборочный чертёж - МГТУ.464656.101СБ.",
                                   "Масса в сборе без обтекателя ~ %s кг (лапа %s кг), обтекатель %s кг - по КД." %
                                   (fm(2.18, 1), fm(MASS["arm"], 2), fm(MASS["rad"], 1))], 114, fs=7.0, gap=0.6)
    items = ["Сверхширокополосная антенна Вивальди для излучения коротких импульсов до 12 кВ (на входе 50 Ом).",
             "Полоса 0,3-4,5 ГГц: КСВН не более 2,01 (средний 1,26), усиление на оси 3,1-12,0 дБи.",
             "Поле в воздухе при импульсе 12 кВ - не более 1,8 кВ/мм: запас не менее 2,1 к расчётной норме.",
             "Горло щели, корни лап у точки питания и конец кабеля - внутри блока полиэтилена; кромки щели на "
             "выходе из блока закрыты кантом.",
             "Кабель от генератора подходит сзади по оси и впаян в узел ввода внутри блока."]
    yb = block(ax, tx0, yb - 2.5, items, 114, fs=7.3, gap=0.7, num="-", title="Что это и что умеет (расчёт CST)", tfs=8.3)
    yb = block(ax, tx0, yb - 1.0, ["Все характеристики - расчёт CST. Образец не изготавливался: КСВН, диаграмма, "
                                   "импульс и пробой не измерялись, ВВ-испытаний не было."], 114, fs=7.3, color=HV)
    # легенда цветов
    txt(ax, tx0, yb - 3.0, "Цвета материалов", fs=8.3, weight="bold", va="top")
    yb = swatch_grid(ax, tx0, yb - 9.5, [(AL_F, AL_E, "алюминий АМг3"), (CU_F, CU_E, "латунь"),
                                         (PE_F, PE_E, "ПЭ-500: корпус"), (PE_LID, PE_E, "ПЭ-500: крышка"),
                                         (KANT_F, PE_E, "кант (ПЭ)"), (PC_F, PC_E, "поликарбонат", 0.35),
                                         (FER_F, "k", "феррит"), (CAB_F, "k", "кабель"),
                                         (STEF_F, STEF_E, "стеклотекстолит"),
                                         (NYL_F, NYL_E, "нейлон (крепёж)")], fs=7.0, colw=38.0)
    block(ax, tx0, yb - 1.0, ["Блок ПЭ на виде спереди показан полупрозрачным: внутри видны лапы, канты, трубка-балун и "
                              "кабель. Обтекатель - голубой штриховой контур (ставится только для улицы)."], 114, fs=7.0)
    results.append(("Лист 1", check(fig, ax, "лист 1")))
    return fig


# ================================================================================================ ЛИСТ 2
def screw_section(ax, w, x, z_bot=-TB, z_top=TB, L=25.0):
    """Нейлоновый винт М4 в разрезе (упрощённо): головка снизу, гайка сверху."""
    m = D.M4
    zb = z_bot - m["s"]
    parts = [rect(x - m["D"] / 2, zb, x + m["D"] / 2, z_bot),
             rect(x - m["dk"] / 2, zb - m["k"], x + m["dk"] / 2, zb),
             rect(x - m["d"] / 2, zb, x + m["d"] / 2, zb + L),
             rect(x - m["D"] / 2, z_top, x + m["D"] / 2, z_top + m["s"]),
             rect(x - m["S"] / 2, z_top + m["s"], x + m["S"] / 2, z_top + m["s"] + m["m"])]
    for pp in parts:
        fill(ax, w.pts(pp), NYL_F, ec=NYL_E, lw=0.5, z=9)


def sheet2(pdf, results):
    fig, ax = new_sheet(2, "Как устроено и как собрать: узел запитки, изолятор, канты")
    # ---------------------------------------------------------------- план узла запитки 1:1 (повёрнут: y вправо)
    k = 1.0
    ox, oy = 270.0, 222.0
    v = View(ox, oy, k, rot=True)
    ylo, yhi = -253.0, 33.0
    box = (-60.0, ylo, 60.0, yhi)
    clip = lambda poly: D.clip_poly(poly, *box)
    br = clip(D.bracket_outline())
    fill(ax, v.pts(br), STEF_F, ec=STEF_E, lw=0.6, z=1)
    fill(ax, v.pts(D.bracket_window()), "white", ec=STEF_E, lw=0.5, z=1.1)
    for s_ in (1, -1):
        fill(ax, v.pts(rect(s_ * 9 - 1, -232.5, s_ * 9 + 1, -227.5)), "white", ec=STEF_E, lw=0.4, z=1.2)
    fill(ax, v.pts(rect(-WB, -LBK, WB, yhi)), PE_F, ec=PE_E, lw=0.7, z=2)
    cav = clip(D.cavity_outline())
    fill(ax, v.pts(cav), PE_POCK, ec=PE_E, lw=0.4, z=2.2)
    fill(ax, v.pts(rect(-D.XCH, D.YCH0, D.XCH, D.YCH1)), CMP_F, ec=CMP_E, lw=0.5, z=2.3, alpha=0.55)
    fill(ax, v.pts(clip(ARM_R)), AL_F, ec=AL_E, lw=0.7, z=3)
    fill(ax, v.pts(clip(ARM_L)), AL_F, ec=AL_E, lw=0.7, z=3)
    for (x, y) in [(15.0, 20.0)] + D.HOLES_CAB:
        for s_ in (1, -1):
            ax.add_patch(Circle(v.p(s_ * x, y), D.D_HOLE / 2, fc="white", ec="k", lw=0.5, zorder=3.5))
    fill(ax, v.pts(rect(-RCAB, ylo, RCAB, D.TB_Y0)), CAB_F, ec="k", lw=0.5, z=3.2)
    fill(ax, v.pts(rect(-D.RD, D.TB_Y0, D.RD, -D.YJ)), DIEL_F, ec="#777777", lw=0.4, z=3.3)
    fill(ax, v.pts(tube_plan()), CU_F, ec=CU_E, lw=0.6, z=3.4)
    fill(ax, v.pts(rect(-RO_T - 0.5, D.TB_Y0, RO_T + 0.5, D.TB_Y0 + 8)), SOLD_F, ec="#555555", lw=0.5, z=3.5,
         hatch="xxxx")
    for xx in (-D.RI, D.RI):
        line(ax, v.pts([(xx, D.TB_Y0), (xx, -D.YJ)]), color=CU_E, lw=0.6, ls=(0, (3, 2)), z=3.6)
    for (ya, yb) in FERS:
        fill(ax, v.pts(rect(-RFER, ya, RFER, yb)), FER_F, ec="k", lw=0.5, z=3.6)
    fill(ax, v.pts(rect(-9.5, -231.8, 9.5, -228.2)), "#777777", ec="k", lw=0.4, z=3.7)
    axis_line(ax, v.p(0, ylo - 3), v.p(0, yhi + 3))
    wavy(ax, v.p(-32, yhi), v.p(32, yhi), amp=0.9, lw=0.8)
    wavy(ax, v.p(-37, ylo), v.p(37, ylo), amp=0.9, lw=0.8)
    ax.plot(*v.p(0, 0), "o", ms=2.4, color="k", zorder=8)
    txt(ax, v.p(0, 0)[0] + 1.2, v.p(0, 0)[1] + 2.4, "О", fs=7.5, z=8)
    txt(ax, 8.5, 272.0, "Узел запитки, вид сверху, крышка изолятора снята, 1:1", fs=8.5, weight="bold")
    # подписи прямо на деталях
    txt(ax, v.p(0, -214)[0], oy, "кабель RG-213", fs=6.8, color="white", ha="center", z=9)
    for (ya, yb) in FERS:
        txt(ax, v.p(0, (ya + yb) / 2)[0], oy, "феррит", fs=6.5, color="white", ha="center", z=9)
    txt(ax, v.p(0, -242)[0], v.p(-11.5, 0)[1], "<- от генератора", fs=6.8, ha="center", z=9, box=True)
    txt(ax, v.p(0, -75)[0], v.p(27.5, 0)[1], "кронштейн (стеклотекстолит)", fs=6.8, ha="center", z=9)
    txt(ax, v.p(0, -160)[0], v.p(15.8, 0)[1], "окно кронштейна под ферриты", fs=6.3, ha="center", z=9, box=True)
    txt(ax, v.p(0, -75)[0], v.p(12.5, 0)[1], "корпус изолятора (ПЭ)", fs=6.5, ha="center", z=9, box=True)
    txt(ax, v.p(0, 22)[0], v.p(-11, 0)[1], "лапа 2", fs=6.8, ha="center", z=9)
    txt(ax, v.p(0, 22)[0], v.p(11, 0)[1], "лапа 1", fs=6.8, ha="center", z=9)
    # выноски (сверху)
    yt1, yt2 = 268.5, 262.0
    lead(ax, v.p(-RO_T - 0.4, -91), (95, yt2), "оплётка кабеля пропаяна на пояске трубки (8 мм)", fs=7)
    lead(ax, v.p(-2.6, -32), (150, yt1), "трубка-балун (латунь) с прямым вырезом; в вырезе видна изоляция кабеля", fs=7)
    lead(ax, v.p(-0.6, -60), (172, yt2), "жила кабеля (внутри изоляции, пунктир)", fs=7)
    lead(ax, v.p(-7.5, -5.0), (232, yt2 - 0.1), "камера узла ввода -> компаунд", fs=7)
    # круг "А"
    ca = v.p(0, -2.5)
    ax.add_patch(Circle(ca, 11.5, fill=False, ec=HV, lw=0.9, zorder=9))
    txt(ax, ca[0] + 8.5, ca[1] + 11.0, "А", fs=10, weight="bold", color=HV)
    # размеры (снизу)
    ya1, ya2 = v.p(41, 0)[1], v.p(48, 0)[1]
    f0, f2 = FERS[-1][0], FERS[0][1]
    hdim(ax, v.p(0, f0)[0], v.p(0, f2)[0], ya1, "79 (3 феррита по 25, зазор 2)",
         yf=(v.p(RFER, 0)[1], v.p(RFER, 0)[1]), above=False)
    hdim(ax, v.p(0, f2)[0], v.p(0, -LBK)[0], ya1, "10", yf=(None, v.p(WB, 0)[1]), above=False, small=True)
    hdim(ax, v.p(0, -LBK)[0], v.p(0, 0)[0], ya1, "110", yf=(None, v.p(P["xa"], 0)[1]), above=False)
    hdim(ax, v.p(0, D.TB_Y0)[0], v.p(0, Y_CUT0)[0], ya2, fm(Y_CUT0 - D.TB_Y0),
         yf=(v.p(RO_T, 0)[1], v.p(RO_T, 0)[1]), above=False)
    hdim(ax, v.p(0, Y_CUT0)[0], v.p(0, D.TB_Y1)[0], ya2, "%s - вырез трубки (вся трубка 92)" % fm(D.TB_Y1 - Y_CUT0),
         yf=(None, v.p(RO_T, 0)[1]), above=False)
    # ---------------------------------------------------------------- узел А 4:1 (разрез по оси кабеля z = 0)
    kz = 4.0
    zb_ = (-10.5, -13.0, 10.5, 8.0)
    oxz, oyz = 362.0, 224.0
    g = View(oxz, oyz, kz, rot=True)
    clz = lambda poly: D.clip_poly(poly, *zb_)
    fill(ax, g.pts(rect(*zb_)), PE_F, ec="none", lw=0, z=1)
    fill(ax, g.pts(clz(D.cavity_outline())), CMP_F, ec=CMP_E, lw=0.4, z=1.5)
    fill(ax, g.pts(clz(D.arm_outline("00", 0.2))), AL_F, ec=AL_E, lw=0.7, z=3)
    fill(ax, g.pts(clz(mirror(D.arm_outline("01", 0.2)))), AL_F, ec=AL_E, lw=0.7, z=3)
    fill(ax, g.pts(rect(-D.RD, zb_[1], D.RD, -D.YJ)), DIEL_F, ec="#666666", lw=0.5, z=3.2)
    fill(ax, g.pts(rect(-D.RI, zb_[1], D.RI, -D.YJ)), CU_F, ec=CU_E, lw=0.6, z=3.3)
    fill(ax, g.pts(rect(RI_T, zb_[1], RO_T, -D.YJ)), CU_F, ec=CU_E, lw=0.6, z=3.3)
    fill(ax, g.pts([(-0.5, -3.0), (D.RI, -3.0), (-0.5, -1.6)]), SOLD_F, ec="#555555", lw=0.4, z=3.4)
    fill(ax, g.pts([(RO_T, -3.0), (RO_T + 1.0, -3.0), (RO_T, -4.0)]), SOLD_F, ec="#555555", lw=0.4, z=3.4)
    fill(ax, g.pts([(RI_T, -3.0), (2.95, -3.0), (RI_T, -3.7)]), SOLD_F, ec="#555555", lw=0.4, z=3.4)
    bx = g.pts(rect(*zb_))
    for i in range(4):
        wavy(ax, bx[i], bx[(i + 1) % 4], amp=0.6, lw=0.6, z=5)
    axis_line(ax, g.p(0, zb_[1] - 1.5), g.p(0, zb_[3] + 1.5))
    txt(ax, 307.0, 272.0, "Узел А (горло), 4:1 - разрез по оси кабеля", fs=8.5, weight="bold", color=HV)
    vdim(ax, g.p(XE, 0)[1], g.p(-XE, 0)[1], g.p(0, 6.0)[0], "3,0", xf=(None, None), left=False, small=True)
    marks = [("а", (0.0, -9.0)), ("б", (3.78, -9.5)), ("в", (-2.6, -11.5)), ("г", (-6.0, -5.0)),
             ("д", (-0.4, -2.2)), ("е", (8.5, 2.0)), ("ж", (-8.6, -11.5))]
    for m, (mx, my) in marks:
        c = g.p(mx, my)
        ax.add_patch(Circle(c, 2.2, fc="white", ec=HV, lw=0.6, zorder=10))
        txt(ax, c[0], c[1] - 0.1, m, fs=7, ha="center", color=HV, z=11, weight="bold")
    leg = ["а - жила кабеля (медь); торец пропаян в монолит и скруглён R ≥ 1",
           "б - стенка трубки-балуна (латунь): полоса трубки припаяна к выступу лапы 1",
           "в - изоляция кабеля (полиэтилен)",
           "г - камера узла ввода 20 × 13 × 10 и зазоры - заливаются компаундом",
           "д - пайка жилы к перемычке лапы 2: галтель гладкая, R ≥ 1, без острий",
           "е - шины лап Ø6 (R3); зазор между шинами у питания 3,0 ± 0,1",
           "ж - корпус изолятора (ПЭ-500)"]
    block(ax, 307.0, 178.5, leg, 106, fs=6.9, gap=0.3, hang=True)
    # ---------------------------------------------------------------- разрез по горлу (y = 80) 2:1
    k2 = 2.0
    y1 = 80.0
    w1 = View(72.0, 126.0, k2)
    xv = 28.0
    fill(ax, w1.pts(D.body_section(y1)), PE_F, ec=PE_E, lw=0.7, z=2)
    fill(ax, w1.pts(D.lid_section(y1)), PE_LID, ec=PE_E, lw=0.7, z=2.1)
    for sgn in (1, -1):
        lp, _ = D.arm_section(y1, xv)
        lp = np.column_stack([sgn * lp[:, 0], lp[:, 1]])
        fill(ax, w1.pts(lp), AL_F, ec=AL_E, lw=0.7, z=3)
        wavy(ax, w1.p(sgn * xv, -R0 - 0.6), w1.p(sgn * xv, R0 + 0.6), amp=0.5, waves=1, z=4)
        screw_section(ax, w1, sgn * 15.0)
    axis_line(ax, w1.p(0, -11.9), w1.p(0, 18))
    xt80 = float(D.xs(y1)) - D.CL                    # язык корпуса между шинами
    line(ax, w1.pts([(-xt80, D.ZJ), (xt80, D.ZJ)]), color=HV, lw=1.2, z=8)
    txt(ax, 8.5, 163.0, "Разрез блока по горлу (y = 80), 2:1", fs=8.5, weight="bold")
    gap80 = 2 * float(D.xs(y1))
    xb80 = float(D.xs(y1)) + RB                       # центр шины
    lab1 = [((18.5, 12.0), "нейлоновый винт М4 с гайкой и шайбами (16 шт.)"),
            ((10.0, 7.0), "крышка изолятора (ПЭ), 3 мм, с выступами"),
            ((xt80 * 0.5, D.ZJ), "стык корпус/крышка (красное) на z = 5 - выше шин, на компаунде"),
            ((xb80 + 2.0, 2.3), "шина лапы Ø6 (R3) - кромка щели скруглена"),
            ((25.0, R0), "полотно лапы 3 мм (АМг3), уходит за блок"),
            ((0.6, -0.5), "между шинами - ПЭ корпуса (щель %s мм на y = 80, у питания 3,0)" % fm(gap80)),
            ((10.0, -6.0), "корпус изолятора (ПЭ), 13 мм; лапы лежат в его гнёздах")]
    for i, (tp, s) in enumerate(lab1):
        lead(ax, w1.p(*tp), (140, 159 - 6.6 * i), s, fs=7)
    # ---------------------------------------------------------------- разрез по щели вне блока (y = 300) 2:1
    y2 = 300.0
    xv2 = 37.0
    w2 = View(85.0, 72.0, k2)
    fill(ax, w2.pts(D.body_section(y2)), PE_F, ec=PE_E, lw=0.7, z=2)
    fill(ax, w2.pts(D.lid_section(y2)), PE_LID, ec=PE_E, lw=0.7, z=2.1)
    for sgn in (1, -1):
        lp, _ = D.arm_section(y2, xv2)
        fill(ax, w2.pts(np.column_stack([sgn * lp[:, 0], lp[:, 1]])), AL_F, ec=AL_E, lw=0.7, z=3)
        kp = D.kant_section(y2)
        fill(ax, w2.pts(np.column_stack([sgn * kp[:, 0], kp[:, 1]])), KANT_F, ec=PE_E, lw=0.7, z=3.5)
        wavy(ax, w2.p(sgn * xv2, -R0 - 0.6), w2.p(sgn * xv2, R0 + 0.6), amp=0.5, waves=1, z=4)
    axis_line(ax, w2.p(0, -11), w2.p(0, 11))
    txt(ax, 8.5, 99.3, "Разрез по щели за блоком (y = 300), 2:1", fs=8.5, weight="bold")
    xk = float(D.xs(y2)) + R0
    lead(ax, w2.p(-10, 7.0), (60, 94.5), "язык блока ПЭ (корпус + крышка) между кромками, до y = 380", fs=7)
    lab2 = [((xk + D.RSL * 0.55, D.RSL * 0.83), "кант ПЭ Ø7 надет на кромку щели (y = 245...380)"),
            ((36.0, R0), "полотно лапы 3 мм; кромка R1,5 - внутри канта"),
            ((24.0, -5.0), "воздух: кант закрывает кромку, поле у неё ниже нормы")]
    for i, (tp, s) in enumerate(lab2):
        lead(ax, w2.p(*tp), (172, 86 - 9.0 * i), s, fs=7)
    # ---------------------------------------------------------------- порядок сборки
    steps = ["Проверить детали: кромки щели - полный радиус, без заусенцев и забоин (шаблон, лупа 4×); "
             "ПЭ без пор и трещин (на просвет). Поясок и торец трубки облудить ПОС-61.",
             "Надеть трубку-балун на изоляцию кабеля, оплётку распустить и пропаять на пояске 8 мм. Торец жилы "
             "пропаять в монолит и скруглить R ≥ 1.",
             "Уложить лапы в гнёзда корпуса: зазор между шинами 3,0 ± 0,1 (y = 0...100), несимметрия кромок ≤ 0,2, "
             "лапы в одной плоскости (отклонение ≤ 1 мм). Кабель с трубкой - в паз корпуса.",
             "Пайка ПОС-61, флюс ФКСп, с теплоотводом: полоса трубки - к выступу лапы 1, жила - к перемычке лапы 2. "
             "Галтели гладкие R ≥ 1, без острий, проволочек и шариков припоя; отмыть спиртом.",
             "Гнёзда, пазы, выступы крышки, канты, трубку и кабель в пазу покрыть компаундом; надеть канты на кромки "
             "(y = 245...380, торцы - в гнезде корпуса и вровень с торцом блока); поставить крышку и кронштейн и "
             "собрать на винтах с выдавливанием излишка компаунда.",
             "Нейлоновые винты М4 (12 шт. М4×25 и 4 шт. М4×35 через кронштейн) затянуть 0,4...0,5 Н·м от середины "
             "блока к краям. Точка фиксации - отверстия y = 20 в лапах и y = -55 в кронштейне (остальные - пазы).",
             "Вакуумировать (≤ 1 кПа, 15 мин), залить камеру узла ввода компаундом через 2 отверстия Ø3 в крышке "
             "под вакуумом, выдержать до отверждения. Воздух в стыках и в камере не допускается.",
             "3 феррита - на кабель в окне кронштейна: первый в 10 мм от торца блока, между ними 2 мм; кабель - "
             "к кронштейну хомутами.",
             "Проверить: изоляция между лапами (мегаомметр 2500 В) ≥ 10 ГОм; КСВН на ВАЦ ≤ 2,0 в 0,3...4,5 ГГц; "
             "ВВ-прогон ступенями до 24 кВ, ≥ 1000 импульсов на ступень, без пробоев и перекрытий."]
    block(ax, 300.0, 140.0, steps, 112, fs=7.0, gap=0.9, num="1.", title="Порядок сборки (кратко, по ТТ СБ)", tfs=8.5)
    block(ax, 8.5, 50.0, [
        "Импульс от генератора идёт по коаксиальному кабелю 50 Ом. В трубке-балуне оплётка постепенно «срезается» "
        "косым прямым вырезом (окно в трубке 68,8 мм; в отчёте - «вырез 80 мм», это длина плоскости среза в "
        "модели): несимметричный кабель плавно переходит в симметричную щель между лапами. "
        "Жила подключена к лапе 2 (через перемычку), оплётка через полосу трубки - к лапе 1 (через выступ).",
        "Три феррита на кабеле за блоком гасят ток по наружной стороне оплётки на частотах ниже ~1 ГГц, чтобы кабель "
        "не излучал. Блок ПЭ снижает сопротивление горла до 50-60 Ом и убирает воздух у точки питания. Щель плавно "
        "расширяется к раскрыву и излучает импульс вдоль оси +y."], 285, fs=7.3, gap=1.0,
        title="Как это работает (простыми словами)", tfs=8.5)
    swatch_legend(ax, 10, 21.5, [(AL_F, AL_E, "алюминий АМг3"), (CU_F, CU_E, "латунь / медь"),
                                 (PE_F, PE_E, "ПЭ корпус"), (PE_LID, PE_E, "ПЭ крышка"), (KANT_F, PE_E, "кант ПЭ"),
                                 (CMP_F, CMP_E, "компаунд"), (DIEL_F, "#777777", "изоляция кабеля"),
                                 (SOLD_F, "#555555", "припой"), (FER_F, "k", "феррит"), (STEF_F, STEF_E, "стеклотекстолит"),
                                 (NYL_F, NYL_E, "нейлон")], fs=6.8)
    results.append(("Лист 2", check(fig, ax, "лист 2")))
    return fig


# ================================================================================================ ЛИСТ 3
def zone140():
    """Нижняя граница зоны "ближе 140 мм к лапам" (для y < 0)."""
    pts = np.vstack([ARM_R, ARM_L])
    xx = np.linspace(-330, 330, 331)
    yy = []
    for x in xx:
        d = np.abs(pts[:, 0] - x)
        m = d < 140
        yy.append(float(np.min(pts[m, 1] - np.sqrt(140 ** 2 - d[m] ** 2))) if m.any() else np.nan)
    return xx, np.array(yy)


def sheet3(pdf, results):
    fig, ax = new_sheet(3, "Где высокое напряжение и что важно")
    k = 0.27
    ox, oy = 96.0, 137.0
    v = View(ox, oy, k)
    # зона "без металла"
    xx, yy = zone140()
    ok = ~np.isnan(yy)
    zx, zy = xx[ok], np.maximum(yy[ok], -330)
    poly = np.vstack([np.column_stack([zx, zy]), [(zx[-1], TOP[1]), (zx[0], TOP[1])]])
    fill(ax, v.pts(poly), HV, ec="none", lw=0, z=0.4, alpha=0.06)
    line(ax, v.pts(np.column_stack([zx, zy])), color=HV, lw=0.8, ls=(0, (5, 2)), z=0.6)
    draw_front(ax, v, radome=False)
    ycab = -330.0
    fill(ax, v.pts(rect(-RCAB, ycab, RCAB, D.TB_Y0)), CAB_F, ec="k", lw=0.4, z=2.4)
    fill(ax, v.pts(tube_plan()), CU_F, ec=CU_E, lw=0.4, z=2.5)
    for (ya, yb) in FERS:
        fill(ax, v.pts(rect(-RFER, ya, RFER, yb)), FER_F, ec="k", lw=0.4, z=3)
    wavy(ax, v.p(-RCAB - 2, ycab), v.p(RCAB + 2, ycab), amp=0.6, waves=1, lw=0.7)
    fill(ax, v.pts(rect(-WB, -LBK, WB, LB)), PE_LID, ec=PE_E, lw=0.7, z=4.0, alpha=0.72)
    # "горячие" области (красный ореол)
    yy_ = np.linspace(0, 100, 40)
    gl = np.vstack([np.column_stack([-D.xs(yy_) - 3, yy_]), np.column_stack([D.xs(yy_[::-1]) + 3, yy_[::-1]])])
    fill(ax, v.pts(gl), HV, ec="none", lw=0, z=4.2, alpha=0.45)
    for (cx_, cy_, r_) in [(0, -2, 10), (21, 278, 9), (-21, 278, 9), (D.xs(380) + 1.5, 380, 8), (-D.xs(380) - 1.5, 380, 8)]:
        ax.add_patch(Circle(v.p(cx_, cy_), r_ * k + 1.2, fc=to_rgba(HV, 0.35), ec="none", zorder=4.3))
    hot = [(1, (0, 50), (-120, 120)), (2, (0, -3), (-105, 30)), (3, (21, 278), (110, 250)),
           (4, (D.xs(380) + 2, 380), (140, 410)), (5, (8, 160), (95, 190)), (6, (0, -95), (60, -60))]
    for n, tip, c in hot:
        ball(ax, v.p(*tip), v.p(*c), n, color=HV)
    ax.add_patch(Rectangle(v.p(-28, -297), 56 * k, 37 * k, fc="none", ec=OK_C, lw=1.0, zorder=5))  # отв. ±20; -270/-290, Ø6,6
    lead(ax, v.p(-28, -280), (v.p(-25, 0)[0] - 3, v.p(0, -280)[1] - 9),
         "крепить к мачте только здесь\n(4 отв. Ø6,6 в кронштейне)", fs=7, ha="right", color=OK_C)
    block(ax, 10, v.p(0, -205)[1], ["Красная штриховая линия и розовая зона: ближе 140 мм к лапам - никакого "
                                    "металла и заземлённых конструкций (вокруг лап - везде, на схеме показан низ). "
                                    "Кронштейн - стеклотекстолит, крепёж у антенны - нейлон."], 66, fs=7.0, color=HV)
    txt(ax, 10, 272.0, "Схема: опасные места (красное), вид спереди, ~1:%s" % fm(1 / k, 1), fs=8.5, weight="bold")
    axis_line(ax, v.p(0, -340), v.p(0, 485))
    # ---------------------------------------------------------------- список опасных мест
    xA, wA = 190.0, 108.0
    hot_txt = ["Горло щели (y = 0...100): самое сильное поле, но внутри твёрдого ПЭ - около 4,2 кВ/мм "
               "при норме ≤ 15. Воздуха в горле нет.",
               "Узел ввода: пайки жилы и трубки к лапам. Острые углы дали бы 40-46 кВ/мм при 24 кВ, поэтому - "
               "скругления R ≥ 1 и камера, залитая компаундом.",
               "Выход кромки щели из блока (y ≈ 274-282) - тройная точка металл-ПЭ-воздух. Без канта в воздухе "
               "3,3-3,8 кВ/мм (запаса нет); с кантом: в канте 2,3, в воздухе ≤ 1,8.",
               "Конец канта (y = 380): воздух около 0,9 кВ/мм.",
               "Стык корпус/крышка по всей длине блока. Посередине (z = 0) было бы 27-39 кВ/мм вдоль стыка "
               "при 24 кВ; при z = 4,5 - не более 3,2, при z = 5,5 - не более 2,3. Стык сделан на z = 5.",
               "Кабель и трубка в блоке: торец оболочки и паз - на компаунде, без воздушных карманов. Снаружи "
               "блока - кабель RG-213: поле на жиле при 12 кВ ~9 кВ/мм (до 12 с отражением), запас ПЭ кабеля кратный."]
    yb = block(ax, xA, 270.0, hot_txt, wA, fs=7.3, gap=1.3, num="1.", title="Опасные места (номера на схеме)", tfs=8.5,
               color="k")
    yb = block(ax, xA, yb - 2.0, ["У прототипа статьи (Pantoja) пробой при 12,4 кВ: голый воздушный зазор 2 мм, "
                                  "путь по поверхности PLA 5 мм, острая кромка листа. В G8 горло в ПЭ, путь по "
                                  "поверхности ≥ 45-50 мм, кромки скруглены, тройные точки под кантом и компаундом."],
               wA, fs=7.3, title="Почему так сделано", tfs=8.5)
    # ---------------------------------------------------------------- обязательные правила
    xB, wB = 304.0, 110.0
    rules = ["Изолятор - только ПЭ-500 (PE-HMW) натуральный белый, первичный, без наполнителей, с сертификатом. "
             "Нельзя: чёрный (сажа проводит), вторичный, вспененный. Поры, включения, трещины не допускаются.",
             "Кромки щели - полный радиус (R1,5 на листе, R3 на шинах), Ra 1,6, без рисок, заусенцев и забоин; "
             "остальные кромки притупить.",
             "Кромки выреза трубки и торцы - скруглить R0,1...0,2 и заполировать; наплывы и заусенцы не допускаются.",
             "Все стыки ПЭ - на компаунде с вакуумированием; сухой прижим нельзя (воздушные микрозазоры "
             "разряжаются); воздух в стыках и камере не допускается.",
             "Канты обязательны: без них поле у выхода кромки из блока на пределе нормы.",
             "Анодирование и порошковая краска изоляцией не являются; крепёж у антенны - только нейлон.",
             "Металл крепления и заземлённые конструкции - не ближе 140 мм от лап; металл - только в "
             "плоскости симметрии позади точки питания.",
             "Разъёма на антенне нет - кабель впаян. На генераторе - штатный ВВ-разъём или HN; SMA нельзя, N - "
             "только до ~7 кВ (при импульсе < 1 нс).",
             "Приёмка после сборки (ТТ СБ): мегаомметр 2500 В между лапами ≥ 10 ГОм; ВВ-прогон ступенями до "
             "24 кВ, ≥ 1000 импульсов на ступень, без пробоев и перекрытий, с контролем формы импульса."]
    yb2 = block(ax, xB, 270.0, rules, wB, fs=7.3, gap=1.2, num="1.", title="Обязательно при изготовлении и сборке",
                tfs=8.5)
    # ---------------------------------------------------------------- таблица поля
    ytab = min(yb, yb2) - 4.0
    txt(ax, xA, ytab, "Поле при импульсе 12 кВ на входе 50 Ом, кВ/мм (импульсный расчёт CST, вариант G6 = G8 у горла)",
        fs=7.8, weight="bold", va="top")
    rows = [["Место", "двуполярный\n0,25 нс", "однополярный\n0,25 нс", "двойная эксп.\n0,1/2,5 нс", "прямоуг.\n1 нс",
             "Норма"],
            ["Горловина (в ПЭ)", "4,16", "4,07", "4,01", "3,96", "≤ 15"],
            ["Кромка у выхода из блока (в канте)", "2,28", "1,74", "1,52", "1,80", "≤ 15 (в ПЭ)"],
            ["Воздух у блока и канта, худшая точка", "1,77", "1,29", "1,17", "1,41", "≤ 4 (≤ 0,3 нс) / ≤ 3"],
            ["Воздух за концом канта", "0,93", "0,67", "0,58", "0,81", "≤ 4 / ≤ 3"]]
    yt = table(ax, xA, ytab - 4.5, [62, 22, 24, 24, 18, 34], rows, fs=6.9,
               aligns=["left", "center", "center", "center", "center", "center"])
    yt = block(ax, xA, yt - 1.5, ["Запас к расчётной норме воздуха - не менее 2,1 для всех форм импульса (сама норма "
                                  "взята с запасом ~2 к пробою). Это расчёт: испытаний не было."], 184, fs=7.3, color=HV)
    # рисунок поля в сечении горла (из отчёта, рис. 7)
    img = mpimg.imread(str(ROOT / "report" / "pics_throat_field.png"))
    img = img[8:828, 180:1200]                     # без белого поля слева (крупнее подписи осей)
    ih, iw = img.shape[:2]
    ph_av = yt - 3.0 - 17.0                        # место до нижней строки листа
    pw = min(150.0, ph_av * iw / ih)
    ph = pw * ih / iw
    py0 = yt - 3.0 - ph
    ai = axes_mm(fig, xA, py0, pw, ph)
    ai.imshow(img)
    ai.axis("off")
    block(ax, xA + pw + 4, py0 + ph - 1, [
        "Для наглядности - поле в сечении горла (2D-электростатика, рис. 7 отчёта):",
        "сверху - прототип статьи: зазор 2 мм, полоса PLA 2 × 6 мм, 12,4 кВ (у авторов - пробой); сильное поле "
        "у кромок PLA выходит в воздух;",
        "снизу - горло в блоке изолятора (предварительный вариант 40 × 13 мм, εr 2,6, зазор 2 мм, 12 кВ): "
        "сильное поле только внутри твёрдого диэлектрика между лапами.",
        "В G8 блок 40 × 16 мм, зазор 3 мм, шины R3."], 414 - (xA + pw + 4), fs=7.0, gap=0.8)
    results.append(("Лист 3", check(fig, ax, "лист 3")))
    return fig


# ================================================================================================ ЛИСТ 4
def vswr_db(db):
    g = 10 ** (np.asarray(db) / 20)
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def sheet4(pdf, results):
    fig, ax = new_sheet(4, "Характеристики (расчёт CST; образец не изготавливался)",
                        foot=r"Источники: выверенный технический отчёт (report\Технический_отчёт_Вивальди_12кВ_сравнение.docx), "
                             r"расчёт CST runs\G8_fillet и R2_radome2; кривые прототипа - журнальная версия статьи Pantoja "
                             r"(Electronics 2026), рис. 16.")
    z = np.load(ROOT / "runs" / "G8_fillet" / "res.npz")
    f8 = z["f"]
    g8 = np.abs(z["s50"])
    v8 = (1 + g8) / (1 - np.minimum(g8, 0.9999))
    jm = np.loadtxt(DATA / "pub16_meas.csv", delimiter=",", comments="#")
    js = np.loadtxt(DATA / "pub16_sim.csv", delimiter=",", comments="#")
    m8 = json.load(open(ROOT / "runs" / "G8_fillet" / "metrics.json", encoding="utf-8"))
    mr2 = json.load(open(ROOT / "runs" / "R2_radome2" / "metrics.json", encoding="utf-8"))
    FF = [0.3, 0.4, 0.5, 0.65, 0.8, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5]
    G8 = [m8["G0"]["%g" % f] for f in FF]
    GR2 = [mr2["G0"]["%g" % f] for f in FF]
    # ---------------------------------------------------------------- КСВН
    a1 = axes_mm(fig, 24, 152, 250, 112)
    a1.axvspan(0.3, 4.5, color="#2ca02c", alpha=0.06, lw=0)
    a1.plot(js[:, 0], vswr_db(js[:, 1]), "--", color="0.45", lw=1.0, label="прототип статьи: расчёт авторов (HFSS), рис. 16")
    a1.plot(jm[:, 0], vswr_db(jm[:, 1]), "-", color="k", lw=1.3, label="прототип статьи: ИЗМЕРЕНИЕ, рис. 16 журнальной версии")
    a1.plot(f8, v8, "-", color=HV, lw=2.4, label="G8: расчёт CST с кабелем RG-213, балуном и ферритами")
    a1.axhline(2.0, color=HV, ls=":", lw=0.9)
    a1.axhline(1.5, color=OK_C, ls=":", lw=0.9)
    a1.set_xlim(0.2, 5.0)
    a1.set_ylim(1.0, 4.0)
    a1.xaxis.set_major_locator(MultipleLocator(0.5))
    a1.yaxis.set_major_locator(MultipleLocator(0.5))
    a1.set_xlabel("Частота, ГГц", fontsize=9)
    a1.set_ylabel("КСВН (к 50 Ом)", fontsize=9)
    a1.tick_params(labelsize=8.5)
    a1.grid(alpha=0.3)
    a1.legend(loc="upper left", fontsize=8, framealpha=0.95)
    a1.text(4.47, 3.93, "<- рабочая\nполоса\n0,3-4,5 ГГц", fontsize=7.5, color="#2c7a2c", ha="left", va="top")
    a1.text(4.97, 2.03, "КСВН 2", fontsize=7.5, color=HV, va="bottom", ha="right")
    a1.text(4.97, 1.53, "КСВН 1,5", fontsize=7.5, color=OK_C, va="bottom", ha="right")
    commas(a1)
    txt(ax, 24, 270.5, "КСВН на входе 50 Ом", fs=9, weight="bold")
    # ---------------------------------------------------------------- усиление
    a2 = axes_mm(fig, 24, 32, 250, 98)
    a2.plot(FF, G8, "o-", color=HV, lw=2.0, ms=5, label="G8 без обтекателя (на оси)")
    a2.plot(FF, GR2, "s--", color=PC_E, lw=1.2, ms=4, label="G8 в обтекателе ПК 2 мм, зазор 40 мм (на оси)")
    special = {0.4: (7, -5, "left", "top"), 0.5: (7, -5, "left", "top")}   # у крутого участка - справа снизу
    for f, gv, gr in zip(FF, G8, GR2):
        up = gv >= gr + 0.3
        dx, dy, ha, va = special.get(f, (0, 7 if up else -9, "center", "bottom" if up else "top"))
        a2.annotate(fm(gv), (f, gv), xytext=(dx, dy), textcoords="offset points", ha=ha,
                    va=va, fontsize=7.5, color=HV, weight="bold")
    a2.set_xlim(0.2, 4.7)
    a2.set_ylim(0, 14)
    a2.xaxis.set_major_locator(MultipleLocator(0.5))
    a2.set_xlabel("Частота, ГГц", fontsize=9)
    a2.set_ylabel("Реализованное усиление на оси, дБи", fontsize=9)
    a2.tick_params(labelsize=8.5)
    a2.grid(alpha=0.3)
    a2.legend(loc="lower right", fontsize=8, framealpha=0.95)
    commas(a2)
    txt(ax, 24, 136.5, "Усиление на оси излучения", fs=9, weight="bold")
    # ---------------------------------------------------------------- цифры
    xR, wR = 286.0, 127.0
    yb = block(ax, xR, 271.0, [
        "G8 (расчёт): КСВН ≤ 2,01 во всей полосе 0,3-4,5 ГГц (единственный выброс 2,01 на 0,39 ГГц), средний 1,26; "
        "КСВН ≤ 1,5 на 93 % полосы.",
        "Прототип статьи, измерение (журнальная версия, рис. 16): в 0,61-3,44 ГГц КСВН до 2,26, средний 1,47, "
        "≤ 1,5 на 54 % полосы; выше 3,44 ГГц - до 3,5-4,3.",
        "В той же полосе 0,61-3,44 ГГц у G8 средний 1,24. Но расчёт авторов (HFSS) даёт там 1,29: расчёт против "
        "расчёта выигрыш G8 мал. Заметный выигрыш (полоса шире, выше 3,44 ГГц нет выбросов, ≤ 1,31) - это расчёт "
        "G8 против измерения прототипа; нужно подтвердить измерением G8.",
        "Нижний край задан размером раскрыва (642 × 480 мм по углам контура, как у прототипа; после скругления "
        "углов лапы 632,9 × 472,4): на 0,36-0,41 ГГц КСВН около 2."],
        wR, fs=7.4, gap=1.3, num="-", title="КСВН - коротко", tfs=8.5)
    txt(ax, xR, yb - 2.5, "G8 и прототип статьи (Pantoja) - по сводке отчёта", fs=8.5, weight="bold", va="top")
    rows = [["Что", "G8", "Прототип"],
            ["Полоса", "0,3-4,5 ГГц при КСВН ≤ 2,01 (расчёт)", "0,61-3,44 ГГц по -10 дБ (измерение)"],
            ["Пробой", "запас ≥ 2 к норме при 12 кВ (расчёт)", "пробой при 12,4 кВ (эксперимент)"],
            ["Импульс", "rE/V 2,35; SR 1,09-1,19", "rE/V ~1,9; SR 1,04-1,09 (расчёт)"],
            ["F/B на 3-4,5 ГГц", "12,7-13,7 дБ - хуже", "25-28 дБ (модель)"],
            ["Масса", "~1,4 кг лапы + блок (в сборе ~2,2)", "< 0,6 кг"],
            ["Изготовление", "сложнее: фрезеровка, ПЭ, вакуум", "проще: резка панели, 3D-печать"],
            ["Подтверждено", "только расчёт", "изготовлен, измерен, испытан"]]
    table(ax, xR, yb - 7.5, [27, 50, 50], rows, fs=6.8, aligns=["left", "left", "left"], bold_first_col=True)
    yb = block(ax, xR, 136.0, [
        "Усиление на оси 3,1-12,0 дБи (0,3-4,5 ГГц), КПД излучения 0,91-1,0.",
        "Кант Ø7 на кромках щели (нужен для пробоя) стоит 0,6-0,8 дБ усиления на 3-4,5 ГГц - уже учтено.",
        "Обратное излучение на 3-4,5 ГГц: F/B (отношение «вперёд/назад») 12,7-13,7 дБ, у модели прототипа "
        "25-28 - хуже.",
        "На 1,5 ГГц максимум луча отклонён на 12° (7,1 дБи на оси, 8,6 в максимуме).",
        "Обтекатель ПК 2 мм: КСВН ≤ 1,98; на 4,5 ГГц усиление ниже на 1,3 дБ. Для помещения - без обтекателя."],
        wR, fs=7.4, gap=1.3, num="-", title="Усиление и диаграмма", tfs=8.5)
    yb = block(ax, xR, yb - 2.0, [
        "Импульс статьи (фронт 110 пс), пик 12 кВ на входе: rE/V = 2,35 на оси (пиковое поле, приведённое к 1 м, "
        "делённое на напряжение на входе; у авторов по расчёту ~1,9), верность формы 0,97 (1 - полное совпадение с идеальной формой).",
        "Растяжение импульса SR (1 - без растяжения): у G8 1,09 на оси и 1,10-1,19 под 15-30°; у авторов по "
        "расчёту 1,04-1,09: у G8 импульс растянут сильнее на 5-12 %."],
        wR, fs=7.4, gap=1.3, num="-", title="Излучённый импульс", tfs=8.5)
    yb = block(ax, xR, yb - 2.0, [
        "Все цифры G8 - расчёт CST (модель с кабелем, балуном, ферритами). Измерений G8 нет, ВВ-испытаний не было. "
        "Нужны: КСВН на ВАЦ, синфазный импеданс ферритов, ДН, излучённый импульс, прогон до 24 кВ."],
        wR, fs=7.4, color=HV, title="Важно", tfs=8.5)
    results.append(("Лист 4", check(fig, ax, "лист 4")))
    return fig


# ================================================================================================ main
SHEETS = [("Лист_1_Общий_вид_и_состав", sheet1), ("Лист_2_Устройство_и_сборка", sheet2),
          ("Лист_3_Высокое_напряжение", sheet3), ("Лист_4_Характеристики", sheet4)]


def main():
    OUT.mkdir(exist_ok=True)
    want = sys.argv[1:]
    results = []
    pdf_path = OUT / (PDF_NAME if not want else "_preview.pdf")
    with PdfPages(pdf_path) as pdf:
        for i, (name, fn) in enumerate(SHEETS, 1):
            if want and str(i) not in want:
                continue
            fig = fn(pdf, results)
            fig.savefig(OUT / (name + ".png"), dpi=DPI)
            pdf.savefig(fig)
            plt.close(fig)
            print("записан", name)
        d = pdf.infodict()
        d["Title"] = "Антенна Вивальди 12 кВ (G8) - простой чертёж-пояснение"
        d["Subject"] = "Не ГОСТ; геометрия по КД МГТУ.464656.101"
    for n, b in results:
        print("%-8s замечаний проверки: %d" % (n, b))
    prev = OUT / "_preview.pdf"
    if not want and prev.exists():
        prev.unlink()


if __name__ == "__main__":
    main()
