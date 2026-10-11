# -*- coding: utf-8 -*-
"""Производственный пакет варианта td=1,2: Gerber, CST, чертежи PDF/DXF, графики, паспорт."""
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
# make_package.py params.json run_tag out_dir gerber_dir name
PJ = sys.argv[1] if len(sys.argv) > 1 else "final_narrow_td12.json"
RUN = sys.argv[2] if len(sys.argv) > 2 else "td12f_L24.22"
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(r"C:\WORK\patch24\package_td12")
GSRC = sys.argv[4] if len(sys.argv) > 4 else "gerber_td12"
NAME = sys.argv[5] if len(sys.argv) > 5 else "patch24_RHCP_td12"
F = json.load(open(W / PJ, encoding="utf-8"))
B, EDGE = 45.0, 0.3
XF, RD, PIN = F["xf"], F["rd"], 1.5
RO = 2.05
CORNER, CORNER_D, KEY, KEY_D, CLR = 19.0, 2.7, (0.0, 19.0), 1.6, 0.6
EPS_SET = [4.65, 4.575, 4.5, 4.425, 4.35]
EPS0 = F.get("eps", 4.4)
L0, C0 = F["Lx"], F["c"]
VAR = [(e, L0 * (EPS0 / e) ** 0.574, C0 * (EPS0 / e) ** 0.574) for e in EPS_SET]
LN, CN = VAR[2][1], VAR[2][2]           # номинал под Dk FR4 Резонит ~4,5
TA, TB, NB, TC, TD = F.get("tA", 1.6), F.get("tB", 1.6), int(F.get("nB", 3)), F.get("tC", 1.6), F["td"]
H = TA + NB * TB + TC + TD
ZD = TA + NB * TB + TC                  # высота диска = длина жилы над землёй


def mm(v):
    return ("%.1f" % v).replace(".", ",")

if OUT.exists():
    shutil.rmtree(OUT)
d_g, d_c, d_d, d_r = (OUT / n for n in ("01_Gerber_Rezonit", "02_CST", "03_Чертежи", "04_Характеристики"))
for d in (d_c, d_d, d_r):
    d.mkdir(parents=True)

# ---------- Gerber
shutil.copytree(W / GSRC, d_g)

# ---------- CST
shutil.copy2(W / "runs" / RUN / (RUN + ".cst"), d_c / (NAME + ".cst"))
shutil.copytree(W / "runs" / RUN / RUN, d_c / NAME)
subprocess.run([sys.executable, str(W / "make_bas.py"), str(W / PJ),
                str(d_c / (NAME + "_build_CST2024.bas")), "fine"], check=True)


# ---------- геометрия
def patch_pts(L, c):
    return [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2), (-L / 2, L / 2 - c)]


MECH = [(sx * CORNER, sy * CORNER, CORNER_D) for sx in (-1, 1) for sy in (-1, 1)] + [(KEY[0], KEY[1], KEY_D)]
BOARDS = {
    "A_GND": dict(t=TA, npth=MECH + [(XF, 0, PIN)], pth=[], cu_bot="gnd", cu_top=None,
                  title="Плата А - земля (1 шт.)", note="Медь снизу: сплошная, отступ 0,3 от края;\nвырез D4,1 вокруг отверстия жилы;\nзазор 0,6 вокруг отверстий крепежа."),
    "B_SPACER": dict(t=TB, npth=MECH + [(XF, 0, PIN)], pth=[], cu_bot=None, cu_top=None,
                     title="Плата Б - проставка (%d шт.)" % NB, note="Медь стравлена полностью с обеих сторон."),
    "C_DISC": dict(t=TC, npth=MECH, pth=[(XF, 0, PIN)], cu_bot=None, cu_top="disc",
                   title="Плата В - диск (1 шт.)", note="Сверху площадка D%.2f, отверстие D%.1f металлизированное.\nНиз без меди." % (2 * RD, PIN)),
    "D_PATCH": dict(t=F["td"], npth=MECH, pth=[], cu_bot=None, cu_top="patch",
                    title="Плата Г - патч (1 шт.)", note="Сверху патч, низ без меди, отверстия под жилу НЕТ.\nНоминал - под Dk 4,5 (FR4 Резонит); варианты - в таблице."),
}


