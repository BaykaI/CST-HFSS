# -*- coding: utf-8 -*-
"""Чертежи патча с U-щелями: PDF (листы) + PNG для проверки глазами. Размеры в мм, координаты от оси штыря."""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.lines as mlines
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

import geom22 as gm

CU, CUB, FR4, FR4B, NY = "#c8792e", "#2f6fc4", "#e3edd3", "#d3e4c0", "#efe9d2"
TITLE = "Патч с двумя U-щелями 2,2-2,9 ГГц, линейная поляризация, FR4 KB-6160"
NSHEETS = 5
FOOT = "Размеры в мм. Начало координат - ось штыря (центр плат), вид сверху (со стороны патча). Ось y - вдоль микрополоски, SMA на торце y = -38,28."
ZT = 10                      # текст поверх графики
INFO = {}                    # цифры из расчётов для текстов листов (задаёт make_package.py)


def mm(v, n=2):
    s = ("%." + str(n) + "f") % v
    if s.startswith("-") and float(s) == 0:
        s = s[1:]
    return s.replace(".", ",")


def frame(fig, title, sheet):
    fig.text(0.02, 0.975, TITLE, fontsize=9, va="top")
    fig.text(0.5, 0.945, title, fontsize=12, ha="center", va="top", weight="bold")
    fig.text(0.98, 0.975, "Лист %d из %d" % (sheet, NSHEETS), fontsize=9, ha="right", va="top")
    fig.text(0.02, 0.012, FOOT, fontsize=8)
    fig.add_artist(Rectangle((0.008, 0.006), 0.984, 0.988, transform=fig.transFigure, fill=False, lw=0.8, ec="k"))
    fig.add_artist(mlines.Line2D([0.008, 0.992], [0.032, 0.032], transform=fig.transFigure, lw=0.5, color="k"))
    fig.add_artist(mlines.Line2D([0.008, 0.992], [0.958, 0.958], transform=fig.transFigure, lw=0.5, color="k"))


def hdim(ax, x1, x2, yf1, yf2, ylev, text, fs=7.5, side=None, tx=None, color="k"):
    """Горизонтальный размер x1..x2 на уровне ylev; выносные линии от yf1/yf2 (None - без выносной)."""
    ax.annotate("", (x1, ylev), (x2, ylev), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0, color=color), zorder=ZT)
    for x, yf in ((x1, yf1), (x2, yf2)):
        if yf is not None and abs(yf - ylev) > 1e-9:
            ax.plot([x, x], [yf, ylev], "-", color=color, lw=0.35, zorder=ZT)
    if not text:
        return
    ref = [v for v in (yf1, yf2) if v is not None]
    up = (ylev >= max(ref) if ref else True) if side is None else side == "up"
    ax.annotate(text, ((x1 + x2) / 2 if tx is None else tx, ylev), xytext=(0, 2.0 if up else -2.0), textcoords="offset points",
                ha="center", va="bottom" if up else "top", fontsize=fs, color=color, zorder=ZT)


def vdim(ax, y1, y2, xf1, xf2, xlev, text, fs=7.5, side=None, ty=None, color="k"):
    ax.annotate("", (xlev, y1), (xlev, y2), arrowprops=dict(arrowstyle="<->", lw=0.6, shrinkA=0, shrinkB=0, color=color), zorder=ZT)
    for y, xf in ((y1, xf1), (y2, xf2)):
        if xf is not None and abs(xf - xlev) > 1e-9:
            ax.plot([xf, xlev], [y, y], "-", color=color, lw=0.35, zorder=ZT)
    if not text:
        return
    ref = [v for v in (xf1, xf2) if v is not None]
    right = (xlev >= max(ref) if ref else True) if side is None else side == "right"
    ax.annotate(text, (xlev, (y1 + y2) / 2 if ty is None else ty), xytext=(2.0 if right else -2.0, 0), textcoords="offset points",
                ha="left" if right else "right", va="center", rotation=90, fontsize=fs, color=color, zorder=ZT)


def note(ax, xy, xytext, text, fs=7.5, color="k", ha="left", va="center"):
    ax.annotate(text, xy, xytext, fontsize=fs, color=color, ha=ha, va=va, zorder=ZT,
                arrowprops=dict(arrowstyle="->", lw=0.5, color=color, shrinkA=2, shrinkB=1))


def table(fig, rect, rows, fs=8, colw=None, title=None, sc=1.3):
    at = fig.add_axes(rect); at.axis("off")
    tb = at.table(cellText=rows[1:], colLabels=rows[0], loc="upper center", cellLoc="center", colWidths=colw)
    tb.auto_set_font_size(False); tb.set_fontsize(fs); tb.scale(1, sc)
    if title:
        at.set_title(title, fontsize=9)
    return at


# ---------------------------------------------------------------- виды плат
def board_rect(ax, G, fc=FR4):
    X, Y = G["dX"] / 2, G["dY"] / 2
    ax.add_patch(Rectangle((-X, -Y), 2 * X, 2 * Y, fc=fc, ec="k", lw=1.1, zorder=1))


