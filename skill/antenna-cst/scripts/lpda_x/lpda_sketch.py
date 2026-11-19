# -*- coding: utf-8 -*-
"""Эскиз печатной ЛПА по переменным прогона (вид сверху: верхний слой тёмный, нижний светлый).
  lpda_sketch.py tag [fig_name]   (python 3.12)"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

ROOT = Path(r"C:\Users\koste\HFSS\LPDA_X")
TAG = sys.argv[1]
NAME = sys.argv[2] if len(sys.argv) > 2 else "sketch.png"
j = json.load(open(ROOT / "res" / TAG / "s11.json"))
V = {k: float(v) * (1e3 if abs(float(v)) < 1 and k not in ("tau", "sig", "ta", "N") else 1) for k, v in j["vars"].items()}
N = int(j["N"])
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12, "savefig.dpi": 300})
c = lambda v, n=2: ("%.*f" % (n, v)).replace(".", ",")

L = [V["Ld%d" % k] for k in range(1, N + 1)]
Z = [V["zd%d" % k] for k in range(1, N + 1)]
W = [V["wd%d" % k] for k in range(1, N + 1)]
wb, dfront, dback, mx = V["wb"], V["dfront"], V["dback"], V["mx"]
zb0 = Z[0] - V["w1"] / 2 - dback
TOP, BOT = "#b5651d", "#f2c48d"
fig, ax = plt.subplots(figsize=(10, 5.2))
# плата
ax.add_patch(Rectangle((zb0, -L[0] / 2 - mx), dfront - zb0, L[0] + 2 * mx, fc="#e8f1e4", ec="black", lw=1.0, zorder=0))
# нижний слой
ax.add_patch(Rectangle((zb0, -wb / 2), dfront - zb0, wb, fc=BOT, ec="black", lw=0.6, zorder=1))
for k in range(N):
    s = 1 if (k + 1) % 2 else -1
    ax.add_patch(Rectangle((Z[k] - W[k] / 2, 0), W[k], -s * L[k] / 2, fc=BOT, ec="black", lw=0.6, zorder=1))
# верхний слой (штанга смещена на 0 - лежит над нижней; показана штриховкой по контуру)
ax.add_patch(Rectangle((zb0, -wb / 2), dfront - zb0, wb, fc=TOP, ec="black", lw=0.8, zorder=2, alpha=0.85))
for k in range(N):
    s = 1 if (k + 1) % 2 else -1
    ax.add_patch(Rectangle((Z[k] - W[k] / 2, 0), W[k], s * L[k] / 2, fc=TOP, ec="black", lw=0.6, zorder=2))
# короткозамыкатель
ax.plot([zb0 + 0.3], [0], "o", ms=4, mfc="white", mec="black", zorder=4)
# порт
ax.add_patch(Polygon([[dfront, -0.9], [dfront + 1.6, 0], [dfront, 0.9]], fc="red", ec="none", zorder=5))
ax.text(dfront + 0.6, -1.4, "порт 50 Ом", va="top", fontsize=11)
ax.annotate("", (dfront + 6.5, -L[0] / 2 + 1), (dfront + 2, -L[0] / 2 + 1), arrowprops=dict(arrowstyle="-|>", lw=1.6))
ax.text(dfront + 4.2, -L[0] / 2 + 1.6, "максимум ДН", ha="center", fontsize=11)
# размеры
def dim(x0, y0, x1, y1, txt, off=(0, 0), rot=0):
    ax.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="<->", lw=0.8))
    ax.text((x0 + x1) / 2 + off[0], (y0 + y1) / 2 + off[1], txt, ha="center", va="center", fontsize=11, rotation=rot,
            bbox=dict(fc="white", ec="none", pad=0.5))
dim(Z[0] - 2.2, -L[0] / 2, Z[0] - 2.2, L[0] / 2, "L$_1$ = %s" % c(L[0]), (-1.2, 0), 90)
xe = dfront + 4.5
for sg in (-1, 1):
    ax.plot([Z[-1], xe + 0.4], [sg * L[-1] / 2] * 2, color="black", lw=0.5)
dim(xe, -L[-1] / 2, xe, L[-1] / 2, "L$_{%d}$ = %s" % (N, c(L[-1])), (1.0, 0), 90)
dim(Z[0], L[0] / 2 + mx + 1.2, Z[-1], L[0] / 2 + mx + 1.2, "%s" % c(Z[-1] - Z[0], 1))
dim(zb0, -L[0] / 2 - mx - 1.2, dfront, -L[0] / 2 - mx - 1.2, "%s" % c(dfront - zb0, 1))
for k in range(N):
    ax.text(Z[k], (L[k] / 2 + 0.6) * (1 if (k + 1) % 2 else -1), str(k + 1), ha="center",
            va="bottom" if (k + 1) % 2 else "top", fontsize=9)
ax.add_patch(Rectangle((0, 0), 0, 0, fc=TOP, ec="black", label="верхний слой"))
ax.add_patch(Rectangle((0, 0), 0, 0, fc=BOT, ec="black", label="нижний слой"))
ax.legend(loc="lower right", fontsize=10, framealpha=1)
ax.set_aspect("equal"); ax.set_xlim(zb0 - 4, dfront + 9); ax.set_ylim(-L[0] / 2 - mx - 3, L[0] / 2 + mx + 3)
ax.set_xlabel("z, мм"); ax.set_ylabel("x, мм"); ax.grid(alpha=0.3)
fig.tight_layout()
out = ROOT / "fig" / TAG; out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / NAME); plt.close(fig)
print("ok", out / NAME)
