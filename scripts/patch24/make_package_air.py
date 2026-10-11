# -*- coding: utf-8 -*-
"""Производственный пакет ВОЗДУШНОГО патча (2 платы FR4 1,5 + воздух на стойках): Gerber, CST, чертежи PDF/DXF, графики, паспорт.
  make_package_air.py params.json run_tag out_dir name"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, Polygon, Rectangle

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

W = Path(r"C:\WORK\patch24\thick_fr4")
PJ, RUN, OUT, NAME = sys.argv[1], sys.argv[2], Path(sys.argv[3]), sys.argv[4]
F = json.load(open(W / PJ, encoding="utf-8"))
HAND = int(F.get("hand", 1))                    # +1 RHCP, -1 LHCP (зеркало y -> -y)
POL, POLRU, OTHRU = ("RHCP", "ПРАВАЯ", "ЛЕВУЮ") if HAND > 0 else ("LHCP", "ЛЕВАЯ", "ПРАВУЮ")
B, EDGE = float(F["S"]), 0.3
XF, RD, PIN, RO = F["xf"], F["rd"], 1.5, 2.05
TA, GA, TB = F["hb"], F["ga"], F["td"]
H = TA + GA + TB
CORNER, CORNER_D, KEY, KEY_D, CLR = B / 2 - 4.0, 2.7, (0.0, B / 2 - 4.0), 1.6, 0.6
SH_HOLE, SH_PAD = 1.1, 2.4
SC = [0.99, 1.0, 1.01]
L0, C0 = F["Lx"], F["c"]
VAR = [(s, L0 * s, C0 * s) for s in SC]
LN, CN = L0, C0
SHIFT = F.get("_shift_per_0p1mm_ga", None)       # МГц на +0,1 мм высоты стоек (если посчитано)


def mm(v, n=1):
    return (("%." + str(n) + "f") % v).replace(".", ",")


if OUT.exists():
    shutil.rmtree(OUT)
d_g, d_c, d_d, d_r = (OUT / n for n in ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики"))
for d in (d_c, d_d, d_r):
    d.mkdir(parents=True)

# ---------- Gerber
subprocess.run([sys.executable, str(W / "gerber_air.py"), str(W / PJ), str(d_g), ",".join("%.2f" % s for s in SC)], check=True)

# ---------- CST
shutil.copy2(W / "runs" / RUN / (RUN + ".cst"), d_c / (NAME + ".cst"))
shutil.copytree(W / "runs" / RUN / RUN, d_c / NAME)
bas = d_c / (NAME + "_build_CST2024.bas")
subprocess.run([sys.executable, str(W / "make_bas.py"), str(W / PJ), str(bas), "fine"], check=True)
txt = bas.read_text(encoding="ascii").replace("FR4 stack 6 x 1.6 mm", "air: FR4 1.5 + air %.1f + FR4 1.5 mm, center short" % GA)
bas.write_text(txt, encoding="ascii")


def patch_pts(L, c):
    return [(x, HAND * y) for x, y in [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2), (-L / 2, L / 2 - c)]]


MECH = [(sx * CORNER, sy * CORNER, CORNER_D) for sx in (-1, 1) for sy in (-1, 1)] + [(KEY[0], KEY[1], KEY_D)]
BOARDS = {
    "A_GND": dict(t=TA, npth=MECH + [(XF, 0, PIN), (0, 0, 1.2)], pth=[], title="Плата А - земля (1 шт.), однослойная",
                  note="Медь снизу: сплошная, отступ 0,3 от края;\nвырез D4,1 вокруг отверстия жилы SMA;\nзазор 0,6 вокруг отверстий стоек;\n"
                       "в центре НЕметаллиз. отверстие D1,2 под провод\nзакоротки D1,0 (пайка снизу к меди земли)."),
    "B_PATCH": dict(t=TB, npth=MECH, pth=[(0, 0, SH_HOLE)], title="Плата Б - патч (1 шт.)",
                    note="Сверху патч; снизу диск D%.2f\n(без отверстия) в точке питания\nи площадка D2,4 закоротки;\nв центре металлиз. отверстие D1,1.\n"
                         "Номинал и 2 варианта ±1%% - в таблице." % (2 * RD)),
}
SNAPDIR = Path(r"C:\Users\D9F8~1\AppData\Local\Temp\claude\C--Users-----------\840aaf6e-1a11-4b94-867e-2d0ce2a24745\scratchpad")
SNAP = [0]


def snap(fig):
    SNAP[0] += 1
    fig.savefig(SNAPDIR / ("air_pg%d.png" % SNAP[0]), dpi=75)


def dim(ax, p1, p2, off, text, vertical=False, fs=8):
    (x1, y1), (x2, y2) = p1, p2
    if vertical:
        xo = x1 + off
        ax.annotate("", (xo, y1), (xo, y2), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.plot([x1, xo], [y1, y1], "k-", lw=0.4); ax.plot([x2, xo], [y2, y2], "k-", lw=0.4)
        ax.text(xo + (0.8 if off > 0 else -0.8), (y1 + y2) / 2, text, rotation=90, va="center", ha="left" if off > 0 else "right", fontsize=fs)
    else:
        yo = y1 + off
        ax.annotate("", (x1, yo), (x2, yo), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.plot([x1, x1], [y1, yo], "k-", lw=0.4); ax.plot([x2, x2], [y2, yo], "k-", lw=0.4)
        ax.text((x1 + x2) / 2, yo + (0.6 if off > 0 else -0.6), text, ha="center", va="bottom" if off > 0 else "top", fontsize=fs)


def frame(fig, title, sheet):
    fig.text(0.02, 0.975, "Патч 2,45 ГГц %s, воздушный, одна точка питания" % POL, fontsize=9, va="top")
    fig.text(0.5, 0.945, title, fontsize=12, ha="center", va="top", weight="bold")
    fig.text(0.98, 0.975, "Лист %d" % sheet, fontsize=9, ha="right", va="top")
    fig.text(0.02, 0.012, "Размеры в мм. Начало координат - центр платы, вид сверху (со стороны патча). Ось x - к точке питания.", fontsize=8)


R = B / 2 + 12


def board_view(ax, key, L=LN, c=CN):
    b = BOARDS[key]
    ax.add_patch(Rectangle((-B / 2, -B / 2), B, B, fc="#e3edd3", ec="k", lw=1.2))
    if key == "A_GND":
        ax.add_patch(Rectangle((-B / 2 + EDGE, -B / 2 + EDGE), B - 2 * EDGE, B - 2 * EDGE, fc="#d9a066", ec="#8a5a2b", lw=0.6, alpha=0.75, hatch="///"))
        ax.add_patch(Circle((XF, 0), RO, fc="#e3edd3", ec="#8a5a2b", lw=0.6))
        for x, y, dd in MECH:
            ax.add_patch(Circle((x, y), dd / 2 + CLR, fc="#e3edd3", ec="#8a5a2b", lw=0.4))
    if key == "B_PATCH":
        ax.add_patch(Polygon(patch_pts(L, c), fc="#c8792e", ec="k", lw=0.8))
        ax.add_patch(Circle((XF, 0), RD, fc="none", ec="#1f5fbf", lw=1.0, ls="--"))
    for x, y, dd in b["npth"]:
        ax.add_patch(Circle((x, y), dd / 2, fc="white", ec="k", lw=0.7))
    for x, y, dd in b["pth"]:
        ax.add_patch(Circle((x, y), SH_PAD / 2, fc="#c8792e", ec="k", lw=0.5))
        ax.add_patch(Circle((x, y), dd / 2, fc="white", ec="#b8860b", lw=1.4))
    ax.plot([-B / 2 - 2, B / 2 + 2], [0, 0], "k-.", lw=0.3); ax.plot([0, 0], [-B / 2 - 2, B / 2 + 2], "k-.", lw=0.3)
    ax.set_xlim(-R - 4, R + 4); ax.set_ylim(-R - 2, R); ax.set_aspect("equal"); ax.axis("off")
    dim(ax, (-B / 2, -B / 2), (B / 2, -B / 2), -6, "%.0f" % B)
    dim(ax, (B / 2, -B / 2), (B / 2, B / 2), 6, "%.0f" % B, vertical=True)
    dim(ax, (-CORNER, B / 2), (CORNER, B / 2), 4, "%.0f (отв. D2,7 x4)" % (2 * CORNER))
    ax.annotate("ключ D1,6", (KEY[0] - 0.9, KEY[1] + 0.6), (-R + 1, R - 3), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))


with PdfPages(d_d / ("Чертежи_%s.pdf" % NAME)) as pdf:
    # лист 1: сборка
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Сборочный чертёж: две платы на стойках, ввод SMA, закоротка", 1)
    ax = fig.add_axes([0.04, 0.42, 0.62, 0.5])
    ax.add_patch(Rectangle((-B / 2, 0), B, TA, fc="#e3edd3", ec="k", lw=0.6)); ax.text(-B / 2 - 1, TA / 2, "А  %s" % mm(TA), ha="right", va="center", fontsize=8)
    ax.add_patch(Rectangle((-B / 2, TA + GA), B, TB, fc="#d3e4c0", ec="k", lw=0.6)); ax.text(-B / 2 - 1, TA + GA + TB / 2, "Б  %s" % mm(TB), ha="right", va="center", fontsize=8)
    ax.text(-B / 2 - 1, TA + GA / 2, "воздух %s" % mm(GA), ha="right", va="center", fontsize=8)
    ax.add_patch(Rectangle((-B / 2 + EDGE, -0.25), B - 2 * EDGE, 0.25, fc="#c8792e", ec="k", lw=0.4))
    ax.add_patch(Rectangle((-LN / 2, H), LN, 0.25, fc="#c8792e", ec="k", lw=0.4))
    ax.add_patch(Rectangle((XF - RD, TA + GA - 0.25), 2 * RD, 0.25, fc="#c8792e", ec="k", lw=0.4))
    ax.add_patch(Rectangle((XF - 0.635, -6), 1.27, 6 + TA + GA - 0.25, fc="#999", ec="k", lw=0.4))
    ax.add_patch(Rectangle((-0.5, -0.25), 1.0, H + 0.5, fc="#b87333", ec="k", lw=0.4))
    ax.add_patch(Rectangle((XF - 6.35, -1.85), 12.7, 1.6, fc="#bbb", ec="k", lw=0.5))
    ax.add_patch(Rectangle((XF - 3.2, -9), 6.4, 7.15, fc="#ccc", ec="k", lw=0.5))
    for sx in (-1, 1):
        ax.add_patch(Rectangle((sx * CORNER - 2.5, TA), 5.0, GA, fc="#f5f5f5", ec="k", lw=0.5, hatch=".."))
        ax.add_patch(Rectangle((sx * CORNER - 1.25, -1.6), 2.5, H + 3.2, fc="none", ec="k", lw=0.5, ls=":"))
    ax.set_xlim(-B / 2 - 14, B / 2 + 14); ax.set_ylim(-15, 18); ax.set_aspect("equal"); ax.axis("off")
    dim(ax, (B / 2, 0), (B / 2, H), 4, "%s" % mm(H), vertical=True)
    dim(ax, (-LN / 2, H), (LN / 2, H), 2.4, "патч %.2f" % LN)
    dim(ax, (0, -9.5), (XF, -9.5), -1.5, "%.2f" % XF)
    ax.text(XF + 7, -4.2, "SMA-розетка, фланец 12,7 x 12,7\n(паять к меди платы А)", fontsize=8, va="center")
    ax.annotate("диск D%.2f снизу платы Б\n(к нему припаяна жила)" % (2 * RD), (XF + RD * 0.6, TA + GA - 0.1), (B / 2 + 13, 15.5), fontsize=8,
                ha="right", va="center", arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.annotate("закоротка - медный\nпровод D1,0 в центре", (0.5, TA + GA / 2), (-B / 2 + 2, 15.5), fontsize=8, ha="left", va="center",
                arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.text(-CORNER, -2.6, "стойка М2,5 x %s, 4 шт." % mm(GA), fontsize=8, ha="center", va="top")
    ax.text(0, -14.5, "Разрез по оси x (через точку питания и центр), масштаб по высоте не искажён", ha="center", fontsize=8)
    ax2 = fig.add_axes([0.66, 0.42, 0.33, 0.5])
    board_view(ax2, "B_PATCH")
    ax2.annotate("точка питания (диск снизу)", (XF, 0), (-B / 2 + 14, -B / 2 - 10), fontsize=7, color="#1f5fbf", ha="center",
                 arrowprops=dict(arrowstyle="->", lw=0.5, color="#1f5fbf"))
    ax2.set_title("Вид сверху", fontsize=9)
    txt = ("Порядок: на плату А (медь вниз) припаять фланец SMA; жилу удлинить медным проводом D1,2-1,3 до высоты %s мм над землёй.\n"
           "Закоротку - медный провод D1,0 длиной %s мм - пропустить сверху в центральное отверстие А, припаять снизу к меди.\n"
           "Плату Б (патч вверх, по ключу) надеть на закоротку; жилу припаять к диску снизу (до установки на стойки),\n"
           "закоротку пропаять сверху на патче. Платы - на 4 стойки М2,5 высотой %s мм (нейлон), винты М2,5 нейлон.\n"
           "Поворот платы Б на 90° даёт %s поляризацию. Кабель - вниз, ферритовая защёлка у разъёма.\n"
           "Материал: FR4 Tg135 1,5 мм (Резонит), фольга 35 мкм, без маски; А - 1 слой без металлизации, Б - 2 слоя с металлизацией."
           % (mm(TA + GA), mm(H + 1.5), mm(GA), OTHRU))
    fig.text(0.04, 0.08, txt, fontsize=9, va="bottom", linespacing=1.5)
    pdf.savefig(fig); snap(fig); plt.close(fig)

    for i, key in enumerate(("A_GND", "B_PATCH")):
        b = BOARDS[key]
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "%s, FR4 %s мм" % (b["title"], mm(b["t"])), i + 2)
        ax = fig.add_axes([0.03, 0.08, 0.6, 0.84])
        board_view(ax, key)
        if key == "A_GND":
            dim(ax, (0, -4), (XF, -4), -4, "%.2f" % XF)
            ax.annotate("вырез меди D4,1", (XF + 1.5, -1.5), (B / 2 + 2, -B / 2 + 4), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
        if key == "B_PATCH":
            dim(ax, (-LN / 2, -LN / 2), (LN / 2, -LN / 2), -3, "%.2f" % LN)
            dim(ax, (-LN / 2, -LN / 2), (-LN / 2, LN / 2), -3, "%.2f" % LN, vertical=True)
            dim(ax, (LN / 2 - CN, LN / 2), (LN / 2, LN / 2), 2.5, "%.2f" % CN)
            ax.annotate("диск D%.2f снизу\n(синий пунктир)" % (2 * RD), (XF + RD * 0.7, -RD * 0.7), (B / 2 + 2, -B / 2 + 4), fontsize=8,
                        arrowprops=dict(arrowstyle="->", lw=0.6))
        rows = [["Отверстие", "D, мм", "x", "y", "Тип"]]
        for x, y, dd in b["npth"]:
            nm_ = ("стойка" if dd == CORNER_D else ("ключ" if dd == KEY_D else
                   ("закоротка" if abs(x) < 1e-6 and abs(y) < 1e-6 else "жила SMA")))
            rows.append([nm_, "%.1f" % dd, "%+.2f" % x, "%+.2f" % y, "неметалл."])
        for x, y, dd in b["pth"]:
            rows.append(["закоротка", "%.1f" % dd, "%+.2f" % x, "%+.2f" % y, "МЕТАЛЛИЗ."])
        at = fig.add_axes([0.64, 0.5, 0.34, 0.4]); at.axis("off")
        tb = at.table(cellText=rows[1:], colLabels=rows[0], loc="upper center", cellLoc="center")
        tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1, 1.3)
        fig.text(0.64, 0.45, b["note"], fontsize=9, va="top", linespacing=1.5)
        if key == "B_PATCH":
            vr = [["Масштаб", "Сторона", "Срез", "Gerber"]] + [["%.2f" % s, "%.2f" % L, "%.2f" % c, "B_PATCH_L%.2f" % L] for s, L, c in VAR]
            at2 = fig.add_axes([0.64, 0.08, 0.34, 0.2]); at2.axis("off")
            t2 = at2.table(cellText=vr[1:], colLabels=vr[0], loc="upper center", cellLoc="center")
            t2.auto_set_font_size(False); t2.set_fontsize(8); t2.scale(1, 1.3)
            at2.set_title("Варианты патча (подгонка под стойки/сборку)", fontsize=9)
        pdf.savefig(fig); snap(fig); plt.close(fig)

# ---------- DXF
for key in ("A_GND", "B_PATCH"):
    b = BOARDS[key]
    variants = [(LN, CN, "")] if key == "A_GND" else [(L, c, "_L%.2f" % L) for _, L, c in VAR]
    for L, c, suf in variants:
        doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
        for n, col in (("OUTLINE", 7), ("COPPER_TOP", 1), ("COPPER_BOT", 5), ("DRILL_NPTH", 3), ("DRILL_PTH", 6)):
            doc.layers.add(n, color=col)
        msp = doc.modelspace()
        msp.add_lwpolyline([(-B / 2, -B / 2), (B / 2, -B / 2), (B / 2, B / 2), (-B / 2, B / 2)], close=True, dxfattribs={"layer": "OUTLINE"})
        if key == "A_GND":
            e = B / 2 - EDGE
            msp.add_lwpolyline([(-e, -e), (e, -e), (e, e), (-e, e)], close=True, dxfattribs={"layer": "COPPER_BOT"})
            msp.add_circle((XF, 0), RO, dxfattribs={"layer": "COPPER_BOT"})
            for x, y, dd in MECH:
                msp.add_circle((x, y), dd / 2 + CLR, dxfattribs={"layer": "COPPER_BOT"})
            msp.add_circle((0, 0), SH_PAD / 2, dxfattribs={"layer": "COPPER_BOT"})
        else:
            msp.add_lwpolyline(patch_pts(L, c), close=True, dxfattribs={"layer": "COPPER_TOP"})
            msp.add_circle((XF, 0), RD, dxfattribs={"layer": "COPPER_BOT"})
            msp.add_circle((0, 0), SH_PAD / 2, dxfattribs={"layer": "COPPER_BOT"})
        for x, y, dd in b["npth"]:
            msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "DRILL_NPTH"})
        for x, y, dd in b["pth"]:
            msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "DRILL_PTH"})
        doc.saveas(d_d / ("%s%s.dxf" % (key, suf)))

# ---------- характеристики
d = np.load(W / "runs" / RUN / "data.npz")
m = json.loads((W / "runs" / RUN / "metrics.json").read_text(encoding="utf-8"))
SG = 1 if HAND > 0 else -1                       # знак эллиптичности по зондам (они считаются для правой)
if HAND < 0:                                     # метрики штатно считаются для RHCP -> пересчёт для LHCP
    _th, _ph, _ng = d["theta"], d["phi"], int(d["ng"])
    _cm = (np.arange(len(_th)) < _ng) & (_th <= 45.001)
    for _k, _fr in enumerate(d["ff_freqs"].astype(float)):
        _key = "%.3f" % _fr
        _Et, _Ep = d["Et"][_k], d["Ep"][_k]
        _r = -pl.ellip(_Et, _Ep)
        m["ell_min_cone"][_key] = float(np.min(np.where(_cm, _r, np.inf)))
        m["ell_broadside"][_key] = float(_r[0])
        _ER, _EL = pl.circ(_Et, _Ep)
        _GL = d["grz"][_k] / (np.abs(_Et[0]) ** 2 + np.abs(_Ep[0]) ** 2) * np.abs(_EL) ** 2
        m["grhcp_bs_dbi"][_key] = float(10 * np.log10(_GL[0]))
        _bw = {}
        for _p0 in (0, 45, 90, 135):
            _i1 = [i for i in range(_ng, len(_th)) if _ph[i] == _p0]; _i2 = [i for i in range(_ng, len(_th)) if _ph[i] == _p0 + 180]
            _bw[str(_p0)] = pl.hpbw_cut(np.concatenate([-_th[_i2][::-1], _th[_i1][1:]]), np.concatenate([_GL[_i2][::-1], _GL[_i1][1:]]))[0]
        m["hpbw"][_key] = _bw
fig, axs = plt.subplots(2, 2, figsize=(13, 9))
g = np.abs(d["s11"]); vs = (1 + g) / (1 - g)
a = axs[0, 0]; a.plot(d["f"], vs, lw=2, color="#2a6fdb"); a.axvspan(2.4, 2.5, color="#ddd", alpha=0.5, lw=0)
a.axhline(1.4, color="#c0392b", ls="--", lw=1); a.set_xlim(2.3, 2.6); a.set_ylim(1, 3); a.grid(alpha=0.3)
a.set_title("КСВН (макс. в полосе %.2f)" % m["vswr_max"]); a.set_xlabel("ГГц")
a = axs[0, 1]
rs = SG * np.array([d["probe_45_%d_r" % p] for p in range(0, 360, 45)])
a.plot(d["probe_45_0_f"], rs.min(0), lw=2, color="#2a6fdb", label="худшее на θ=45°")
a.plot(d["probe_0_0_f"], SG * d["probe_0_0_r"], lw=1.2, ls="--", color="#2a6fdb", label="нормаль θ=0")
fc = sorted(m["ell_min_cone"]); a.plot([float(k) for k in fc], [m["ell_min_cone"][k] for k in fc], "o", color="#2a6fdb", label="минимум по конусу θ≤45°")
for y in (0.6, 0.7): a.axhline(y, color="#c0392b", ls=":", lw=1)
a.axvspan(2.4, 2.5, color="#ddd", alpha=0.5, lw=0); a.set_xlim(2.3, 2.6); a.set_ylim(0.2, 1); a.grid(alpha=0.3)
a.set_title("Эллиптичность %s КП" % ("правой" if HAND > 0 else "левой")); a.set_xlabel("ГГц"); a.legend(fontsize=8, loc="lower center")
th, ph, ng = d["theta"], d["phi"], int(d["ng"])
k = int(np.argmin(np.abs(d["ff_freqs"].astype(float) - 2.45)))
ER, EL = pl.circ(d["Et"][k], d["Ep"][k])
cal = d["grz"][k] / (np.abs(d["Et"][k][0]) ** 2 + np.abs(d["Ep"][k][0]) ** 2)
for j, p0 in enumerate((0, 90)):
    a = axs[1, j]
    for comp, lab, ls in (((ER, "RHCP", "-"), (EL, "LHCP (кросс)", "--")) if HAND > 0 else ((EL, "LHCP", "-"), (ER, "RHCP (кросс)", "--"))):
        G = 10 * np.log10(np.maximum(cal * np.abs(comp) ** 2, 1e-6))
        i1 = [i for i in range(ng, len(th)) if ph[i] == p0]; i2 = [i for i in range(ng, len(th)) if ph[i] == p0 + 180]
        a.plot(np.concatenate([-th[i2][::-1], th[i1][1:]]), np.concatenate([G[i2][::-1], G[i1][1:]]), ls, lw=2 if ls == "-" else 1.2, color="#2a6fdb", label=lab)
    a.set_xlim(-90, 90); a.set_ylim(-25, 9); a.set_xticks(range(-90, 91, 15)); a.grid(alpha=0.3); a.legend(fontsize=8)
    a.set_title("ДН 2450 МГц, φ=%d° (−3 дБ: %.0f°)" % (p0, m["hpbw"]["2.450"][str(p0)])); a.set_xlabel("θ, град"); a.set_ylabel("дБи")
fig.suptitle("Патч " + POL + " воздушный, FR4 1,5 + воздух %s + FR4 1,5 мм (CST, мелкая сетка, SMA + кабель 150 мм, eps %s)" % (mm(GA), mm(F["eps"], 2)))
fig.tight_layout(); fig.savefig(d_r / "Характеристики.png", dpi=120); plt.close(fig)
cone = [m["ell_min_cone"]["%.3f" % f] for f in (2.4, 2.425, 2.45, 2.475, 2.5)]
bsl = [m["ell_broadside"]["%.3f" % f] for f in (2.4, 2.425, 2.45, 2.475, 2.5)]
vsw = [np.interp(f, d["f"], vs) for f in (2.4, 2.425, 2.45, 2.475, 2.5)]
P = f"""ПАТЧ-АНТЕННА 2,45 ГГц, {POLRU} КРУГОВАЯ ПОЛЯРИЗАЦИЯ ({POL}), ВОЗДУШНАЯ (2 ПЛАТЫ НА СТОЙКАХ), ОДНА ТОЧКА ПИТАНИЯ
Дата расчёта 01.10.2026, CST Studio Suite 2026.

