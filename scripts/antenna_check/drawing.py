# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, FancyArrowPatch
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 7))
H, WT, WB, GAP, DG = 200.0, 212.0, 19.0, 1.5, 140.0
# --- вид спереди ---
tr = Polygon([(-WB/2, GAP), (WB/2, GAP), (WT/2, GAP+H), (-WT/2, GAP+H)],
             closed=True, facecolor="#d9a441", edgecolor="#8a6420", lw=1.6)
ax1.add_patch(tr)
ax1.add_patch(plt.Rectangle((-DG/2, -6), DG, 6, facecolor="#b0b7bd", edgecolor="#6b7177", lw=1.4))
ax1.plot([0, 0], [-6, GAP], color="#c0392b", lw=2.5, solid_capstyle="butt")
ax1.plot(0, -3, marker="o", ms=7, color="#c0392b")
def dim(ax, x1, y1, x2, y2, text, off=0, va="center", ha="center", col="#1f5fbf"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="<->", color=col, lw=1.2))
    ax.text((x1+x2)/2, (y1+y2)/2+off, text, color=col, fontsize=9.5, ha=ha, va=va,
            bbox=dict(fc="white", ec="none", pad=1.2))
dim(ax1, -WT/2, GAP+H+14, WT/2, GAP+H+14, u"верх 212 мм", off=5)
dim(ax1, -WB/2-30, GAP, WB/2-30+30, GAP, u"", off=0, col="white")
ax1.annotate(u"низ 19 мм", xy=(0, GAP), xytext=(52, -30), fontsize=9.5, color="#1f5fbf",
             arrowprops=dict(arrowstyle="->", color="#1f5fbf", lw=1.2))
dim(ax1, WT/2+22, GAP, WT/2+22, GAP+H, u"", col="#1f5fbf")
ax1.text(WT/2+27, GAP+H/2, u"высота\n200 мм", color="#1f5fbf", fontsize=9.5, va="center")
dim(ax1, -DG/2, -14, DG/2, -14, u"земля Ø140 мм", off=-9)
ax1.annotate(u"зазор 1,5 мм", xy=(-WB/2-1, GAP/2), xytext=(-104, 34), fontsize=9.5, color="#c0392b",
             arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.2))
ax1.annotate(u"SMA снизу", xy=(0, -3), xytext=(-104, -34), fontsize=9.5, color="#c0392b",
             arrowprops=dict(arrowstyle="->", color="#c0392b", lw=1.2))
ax1.set_xlim(-135, 135); ax1.set_ylim(-52, 240); ax1.set_aspect("equal"); ax1.axis("off")
ax1.set_title(u"Вид спереди", fontsize=12)
# --- вид сверху ---
ax2.add_patch(Circle((0, 0), DG/2, facecolor="#b0b7bd", edgecolor="#6b7177", lw=1.4))
ax2.add_patch(plt.Rectangle((-WT/2, -1.2), WT, 2.4, facecolor="#d9a441", edgecolor="#8a6420", lw=1.4))
ax2.plot(0, 0, marker="o", ms=8, color="#c0392b")
ax2.annotate(u"лист 0,4 мм,\nстоит вертикально", xy=(70, 0), xytext=(58, 52), fontsize=9.5,
             color="#8a6420", arrowprops=dict(arrowstyle="->", color="#8a6420", lw=1.2))
ax2.annotate(u"диск 0,5 мм", xy=(-49, -49), xytext=(-128, -86), fontsize=9.5, color="#6b7177",
             arrowprops=dict(arrowstyle="->", color="#6b7177", lw=1.2))
ax2.set_xlim(-135, 135); ax2.set_ylim(-100, 100); ax2.set_aspect("equal"); ax2.axis("off")
ax2.set_title(u"Вид сверху", fontsize=12)
fig.suptitle(u"Пластинчатый монополь,  КСВН 1,84 / 1,68   —   две детали из листа", fontsize=13)
fig.tight_layout()
out = r"C:\WORK\antenna_check\cst_run\export\antenna_drawing.png"
fig.savefig(out, dpi=150, facecolor="white"); print("saved", out)