def draw_patch(ax, G, zorder=3):
    x0, x1, y0, y1 = G["patch"]["rect"]
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=CU, ec="k", lw=0.6, zorder=zorder))
    for u in ("U1", "U2"):
        ax.add_patch(Polygon(G["patch"][u]["poly"], fc=FR4, ec="k", lw=0.5, zorder=zorder + 0.1))


def draw_feed(ax, G, style="fill", zorder=3, sma=True):
    pts = G["feed_poly"]
    if style == "fill":
        ax.add_patch(Polygon(pts, fc=CU, ec="k", lw=0.5, zorder=zorder))
        if sma:
            for x1, x2, y1, y2 in G["sma_pads"]:
                ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fc=CU, ec="k", lw=0.5, zorder=zorder))
    else:
        ax.add_patch(Polygon(pts, fc="none", ec=CUB, lw=0.9, ls="--", zorder=zorder + 1))


def draw_gnd(ax, G, zorder=2):
    x1, x2, y1, y2 = G["gnd"]
    ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fc=CUB, ec="k", lw=0.5, alpha=0.8, zorder=zorder))
    for x, y, d in G["gnd_clear"]:
        ax.add_patch(Circle((x, y), d / 2, fc=FR4, ec="k", lw=0.5, zorder=zorder + 0.1))


def draw_holes(ax, holes, zorder=6, plated_col="#b8860b"):
    for x, y, d, nm, pl in holes:
        ax.add_patch(Circle((x, y), d / 2, fc="white", ec=plated_col if pl else "k", lw=1.2 if pl else 0.7, zorder=zorder))


def axes_cross(ax, G, ext=3):
    X, Y = G["dX"] / 2 + ext, G["dY"] / 2 + ext
    ax.plot([-X, X], [0, 0], "k-.", lw=0.3, zorder=7); ax.plot([0, 0], [-Y, Y], "k-.", lw=0.3, zorder=7)


def sma_body(ax, G, zorder=4):
    Y = G["dY"] / 2
    ax.add_patch(Rectangle((-3.2, -Y - 9.5), 6.4, 9.5, fc="#bbbbbb", ec="k", lw=0.6, zorder=zorder))
    ax.add_patch(Rectangle((-4.75, -Y - 1.6), 9.5, 1.6, fc="#999999", ec="k", lw=0.5, zorder=zorder))