1. ХАРАКТЕРИСТИКИ (расчёт, мелкая сетка, с SMA и кабелем 150 мм, eps FR4 {F['eps']}, tg {F.get('tand', 0.022)})
   Полоса                         2400-2500 МГц
   КСВН, макс. в полосе           {m['vswr_max']:.2f}   (требование <= 1,4 - {'выполнено' if m['vswr_max'] <= 1.4 else 'НЕ ВЫПОЛНЕНО'})
   КСВН 2400/2425/2450/2475/2500  {' / '.join('%.2f' % v for v in vsw)}
   Эллиптичность в конусе ±45°    {' / '.join('%.2f' % v for v in cone)}  (2400/2425/2450/2475/2500)
                                  требование >= 0,6-0,7 - выполнено только в центре полосы
   Эллиптичность на нормали       {' / '.join('%.2f' % v for v in bsl)}
   Ширина ДН по -3 дБ (2450)      {min(m['hpbw']['2.450'].values()):.0f}-{max(m['hpbw']['2.450'].values()):.0f}°
   Усиление {POL}                  {min(m['grhcp_bs_dbi'].values()):.1f}-{max(m['grhcp_bs_dbi'].values()):.1f} дБи, КПД {min(v for v in m['eff_tot'].values() if v):.2f}-{max(v for v in m['eff_tot'].values() if v):.2f}
   Габарит                        {B:.0f} x {B:.0f} x {mm(H)} мм (+ разъём SMA снизу)
   ВЫВОД: выше усиление и КПД, дешевле (2 платы), но полоса КП в конусе ±45° уже, чем у пакетных вариантов
   (Резонит / 1,6+1,2) - для требования ±45° эти варианты лучше; воздушный - если важнее усиление на нормали.