SNAP = [0]
SNAPDIR = Path(r"C:\Users\D9F8~1\AppData\Local\Temp\claude\C--Users-----------\840aaf6e-1a11-4b94-867e-2d0ce2a24745\scratchpad")


def snap(fig):
    SNAP[0] += 1
    fig.savefig(SNAPDIR / ("pg%d.png" % SNAP[0]), dpi=75)


def dim(ax, p1, p2, off, text, vertical=False, fs=8):
    (x1, y1), (x2, y2) = p1, p2
    if vertical:
        xo = x1 + off
        ax.annotate("", (xo, y1), (xo, y2), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.plot([x1, xo], [y1, y1], "k-", lw=0.4); ax.plot([x2, xo], [y2, y2], "k-", lw=0.4)
        ax.text(xo + (0.8 if off > 0 else -0.8), (y1 + y2) / 2, text, rotation=90, va="center",
                ha="left" if off > 0 else "right", fontsize=fs)
    else:
        yo = y1 + off
        ax.annotate("", (x1, yo), (x2, yo), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.plot([x1, x1], [y1, yo], "k-", lw=0.4); ax.plot([x2, x2], [y2, yo], "k-", lw=0.4)
        ax.text((x1 + x2) / 2, yo + (0.6 if off > 0 else -0.6), text, ha="center",
                va="bottom" if off > 0 else "top", fontsize=fs)


def frame(fig, title, sheet):
    fig.text(0.02, 0.975, "Патч 2,45 ГГц RHCP, одна точка питания, FR4", fontsize=9, va="top")
    fig.text(0.5, 0.975, title, fontsize=12, ha="center", va="top", weight="bold")
    fig.text(0.98, 0.975, "Лист %d" % sheet, fontsize=9, ha="right", va="top")
    fig.text(0.02, 0.012, "Размеры в мм. Начало координат - центр платы, вид сверху (со стороны патча). "
             "Ось x - к точке питания.", fontsize=8)


def board_view(ax, key, L=LN, c=CN):
    b = BOARDS[key]
    ax.add_patch(Rectangle((-B / 2, -B / 2), B, B, fc="#e3edd3", ec="k", lw=1.2))
    if b["cu_bot"] == "gnd":
        ax.add_patch(Rectangle((-B / 2 + EDGE, -B / 2 + EDGE), B - 2 * EDGE, B - 2 * EDGE, fc="#d9a066", ec="#8a5a2b", lw=0.6, alpha=0.75, hatch="///"))
        ax.add_patch(Circle((XF, 0), RO, fc="#e3edd3", ec="#8a5a2b", lw=0.6))
        for x, y, dd in MECH:
            ax.add_patch(Circle((x, y), dd / 2 + CLR, fc="#e3edd3", ec="#8a5a2b", lw=0.4))
    if b["cu_top"] == "disc":
        ax.add_patch(Circle((XF, 0), RD, fc="#c8792e", ec="k", lw=0.6))
    if b["cu_top"] == "patch":
        ax.add_patch(Polygon(patch_pts(L, c), fc="#c8792e", ec="k", lw=0.8))
    for x, y, dd in b["npth"]:
        ax.add_patch(Circle((x, y), dd / 2, fc="white", ec="k", lw=0.7))
    for x, y, dd in b["pth"]:
        ax.add_patch(Circle((x, y), dd / 2, fc="white", ec="#b8860b", lw=1.6))
    ax.plot([-B / 2 - 2, B / 2 + 2], [0, 0], "k-.", lw=0.3); ax.plot([0, 0], [-B / 2 - 2, B / 2 + 2], "k-.", lw=0.3)
    ax.set_xlim(-36, 40); ax.set_ylim(-37, 34); ax.set_aspect("equal"); ax.axis("off")
    dim(ax, (-B / 2, -B / 2), (B / 2, -B / 2), -6, "45")
    dim(ax, (B / 2, -B / 2), (B / 2, B / 2), 6, "45", vertical=True)
    dim(ax, (-CORNER, B / 2), (CORNER, B / 2), 4, "38 (отв. D2,7 x4)")
    if key != "D_PATCH":
        dim(ax, (0, -3), (XF, -3), -3.5, "%.2f" % XF)
    ax.annotate("ключ D1,6", (KEY[0] - 0.9, KEY[1] + 0.6), (-33, 30), fontsize=7, arrowprops=dict(arrowstyle="->", lw=0.5))


with PdfPages(d_d / ("Чертежи_%s.pdf" % NAME)) as pdf:
    # лист 1: сборка (разрез + вид сверху)
    fig = plt.figure(figsize=(11.69, 8.27))
    frame(fig, "Сборочный чертёж: пакет плат и ввод SMA", 1)
    ax = fig.add_axes([0.04, 0.42, 0.62, 0.5])
    z = 0.0
    layers = [("А", TA)] + [("Б", TB)] * NB + [("В", TC), ("Г", TD)]
    for i, (n, t) in enumerate(layers):
        ax.add_patch(Rectangle((-B / 2, z), B, t, fc="#e3edd3" if i % 2 == 0 else "#d3e4c0", ec="k", lw=0.6))
        ax.text(-B / 2 - 1, z + t / 2, "%s  %.1f" % (n, t), ha="right", va="center", fontsize=8)
        z += t
    ax.add_patch(Rectangle((-B / 2 + EDGE, -0.25), B - 2 * EDGE, 0.25, fc="#c8792e", ec="k", lw=0.4))
    ax.add_patch(Rectangle((XF - RD, ZD - 0.05), 2 * RD, 0.25, fc="#c8792e", ec="k", lw=0.4))
    ax.add_patch(Rectangle((-LN / 2, H), LN, 0.25, fc="#c8792e", ec="k", lw=0.4))
    ax.add_patch(Rectangle((XF - 0.635, -6), 1.27, 6 + ZD, fc="#999", ec="k", lw=0.4))
    ax.add_patch(Rectangle((XF - 6.35, -1.85), 12.7, 1.6, fc="#bbb", ec="k", lw=0.5))
    ax.add_patch(Rectangle((XF - 3.2, -9), 6.4, 7.15, fc="#ccc", ec="k", lw=0.5))
    for sx in (-1, 1):
        ax.add_patch(Rectangle((sx * CORNER - 1.25, -1.2), 2.5, H + 2.4, fc="#f5f5f5", ec="k", lw=0.5, hatch=".."))
    ax.set_xlim(-40, 40); ax.set_ylim(-15, 16); ax.set_aspect("equal"); ax.axis("off")
    dim(ax, (B / 2, 0), (B / 2, H), 4, "%.1f" % H, vertical=True)
    dim(ax, (-LN / 2, H), (LN / 2, H), 2.2, "патч %.2f (номинал под Dk 4,5)" % LN)
    dim(ax, (0, -9.5), (XF, -9.5), -1.5, "%.2f" % XF)
    ax.text(XF + 7, -4.2, "SMA-розетка, фланец 12,7 x 12,7\n(паять к меди платы А)", fontsize=8, va="center")
    ax.annotate("диск D%.2f на плате В\n(жила припаяна, заподлицо)" % (2 * RD), (XF + 0.5, ZD + 0.1), (39, 15.2), fontsize=8, ha="right",
                va="center", arrowprops=dict(arrowstyle="->", lw=0.5))
    ax.text(-CORNER - 1.5, -2.5, "нейлон М2,5 x4", fontsize=8, ha="center", va="top")
    ax.text(0, -14.5, "Разрез по оси x (через точку питания), масштаб по высоте не искажён", ha="center", fontsize=8)
    ax2 = fig.add_axes([0.66, 0.42, 0.33, 0.5])
    board_view(ax2, "D_PATCH")
    ax2.add_patch(Circle((XF, 0), 0.7, fc="none", ec="red", lw=1, ls="--"))
    ax2.annotate("точка питания\n(под патчем)", (XF, 0), (25, -10), fontsize=7, color="red",
                 arrowprops=dict(arrowstyle="->", lw=0.5, color="red"))
    ax2.set_title("Вид сверху", fontsize=9)
    txt = ("Порядок снизу вверх: А (медь вниз, к ней припаян фланец SMA) - " + "Б - " * NB + "В (площадкой вверх) - Г (патчем вверх).\n"
           "Все платы совмещаются по ключу D1,6 (сверху по оси y). Поворот платы Г на 90° даёт ЛЕВУЮ поляризацию.\n"
           "Жила SMA ⌀1,27 проходит платы А..В (%s мм), паяется к площадке диска и зачищается заподлицо; до патча не доходит.\n"
           "Пакет стягивается 4 нейлоновыми винтами М2,5 плотно, без зазоров (зазоры сдвигают частоту вверх).\n"
           "Материал FR4 Tg135: А %s; Б %s x%d; В %s; Г %s мм; фольга 35 мкм; без маски и маркировки.\n"
           "Кабель - вниз перпендикулярно земле, ферритовая защёлка у разъёма."
           % (mm(ZD), mm(TA), mm(TB), NB, mm(TC), mm(TD)))
    fig.text(0.04, 0.08, txt, fontsize=9, va="bottom", linespacing=1.5)
    pdf.savefig(fig); snap(fig); plt.close(fig)

    # листы 2-5: платы
    for i, key in enumerate(("A_GND", "B_SPACER", "C_DISC", "D_PATCH")):
        b = BOARDS[key]
        fig = plt.figure(figsize=(11.69, 8.27))
        frame(fig, "%s, FR4 %.1f мм" % (b["title"], b["t"]), i + 2)
        ax = fig.add_axes([0.03, 0.08, 0.6, 0.84])
        board_view(ax, key)
        if key == "C_DISC":
            ax.annotate("D%.2f медь" % (2 * RD), (XF + RD * 0.7, RD * 0.7), (25, 10), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
        if key == "A_GND":
            ax.annotate("вырез меди D4,1", (XF + 1.5, -1.5), (25, -14), fontsize=8, arrowprops=dict(arrowstyle="->", lw=0.6))
        if key == "D_PATCH":
            p = patch_pts(LN, CN)
            dim(ax, (-LN / 2, -LN / 2), (LN / 2, -LN / 2), -3, "%.2f" % LN)
            dim(ax, (-LN / 2, -LN / 2), (-LN / 2, LN / 2), -3, "%.2f" % LN, vertical=True)
            dim(ax, (LN / 2 - CN, LN / 2), (LN / 2, LN / 2), 2.5, "%.2f" % CN)
            ax.annotate("срез %.2f x %.2f\n(2 угла по диагонали)" % (CN, CN), (LN / 2 - CN / 2, -LN / 2 + CN / 2), (4, -34.5), fontsize=8,
                        arrowprops=dict(arrowstyle="->", lw=0.6))
        rows = [["Отверстие", "D, мм", "x", "y", "Тип"]]
        for x, y, dd in b["npth"]:
            rows.append(["крепёж" if dd == CORNER_D else ("ключ" if dd == KEY_D else "жила SMA"), "%.1f" % dd, "%+.2f" % x, "%+.2f" % y, "неметалл."])
        for x, y, dd in b["pth"]:
            rows.append(["жила SMA", "%.1f" % dd, "%+.2f" % x, "%+.2f" % y, "МЕТАЛЛИЗ."])
        at = fig.add_axes([0.64, 0.5, 0.34, 0.4]); at.axis("off")
        tb = at.table(cellText=rows[1:], colLabels=rows[0], loc="upper center", cellLoc="center")
        tb.auto_set_font_size(False); tb.set_fontsize(8); tb.scale(1, 1.3)
        fig.text(0.64, 0.45, b["note"], fontsize=9, va="top", linespacing=1.5)
        if key == "D_PATCH":
            vr = [["Dk (eps)", "Сторона", "Срез", "Gerber"]] + [["%.3f" % e, "%.2f" % L, "%.2f" % c, "D_PATCH_L%.2f" % L] for e, L, c in VAR]
            at2 = fig.add_axes([0.64, 0.08, 0.34, 0.25]); at2.axis("off")
            t2 = at2.table(cellText=vr[1:], colLabels=vr[0], loc="upper center", cellLoc="center")
            t2.auto_set_font_size(False); t2.set_fontsize(8); t2.scale(1, 1.3)
            at2.set_title("Варианты патча (подгонка под партию FR4)", fontsize=9)
        pdf.savefig(fig); snap(fig); plt.close(fig)

# ---------- DXF
for key, b in BOARDS.items():
    variants = [(LN, CN, "")] if key != "D_PATCH" else [(L, c, "_L%.2f" % L) for _, L, c in VAR]
    for L, c, suf in variants:
        doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
        for n, col in (("OUTLINE", 7), ("COPPER_TOP", 1), ("COPPER_BOT", 5), ("DRILL_NPTH", 3), ("DRILL_PTH", 6)):
            doc.layers.add(n, color=col)
        msp = doc.modelspace()
        msp.add_lwpolyline([(-B / 2, -B / 2), (B / 2, -B / 2), (B / 2, B / 2), (-B / 2, B / 2)], close=True, dxfattribs={"layer": "OUTLINE"})
        if b["cu_bot"] == "gnd":
            e = B / 2 - EDGE
            msp.add_lwpolyline([(-e, -e), (e, -e), (e, e), (-e, e)], close=True, dxfattribs={"layer": "COPPER_BOT"})
            msp.add_circle((XF, 0), RO, dxfattribs={"layer": "COPPER_BOT"})
            for x, y, dd in MECH:
                msp.add_circle((x, y), dd / 2 + CLR, dxfattribs={"layer": "COPPER_BOT"})
        if b["cu_top"] == "disc":
            msp.add_circle((XF, 0), RD, dxfattribs={"layer": "COPPER_TOP"})
        if b["cu_top"] == "patch":
            msp.add_lwpolyline(patch_pts(L, c), close=True, dxfattribs={"layer": "COPPER_TOP"})
        for x, y, dd in b["npth"]:
            msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "DRILL_NPTH"})
        for x, y, dd in b["pth"]:
            msp.add_circle((x, y), dd / 2, dxfattribs={"layer": "DRILL_PTH"})
        doc.saveas(d_d / ("%s%s.dxf" % (key, suf)))

# ---------- характеристики
d = np.load(W / "runs" / RUN / "data.npz")
m = json.loads((W / "runs" / RUN / "metrics.json").read_text(encoding="utf-8"))
fig, axs = plt.subplots(2, 2, figsize=(13, 9))
g = np.abs(d["s11"]); vs = (1 + g) / (1 - g)
a = axs[0, 0]; a.plot(d["f"], vs, lw=2, color="#2a6fdb"); a.axvspan(2.4, 2.5, color="#ddd", alpha=0.5, lw=0)
a.axhline(1.4, color="#c0392b", ls="--", lw=1); a.set_xlim(2.3, 2.6); a.set_ylim(1, 2); a.grid(alpha=0.3)
a.set_title("КСВН (макс. в полосе %.2f)" % m["vswr_max"]); a.set_xlabel("ГГц")
a = axs[0, 1]
rs = np.array([d["probe_45_%d_r" % p] for p in range(0, 360, 45)])
a.plot(d["probe_45_0_f"], rs.min(0), lw=2, color="#2a6fdb", label="худшее на θ=45°")
a.plot(d["probe_0_0_f"], d["probe_0_0_r"], lw=1.2, ls="--", color="#2a6fdb", label="нормаль θ=0")
fc = sorted(m["ell_min_cone"]); a.plot([float(k) for k in fc], [m["ell_min_cone"][k] for k in fc], "o", color="#2a6fdb", label="минимум по конусу θ≤45°")
for y in (0.6, 0.7): a.axhline(y, color="#c0392b", ls=":", lw=1)
a.axvspan(2.4, 2.5, color="#ddd", alpha=0.5, lw=0); a.set_xlim(2.3, 2.6); a.set_ylim(0.3, 1); a.grid(alpha=0.3)
a.set_title("Эллиптичность правой КП"); a.set_xlabel("ГГц"); a.legend(fontsize=8, loc="lower center")
th, ph, ng = d["theta"], d["phi"], int(d["ng"])
k = int(np.argmin(np.abs(d["ff_freqs"].astype(float) - 2.45)))
ER, EL = pl.circ(d["Et"][k], d["Ep"][k])
cal = d["grz"][k] / (np.abs(d["Et"][k][0]) ** 2 + np.abs(d["Ep"][k][0]) ** 2)
for j, p0 in enumerate((0, 90)):
    a = axs[1, j]
    for comp, lab, ls in ((ER, "RHCP", "-"), (EL, "LHCP (кросс)", "--")):
        G = 10 * np.log10(np.maximum(cal * np.abs(comp) ** 2, 1e-6))
        i1 = [i for i in range(ng, len(th)) if ph[i] == p0]; i2 = [i for i in range(ng, len(th)) if ph[i] == p0 + 180]
        a.plot(np.concatenate([-th[i2][::-1], th[i1][1:]]), np.concatenate([G[i2][::-1], G[i1][1:]]), ls, lw=2 if ls == "-" else 1.2, color="#2a6fdb", label=lab)
    a.set_xlim(-90, 90); a.set_ylim(-25, 7); a.set_xticks(range(-90, 91, 15)); a.grid(alpha=0.3); a.legend(fontsize=8)
    a.set_title("ДН 2450 МГц, φ=%d° (−3 дБ: %.0f°)" % (p0, m["hpbw"]["2.450"][str(p0)])); a.set_xlabel("θ, град"); a.set_ylabel("дБи")
fig.suptitle("Патч RHCP, пакет %s мм (CST, мелкая сетка, SMA + кабель 150 мм, eps %s)" % (mm(H), ("%.2f" % EPS0).replace(".", ",")))
fig.tight_layout(); fig.savefig(d_r / "Характеристики.png", dpi=120); plt.close(fig)
cone = [m["ell_min_cone"]["%.3f" % f] for f in (2.4, 2.425, 2.45, 2.475, 2.5)]
vsw = [np.interp(f, d["f"], vs) for f in (2.4, 2.425, 2.45, 2.475, 2.5)]
STD = {0.8, 1.0, 1.5, 2.0}
std_ok = all(round(t, 2) in STD for t in (TA, TB, TC, TD))

# ---------- паспорт
P = f"""ПАТЧ-АНТЕННА 2,45 ГГц, ПРАВАЯ КРУГОВАЯ ПОЛЯРИЗАЦИЯ, ОДНА ТОЧКА ПИТАНИЯ
Пакет {NB + 3} плат FR4, высота {mm(H)} мм. Дата расчёта 29.09.2026, CST Studio Suite 2026.

1. ХАРАКТЕРИСТИКИ (расчёт, мелкая сетка, с SMA и кабелем 150 мм, eps FR4 {EPS0}, tg {F.get('tand', 0.02)})
   Полоса                         2400-2500 МГц
   КСВН, макс. в полосе           {m['vswr_max']:.2f}   (требование <= 1,4)
   КСВН 2400/2425/2450/2475/2500  {' / '.join('%.2f' % v for v in vsw)}
   Эллиптичность в конусе ±45°    {' / '.join('%.2f' % v for v in cone)}  (2400/2425/2450/2475/2500)
                                  требование >= 0,6-0,7
   Ширина ДН по -3 дБ (2450)      {min(m['hpbw']['2.450'].values()):.0f}-{max(m['hpbw']['2.450'].values()):.0f}°
   Усиление RHCP                  {min(m['grhcp_bs_dbi'].values()):.1f}-{max(m['grhcp_bs_dbi'].values()):.1f} дБи, КПД {min(v for v in m['eff_tot'].values() if v):.2f}
   Габарит                        45 x 45 x {mm(H)} мм (+ разъём SMA снизу)

2. СОСТАВ
   Платы FR4 Tg135 (Gerber: 01_Gerber_Rezonit, чертежи: 03_Чертежи):
     А  A_GND       {mm(TA)} мм   1 шт.  медь снизу - земля
     Б  B_SPACER    {mm(TB)} мм   {NB} шт.  без меди
     В  C_DISC      {mm(TC)} мм   1 шт.  площадка D{2*RD:.2f}, металлиз. отв. D{PIN}
     Г  D_PATCH_*   {mm(TD)} мм   1 шт.  патч (5 вариантов на первый заказ)
   SMA-розетка на фланце 12,7 x 12,7 (4 отв.), жила D1,27 с выступом >= {mm(ZD)} мм над фланцем
     (либо нарастить медной проволокой D1,2-1,3).
   Нейлоновые винты М2,5 с гайками - 4 шт. (длина под пакет {mm(H)} мм + гайка); ферритовая защёлка на кабель.

3. ПОДГОНКА ПОД ПАРТИЮ FR4
   Центр КП сдвигается на ~27 МГц на каждые 0,1 eps и на ~25 МГц на 0,5 мм высоты пакета.
   Размер патча ~ eps^-0,574; номинал {L0:.2f} / срез {C0:.2f} рассчитан при eps {EPS0}.
   FR4 Резонит Tg135: Dk 4,58 @1 ГГц -> ожидаемо ~4,5 на 2,45 ГГц -> номинал D_PATCH_L{LN:.2f}.
""" + "".join("     eps %.3f -> сторона %.2f, срез %.2f   (D_PATCH_L%.2f)\n" % (e, L, c, L) for e, L, c in VAR) + f"""   Первый заказ - все 5 вариантов; собрать, снять КСВН, выбрать вариант с центром на 2450 МГц.

4. ЗАКАЗ В РЕЗОНИТЕ
""" + ("""   Все толщины плат - из стандартного ряда Резонита для FR4 Tg135 (0,8 / 1,0 / 1,5 / 2,0 мм).
   Заказ через обычный калькулятор: 1-2 слоя, FR4 Tg135, фольга 35 мкм, без маски, без маркировки.
""" if std_ok else """   ВНИМАНИЕ: в калькуляторе Резонита для FR4 Tg135 доступны толщины 0,8 / 1,0 / 1,5 / 2,0 мм.
   Часть толщин этого варианта нестандартна для Резонита (запрос отдельно) - есть вариант под их ряд.
""") + f"""
5. ФАЙЛЫ
   01_Gerber_Rezonit   - RS-274X + Excellon по требованиям Резонита (README в каждой папке)
   02_CST              - проект CST 2026 с результатами ({NAME}.cst + папка);
                         {NAME}_build_CST2024.bas - макрос, строит модель в CST 2024 и др.
                         (новый пустой проект -> VBA Macros -> Run); hand=-1 - левая поляризация
   03_Чертежи          - PDF (сборка + 4 платы) и DXF каждой платы (слои OUTLINE, COPPER_TOP/BOT, DRILL_*)
   04_Характеристики   - графики КСВН, эллиптичности, ДН

6. ЛЕВАЯ ПОЛЯРИЗАЦИЯ
   Срезанные углы патча переносятся на другую диагональ (зеркало по y), остальное без изменений.
"""
(OUT / "ПАСПОРТ.txt").write_text(P, encoding="utf-8")
print("ok", OUT)