# ---------------------------------------------------------------- листы
def sheet1(pdf, G, P, snap, bom_note):
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Сборочный чертёж: две платы на стойках 8 мм, штырь, торцевой SMA", 1)
    h1, h2, h3 = G["h1"], G["h2"], G["h3"]
    Y = G["dY"] / 2
    H = h1 + h2 + h3
    tc = 0.3                                    # медь на разрезе утрирована для видимости
    # ---------------- разрез по оси линии (x = 0), во всю ширину листа
    ax = fig.add_axes([0.01, 0.555, 0.98, 0.38])
    ax.add_patch(Rectangle((-Y, 0), 2 * Y, h1, fc=FR4, ec="k", lw=0.6))
    ax.add_patch(Rectangle((-Y, h1 + h2), 2 * Y, h3, fc=FR4B, ec="k", lw=0.6))
    r4 = G["d4"] / 2
    ax.add_patch(Rectangle((-Y + gm.EDGE_SMA, -tc), Y - gm.EDGE_SMA - r4, tc, fc=CUB, ec="k", lw=0.3))
    ax.add_patch(Rectangle((r4, -tc), Y - gm.EDGE - r4, tc, fc=CUB, ec="k", lw=0.3))
    ax.add_patch(Rectangle((-Y + gm.EDGE_SMA, h1), Y - gm.EDGE_SMA + G["dT"] / 2, tc, fc=CU, ec="k", lw=0.3))
    x0, x1, py0, py1 = G["patch"]["rect"]
    U2 = G["patch"]["U2"]
    yb, hw = U2["yb"], U2["w"] / 2
    for a, b in [(py0, -yb - hw), (-yb + hw, yb - hw), (yb + hw, py1)]:
        ax.add_patch(Rectangle((a, H), b - a, tc, fc=CU, ec="k", lw=0.3))
    rp = gm.PIN_D / 2
    ax.add_patch(Rectangle((-rp, -tc), 2 * rp, H + 2 * tc, fc="#b87333", ec="k", lw=0.5, zorder=4))
    for s in (-1, 1):
        yc = s * P["p_so"]
        ax.add_patch(Rectangle((yc - P["d_so"] / 2, h1), P["d_so"], h2, fc=NY, ec="k", lw=0.5, hatch="..", zorder=3))
        ax.add_patch(Rectangle((yc - P["d_hole"] / 2, -tc), P["d_hole"], H + 2 * tc, fc="none", ec="k", lw=0.5, ls=":", zorder=3))
        for z0 in (-tc - P["h_head"], H + tc):
            ax.add_patch(Rectangle((yc - P["d_so"] / 2, z0), P["d_so"], P["h_head"], fc=NY, ec="k", lw=0.5, zorder=3))
    zc = h1 + 0.8
    ax.add_patch(Rectangle((-Y - 9.5, zc - 3.2), 8.0, 6.4, fc="#bbbbbb", ec="k", lw=0.6, zorder=3))
    ax.add_patch(Rectangle((-Y - 1.5, zc - 4.75), 1.5, 9.5, fc="#999999", ec="k", lw=0.5, zorder=3))
    ax.add_patch(Rectangle((-Y - 0.2, h1 + tc), 3.0, 0.45, fc="#777777", ec="k", lw=0.3, zorder=4))
    ax.set_xlim(-Y - 13, Y + 40); ax.set_ylim(-11.5, H + 10); ax.set_aspect("equal"); ax.axis("off")
    vdim(ax, 0, H, Y, Y, Y + 11, mm(H, 1), fs=8)
    vdim(ax, h1, h1 + h2, Y, Y, Y + 5, mm(h2, 1), fs=8)
    hdim(ax, py0, py1, H + tc, H + tc, H + 5.0, "патч %s (вдоль оси y)" % mm(py1 - py0), fs=8)
    hdim(ax, -Y, Y, -tc, -tc, -7.0, mm(2 * Y), fs=8)
    note(ax, (Y - 2, H - 0.5), (Y + 15, H + 4.0), "плата Б (патч сверху), FR4 %s" % mm(h3, 1), fs=8)
    note(ax, (Y - 2, 0.5), (Y + 15, -3.5), "плата А (питание), FR4 %s" % mm(h1, 1), fs=8)
    note(ax, (rp, h1 + h2 * 0.75), (6, h1 + h2 - 1.2), "штырь D%s (поз. 3), см. узел В" % mm(gm.PIN_D, 2), fs=8)
    note(ax, (-Y + 16, h1 + tc), (-28, h1 + h2 - 1.2), "микрополоска 50 Ом (верх платы А)", fs=8)
    note(ax, (Y - 22, -tc), (Y - 1.5, -5.0), "земля (низ платы А)", fs=8, ha="right")   # левее выносной линии размера 76,56
    note(ax, (P["p_so"] - P["d_so"] / 2, h1 + h2 * 0.3), (7, h1 + 2.2), "стойка М3 x %s (в проекции)" % mm(h2, 0), fs=8, ha="left")
    note(ax, (-Y - 5, zc - 3.2), (-Y - 5, -3.8), "SMA", fs=8, ha="center", va="top")
    ax.text(-Y, -10.2, "Вид сбоку: разрез по оси микрополоски x = 0; стойки и винты М3 - в проекции; масштаб по высоте не искажён.",
            ha="left", va="center", fontsize=7.5)
    # ---------------- узел В: штырь
    az = fig.add_axes([0.01, 0.17, 0.36, 0.37])
    Z = 9.5
    t = 0.12
    az.add_patch(Rectangle((-Z, 0), 2 * Z, h1, fc=FR4, ec="none"))
    az.add_patch(Rectangle((-Z, h1 + h2), 2 * Z, h3, fc=FR4B, ec="none"))
    for zz in (0, h1, h1 + h2, H):
        az.plot([-Z, -rp], [zz, zz], "k-", lw=0.5); az.plot([rp, Z], [zz, zz], "k-", lw=0.5)
    az.add_patch(Rectangle((-Z, -t), Z - r4, t, fc=CUB, ec="k", lw=0.3))
    az.add_patch(Rectangle((r4, -t), Z - r4, t, fc=CUB, ec="k", lw=0.3))
    az.add_patch(Rectangle((-Z, h1), Z + G["dT"] / 2, t, fc=CU, ec="k", lw=0.3))
    az.add_patch(Rectangle((rp, h1), G["dT"] / 2 - rp, t, fc=CU, ec="k", lw=0.3))
    for a, b in [(-Z, -yb - hw), (-yb + hw, yb - hw), (yb + hw, Z)]:
        a2, b2 = max(a, -Z), min(b, Z)
        if b2 > a2:
            az.add_patch(Rectangle((a2, H), b2 - a2, t, fc=CU, ec="k", lw=0.3))
    az.add_patch(Rectangle((-rp, -t), 2 * rp, H + 2 * t, fc="#b87333", ec="k", lw=0.6, zorder=4))
    for zz in (h1 + t, H + t):
        for s in (-1, 1):
            az.add_patch(Polygon([(s * rp, zz), (s * (rp + 0.7), zz), (s * rp, zz + 0.7)], fc="#9a9a9a", ec="k", lw=0.3, zorder=5))
    for xx in (-Z, Z):
        az.plot([xx, xx], [-0.5, H + 0.5], color="#888888", lw=0.6, ls=(0, (4, 2)))
    az.set_xlim(-Z - 4.0, Z + 12.0); az.set_ylim(-4.6, H + 4.2); az.set_aspect("equal"); az.axis("off")
    az.set_title("Узел В: штырь (разрез по оси, увеличено)", fontsize=9, color="#c0392b")
    k = dict(fs=7)
    hdim(az, -rp, rp, H + t, H + t, H + 2.2, "D%s" % mm(gm.PIN_D, 2), **k)
    hdim(az, -r4, r4, -t, -t, -2.0, "вырез земли D%s" % mm(G["d4"]), **k)
    lvT = h1 + 2.4                                # площадка: размерная линия продлена влево полкой, подпись на полке
    hdim(az, -G["dT"] / 2, G["dT"] / 2, h1 + t, h1 + t, lvT, "", **k)
    az.plot([-Z + 1.2, -G["dT"] / 2], [lvT, lvT], "k-", lw=0.6, zorder=ZT)
    az.annotate("площадка\nD%s" % mm(G["dT"]), ((-Z + 1.2 - G["dT"] / 2) / 2, lvT), xytext=(0, 2.0), textcoords="offset points",
                ha="center", va="bottom", fontsize=7, zorder=ZT)
    vdim(az, 0, h1, Z, Z, Z + 1.0, "", **k)
    vdim(az, h1, h1 + h2, Z, Z, Z + 1.0, mm(h2, 1), **k)
    vdim(az, h1 + h2, H, Z, Z, Z + 1.0, "", **k)
    for zc_, hh in ((h1 / 2, h1), (h1 + h2 + h3 / 2, h3)):      # малые размеры: подпись горизонтально, в стороне от стрелок
        az.text(Z + 1.9, zc_, mm(hh, 1), fontsize=7, ha="left", va="center", zorder=ZT)
    vdim(az, -t, H + t, -Z, -Z, -Z - 1.2, "штырь %s\n(после подрезки)" % mm(H + 2 * 0.035, 2), **k)
    note(az, (rp + 0.35, H + t + 0.35), (3.2, H + 2.9), "пайка к патчу", fs=7)
    note(az, (rp + 0.35, h1 + t + 0.35), (3.0, h1 + 4.4), "пайка к\nплощадке", fs=7)
    note(az, (rp, h1 * 0.5), (Z + 3.6, -0.9), "отверстия\nметаллиз.\nD%s +0,1" % mm(gm.PIN_HOLE, 1), fs=7, ha="left", va="top")
    az.text(0, -4.3, "медь 35 мкм показана утолщённой", fontsize=7, ha="center", va="center", color="#555555")
    # ---------------- вид сверху
    a2 = fig.add_axes([0.37, 0.17, 0.31, 0.37])
    board_rect(a2, G, FR4B)
    draw_feed(a2, G, style="dash")
    draw_patch(a2, G)
    draw_holes(a2, G["holes_B"])
    sma_body(a2, G)
    axes_cross(a2, G)
    X = G["dX"] / 2
    a2.set_xlim(-X - 3, X + 9); a2.set_ylim(-Y - 13, Y + 9); a2.set_aspect("equal"); a2.axis("off")
    hdim(a2, -X, X, Y, Y, Y + 3.5, mm(2 * X), fs=7)
    vdim(a2, -Y, Y, X, X, X + 3.5, mm(2 * Y), fs=7)
    a2.set_title("Вид сверху (линия платы А - пунктир)", fontsize=9)
    note(a2, (P["k_x"] + 0.4, -0.6), (10, -Y - 4.5), "ключ D%s", fs=7, ha="left", va="top")
    a2.texts[-1].set_text("ключ D%s (обе платы)" % mm(P["d_key"], 1))
    note(a2, (-3.3, -Y - 5), (-X + 1, -Y - 4.5), "SMA", fs=7, ha="left", va="top")
    # ---------------- текст: порядок сборки
    fig.text(0.70, 0.52, bom_note, fontsize=8, va="top", linespacing=1.55)
    pdf.savefig(fig); snap(fig); plt.close(fig)