2. СОСТАВ
   Платы FR4 Tg135 1,5 мм (Gerber: 01_Gerber_Rezonit, чертежи: 03_Чертежи):
     А  A_GND       1,5 мм  1 шт.  ОДНОСЛОЙНАЯ: медь снизу - земля, центр - НЕметаллиз. D1,2 под закоротку
     Б  B_PATCH_*   1,5 мм  1 шт.  сверху патч, снизу диск D{2*RD:.2f} (без отверстия) + площадка закоротки
   Стойки нейлоновые М2,5 x {mm(GA)} мм - 4 шт., винты М2,5 нейлон - 8 шт.
   Закоротка: медный провод D1,0, длина ~{mm(H + 1.5)} мм (пропаять снизу на А и сверху на патче).
   SMA-розетка на фланце 12,7 x 12,7, жила удлиняется медным проводом D1,2-1,3 до {mm(TA + GA)} мм над землёй
   (паяется к диску снизу платы Б до установки платы на стойки). Ферритовая защёлка на кабель.

3. ПОДГОНКА
   Влияние партии FR4 мало (поле в основном в воздухе); главное - высота стоек и сборка.
   Варианты патча: масштаб 0,99 / 1,00 / 1,01 (B_PATCH_L*): {' / '.join('%.2f' % L for _, L, _ in VAR)} мм.
   Первый заказ - все 3 варианта; собрать, снять КСВН/КП, выбрать с центром на 2450 МГц.
   Стойки - с допуском по высоте не хуже ±0,1 мм; зазоры под стойками не допускаются.

