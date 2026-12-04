# -*- coding: utf-8 -*-
"""Эскиз итоговой антенны билета 26: вид сверху и разрез по оси x (размеры в мм).  python 3.12"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

ROOT = Path(r"C:\Users\koste\HFSS\bilet26")
X = json.load(open(ROOT / "final_x.json"))
num = lambda v: float(str(v).replace("mm", ""))
L1, W1, L2, W2, xf, ha, rd = (num(X[k]) for k in ("L1", "W1", "L2", "W2", "xf", "ha", "rd"))
h1, gd, t2, G = num(X["h1"]), num(X["gd"]), 1.0, 150.0
c = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12, "savefig.dpi": 300})
fig, (a, b) = plt.subplots(1, 2, figsize=(14, 6.6), gridspec_kw={"width_ratios": [1, 1.15]})

# ---- вид сверху
a.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#e8f1e4", ec="black", lw=1))
a.add_patch(Rectangle((-L2 / 2, -W2 / 2), L2, W2, fc="none", ec="#1f5fbf", lw=2, ls="--", label="патч 2 (верхний)"))
a.add_patch(Rectangle((-L1 / 2, -W1 / 2), L1, W1, fc="#c98a3c", ec="black", lw=1, alpha=0.9, label="патч 1 (нижний)"))
a.add_patch(Circle((xf, 0), rd, fc="#7a4a12", ec="black", lw=1, label="диск запитки (внутр. слой)"))
a.add_patch(Circle((xf, 0), 0.65, fc="white", ec="black", lw=0.8))
for (x0, y0, x1, y1, t, o, r) in ((-L1 / 2, -W1 / 2 - 6, L1 / 2, -W1 / 2 - 6, "L1 = %s" % c(L1), (0, -2.5), 0),
                                  (L1 / 2 + 3, -W1 / 2, L1 / 2 + 3, W1 / 2, "W1 = %s" % c(W1), (-2.6, 0), 90),
                                  (-L2 / 2, W2 / 2 + 5, L2 / 2, W2 / 2 + 5, "L2 = %s" % c(L2), (0, 2.5), 0),
                                  (L2 / 2 + 12, -W2 / 2, L2 / 2 + 12, W2 / 2, "W2 = %s" % c(W2), (2.6, 0), 90),
                                  (-G / 2, -G / 2 - 6, G / 2, -G / 2 - 6, "150", (0, -2.5), 0),
                                  (xf, 8, 0, 8, "%s" % c(abs(xf)), (0, 2.2), 0)):
    a.annotate("", (x1, y1), (x0, y0), arrowprops=dict(arrowstyle="<->", lw=0.8))
    a.text((x0 + x1) / 2 + o[0], (y0 + y1) / 2 + o[1], t, ha="center", va="center", rotation=r, fontsize=11)
a.text(xf, -rd - 3.5, "Ø%s" % c(2 * rd), ha="center", fontsize=11)
a.text(-G / 2 + 3, -G / 2 + 4, "диск выступает за край патча 1 на %s мм" % c(rd - (L1 / 2 + xf)), fontsize=10)
a.plot([0], [0], "+", color="black", ms=10)
a.legend(loc="upper right", fontsize=9.5, framealpha=1)
a.set_aspect("equal"); a.set_xlim(-G / 2 - 8, G / 2 + 14); a.set_ylim(-G / 2 - 14, G / 2 + 8)
a.set_xlabel("x, мм"); a.set_ylabel("y, мм"); a.set_title("Вид сверху", fontsize=13)

# ---- разрез по y = 0 (масштаб по z увеличен)
k = 3.0
z = lambda v: v * k
b.add_patch(Rectangle((-G / 2, z(0)), G, z(h1 - gd), fc="#cfe3c4", ec="black", lw=0.8))
b.add_patch(Rectangle((-G / 2, z(h1 - gd)), G, z(gd), fc="#b6d3a6", ec="black", lw=0.8))
b.add_patch(Rectangle((-G / 2, z(h1 + ha)), G, z(t2), fc="#cfe3c4", ec="black", lw=0.8))
b.plot([-G / 2, G / 2], [0, 0], color="#7a4a12", lw=3)
b.plot([-L1 / 2, L1 / 2], [z(h1)] * 2, color="#c98a3c", lw=3)
b.plot([-L2 / 2, L2 / 2], [z(h1 + ha)] * 2, color="#1f5fbf", lw=3)
b.plot([xf - rd, xf + rd], [z(h1 - gd)] * 2, color="#7a4a12", lw=3)
b.add_patch(Rectangle((xf - 0.65, -z(4)), 1.3, z(4) + z(h1 - gd), fc="#888", ec="black", lw=0.6))
b.add_patch(Rectangle((xf - 2.2, -z(4)), 4.4, z(4), fc="none", ec="black", lw=0.8))
b.text(xf, -z(4) - 3, "коаксиал 50 Ом", ha="center", va="top", fontsize=11)
ann = [(h1 + ha + t2 + 2.5, "плата 2: FR-4 1,0 мм, патч 2 снизу"), (h1 + ha / 2, "воздух (стойки) %s мм" % c(ha)),
       (h1 + 0.9, "патч 1 на плате 1"), (h1 - gd / 2 - 0.2, "FR-4 %s мм (над диском)" % c(gd)),
       ((h1 - gd) / 2, "FR-4 %s мм (2,0 + 2,0 + 1,5)" % c(h1 - gd)), (-1.3, "земля")]
for zz, t in ann:
    b.text(G / 2 + 3, z(zz), t, va="center", fontsize=10.5)
b.set_xlim(-G / 2 - 5, G / 2 + 92); b.set_ylim(-z(8), z(h1 + ha + t2 + 6))
b.set_yticks([z(v) for v in (0, h1, h1 + ha + t2)])
b.set_yticklabels([c(v) for v in (0, h1, h1 + ha + t2)])
b.set_xlabel("x, мм"); b.set_ylabel("z, мм (масштаб по z ×3)"); b.set_title("Разрез по оси x (y = 0)", fontsize=13)
b.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(ROOT / "fig" / "Эскиз.png"); plt.close(fig)
print("ok")

