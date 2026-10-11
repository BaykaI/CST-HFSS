# -*- coding: utf-8 -*-
"""Чертежи патча с U-щелями: PDF (листы) + PNG каждого листа в review/ + DXF по деталям.
Вызывается из make_package.py: make_drawings(out_dir, name, P, X, G, review_dir)."""
import math
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

CU, CUB, FR4, FR4B, PIN, NYL = "#c8792e", "#3b73c4", "#e3edd3", "#d3e4c0", "#b08d2a", "#f2efe0"
RED = "#c0392b"
TITLE = "Патч-антенна 5,0-6,0 ГГц, две U-щели, FR4 KB-6160 (2 платы 1,0 мм + воздух 3,0 мм)"


def mm(v, n=2):
    s = ("%." + str(n) + "f") % v
    if s.startswith("-0") and float(s) == 0:
        s = s[1:]
    return s.replace(".", ",")


def frame(fig, title, sheet, nsh):
    fig.text(0.02, 0.975, TITLE, fontsize=9, va="top")
    fig.text(0.5, 0.945, title, fontsize=12, ha="center", va="top", weight="bold")
    fig.text(0.98, 0.975, "Лист %d из %d" % (sheet, nsh), fontsize=9, ha="right", va="top")
    fig.add_artist(Rectangle((0.008, 0.006), 0.984, 0.988, transform=fig.transFigure, fill=False, lw=0.8, ec="k"))
    fig.text(0.02, 0.014, "Размеры в мм. На видах начало координат - центр платы (x вправо, y вверх; SMA внизу), вид сверху. "
                          "В Gerber/Excellon/DXF начало - левый нижний угол: X = x + 17,5; Y = y + 17,5.", fontsize=7)