def sheet2(pdf, G, P, snap):
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Плата А (питание) - верхний слой (Top): микрополоска и площадки, FR4 %s мм" % mm(G["h1"], 1), 2)
    X, Y = G["dX"] / 2, G["dY"] / 2
    ax = fig.add_axes([0.02, 0.07, 0.50, 0.84])
    board_rect(ax, G)
    draw_feed(ax, G)
    draw_holes(ax, G["holes_A"])
    axes_cross(ax, G)
    ax.set_xlim(-X - 12, X + 12); ax.set_ylim(-Y - 14, Y + 10); ax.set_aspect("equal"); ax.axis("off")
    hdim(ax, -X, X, -Y, -Y, -Y - 9, mm(2 * X), fs=8)
    vdim(ax, -Y, Y, X, X, X + 5, mm(2 * Y), fs=8)
    LT = P["L_T"]
    vdim(ax, -LT, 0, 0.7, 0, 9, "L_T = %s" % mm(LT), fs=7.5)
    vdim(ax, -Y, -LT, 1.4, 1.4, 9, mm(Y - LT), fs=7.5)
    hdim(ax, -P["p_so"], P["p_so"], P["p_so"], P["p_so"], Y + 4, "%s (отв. стоек D%s x 4)" % (mm(2 * P["p_so"], 1), mm(P["d_hole"], 1)), fs=7.5)
    vdim(ax, -P["p_so"], P["p_so"], -P["p_so"], -P["p_so"], -X - 5, mm(2 * P["p_so"], 1), fs=7.5)
    note(ax, (-1.4, -LT - 8), (-20, -20), "микрополоска 50 Ом,\nширина w0 = %s" % mm(P["w0"]), fs=7.5, ha="center")
    note(ax, (-0.64, -6), (-16, -4), "трансформатор,\nширина w_T = %s" % mm(P["w_T"]), fs=7.5, ha="center")
    note(ax, (-G["dT"] / 2 * 0.7, G["dT"] / 2 * 0.7), (-16, 12), "площадка штыря D%s,\nметаллиз. отв. D%s" % (mm(G["dT"]), mm(gm.PIN_HOLE, 1)), fs=7.5, ha="center")
    note(ax, (P["k_x"] - 0.5, -0.6), (22, -12), "ключ D%s" % mm(P["d_key"], 1), fs=7.5, ha="center", va="top")
    ax.add_patch(Rectangle((-8, -Y - 1.5), 16, 9, fc="none", ec="#c0392b", lw=0.9, ls="--", zorder=8))
    ax.text(-8.5, -Y + 7.5, "узел А", color="#c0392b", fontsize=8, ha="right", va="center", zorder=ZT)
    # узел А
    az = fig.add_axes([0.53, 0.47, 0.46, 0.43])
    board_rect(az, G)
    draw_feed(az, G)
    draw_holes(az, G["holes_A"])
    az.set_xlim(-9.5, 11.5); az.set_ylim(-Y - 2.6, -Y + 8.6); az.set_aspect("equal"); az.axis("off")
    az.set_title("Узел А: ввод торцевого SMA (увеличено)", fontsize=9, color="#c0392b")
    (px1, px2, py1, py2) = G["sma_pads"][1]
    k = dict(fs=7)
    hdim(az, -P["w0"] / 2, P["w0"] / 2, None, None, -Y + 7.6, "w0 = %s" % mm(P["w0"]), side="up", tx=-4.6, **k)
    hdim(az, px1, px2, py2, py2, -Y + 5.8, mm(px2 - px1, 1), **k)
    lg = -Y + 6.7                                 # зазор: свой уровень выше размера 2,2, подпись на полке справа
    hdim(az, P["w0"] / 2, px1, None, py2, lg, "", **k)
    az.plot([px1, px1 + 2.4], [lg, lg], "k-", lw=0.6, zorder=ZT)
    az.annotate("зазор %s" % mm(px1 - P["w0"] / 2), (px1 + 0.25, lg), xytext=(0, 2.0), textcoords="offset points",
                ha="left", va="bottom", fontsize=7, zorder=ZT)
    lp = G["sma_pads"][0]
    vdim(az, lp[2], lp[3], lp[0], lp[0], lp[0] - 1.2, mm(lp[3] - lp[2]), **k)
    note(az, (P["sma_x"] + 0.25, -Y + P["via_y"] + 0.2), (6.0, -Y + 3.4),
         "переходы D%s на землю\n(металлиз.): x = ±%s;\n%s от торца" % (mm(P["via_d"], 1), mm(P["sma_x"], 1), mm(P["via_y"], 1)), fs=7, ha="left")
    note(az, (0.0, -Y + 0.12), (-6.8, -Y - 1.7), "медь отступает от торца на %s" % mm(gm.EDGE_SMA), fs=7, ha="left")
    az.text(4.0, -Y - 0.5, "торец платы (SMA)", fontsize=7, ha="left", va="top", color="#555555", zorder=ZT)
    rows = [["Элемент (медь сверху)", "x1", "x2", "y1", "y2"],
            ["микрополоска w0", mm(G["line"][0]), mm(G["line"][1]), mm(G["line"][2]), mm(G["line"][3])],
            ["трансформатор w_T", mm(G["trans"][0]), mm(G["trans"][1]), mm(G["trans"][2]), mm(G["trans"][3])],
            ["площадка SMA левая", mm(G["sma_pads"][0][0]), mm(G["sma_pads"][0][1]), mm(G["sma_pads"][0][2]), mm(G["sma_pads"][0][3])],
            ["площадка SMA правая", mm(G["sma_pads"][1][0]), mm(G["sma_pads"][1][1]), mm(G["sma_pads"][1][2]), mm(G["sma_pads"][1][3])],
            ["площадка штыря (круг)", "центр (0; 0)", "D " + mm(G["dT"]), "", ""]]
    table(fig, [0.55, 0.21, 0.42, 0.2], rows, fs=7.5, colw=[0.34, 0.165, 0.165, 0.165, 0.165], title="Медь верхнего слоя (прямоугольники объединяются)")
    fig.text(0.55, 0.185, ("Медь отступает от торца SMA на %s мм (ножки разъёма перекрывают).\nМинимальный зазор %s мм, минимальная дорожка %s мм.\n"
                           "Допуск травления ±0,05 мм. Остальная верхняя сторона - без меди.") % (mm(gm.EDGE_SMA), mm(px1 - P["w0"] / 2), mm(P["w_T"])),
             fontsize=8, va="top", linespacing=1.5)
    pdf.savefig(fig); snap(fig); plt.close(fig)


