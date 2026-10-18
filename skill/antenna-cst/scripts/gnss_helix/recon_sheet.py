# -*- coding: utf-8 -*-
"""Восстановленная геометрия: вид сбоку (развёртка витков), вид сверху (ввод), таблица размеров с источником.
python recon_sheet.py <tag> -> recon_<tag>.png"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Wedge, Polygon

sys.path.insert(0, r"C:\WORK\gnss_helix")
import glib  # noqa: E402

plt.rcParams.update({"font.family": "Arial", "font.size": 10.5})
cm = lambda s: re.sub(r"(\d)\.(\d)", r"\1,\2", s)       # десятичная запятая
INK, TEAL, COP, GR, PINK = "#1A2328", "#1B7F86", "#C9783A", "#7A8C94", "#E8A598"
tag = sys.argv[1]
P = glib.full(json.load(open(glib.RUNS / tag / "params.json", encoding="utf-8")))
R, rw, rf, hl, ha = P["R"], P["rw"], P["rf"], P["hl"], max(P["ha"], P["hl"])
dlow, z1, nt, pitch, s = P["dlow"], P["z1"], P["nt"], P["pitch"], float(P["hand"])
zend = z1 + nt * pitch

fig = plt.figure(figsize=(15, 8.2), dpi=150)
a1 = fig.add_axes([0.03, 0.08, 0.36, 0.84])
a2 = fig.add_axes([0.40, 0.30, 0.26, 0.62])
a3 = fig.add_axes([0.67, 0.08, 0.32, 0.84])
for a in (a1, a2, a3):
    a.axis("off")
# --- вид сбоку: экран, каркас, обтекатель, провод (проекция на плоскость xz)
a1.set_aspect("equal")
tp, gR = P["tp"], P["gR"]
a1.add_patch(Rectangle((-gR, -tp), 2 * gR, tp, fc="#C9D1D6", ec=INK, lw=0.8))
a1.add_patch(Rectangle((-P["Rf"], 0), 2 * P["Rf"], P["hf"], fc="#F2EEDF", ec=INK, lw=0.8))
pts = np.array(glib.radome_profile(P))
a1.add_patch(Polygon(np.c_[pts[:, 0], pts[:, 1]], closed=True, fc="#DCE8F5", ec=GR, lw=0.8, alpha=0.6))
a1.add_patch(Polygon(np.c_[-pts[:, 0], pts[:, 1]], closed=True, fc="#DCE8F5", ec=GR, lw=0.8, alpha=0.6))
# провод: низкий участок, первый виток, регулярные
ph = math.pi
seg = []
th = np.linspace(0, math.radians(dlow), 40)
seg.append((ph + s * th, np.linspace(ha, hl, 40)))
ph1 = ph + s * math.radians(dlow)
th = np.linspace(0, math.radians(P["dramp"]), 120)
seg.append((ph1 + s * th, np.linspace(hl, z1, 120)))
ph2 = ph1 + s * math.radians(P["dramp"])
th = np.linspace(0, 2 * math.pi * nt, 400)
seg.append((ph2 + s * th, z1 + pitch * th / (2 * math.pi)))
for k, (pp, zz) in enumerate(seg):
    x, y = R * np.cos(pp), R * np.sin(pp)
    front = y < 0
    xs, zs = np.where(front, x, np.nan), np.where(front, zz, np.nan)
    xb, zb = np.where(~front, x, np.nan), np.where(~front, zz, np.nan)
    a1.plot(xb, zb, color=COP, lw=1, ls=":", alpha=0.7)
    a1.plot(xs, zs, color=COP if k else "#B5532A", lw=2.2)
a1.plot([-rf, -rf], [0, ha], color="#B5532A", lw=2.2)
for z, t in ((zend, "конец z = %.1f" % zend), (hl, "низкий участок h = %.1f" % hl)):
    a1.annotate(cm(t), (R if z > 5 else -R, z), (gR + 4, z + (3 if z > 5 else -2)), fontsize=9.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=GR, lw=0.6))
a1.text(0, P["Hr"] + 3, "обтекатель H 75, стенка 3", ha="center", color=GR, fontsize=9.5)
a1.text(0, -tp - 8, cm("экран Ø%.1f × %.0f" % (2 * gR, tp)), ha="center", fontsize=9.5)
a1.set_xlim(-gR - 3, gR + 45)
a1.set_ylim(-tp - 12, P["Hr"] + 8)
a1.set_title("Вид сбоку (провод: сплошной — спереди, пунктир — сзади)", fontsize=11, loc="left")
# --- вид сверху: ввод
a2.set_aspect("equal")
a2.add_patch(Circle((0, 0), gR, fc="#E7EBEE", ec=INK, lw=0.8))
a2.add_patch(Circle((0, 0), P["Rf"], fc="#F2EEDF", ec=INK, lw=0.8))
a2.add_patch(Circle((0, 0), P["Rf"] - P["tw"], fc="white", ec=INK, lw=0.6))
st = 180 - dlow if s < 0 else 180
a2.add_patch(Wedge((0, 0), R + P["rtv_w"], st, st + dlow, width=P["rtv_w"], fc=PINK, ec="none", alpha=0.9))
th = np.linspace(0, math.radians(dlow), 40)
a2.plot(R * np.cos(math.pi + s * th), R * np.sin(math.pi + s * th), color="#B5532A", lw=2.5)
a2.plot([-rf, -R], [0, 0], color="#B5532A", lw=2.5)
a2.add_patch(Circle((-rf, 0), 3.35, fc="white", ec=INK, lw=0.8))
a2.add_patch(Circle((-rf, 0), 1.0, fc=COP, ec="none"))
xs_, ys_ = R * math.cos(math.pi + s * math.radians(dlow)), R * math.sin(math.pi + s * math.radians(dlow))
a2.add_patch(Circle((xs_, ys_), 2.0, fc="#BFC6CB", ec=INK, lw=0.6))
a2.annotate(cm("жила N в отверстии\n(фторопласт Ø6,7), r = %.1f" % rf), (-rf, 0), (-gR + 2, gR - 6), fontsize=9,
            arrowprops=dict(arrowstyle="->", color=GR, lw=0.6))
a2.annotate("нижний винт —\nначало витков", (xs_, ys_), (5, -gR + 10), fontsize=9,
            arrowprops=dict(arrowstyle="->", color=GR, lw=0.6))
a2.text(-R - 2, -22, "%.0f°" % dlow, color="#B5532A", fontsize=11, weight="bold")
a2.text(0, gR + 3, "Вид сверху: ввод и герметик (розовый)", ha="center", fontsize=11)
a2.set_xlim(-gR - 2, gR + 2)
a2.set_ylim(-gR - 2, gR + 8)
# --- таблица
rows = [("Экран", "Ø%.1f × %.0f, алюминий" % (2 * gR, tp), "замер / заказчик"),
        ("Каркас", "Ø50,4, высота %.1f, стенка 3, печать εr 2,7" % P["hf"], "замер, оценка"),
        ("Провод", "Ø1,25 медь, в пазах на радиусе %.2f" % R, "заказчик"),
        ("Навивка", "ЛЕВАЯ → LHCP вверх", "фото 3, 4, 7"),
        ("Витки", "4 между винтами: 1-й с подъёмом %.1f→%.1f,\nзатем %.0f по %.2f мм до z = %.1f" % (hl, z1, nt, pitch, zend),
         "фото 7 + подгонка"),
        ("Ввод", "жила N на r = %.1f; провод на h = %.1f (зазор %.1f)\nдугой %.0f° до нижнего винта" % (rf, hl, hl - rw, dlow),
         "фото 9 + подгонка"),
        ("Герметик", "RTV εr≈3 вдоль ввода, ширина %.1f мм —\nчетвертьволновый трансформатор ≈ 72 Ом" % P["rtv_w"], "фото 7, 9 + подгонка"),
        ("Обтекатель", "H 75, стенка 3, Ø у осн. %.0f, εr 2,9 (оценка)" % (2 * P["Rb"]), "заказчик + фото 1")]
a3.text(0, 0.97, "Восстановленные размеры (мм)", fontsize=13, weight="bold", transform=a3.transAxes)
y = 0.90
for nm, val, src in rows:
    a3.text(0.0, y, nm, fontsize=10.5, weight="bold", transform=a3.transAxes, va="top")
    val = cm(val)
    a3.text(0.20, y, val, fontsize=10, transform=a3.transAxes, va="top")
    a3.text(0.20, y - 0.032 * (1 + val.count("\n")), src, fontsize=9, color=TEAL, transform=a3.transAxes, va="top",
            style="italic")
    y -= 0.075 + 0.03 * val.count("\n")
fig.savefig(Path(r"C:\WORK\gnss_helix") / ("recon_%s.png" % tag))
print("ok")