def hdim(ax, x1, y1, x2, y2, ylev, text, fs=7.5, pad=0.35, tpos=0.5, ha="center", ext=True):
    ax.annotate("", (x1, ylev), (x2, ylev), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
    if ext:
        ax.plot([x1, x1], [y1, ylev], "k-", lw=0.35); ax.plot([x2, x2], [y2, ylev], "k-", lw=0.35)
    up = ylev >= max(y1, y2)
    ax.text(x1 + (x2 - x1) * tpos, ylev + (pad if up else -pad), text, ha=ha, va="bottom" if up else "top", fontsize=fs)


def vdim(ax, x1, y1, x2, y2, xlev, text, fs=7.5, pad=0.35, tpos=0.5, ext=True):
    ax.annotate("", (xlev, y1), (xlev, y2), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
    if ext:
        ax.plot([x1, xlev], [y1, y1], "k-", lw=0.35); ax.plot([x2, xlev], [y2, y2], "k-", lw=0.35)
    right = xlev >= max(x1, x2)
    ax.text(xlev + (pad if right else -pad), y1 + (y2 - y1) * tpos, text, rotation=90, va="center",
            ha="left" if right else "right", fontsize=fs)


def lead(ax, xy, xytext, text, fs=7.5, ha="left", va="center", color="k"):
    ax.annotate(text, xy, xytext, fontsize=fs, ha=ha, va=va, color=color,
                arrowprops=dict(arrowstyle="->", lw=0.5, color=color, shrinkA=1, shrinkB=0))


def table(fig, rect, rows, colw=None, fs=7.5, title=None, scale=1.25):
    at = fig.add_axes(rect); at.axis("off")
    tb = at.table(cellText=rows[1:], colLabels=rows[0], loc="upper center", cellLoc="center", colWidths=colw)
    tb.auto_set_font_size(False); tb.set_fontsize(fs); tb.scale(1, scale)
    if title:
        at.set_title(title, fontsize=8.5)
    return at


# ------------------------------------------------------------------ виды плат
def draw_board(ax, G, BX, BY, fc=FR4):
    ax.add_patch(Rectangle((-BX / 2, -BY / 2), BX, BY, fc=fc, ec="k", lw=1.0, zorder=1))


def draw_holes(ax, holes, pth=True, pads=None, ring=None):
    for h in holes:
        x, y, d = h[0], h[1], h[2]
        if pads is not None and pth:
            ax.add_patch(Circle((x, y), (pads.get(round(d, 3), d + 0.5)) / 2, fc=ring or CU, ec="none", zorder=4))
        ax.add_patch(Circle((x, y), d / 2, fc="white", ec="k" if not pth else "#8a6d1a", lw=0.6, zorder=5))


def draw_A_top(ax, G, BX, BY):
    draw_board(ax, G, BX, BY)
    for nm, poly in G["A"]["top"]:
        ax.add_patch(Polygon(poly, fc=CU, ec="none", zorder=2))
    for x, y, d in G["A"]["top_pads"]:
        ax.add_patch(Circle((x, y), d / 2, fc=CU, ec="none", zorder=2))
    for x, y, d, _ in G["A"]["pth"]:
        ax.add_patch(Circle((x, y), d / 2, fc="white", ec="#8a6d1a", lw=0.6, zorder=5))
    for x, y, d, _ in G["A"]["npth"]:
        ax.add_patch(Circle((x, y), d / 2, fc="white", ec="k", lw=0.6, zorder=5))


def draw_A_bot(ax, G, BX, BY):
    draw_board(ax, G, BX, BY)
    ax.add_patch(Polygon(G["A"]["bot"], fc=CUB, ec="none", alpha=0.85, zorder=2))
    for x, y, d in G["A"]["bot_clear"]:
        ax.add_patch(Circle((x, y), d / 2, fc=FR4, ec="none", zorder=3))
    for x, y, d in G["A"]["bot_pads"]:
        ax.add_patch(Circle((x, y), d / 2, fc=CUB, ec="none", alpha=0.85, zorder=4))
    for x, y, d, _ in G["A"]["pth"]:
        ax.add_patch(Circle((x, y), d / 2, fc="white", ec="#8a6d1a", lw=0.6, zorder=5))
    for x, y, d, _ in G["A"]["npth"]:
        ax.add_patch(Circle((x, y), d / 2, fc="white", ec="k", lw=0.6, zorder=5))


def draw_B_top(ax, G, BX, BY, holes=True):
    draw_board(ax, G, BX, BY, FR4B)
    ax.add_patch(Polygon(G["patch"], fc=CU, ec="k", lw=0.5, zorder=2))
    for s in G["slots"]:
        ax.add_patch(Polygon(s, fc=FR4B, ec="k", lw=0.4, zorder=3))
    if holes:
        for x, y, d, _ in G["B"]["pth"]:
            ax.add_patch(Circle((x, y), d / 2, fc="white", ec="#8a6d1a", lw=0.6, zorder=5))
        for x, y, d, _ in G["B"]["npth"]:
            ax.add_patch(Circle((x, y), d / 2, fc="white", ec="k", lw=0.6, zorder=5))


def cut_x0(G):
    """Отрезки меди патча на линии x = 0 (для разреза)."""
    import numpy as np
    ys = np.linspace(-20, 20, 40001)
    from geom50 import area  # noqa

    def inside(x, y, poly):
        c = False
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c
    on = [inside(0.0, y, G["patch"]) and not any(inside(0.0, y, s) for s in G["slots"]) for y in ys]
    segs, st = [], None
    for y, o in zip(ys, on):
        if o and st is None:
            st = y
        if not o and st is not None:
            segs.append((st, y)); st = None
    return segs


# ------------------------------------------------------------------ листы
def make_drawings(d_d, name, P, X, G, review, nsheets=6, eff=None):
    BX, BY = P["d_X"], P["d_Y"]
    h1, h2, h3, t = P["h1"], P["h2"], P["h3"], P["t"]
    H = h1 + h2 + h3
    review = Path(review); review.mkdir(parents=True, exist_ok=True)
    for f in review.glob("sheet_*.png"):
        f.unlink()
    pdfp = d_d / ("Чертежи_%s.pdf" % name)
    k = [0]

    def save(pdf, fig):
        k[0] += 1
        pdf.savefig(fig)
        fig.savefig(review / ("sheet_%d.png" % k[0]), dpi=200)
        plt.close(fig)

    so_x, so_d, so_D = X["so_x"], X["so_d"], X["so_sl"]
    sma = G["sma"]
    a, b, a0 = P["a"], P["b"], P["a0"]
    px1, px2 = a0 - a / 2, a0 + a / 2
    with PdfPages(pdfp) as pdf:
        # ================= ЛИСТ 1: общий вид и сборка
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "Общий вид и сборка", 1, nsheets)
        ax = fig.add_axes([0.02, 0.47, 0.96, 0.45])
        ax.set_xlim(-37, 43); ax.set_ylim(-10.6, 10.8); ax.set_aspect("equal"); ax.axis("off")
        # стойки (за плоскостью разреза) - пунктир
        for sy in (-1, 1):
            y0 = sy * so_x
            for (yy1, yy2, z1, z2) in ((y0 - so_D / 2, y0 + so_D / 2, h1, h1 + h2), (y0 - so_d / 2, y0 + so_d / 2, -t, H),
                                       (y0 - X["so_hd"] / 2, y0 + X["so_hd"] / 2, H, H + X["so_hh"]),
                                       (y0 - X["so_nd"] / 2, y0 + X["so_nd"] / 2, -t - X["so_nh"], -t)):
                ax.add_patch(Rectangle((yy1, z1), yy2 - yy1, z2 - z1, fc=NYL, ec="#666", lw=0.5, ls="--", zorder=1))
        ax.add_patch(Rectangle((-BY / 2, 0), BY, h1, fc=FR4, ec="k", lw=0.6, zorder=2))
        ax.add_patch(Rectangle((-BY / 2, h1 + h2), BY, h3, fc=FR4B, ec="k", lw=0.6, zorder=2))
        r4 = P["d4"] / 2
        e = 0.3
        tz = 0.12                                   # толщина меди на рисунке (утрировано для видимости)
        ax.add_patch(Rectangle((-BY / 2 + e, -tz), BY / 2 - e - r4, tz, fc=CUB, ec="none", zorder=3))
        ax.add_patch(Rectangle((r4, -tz), BY / 2 - e - r4, tz, fc=CUB, ec="none", zorder=3))
        ax.add_patch(Rectangle((-BY / 2 + 0.25, h1), BY / 2 - 0.25 + P["d_T"] / 2, tz, fc=CU, ec="none", zorder=3))
        for y1_, y2_ in cut_x0(G):
            ax.add_patch(Rectangle((y1_, H), y2_ - y1_, tz, fc=CU, ec="none", zorder=3))
        ax.add_patch(Rectangle((-P["d1"] / 2, -tz), P["d1"], H + 2 * tz, fc=PIN, ec="k", lw=0.4, zorder=4))
        # SMA (схематично)
        ys = -BY / 2
        ax.add_patch(Rectangle((ys - 9.5, h1 - 3.2), 9.5, 6.4, fc="#c9c9c9", ec="k", lw=0.6, zorder=2))
        ax.add_patch(Rectangle((ys - 15.5, h1 - 2.4), 6.0, 4.8, fc="#dcdcdc", ec="k", lw=0.6, zorder=2))
        ax.add_patch(Rectangle((ys, h1 + tz), 1.4, 0.35, fc="#999", ec="k", lw=0.4, zorder=4))
        ax.add_patch(Rectangle((ys, h1 + tz), 3.2, 0.25, fc="#bbb", ec="k", lw=0.3, zorder=3, alpha=0.8))
        ax.add_patch(Rectangle((ys, -tz - 0.3), 3.2, 0.3, fc="#bbb", ec="k", lw=0.3, zorder=3))
        # подписи: названия слоёв - справа от торца, выноски - строго вертикальные над/под разрезом
        xr = BY / 2
        ax.text(xr + 0.8, H - h3 / 2, "плата Б (патч), FR4 %s" % mm(h3, 1), fontsize=7.5, va="center")
        ax.text(xr + 0.8, h1 + h2 / 2, "воздух (стойки)", fontsize=7.5, va="center")
        ax.text(xr + 0.8, h1 / 2, "плата А (питание), FR4 %s" % mm(h1, 1), fontsize=7.5, va="center")
        ax.text(1.3, h1 + h2 / 2, "штырь D%s\n(лист 6)" % mm(P["d1"], 1), fontsize=7, va="center", ha="left")
        ax.text(-6.0, h1 + h2 / 2 + 0.3, "микрополоска 50 Ом\n(верх платы А)", fontsize=7, va="center", ha="center")
        ax.annotate("", (-6.0, h1 + tz + 0.02), (-6.0, h1 + h2 / 2 - 0.55), arrowprops=dict(arrowstyle="->", lw=0.5, shrinkA=0, shrinkB=0))
        lead(ax, (8.5, H + tz), (8.5, 7.4), "патч с U-щелями (медь, верх платы Б)", ha="center", va="bottom")
        lead(ax, (7.0, -tz), (7.0, -4.2), "земля (низ платы А)", ha="center", va="top")
        lead(ax, (0.0, -tz), (0.0, -6.1), "вырез земли D%s\nвокруг штыря (низ платы А)" % mm(P["d4"]), ha="center", va="top")
        lead(ax, (so_x, -t - X["so_nh"]), (so_x, -6.1), "стойки по углам, 4 шт.\n(за плоскостью разреза)", ha="center", va="top")
        lead(ax, (ys - 12.5, h1 - 2.4), (ys - 12.5, -6.1), "SMA-розетка торцевая\n(требования - лист 6)", ha="center", va="top")
        # размеры по высоте (справа, за подписями)
        xd = xr + 16.5
        for z1, z2, txt_ in ((0, h1, mm(h1, 1)), (h1, h1 + h2, mm(h2, 1)), (h1 + h2, H, mm(h3, 1))):
            ax.annotate("", (xd, z1), (xd, z2), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
            ax.text(xd + 0.5, (z1 + z2) / 2, txt_, fontsize=7, va="center", ha="left")
        for z_ in (0, h1, h1 + h2, H):
            ax.plot([xr, xd + 0.3], [z_, z_], "k-", lw=0.3)
        xd2 = xd + 5.0
        ax.annotate("", (xd2, -t), (xd2, H + t), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0))
        ax.plot([xd + 0.3, xd2 + 0.3], [H + t, H + t], "k-", lw=0.3); ax.plot([xd + 0.3, xd2 + 0.3], [-t, -t], "k-", lw=0.3)
        ax.text(xd2 + 0.5, H / 2, "%s\n(с медью)" % mm(H + 2 * t, 2), fontsize=7, va="center", ha="left")
        hdim(ax, -BY / 2, H, BY / 2, H, 10.0, mm(BY, 0), fs=7.5, pad=0.2, tpos=0.2)
        ax.text(3.0, -10.5, "Разрез по оси линии питания (x = 0), вид со стороны +x. Масштаб по высоте не искажён; толщина меди "
                            "показана утрированно.", fontsize=7.5, ha="center", va="bottom")
        # вид сверху
        a2 = fig.add_axes([0.02, 0.06, 0.30, 0.38])
        draw_B_top(a2, G, BX, BY, holes=True)
        lx = [(-P["w0"] / 2, -BY / 2), (P["w0"] / 2, -BY / 2), (P["w0"] / 2, -P["L_T"]), (P["w_T"] / 2, -P["L_T"]), (P["w_T"] / 2, 0),
              (-P["w_T"] / 2, 0), (-P["w_T"] / 2, -P["L_T"]), (-P["w0"] / 2, -P["L_T"])]
        a2.add_patch(Polygon(lx, fc="none", ec=CUB, lw=0.9, ls="--", zorder=6))
        for x, y, d in G["mech"]:
            a2.add_patch(Circle((x, y), so_D / 2, fc="none", ec="#666", lw=0.5, ls="--", zorder=6))
        a2.add_patch(Rectangle((-3.2, -BY / 2 - 9.5), 6.4, 9.5, fc="#c9c9c9", ec="k", lw=0.6))
        a2.set_xlim(-24, 34); a2.set_ylim(-28, 23); a2.set_aspect("equal"); a2.axis("off")
        hdim(a2, -BX / 2, BY / 2, BX / 2, BY / 2, BY / 2 + 2.5, mm(BX, 0), fs=7, pad=0.3)
        vdim(a2, -BX / 2, -BY / 2, -BX / 2, BY / 2, -BX / 2 - 2.5, mm(BY, 0), fs=7, pad=0.3)
        lead(a2, (P["w0"] / 2, -BY / 2 + 2.5), (BX / 2 + 1.5, -BY / 2 - 3.0), "линия питания\n(плата А, пунктир)", fs=7, color=CUB, va="center")
        lead(a2, (3.2, -BY / 2 - 6.5), (BX / 2 + 1.5, -BY / 2 - 8.5), "SMA", fs=7, va="center")
        a2.set_title("Вид сверху (со стороны патча)", fontsize=9)
        txt = ("СОСТАВ (на 1 антенну)\n"
               "плата А (питание) FR4 %s - 1 шт.; плата Б (патч) FR4 %s - 1 шт.;\n"
               "штырь D%s x %s (лист 6) - 1 шт.; втулки-стойки D%s x %s (полиамид) - 4 шт.;\n"
               "винты М2,5 x 8 и гайки М2,5 (полиамид) - по 4 шт.; SMA-розетка торцевая 50 Ом - 1 шт.\n\n"
               "СБОРКА\n"
               "1) SMA на торец платы А: центр. контакт - на линию, 4 ножки пропаять (лист 6).\n"
               "2) Штырь (заготовка 5,5) - в отверстие D1,6 платы А заподлицо с её низом; пропаять\n"
               "    к площадке D2,0 сверху платы А, проверить перпендикулярность (отв. неметаллиз.).\n"
               "3) Втулки на плату А, сверху плата Б патчем вверх (штырь входит в её отверстие);\n"
               "    винты сверху, гайки снизу.\n"
               "4) Пропаять штырь на патче, выступ подрезать заподлицо (наплыв припоя <= 0,3).\n"
               "Зазор между платами %s (втулки +-0,05), платы параллельны. Паяльная маска не наносится.")\
            % (mm(h1, 1), mm(h3, 1), mm(P["d1"], 1), mm(H + 2 * t, 2), mm(so_D, 0), mm(h2, 1), mm(h2, 1))
        fig.text(0.37, 0.43, txt, fontsize=8.5, va="top", linespacing=1.5)
        save(pdf, fig)

        # ================= ЛИСТ 2: плата А, верхний слой
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "Плата А (питание), FR4 %s мм, 1 шт.: верхний слой - линия питания" % mm(h1, 1), 2, nsheets)
        ax = fig.add_axes([0.02, 0.07, 0.56, 0.83])
        draw_A_top(ax, G, BX, BY)
        ax.set_xlim(-27, 27); ax.set_ylim(-27, 25); ax.set_aspect("equal"); ax.axis("off")
        hdim(ax, -BX / 2, -BY / 2, BX / 2, -BY / 2, -BY / 2 - 6.5, mm(BX, 0))
        vdim(ax, -BX / 2, -BY / 2, -BX / 2, BY / 2, -BX / 2 - 4.5, mm(BY, 0))
        hdim(ax, -so_x, so_x, so_x, so_x, BY / 2 + 3.5, "%s (стойки D%s, 4 шт.)" % (mm(2 * so_x, 0), mm(so_d, 1)))
        vdim(ax, so_x, -so_x, so_x, so_x, BX / 2 + 3.5, mm(2 * so_x, 0))
        ax.add_patch(Rectangle((-5.8, -BY / 2 - 0.8), 11.6, BY / 2 + 2.6, fc="none", ec=RED, lw=0.9, ls="--", zorder=7))
        ax.text(-5.8, 2.0, "узел А", color=RED, fontsize=8, ha="left", va="bottom")
        az = fig.add_axes([0.60, 0.33, 0.38, 0.57])
        draw_A_top(az, G, BX, BY)
        az.set_xlim(-9.6, 9.6); az.set_ylim(-19.6, 2.6); az.set_aspect("equal"); az.axis("off")
        az.set_title("Узел А: ввод SMA и трансформатор (увеличено)", fontsize=9, color=RED)
        kk = dict(fs=7, pad=0.15)
        w0, wT, LT = P["w0"], P["w_T"], P["L_T"]
        hdim(az, -w0 / 2, -6.0, w0 / 2, -6.0, -6.0, "", ext=False, **kk)
        az.text(-w0 / 2 - 0.25, -6.0, "w0=%s" % mm(w0), fontsize=7, ha="right", va="center")
        hdim(az, -wT / 2, -2.2, wT / 2, -2.2, -2.2, "", ext=False, **kk)
        az.text(-wT / 2 - 0.25, -2.2, "wT=%s" % mm(wT), fontsize=7, ha="right", va="center")
        vdim(az, wT / 2, -LT, wT / 2, 0, 1.45, "LT=%s" % mm(LT), **kk)
        vdim(az, w0 / 2, -BY / 2 + 0.25, w0 / 2, -LT, 1.45, mm(BY / 2 - 0.25 - LT), **kk)
        lead(az, (0.7, 0.7), (3.2, 1.8), "площадка D%s" % mm(P["d_T"], 1), fs=7)
        g0, g1, y1, y2 = sma["g0"], sma["g1"], sma["y1"], sma["y2"]
        hdim(az, -g0, y2, -w0 / 2, y2, y2 + 0.9, "", ext=True, **kk)
        az.text(-g0 - 0.15, y2 + 0.9, "зазор %s" % mm(g0 - w0 / 2), fontsize=7, ha="right", va="center")
        hdim(az, -g1, y1, -g0, y1, -BY / 2 - 1.2, mm(g1 - g0), **kk)
        vdim(az, -g1, y1, -g1, y2, -g1 - 0.6, mm(y2 - y1), **kk)
        vdim(az, g1, -BY / 2, g1, y1, g1 + 0.6, mm(y1 + BY / 2), **kk)
        lead(az, (sma["vias"][1][0], sma["vias"][1][1]), (5.6, -11.5), "переходы D%s на землю\n4 шт., центры x = +-%s,\ny = %s и %s" %
             (mm(X["sma_v"], 1), mm(sma["xc"]), mm(sma["vias"][0][1]), mm(sma["vias"][1][1])), fs=7, ha="center", va="bottom")
        lead(az, (-g1 + 0.5, (y1 + y2) / 2), (-6.4, -11.5), "площадки ножек\nSMA (земля)", fs=7, ha="center", va="bottom")
        fig.text(0.60, 0.29, ("Верхний слой (Top):\n"
                              " - микрополоска 50 Ом шириной w0 = %s от торца до y = -%s;\n"
                              " - трансформатор wT = %s длиной LT = %s до центра платы;\n"
                              " - площадка D%s вокруг отверстия D1,6 (неметаллиз.) под штырь;\n"
                              " - 2 площадки ножек SMA %s x %s с переходами D%s на землю.\n"
                              "Линия отступает от торца на 0,25; площадки SMA - с %s от торца.\n"
                              "Остальное - без меди. Допуск травления +-0,03.\n"
                              "Земля - на нижнем слое (лист 3).")
                 % (mm(w0), mm(LT), mm(wT), mm(LT), mm(P["d_T"], 1), mm(g1 - g0, 1), mm(y2 - y1, 1), mm(X["sma_v"], 1),
                    mm(y1 + BY / 2, 1)),
                 fontsize=8, va="top", linespacing=1.5)
        save(pdf, fig)

        # ================= ЛИСТ 3: плата А, нижний слой и сверловка
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "Плата А (питание): нижний слой - земля (вид сверху сквозь плату), сверловка", 3, nsheets)
        ax = fig.add_axes([0.02, 0.07, 0.52, 0.83])
        draw_A_bot(ax, G, BX, BY)
        ax.set_xlim(-26, 26); ax.set_ylim(-27, 25); ax.set_aspect("equal"); ax.axis("off")
        e = 0.3
        hdim(ax, -BX / 2, -BY / 2, BX / 2, -BY / 2, -BY / 2 - 6.5, mm(BX, 0))
        hdim(ax, -BX / 2 + e, -BY / 2 + e, BX / 2 - e, -BY / 2 + e, -BY / 2 - 3.0, "медь %s (отступ %s от края)" % (mm(BX - 2 * e, 1), mm(e, 1)))
        vdim(ax, -BX / 2, -BY / 2, -BX / 2, BY / 2, -BX / 2 - 3.5, mm(BY, 0))
        lead(ax, (P["d4"] / 2 * 0.7, P["d4"] / 2 * 0.7), (19.0, 5.0), "вырез меди D%s\nвокруг отверстия\nштыря D1,6" % mm(P["d4"]), fs=7.5, va="bottom")
        lead(ax, (sma["vias"][0][0], sma["vias"][0][1]), (19.0, -17.2), "4 перехода D%s\n(ножки SMA)" % mm(X["sma_v"], 1), fs=7.5, va="center")
        lead(ax, (so_x - 1.2, so_x - 1.2), (5.0, 21.5), "вырез меди D%s вокруг\nотверстий стоек D%s" % (mm(so_d + 2 * X["so_cl"], 1), mm(so_d, 1)), fs=7.5, ha="center", va="bottom")
        rows = [["Отверстие", "D, мм", "Тип", "x", "y", "X (Gerber)", "Y (Gerber)"]]
        for x, y, d, nm in G["A"]["pth"]:
            rows.append([nm, mm(d, 1), "металлиз.", mm(x), mm(y), mm(x + BX / 2), mm(y + BY / 2)])
        for x, y, d, nm in G["A"]["npth"]:
            rows.append([nm, mm(d, 1), "неметалл.", mm(x), mm(y), mm(x + BX / 2), mm(y + BY / 2)])
        table(fig, [0.56, 0.52, 0.42, 0.36], rows, colw=[0.19, 0.11, 0.15, 0.12, 0.12, 0.155, 0.155], fs=7.5,
              title="Таблица отверстий платы А (готовые диаметры)")
        fig.text(0.57, 0.40, ("Нижний слой (Bot): сплошная земля, отступ меди 0,3 от контура;\n"
                              "вырез D%s вокруг отверстия штыря (штырь не касается земли);\n"
                              "вырезы D%s вокруг 4 отверстий стоек.\n"
                              "Ножки SMA снизу паяются к земле у торца (y = -17,2).\n"
                              "Отверстие под штырь D1,6 - НЕметаллизированное (штырь паяется\n"
                              "только к площадке D%s на верхнем слое).\n"
                              "Металлизированные - файл *_PTH.drl (4 перехода D%s у SMA),\n"
                              "неметаллизированные - *_NPTH.drl (штырь, 4 стойки).")
                 % (mm(P["d4"]), mm(so_d + 2 * X["so_cl"], 1), mm(P["d_T"], 1), mm(X["sma_v"], 1)), fontsize=8, va="top", linespacing=1.5)
        save(pdf, fig)

        # ================= ЛИСТ 4: плата Б, патч
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "Плата Б (патч), FR4 %s мм, 1 шт.: верхний слой - патч с двумя U-щелями" % mm(h3, 1), 4, nsheets)
        ax = fig.add_axes([0.02, 0.07, 0.50, 0.83])
        draw_B_top(ax, G, BX, BY)
        ax.set_xlim(-26, 26); ax.set_ylim(-28, 25); ax.set_aspect("equal"); ax.axis("off")
        hdim(ax, -BX / 2, -BY / 2, BX / 2, -BY / 2, -BY / 2 - 7.5, mm(BX, 0))
        vdim(ax, -BX / 2, -BY / 2, -BX / 2, BY / 2, -BX / 2 - 4.0, mm(BY, 0))
        hdim(ax, px1, -b / 2, px2, -b / 2, -BY / 2 - 3.5, "a = %s" % mm(a))
        vdim(ax, px2, -b / 2, px2, b / 2, BX / 2 + 3.5, "b = %s" % mm(b))
        hdim(ax, -BX / 2, b / 2, px1, b / 2, BY / 2 + 3.0, mm(px1 + BX / 2))
        hdim(ax, px2, b / 2, BX / 2, b / 2, BY / 2 + 3.0, mm(BX / 2 - px2))
        vdim(ax, px2, b / 2, px2, BY / 2, px2 + 2.0, mm(BY / 2 - b / 2))
        az = fig.add_axes([0.53, 0.30, 0.46, 0.60])
        draw_B_top(az, G, BX, BY)
        az.set_xlim(px1 - 2.6, px2 + 4.6); az.set_ylim(-6.6, 6.2); az.set_aspect("equal"); az.axis("off")
        az.set_title("Узел Б: U-щели (увеличено; щели - без меди)", fontsize=9, color=RED)
        s1, s2 = G["slots"]
        kk = dict(fs=7, pad=0.12)
        # щель 2 (большая, открыта к +x)
        x2o = min(p[0] for p in s2); x2e = max(p[0] for p in s2); y2o = max(p[1] for p in s2); y2i = min(abs(p[1]) for p in s2)
        x2i = sorted({p[0] for p in s2})[1]
        hdim(az, px1, -y2o, x2o, -y2o, -5.4, mm(x2o - px1), **kk)
        hdim(az, x2o, -y2o, x2e, -y2o, -5.4, mm(x2e - x2o), **kk)
        vdim(az, x2o, -y2o, x2o, y2o, px1 - 1.0, mm(2 * y2o), **kk)
        vdim(az, x2e, y2i, x2e, y2o, x2e + 0.5, "", ext=False, **kk)
        az.text(x2e + 0.25, y2o + 0.35, "w2 = %s" % mm(y2o - y2i), fontsize=7, ha="right", va="bottom")
        hdim(az, x2o, 4.6, x2i, 4.6, 4.9, "", ext=False, **kk)
        az.plot([x2o, x2o], [y2o, 5.1], "k-", lw=0.35); az.plot([x2i, x2i], [y2o, 5.1], "k-", lw=0.35)
        az.text(x2i + 0.2, 4.9, "w2 = %s" % mm(x2i - x2o), fontsize=7, ha="left", va="center")
        # щель 1 (малая, открыта к -x)
        x1e = min(p[0] for p in s1); x1o = max(p[0] for p in s1); y1o = max(p[1] for p in s1); y1i = min(abs(p[1]) for p in s1)
        x1i = sorted({p[0] for p in s1})[1]
        hdim(az, x1e, y1o, x1o, y1o, 2.35, mm(x1o - x1e), **kk)
        hdim(az, x1o, y1o, px2, y1o, 2.35, mm(px2 - x1o), **kk)
        vdim(az, x1o, -y1o, x1o, y1o, px2 + 1.2, mm(2 * y1o), **kk)
        lead(az, (x1e + 2.5, -(y1o + y1i) / 2), (px2 + 2.4, -3.4), "w1 = %s" % mm(y1o - y1i), fs=7, ha="center", va="top")
        fig.text(0.54, 0.26, ("Патч a x b = %s x %s (медь, верхний слой), центр патча смещён от центра платы\n"
                              "на a0 = %s по +x (к щели 1). Щель 2 (большая) открыта к +x, щель 1 (малая) -\n"
                              "к -x; углы щелей прямые. Координаты вершин щелей - лист 5.\n"
                              "Отверстие D1,6 под штырь - в центре платы (неметаллиз., штырь паяется к патчу\nсверху). Нижний слой платы Б - без меди.%s\n"
                              "Допуск травления щелей и кромок патча +-0,03.")
                 % (mm(a), mm(b), mm(a0), ""), fontsize=8, va="top", linespacing=1.5)
        save(pdf, fig)

        # ================= ЛИСТ 5: плата Б - координаты щелей, сверловка
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "Плата Б (патч): координаты вершин щелей, нижний слой, сверловка", 5, nsheets)
        ax = fig.add_axes([0.02, 0.30, 0.41, 0.60])
        draw_B_top(ax, G, BX, BY)
        lab = {}
        for i, sl in enumerate(G["slots"]):
            n = len(sl)
            for j, (x, y) in enumerate(sl):
                nm = "%d.%d" % (i + 1, j + 1)
                lab[nm] = (x, y)
                xp, yp = sl[j - 1]; xn, yn = sl[(j + 1) % n]
                e1 = ((xp - x), (yp - y)); e2 = ((xn - x), (yn - y))
                l1 = math.hypot(*e1); l2 = math.hypot(*e2)
                bx, by = e1[0] / l1 + e2[0] / l2, e1[1] / l1 + e2[1] / l2      # биссектриса внутрь угла
                cross = e2[0] * e1[1] - e2[1] * e1[0]                        # >0: выпуклая вершина (обход против часовой)
                sgn = -1.0 if cross > 0 else 1.0                             # наружу из щели - в медь
                lb = math.hypot(bx, by)
                ox_, oy_ = sgn * bx / lb * 0.36, sgn * by / lb * 0.36
                ax.plot([x], [y], "o", ms=2.2, color=RED, zorder=8)
                ax.text(x + ox_, y + oy_, nm, fontsize=6.5, color="k", ha="center", va="center", zorder=9,
                        bbox=dict(boxstyle="round,pad=0.08", fc="white", ec="none", alpha=0.85))
        ax.set_xlim(-5.6, 6.4); ax.set_ylim(-4.9, 4.9); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title("Нумерация вершин щелей (увеличено)", fontsize=9)
        rows = [["Вершина", "x", "y", "X (Gerber)", "Y (Gerber)"]]
        for nm, (x, y) in lab.items():
            rows.append([nm, mm(x, 3), mm(y, 3), mm(x + BX / 2, 3), mm(y + BY / 2, 3)])
        table(fig, [0.44, 0.08, 0.30, 0.82], rows, colw=[0.16, 0.21, 0.21, 0.21, 0.21], fs=7.5,
              title="Вершины щелей (обход контура, мм)", scale=1.18)
        rows = [["Отв.", "D", "Тип", "x", "y", "X", "Y"]]
        for x, y, d, nm in G["B"]["pth"]:
            rows.append([nm, mm(d, 1), "мет.", mm(x, 1), mm(y, 1), mm(x + BX / 2, 1), mm(y + BY / 2, 1)])
        for x, y, d, nm in G["B"]["npth"]:
            rows.append([nm, mm(d, 1), "немет.", mm(x, 1), mm(y, 1), mm(x + BX / 2, 1), mm(y + BY / 2, 1)])
        table(fig, [0.755, 0.55, 0.235, 0.35], rows, colw=[0.18, 0.1, 0.14, 0.15, 0.15, 0.14, 0.14], fs=7,
              title="Отверстия платы Б")
        fig.text(0.76, 0.48, ("Патч (верх): прямоугольник\nx = %s ... %s,\ny = %s ... %s,\nминус 2 щели (вершины в таблице).\n\n"
                              "Нижний слой (Bot): без меди.\nОтверстие D1,6 под штырь -\nнеметаллизированное.%s\n\n"
                              "x, y - от центра платы;\nX, Y - от левого нижнего\nугла (как в Gerber).")
                 % (mm(px1, 3), mm(px2, 3), mm(-b / 2, 3), mm(b / 2, 3), ""), fontsize=8, va="top", linespacing=1.45)
        fig.text(0.03, 0.25, ("Щель 1 (малая): вершины 1.1-1.8; щель 2 (большая): 2.1-2.8.\n"
                              "Контур щели - замкнутый многоугольник по порядку вершин.\n"
                              "Источник: параметры модели CST (a1 = %s, b1 = %s, c1 = %s, w1 = %s;\n"
                              "a2 = %s, b2 = %s, c2 = %s, w2 = %s - по оси щели),\n"
                              "проверено выгрузкой геометрии из CST (площадь меди патча %s мм2).")
                 % (mm(P["a1"], 3), mm(P["b1"], 3), mm(P["c1"], 3), mm(P["w1"], 3), mm(P["a2"], 3), mm(P["b2"], 3), mm(P["c2"], 3),
                    mm(P["w2"], 3), mm(G["patch_area"], 2)), fontsize=8, va="top", linespacing=1.5)
        save(pdf, fig)

        # ================= ЛИСТ 6: штырь, стойки, SMA
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "Штырь (деталь), стойки и требования к разъёму SMA", 6, nsheets)
        ax = fig.add_axes([0.03, 0.45, 0.30, 0.45])
        Lp = H + 2 * t
        dp = P["d1"]
        ax.add_patch(Rectangle((-dp / 2, 0), dp, Lp, fc=PIN, ec="k", lw=0.8))
        ax.plot([0, 0], [-0.4, Lp + 0.4], "k-.", lw=0.4)
        ax.add_patch(Circle((3.4, Lp / 2), dp / 2, fc=PIN, ec="k", lw=0.8))
        ax.plot([3.4 - 1.1, 3.4 + 1.1], [Lp / 2, Lp / 2], "k-.", lw=0.4); ax.plot([3.4, 3.4], [Lp / 2 - 1.1, Lp / 2 + 1.1], "k-.", lw=0.4)
        ax.set_xlim(-3.6, 5.4); ax.set_ylim(-1.6, Lp + 1.4); ax.set_aspect("equal"); ax.axis("off")
        vdim(ax, -dp / 2, 0, -dp / 2, Lp, -2.0, "L = %s" % mm(Lp, 2), fs=8, pad=0.12)
        hdim(ax, -dp / 2, 0, dp / 2, 0, -0.9, "D%s" % mm(dp, 1), fs=8, pad=0.12)
        ax.set_title("Штырь, 1 шт.", fontsize=9)
        fig.text(0.34, 0.88, ("Штырь: D%s h9 (-0,025), L = %s - номинал (от низа платы А до верха меди патча);\n"
                              "заготовка 5,5 мм: толщина плат 1,0 +-0,1, пакет может отличаться от номинала на +-0,25 -\n"
                              "нижний торец заподлицо с низом платы А, верхний после пайки подрезать заподлицо с патчем.\n"
                              "Материал - медь М1 или латунь Л63 (пруток / проволока D1,5), торцы без заусенцев,\n"
                              "фаска 0,1 x 45° допускается; покрытие - лужение (олово) или серебрение.\n"
                              "Ставится в отверстия D1,6 обеих плат (неметаллиз.), паяется к площадке D2,0 сверху платы А\nи к патчу сверху платы Б; наплыв припоя над патчем <= 0,3 мм.\n"
                              "В модели CST: цилиндр D%s от z = -t до z = h1+h2+h3+t (t = %s - медь).")
                 % (mm(dp, 1), mm(Lp, 2), mm(dp, 1), mm(t, 3)), fontsize=8.5, va="top", linespacing=1.55)
        fig.text(0.34, 0.66, ("Стойки (покупные), 4 шт. по углам, центры (+-%s; +-%s):\n"
                              "втулка-проставка полиамид (нейлон) D%s / D2,7 x %s +-0,05 мм (высота = воздушный зазор),\n"
                              "винт М2,5 x 8 и гайка М2,5 (под головкой 1,0 + 3,0 + 1,0 + гайка 2,0 = 7,0 мм, выход ~1 мм) -\n"
                              "полиамид. Отверстия в платах D%s (неметалл.).\n"
                              "Расчёт (КСВН макс. в 5,0-6,0 ГГц): без стоек %s, нейлоновые %s, металлические %s.\n"
                              "%s")
                 % (mm(so_x, 1), mm(so_x, 1), mm(so_D, 1), mm(h2, 1), mm(so_d, 1),
                    *(mm(eff[k]) if eff and k in eff else "нет расчёта" for k in ("base", "nylon", "metal")),
                    "МЕТАЛЛИЧЕСКИЕ стойки, винты и гайки НЕ ПРИМЕНЯТЬ - только полиамид." if eff and eff.get("metal", 0) > 1.3
                    else "Металлические стойки - по расчёту выше."),
                 fontsize=8.5, va="top", linespacing=1.55)
        fig.text(0.04, 0.40, ("ТРЕБОВАНИЯ К РАЗЪЁМУ И ВВОДУ SMA (5-6 ГГц)\n"
                              "1. Розетка SMA торцевая (end launch / edge mount), 50 Ом, под плату 1,0 мм (зазор между ножками 1,0-1,1 мм),\n"
                              "    рабочий диапазон разъёма не ниже 12 ГГц (лучше 18 ГГц), собственный КСВН <= 1,15 до 6 ГГц.\n"
                              "2. Центральный контакт - на микрополоску w0 = %s у торца платы А, ширина контакта не больше 1,0 мм,\n"
                              "    длина пайки на линии не более 1,5 мм (длинный контакт - ёмкостная неоднородность на 5-6 ГГц).\n"
                              "3. Ножки земли: 2 нижние - на землю платы А, 2 верхние - на площадки %s x %s, каждая с 2 переходами D%s\n"
                              "    на землю (площадки - с 1,5 мм от торца, как в модели). Пропаять все 4 ножки, корпус прижат к торцу.\n"
                              "    Верхние ножки - целиком на площадках: внутренний край ножки не ближе %s мм от оси линии\n"
                              "    (между ножками >= %s мм); ножка над зазором сближает землю с линией (расчёт: зазор 1,0 - КСВН %s).\n"
                              "4. Корпус разъёма не должен выступать за торец платы Б внутрь антенны; плата Б над вводом не обрезается.\n"
                              "5. В модели CST - волноводный порт на торце платы А, сам разъём не моделировался: его неоднородность\n"
                              "    в расчётный КСВН не входит. После сборки обязательно измерить КСВН антенны с разъёмом.")
                 % (mm(P["w0"], 1), mm(X["sma_w"], 1), mm(X["sma_l"], 1), mm(X["sma_v"], 1),
                    mm(P["w0"] / 2 + X["sma_g"], 2), mm(P["w0"] + 2 * X["sma_g"], 1),
                    mm(eff["sma10"]) if eff and "sma10" in eff else "выше 1,3"), fontsize=8.5, va="top", linespacing=1.55)
        save(pdf, fig)

    # ================= DXF по деталям
    for key in ("A_FEED", "B_PATCH", "PIN"):
        doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
        for n, col in (("OUTLINE", 7), ("TOP", 1), ("BOTTOM", 5), ("HOLES", 3)):
            doc.layers.add(n, color=col)
        msp = doc.modelspace()
        ox, oy = BX / 2, BY / 2
        sh = lambda pts: [(x + ox, y + oy) for x, y in pts]
        if key != "PIN":
            msp.add_lwpolyline([(0, 0), (BX, 0), (BX, BY), (0, BY)], close=True, dxfattribs={"layer": "OUTLINE"})
        if key == "A_FEED":
            # верх: линия+трансформатор одним контуром, площадка, площадки SMA
            lx = [(-P["w0"] / 2, -BY / 2 + 0.25), (P["w0"] / 2, -BY / 2 + 0.25), (P["w0"] / 2, -P["L_T"]), (P["w_T"] / 2, -P["L_T"]),
                  (P["w_T"] / 2, 0), (-P["w_T"] / 2, 0), (-P["w_T"] / 2, -P["L_T"]), (-P["w0"] / 2, -P["L_T"])]
            msp.add_lwpolyline(sh(lx), close=True, dxfattribs={"layer": "TOP"})
            for nm, poly in G["A"]["top"][2:]:
                msp.add_lwpolyline(sh(poly), close=True, dxfattribs={"layer": "TOP"})
            for x, y, d in G["A"]["top_pads"]:
                msp.add_circle((x + ox, y + oy), d / 2, dxfattribs={"layer": "TOP"})
            msp.add_lwpolyline(sh(G["A"]["bot"]), close=True, dxfattribs={"layer": "BOTTOM"})
            for x, y, d in G["A"]["bot_clear"] + G["A"]["bot_pads"]:
                msp.add_circle((x + ox, y + oy), d / 2, dxfattribs={"layer": "BOTTOM"})
            for x, y, d, _ in G["A"]["pth"]:
                msp.add_circle((x + ox, y + oy), d / 2, dxfattribs={"layer": "HOLES", "color": 6})
            for x, y, d, _ in G["A"]["npth"]:
                msp.add_circle((x + ox, y + oy), d / 2, dxfattribs={"layer": "HOLES", "color": 3})
        elif key == "B_PATCH":
            msp.add_lwpolyline(sh(G["patch"]), close=True, dxfattribs={"layer": "TOP"})
            for s in G["slots"]:
                msp.add_lwpolyline(sh(s), close=True, dxfattribs={"layer": "TOP"})
            for x, y, d in G["B"]["bot_pads"]:
                msp.add_circle((x + ox, y + oy), d / 2, dxfattribs={"layer": "BOTTOM"})
            for x, y, d, _ in G["B"]["pth"]:
                msp.add_circle((x + ox, y + oy), d / 2, dxfattribs={"layer": "HOLES", "color": 6})
            for x, y, d, _ in G["B"]["npth"]:
                msp.add_circle((x + ox, y + oy), d / 2, dxfattribs={"layer": "HOLES", "color": 3})
        else:
            Lp = H + 2 * t; dp = P["d1"]
            msp.add_lwpolyline([(0, 0), (dp, 0), (dp, Lp), (0, Lp)], close=True, dxfattribs={"layer": "OUTLINE"})
            msp.add_circle((dp + 3.0, Lp / 2), dp / 2, dxfattribs={"layer": "OUTLINE"})
        doc.saveas(d_d / ("%s.dxf" % key))
    return pdfp, k[0]