def hole_rows(holes):
    rows = [["Отверстие", "D, мм", "x", "y", "Тип"]]
    for x, y, d, nm, pl in holes:
        rows.append([nm, mm(d, 1), mm(x), mm(y), "металлиз." if pl else "неметалл."])
    return rows


def sheet3(pdf, G, P, snap):
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Плата А (питание) - нижний слой (Bot, вид сверху сквозь плату): земля; сверловка", 3)
    X, Y = G["dX"] / 2, G["dY"] / 2
    ax = fig.add_axes([0.02, 0.07, 0.56, 0.84])
    board_rect(ax, G)
    draw_gnd(ax, G)
    draw_holes(ax, G["holes_A"])
    axes_cross(ax, G)
    ax.set_xlim(-X - 12, X + 42); ax.set_ylim(-Y - 14, Y + 10); ax.set_aspect("equal"); ax.axis("off")
    hdim(ax, -X, X, -Y, -Y, -Y - 9, mm(2 * X), fs=8)
    vdim(ax, -Y, Y, -X, -X, -X - 5, mm(2 * Y), fs=8)
    xt = X + 3
    note(ax, (G["d4"] / 2 * 0.72, G["d4"] / 2 * 0.72), (xt, 10), "вырез в земле D%s:\nштырь не касается земли" % mm(G["d4"]), fs=7.5)
    note(ax, (P["p_so"] + P["d_clr"] / 2 * 0.72, P["p_so"] - P["d_clr"] / 2 * 0.72), (xt, P["p_so"] - 2), "вырез D%s вокруг\nотверстий стоек (x4)" % mm(P["d_clr"], 1), fs=7.5)
    note(ax, (P["k_x"] + P["d_kclr"] / 2 * 0.72, -P["d_kclr"] / 2 * 0.72), (xt, -8), "вырез D%s вокруг ключа" % mm(P["d_kclr"], 1), fs=7.5)
    note(ax, (P["sma_x"] + 0.3, -Y + P["via_y"]), (xt, -Y + 0.5), "переходы D%s\n(земля ножек SMA)" % mm(P["via_d"], 1), fs=7.5)
    note(ax, (X - 0.1, -Y + 20), (xt, -Y + 18), "отступ меди от кромок %s\n(от торца SMA %s)" % (mm(gm.EDGE, 1), mm(gm.EDGE_SMA)), fs=7.5)
    rows = hole_rows(G["holes_A"])
    table(fig, [0.60, 0.48, 0.38, 0.40], rows, fs=8, colw=[0.27, 0.13, 0.17, 0.17, 0.26], title="Таблица отверстий платы А (x, y от оси штыря)")
    fig.text(0.60, 0.42, ("Земля - сплошная медь снизу. Отверстия штыря и переходов -\nметаллизированные (готовый диаметр); стойки и ключ -\n"
                          "неметаллизированные. Допуск готовых отверстий: штырь D%s\n+0,1/-0 (штырь D%s должен входить), остальные ±0,1.\n"
                          "Снизу у отверстия штыря площадки нет (вырез земли D%s).\n"
                          "В Gerber/Excellon начало координат -\nлевый нижний угол платы: X = x + %s, Y = y + %s.")
             % (mm(gm.PIN_HOLE, 1), mm(gm.PIN_D, 2), mm(G["d4"]), mm(X), mm(Y)), fontsize=8.5, va="top", linespacing=1.6)
    pdf.savefig(fig); snap(fig); plt.close(fig)