4. ЗАКАЗ В РЕЗОНИТЕ
   FR4 Tg135 1,5 мм - стандартная толщина Резонита. Плата А: 1 слой (медь снизу), без металлизации;
   плата Б: 2 слоя, металлизация центрального отверстия;
   фольга 35 мкм, без маски, без маркировки.

5. ФАЙЛЫ
   01_Gerber_Rezonit   - RS-274X + Excellon (README в каждой папке, ЗАКАЗ_README.txt)
   02_CST              - проект CST 2026 с результатами ({NAME}.cst + папка);
                         {NAME}_build_CST2024.bas - макрос для CST 2024 (новый проект -> VBA Macros -> Run); {"hand=-1 - LHCP" if HAND > 0 else "в модели hand=-1 (LHCP); hand=+1 - RHCP"}
   03_Чертежи          - PDF (сборка + 2 платы) и DXF каждой платы
   04_Характеристики   - графики КСВН, эллиптичности, ДН

6. {"ЛЕВАЯ" if HAND > 0 else "ПРАВАЯ"} ПОЛЯРИЗАЦИЯ
   Срезанные углы патча переносятся на другую диагональ (или плата Б поворачивается на 90°).
"""
(OUT / "ПАСПОРТ.txt").write_text(P, encoding="utf-8")
print("ok", OUT)
