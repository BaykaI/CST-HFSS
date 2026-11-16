# -*- coding: utf-8 -*-
"""Рисунки этапа 2 (ЧБ, десятичная запятая).
  figs.py proto                                  - прототип и подогнанная керамика
  figs.py final <fd_tag> <td_tag> <params.json>  - итог: КСВН, Смит, ДН, КУ/КПД, эскиз, 3D-вид"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle, Circle
from matplotlib.ticker import FuncFormatter
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(r"C:\WORK\bilet15")
OUT = ROOT / "fig"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.grid": True,
                     "grid.color": "0.85", "grid.linewidth": 0.5, "axes.unicode_minus": True})
CF = FuncFormatter(lambda v, p: ("%g" % v).replace(".", ",").replace("-", "−"))


def comma(ax, x=True, y=True):
    if x:
        ax.xaxis.set_major_formatter(CF)
    if y:
        ax.yaxis.set_major_formatter(CF)


def load(tag):
    d = np.load(ROOT / "runs" / tag / "data.npz")
    return d["f"] * 1000, d["s11"]


def vs(s):
    g = np.abs(s)
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def band(ax):
    ax.axvspan(1365, 1635, color="0.92", zorder=0)


def fig_proto():
    fig, ax = plt.subplots(figsize=(8, 4.6))
    band(ax)
    f, s = load("proto")
    ax.semilogy(f, vs(s), "k-", lw=1.5, label="Прототип: размеры таблицы 1, фидер 2,49 мм")
    f, s = load("ce25_003")
    ax.semilogy(f, vs(s), "k--", lw=1.5, label="Керамика εᵣ = 25: патчи и линия питания подогнаны под 1,5 ГГц")
    ax.axhline(1.4, color="k", ls=":", lw=1.2)
    ax.text(1010, 1.43, "КСВН 1,4", fontsize=9)
    ax.set_xlim(1000, 2500)
    ax.set_ylim(1, 120)
    ax.set_xlabel("Частота, МГц")
    ax.set_ylabel("КСВН")
    comma(ax)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), fontsize=9, ncol=1, frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "r1_keramika.png", dpi=200)
    fig, ax = plt.subplots(figsize=(8, 3.4))
    f, s = load("ce25_003")
    m = (f > 1455) & (f < 1495)
    ax.plot(f[m], vs(s)[m], "k-", lw=1.5)
    ax.axhline(1.4, color="k", ls=":", lw=1.2)
    ax.axhline(2.0, color="k", ls="--", lw=0.8)
    ax.text(1456, 1.45, "КСВН 1,4", fontsize=9)
    ax.text(1456, 2.05, "КСВН 2", fontsize=9)
    ax.set_ylim(1, 6)
    ax.set_xlabel("Частота, МГц")
    ax.set_ylabel("КСВН")
    comma(ax)
    fig.tight_layout()
    fig.savefig(OUT / "r1b_keramika_zoom.png", dpi=200)


def smith(ax):
    th = np.linspace(0, 2 * np.pi, 400)
    ax.plot(np.cos(th), np.sin(th), "k", lw=1)
    for r in (0.2, 0.5, 1, 2, 5):
        c, rad = r / (1 + r), 1 / (1 + r)
        ax.plot(c + rad * np.cos(th), rad * np.sin(th), color="0.8", lw=0.6)
    for x in (0.2, 0.5, 1, 2, 5):
        for sg in (1, -1):
            c = (1, sg / x)
            pts = c[0] + np.cos(th) / x, c[1] + np.sin(th) / x
            ins = pts[0] ** 2 + pts[1] ** 2 <= 1.0001
            ax.plot(np.where(ins, pts[0], np.nan), np.where(ins, pts[1], np.nan), color="0.8", lw=0.6)
    ax.plot([-1, 1], [0, 0], color="0.8", lw=0.6)
    ax.set_aspect("equal")
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.05, 1.05)
    ax.axis("off")


def fig_final(fd, td, P):
    mfd = json.load(open(ROOT / "runs" / fd / "metrics.json", encoding="utf-8"))
    # КСВН
    fig, ax = plt.subplots(figsize=(8, 4.2))
    band(ax)
    f, s = load(fd)
    ax.plot(f, vs(s), "k-", lw=1.8, label="Частотная область, тетраэдры")
    f2, s2 = load(td)
    ax.plot(f2, vs(s2), "k--", lw=1.2, label="Временная область, гексаэдры")
    ax.axhline(1.4, color="k", ls=":", lw=1.2)
    ax.text(1205, 1.42, "КСВН 1,4", fontsize=9)
    ax.set_xlim(1200, 1800)
    ax.set_ylim(1, 3)
    ax.set_xlabel("Частота, МГц")
    ax.set_ylabel("КСВН")
    comma(ax)
    ax.legend(loc="upper center", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "r2_itog_ksvn.png", dpi=200)
    sel = (f >= 1365) & (f <= 1635)
    print("КСВН max в полосе (FD) %.3f" % vs(s)[sel].max())
    # диаграмма Смита
    fig, ax = plt.subplots(figsize=(6, 6))
    smith(ax)
    rho = 0.4 / 2.4
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(rho * np.cos(th), rho * np.sin(th), "k:", lw=1.2)
    ax.text(rho * 0.72, rho * 0.75, "КСВН 1,4", fontsize=8)
    m = (f >= 1250) & (f <= 1750)
    ax.plot(s.real[m], s.imag[m], color="0.55", lw=1.0)
    ax.plot(s.real[sel], s.imag[sel], "k-", lw=2.0)
    offs = {1365: (-62, -16), 1500: (10, -14), 1635: (8, 10)}
    for fm in (1365, 1500, 1635):
        i = np.argmin(abs(f - fm))
        ax.plot(s.real[i], s.imag[i], "ko", ms=4)
        ax.annotate("%d МГц" % fm, (s.real[i], s.imag[i]), xytext=offs[fm], textcoords="offset points", fontsize=9,
                    arrowprops=dict(arrowstyle="-", lw=0.5))
    ax.set_xlim(-0.45, 0.45)
    ax.set_ylim(-0.45, 0.45)
    ax.text(-0.43, 0.41, "центральная область диаграммы Смита", fontsize=8)
    for r in (0.5, 1, 2):
        ax.text(r / (1 + r) - 1 / (1 + r) + 0.005, 0.005, ("R = %g" % (50 * r)).replace(".", ",") + " Ом", fontsize=7,
                color="0.5")
    fig.tight_layout()
    fig.savefig(OUT / "r3_smith.png", dpi=200)
    # ДН
    cz = ROOT / "runs" / fd / "ffcut.npz"
    if cz.exists():
        c = np.load(cz)
        th = c["th"]
        for plane, name, lo in (("E", "yz (плоскость E)", -60), ("H", "xz (плоскость H)", -40)):
            fig, ax = plt.subplots(figsize=(8, 4.4))
            styles = {"ff1365": ("k:", "1365 МГц"), "ff1500": ("k-", "1500 МГц"), "ff1635": ("k--", "1635 МГц")}
            for k, (st, lab) in styles.items():
                if k + "_%s_co" % plane not in c:
                    continue
                co, x = c[k + "_%s_co" % plane], c[k + "_%s_x" % plane]
                mx = co.max()
                ax.plot(th, 10 * np.log10(np.maximum(co / mx, 1e-9)), st, lw=1.6, label=lab + ", основная")
                ax.plot(th, 10 * np.log10(np.maximum(x / mx, 1e-9)), st[1:], lw=0.8, color="0.45", label=lab + ", кросс")
            ax.axhline(-3, color="k", lw=0.8)
            ax.text(-178, -2.6, "−3 дБ", fontsize=9)
            ax.set_xlim(-180, 180)
            ax.set_xticks(range(-180, 181, 30))
            ax.set_ylim(lo, 2)
            ax.set_xlabel("Угол θ, град")
            ax.set_ylabel("Нормированное усиление, дБ")
            ax.set_title("Сечение %s" % name, fontsize=11)
            comma(ax)
            ax.legend(loc="lower center", fontsize=8, ncol=3)
            fig.tight_layout()
            fig.savefig(OUT / ("r4_dn_%s.png" % plane), dpi=200)
    # КУ и КПД по частоте
    fr = sorted(float(k) for k in mfd["gmax_dbi"])
    if len(fr) >= 4:
        fig, ax = plt.subplots(figsize=(8, 3.8))
        band(ax)
        ax.plot([x * 1000 for x in fr], [mfd["gmax_dbi"]["%.3f" % x] for x in fr], "ko-", lw=1.6, ms=4)
        ax.set_xlabel("Частота, МГц")
        ax.set_ylabel("Реализованный КУ, дБи")
        ax.set_ylim(4, 9)
        comma(ax)
        a2 = ax.twinx()
        a2.plot([x * 1000 for x in fr], [mfd["eff"]["%.3f" % x][1] for x in fr], "ks--", lw=1.2, ms=4)
        a2.set_ylabel("Полный КПД")
        a2.set_ylim(0.4, 1.0)
        a2.grid(False)
        comma(a2, x=False)
        ax.legend([plt.Line2D([], [], color="k", marker="o"), plt.Line2D([], [], color="k", ls="--", marker="s")],
                  ["КУ (левая ось)", "полный КПД (правая ось)"], loc="lower center", fontsize=9)
        fig.tight_layout()
        fig.savefig(OUT / "r6_ku_kpd.png", dpi=200)
    if P.get("feed") != "ms":        # эскиз и 3D-вид - только для варианта со щелью
        sketch(P)
        view3d(P)


def sketch(P):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.8), gridspec_kw=dict(width_ratios=[1.25, 1]))
    By, hf, h1, h2, tb = P["By"], P["hf"], P["h1"], P["h2"], P["tb1"]
    a1.add_patch(Rectangle((-By / 2, -hf), By, hf, fc="0.85", ec="k"))
    a1.plot([-By / 2, -P["Ws"] / 2], [0, 0], "k", lw=2.5)
    a1.plot([P["Ws"] / 2, By / 2], [0, 0], "k", lw=2.5)
    a1.add_patch(Rectangle((-By / 2, h1 - tb), By, tb, fc="0.85", ec="k"))
    a1.add_patch(Rectangle((-By / 2, h1 + h2 - tb), By, tb, fc="0.85", ec="k"))
    a1.plot([-P["Ly1"] / 2, P["Ly1"] / 2], [h1, h1], "k", lw=3)
    a1.plot([-P["Ly2"] / 2, P["Ly2"] / 2], [h1 + h2, h1 + h2], "k", lw=3)
    a1.plot([-By / 2, P["Lst"]], [-hf, -hf], "k", lw=2.5)
    a1.text(-By / 2 + 2, -hf - 2.8, "линия 50 Ом и согласующая цепь (низ платы питания)", fontsize=8)
    a1.text(-By / 2 + 2, 0.6, "экран со щелью", fontsize=8)
    a1.text(-By / 2 + 2, h1 + 0.6, "нижний патч", fontsize=8)
    a1.text(-By / 2 + 2, h1 + h2 + 0.6, "верхний патч", fontsize=8)
    for z0, z1, xx, lab in ((0, h1, 70, "h1 = %s" % ("%.2f" % h1).replace(".", ",")),
                            (h1, h1 + h2, 70, "h2 = %s" % ("%.2f" % h2).replace(".", ","))):
        a1.annotate("", (xx, z0), (xx, z1), arrowprops=dict(arrowstyle="<->", lw=0.8))
        a1.text(xx + 2, (z0 + z1) / 2, lab, fontsize=8, va="center")
    a1.set_xlim(-By / 2 - 5, By / 2 + 5)
    a1.set_ylim(-hf - 5, h1 + h2 + 5)
    a1.set_xlabel("y, мм (ось питания)")
    a1.set_ylabel("z, мм")
    a1.set_title("а) сечение по оси питания (масштаб по z увеличен)", fontsize=10)
    a1.grid(False)
    comma(a1)
    a2.add_patch(Rectangle((-P["Bx"] / 2, -By / 2), P["Bx"], By, fc="none", ec="k"))
    a2.add_patch(Rectangle((-P["Wx2"] / 2, -P["Ly2"] / 2), P["Wx2"], P["Ly2"], fc="none", ec="k", lw=1.5,
                           label="верхний патч"))
    a2.add_patch(Rectangle((-P["Wx1"] / 2, -P["Ly1"] / 2), P["Wx1"], P["Ly1"], fc="none", ec="k", ls="--",
                           label="нижний патч"))
    a2.add_patch(Rectangle((-P["Ls"] / 2, -P["Ws"] / 2), P["Ls"], P["Ws"], fc="0.3", ec="k", label="щель в экране"))
    ys0 = P["yp"] + P["ys"] - P["lt"]
    y = -By / 2
    first = True
    for w, l in ((P["w"], (ys0 - P["l1"] - P["l2"]) - y), (P["w2"], P["l2"]), (P["w1"], P["l1"]),
                 (P["wt"], P["lt"] + P["Lst"])):
        a2.add_patch(Rectangle((-w / 2, y), w, l, fc="none", ec="0.35", lw=0.8, ls=(0, (3, 1.5)),
                               label="линия под экраном" if first else None))
        first = False
        y += l
    a2.set_xlim(-P["Bx"] / 2 - 5, P["Bx"] / 2 + 5)
    a2.set_ylim(-By / 2 - 5, By / 2 + 5)
    a2.set_aspect("equal")
    a2.set_xlabel("x, мм")
    a2.set_ylabel("y, мм")
    a2.set_title("б) вид сверху", fontsize=10)
    a2.legend(loc="upper left", fontsize=7)
    a2.grid(False)
    comma(a2)
    fig.tight_layout()
    fig.savefig(OUT / "r5_eskiz.png", dpi=200)


def box(ax, x0, x1, y0, y1, z0, z1, fc, alpha):
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
                  [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    f = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [2, 3, 7, 6], [1, 2, 6, 5], [0, 3, 7, 4]]
    ax.add_collection3d(Poly3DCollection([v[i] for i in f], facecolor=fc, edgecolor="k", lw=0.3, alpha=alpha))


def view3d(P):
    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection="3d")
    B, h1, h2, tb, hf = P["Bx"] / 2, P["h1"], P["h2"], P["tb1"], P["hf"]
    zs = 3.0     # растяжение по высоте для наглядности
    box(ax, -B, B, -B, B, -hf * zs, 0, "0.85", 0.35)
    box(ax, -B, B, -B, B, 0, 0.3, "0.6", 0.5)
    box(ax, -B, B, -B, B, (h1 - tb) * zs, h1 * zs, "0.9", 0.15)
    box(ax, -B, B, -B, B, (h1 + h2 - tb) * zs, (h1 + h2) * zs, "0.9", 0.15)
    box(ax, -P["Wx1"] / 2, P["Wx1"] / 2, -P["Ly1"] / 2, P["Ly1"] / 2, h1 * zs, h1 * zs + 0.4, "0.25", 0.9)
    box(ax, -P["Wx2"] / 2, P["Wx2"] / 2, -P["Ly2"] / 2, P["Ly2"] / 2, (h1 + h2) * zs, (h1 + h2) * zs + 0.4, "0.25", 0.9)
    box(ax, -P["Ls"] / 2, P["Ls"] / 2, -P["Ws"] / 2, P["Ws"] / 2, 0, 0.6, "1.0", 1.0)
    box(ax, -P["w"] / 2, P["w"] / 2, -B, P["Lst"], -hf * zs - 0.4, -hf * zs, "0.1", 1.0)
    ax.set_xlim(-B, B)
    ax.set_ylim(-B, B)
    ax.set_zlim(-10, (h1 + h2) * zs + 10)
    ax.set_box_aspect((1, 1, 0.55))
    ax.view_init(elev=24, azim=-58)
    ax.set_xlabel("x, мм")
    ax.set_ylabel("y, мм")
    ax.set_zticks([])
    ax.text(-B, -B, (h1 + h2) * zs + 8, "высота растянута в %g раза" % zs, fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "r0_vid3d.png", dpi=200)


if __name__ == "__main__":
    if sys.argv[1] == "proto":
        fig_proto()
    else:
        P = json.load(open(sys.argv[4], encoding="utf-8"))["P"]
        full = json.load(open(ROOT / "runs" / sys.argv[2] / "metrics.json", encoding="utf-8"))["params"]
        full.update(P)
        fig_final(sys.argv[2], sys.argv[3], full)
    print("ok")