def sheet4(pdf, G, P, snap):
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Плата Б (патч) - верхний слой (Top): патч с двумя U-щелями, FR4 %s мм" % mm(G["h3"], 1), 4)
    X, Y = G["dX"] / 2, G["dY"] / 2
    x0, x1, y0, y1 = G["patch"]["rect"]
    U1, U2 = G["patch"]["U1"], G["patch"]["U2"]
    # ---------------- основной вид (слева сверху)
    ax = fig.add_axes([0.02, 0.31, 0.48, 0.61])
    board_rect(ax, G)
    draw_patch(ax, G)
    draw_holes(ax, G["holes_B"])
    axes_cross(ax, G)
    ax.set_xlim(-X - 12, X + 12); ax.set_ylim(-Y - 14, Y + 10); ax.set_aspect("equal"); ax.axis("off")
    hdim(ax, -X, X, -Y, -Y, -Y - 9, mm(2 * X), fs=8)
    vdim(ax, -Y, Y, X, X, X + 5, mm(2 * Y), fs=8)
    # подписи a и b сдвинуты вдоль размерных линий с осевых x = 0 / y = 0
    hdim(ax, x0, x1, y1, y1, y1 + 4.5, "a = %s" % mm(x1 - x0), fs=8, tx=x0 + 0.27 * (x1 - x0))
    vdim(ax, y0, y1, x0, x0, x0 - 6, "b = %s" % mm(y1 - y0), fs=8, ty=y0 + 0.76 * (y1 - y0))
    hdim(ax, x0, 0, y0, -U2["yb"] - U2["w"] / 2, y0 - 4.5, mm(-x0), fs=7.5)
    hdim(ax, 0, x1, None, y0, y0 - 4.5, mm(x1), fs=7.5)
    note(ax, (P["k_x"], 0.8), (27, 12), "ключ D%s" % mm(P["d_key"], 1), fs=7.5, ha="center", va="bottom")
    ax.add_patch(Rectangle((-15, -12.5), 30.5, 25, fc="none", ec="#c0392b", lw=0.9, ls="--", zorder=8))
    ax.text(15.5, 13.0, "узел Б", color="#c0392b", fontsize=8, ha="right", va="bottom", zorder=ZT)
    # ---------------- узел Б (справа сверху)
    az = fig.add_axes([0.51, 0.42, 0.47, 0.47])
    board_rect(az, G)
    draw_patch(az, G)
    draw_holes(az, G["holes_B"])
    az.plot([-14.2, 14.6], [0, 0], "k-.", lw=0.3, zorder=7); az.plot([0, 0], [-12.0, 12.0], "k-.", lw=0.3, zorder=7)
    az.set_xlim(-17.5, 18.5); az.set_ylim(-16.5, 15.5); az.set_aspect("equal"); az.axis("off")
    az.set_title("Узел Б: U-щели (увеличено), координаты от оси штыря", fontsize=9, color="#c0392b")
    k = dict(fs=7)
    hdim(az, U2["x_out"], U2["x_end"], U2["yb"] + U2["w"] / 2, U2["yb"] + U2["w"] / 2, 13.3,
         "x: %s ... %s" % (mm(U2["x_out"]), mm(U2["x_end"])), tx=U2["x_out"] + 0.36 * (U2["x_end"] - U2["x_out"]), **k)
    vdim(az, -U2["yb"] - U2["w"] / 2, U2["yb"] + U2["w"] / 2, U2["x_out"], U2["x_out"], U2["x_out"] - 1.6,
         "y: ±%s" % mm(U2["yb"] + U2["w"] / 2), ty=0.5 * (U2["yb"] + U2["w"] / 2), **k)
    vdim(az, U2["yb"] - U2["w"] / 2, U2["yb"] + U2["w"] / 2, U2["x_end"], U2["x_end"], U2["x_end"] + 1.2, "w2 = %s" % mm(U2["w"]), side="right", **k)
    hdim(az, U1["x_end"], U1["x_out"], -U1["yb"] - U1["w"] / 2, -U1["yb"] - U1["w"] / 2, -7.0, "x: %s ... %s" % (mm(U1["x_end"]), mm(U1["x_out"])), **k)
    vdim(az, -U1["yb"] - U1["w"] / 2, U1["yb"] + U1["w"] / 2, U1["x_out"], U1["x_out"], U1["x_out"] + 1.6,
         "y: ±%s" % mm(U1["yb"] + U1["w"] / 2), ty=0.62 * (U1["yb"] + U1["w"] / 2), **k)
    vdim(az, U1["yb"] - U1["w"] / 2, U1["yb"] + U1["w"] / 2, U1["x_end"], U1["x_end"], U1["x_end"] - 1.2, "w1 = %s" % mm(U1["w"]), side="left", **k)
    note(az, (U2["x_out"] + 0.5, -6), (-9, -13.8), "большая U-щель", fs=7, ha="left", va="center")
    note(az, (-1.25, -1.05), (-5.6, -4.6), "отв. штыря D%s +0,1\n(металлиз.)" % mm(gm.PIN_HOLE, 1), fs=7, ha="center", va="center")
    note(az, (0.5 * (U1["x_end"] + U1["x_out"]) + 1.0, U1["yb"] + 0.3), (12.6, 8.2), "малая U-щель", fs=7, ha="center", va="bottom")
    # ---------------- таблицы
    rows = [["Вырез меди (щель)", "x1", "x2", "y1", "y2"]]
    for nm, U in (("большая U", U2), ("малая U", U1)):
        r = U["rects"]
        rows.append([nm + ": плечо (2 шт.)", mm(r[0][0]), mm(r[0][1]), "±" + mm(r[0][2]), "±" + mm(r[0][3])])
        rows.append([nm + ": основание", mm(r[2][0]), mm(r[2][1]), mm(r[2][2]), mm(r[2][3])])
    rows.append(["патч (медь)", mm(x0), mm(x1), mm(y0), mm(y1)])
    table(fig, [0.53, 0.13, 0.44, 0.22], rows, fs=7.5, colw=[0.32, 0.17, 0.17, 0.17, 0.17], title="Патч и щели (прямоугольники; в щелях меди нет)")
    table(fig, [0.04, 0.06, 0.44, 0.19], hole_rows(G["holes_B"]), fs=7.5, colw=[0.27, 0.13, 0.17, 0.17, 0.26],
          title="Таблица отверстий платы Б (x, y от оси штыря)", sc=1.2)
    fig.text(0.53, 0.105, ("Нижний слой платы Б: только кольцо D%s вокруг отверстия штыря (B_PATCH_Bot.gbl),\n"
                           "остальное без меди. Допуск готовых отверстий: штырь D%s +0,1/-0, остальные ±0,1.\n"
                           "Допуск травления ±0,05 мм.") % (mm(gm.PIN_RING_B, 1), mm(gm.PIN_HOLE, 1)),
             fontsize=7.5, va="top", linespacing=1.5)
    pdf.savefig(fig); snap(fig); plt.close(fig)


def sheet5(pdf, G, P, snap, bom):
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Деталь поз. 3 - штырь; спецификация сборки", 5)
    H = G["h1"] + G["h2"] + G["h3"]
    Hc = H + 2 * 0.035
    Lp = gm.PIN_BLANK
    ax = fig.add_axes([0.04, 0.42, 0.40, 0.48])
    rp = gm.PIN_D / 2
    ax.add_patch(Rectangle((-rp, 0), 2 * rp, Lp, fc="#d9a066", ec="k", lw=1.0))
    ax.plot([0, 0], [-1.0, Lp + 1.0], "k-.", lw=0.4)
    ax.plot([-rp - 0.6, rp + 0.6], [Hc, Hc], color="#c0392b", lw=0.8, ls=(0, (4, 2)))
    ax.set_xlim(-12, 12); ax.set_ylim(-4.5, Lp + 3); ax.set_aspect("equal"); ax.axis("off")
    vdim(ax, 0, Lp, rp, rp, rp + 6.5, mm(Lp, 1) + " ±0,1 (заготовка)", fs=8)
    vdim(ax, 0, Hc, -rp, -rp, -rp - 1.6, mm(Hc, 2), fs=7.5, side="left")
    ax.text(rp + 0.9, Hc - 0.3, "линия подрезки\nпосле пайки", fontsize=7, color="#c0392b", ha="left", va="top")
    hdim(ax, -rp, rp, 0, 0, -2.2, "D" + mm(gm.PIN_D, 2) + " -0,02", fs=8)
    note(ax, (-rp, 0), (-rp - 1.3, -0.9), "нижний торец\nплоский, фаска\n0,2 x 45°", fs=7.5, ha="right", va="top")
    ax.set_title("Штырь, 1 шт. (увеличено)", fontsize=9)
    fig.text(0.47, 0.88, ("Материал: медь М1 (допускается латунь Л63), лужёный; точёный\n"
                          "из прутка, D%s -0,02 (как параметр d1 модели CST).\n"
                          "Калиброванный пруток D3,2 без обработки допустим, но по расчёту\n"
                          "КСВН растёт до %s - на границе требования 1,4 (ПАСПОРТ, п. 2).\n"
                          "Заготовка %s мм длиннее пакета плат: %s мм по номиналу\n"
                          "(h1 + h2 + h3 + 2 x 0,035), %s...%s мм с допусками стоек и плат.\n"
                          "Нижний торец - заподлицо с медью земли платы А (в вырезе D%s);\n"
                          "верхний конец после пайки к патчу подрезать заподлицо с медью\n"
                          "патча (выступ после подрезки не более 0,2 мм).\n"
                          "Отверстия под штырь в обеих платах - металлизированные\n"
                          "D%s +0,1/-0 (готовый диаметр). Пайка: сверху платы А - к площадке\n"
                          "D%s микрополоски; сверху платы Б - к патчу по периметру отверстия.")
             % (mm(gm.PIN_D, 2), INFO.get("v_pin32", "1,40"), mm(Lp, 1), mm(Hc, 2),
                mm(2 * 1.35 + G["h2"] - 0.2 + 0.07, 1), mm(2 * 1.65 + G["h2"] + 0.1 + 0.07, 1), mm(G["d4"]), mm(gm.PIN_HOLE, 1), mm(G["dT"])),
             fontsize=9, va="top", linespacing=1.6)
    table(fig, [0.04, 0.06, 0.92, 0.30], bom, fs=8, colw=[0.05, 0.36, 0.07, 0.06, 0.46], title="Спецификация (на одну антенну)", sc=1.35)
    pdf.savefig(fig); snap(fig); plt.close(fig)


def render(G, P, bom, bom_note, pdf_path, review_dir):
    review_dir = Path(review_dir); review_dir.mkdir(parents=True, exist_ok=True)
    n = [0]

    def snap(fig):
        n[0] += 1
        fig.savefig(review_dir / ("sheet_%d.png" % n[0]), dpi=150)
        (review_dir / "hi").mkdir(exist_ok=True)
        fig.savefig(review_dir / "hi" / ("sheet_%d.png" % n[0]), dpi=300)      # для проверки наездов в увеличении

    with PdfPages(pdf_path) as pdf:
        sheet1(pdf, G, P, snap, bom_note)
        sheet2(pdf, G, P, snap)
        sheet3(pdf, G, P, snap)
        sheet4(pdf, G, P, snap)
        sheet5(pdf, G, P, snap, bom)
    return n[0]
