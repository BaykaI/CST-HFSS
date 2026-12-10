# -*- coding: utf-8 -*-
"""Состав плат антенны по параметрам расчёта: каждая плата, медь на верхней и нижней стороне, односторонняя или
двусторонняя. Несколько вариантов в одном рисунке (по строке на вариант).
  python boards.py тег1[:подпись] [тег2[:подпись] ...] [--out файл.png]"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle

sys.path.insert(0, r"C:\WORK\cube_ant")
import topo  # noqa: E402

args = sys.argv[1:]
out = Path(args[args.index("--out") + 1]) if "--out" in args else Path(r"C:\WORK\cube_ant\устойчивость\платы.png")
items = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--out")]
CU, FR, BG = (0.85, 0.53, 0.18), (0.80, 0.91, 0.78), (1, 1, 1)


def boards_of(P):
    """[(имя, контур rect, толщина, медь сверху маска, медь снизу маска, штыри (x, y, r))]"""
    zt = float(P.get("g_air", 0) or 0) + float(P.get("t_p", 1.5))
    tcu = float(P.get("t_cu", 0.035))
    sheets = P.get("sheets") or []
    lp, wp = float(P.get("Lp", 130)), float(P.get("Wp", 130))
    res = [("нижняя плата", [-lp / 2, lp / 2, -wp / 2, wp / 2], float(P.get("t_p", 1.5)),
            topo.copper(P.get("cu") or [], "gnd"), np.zeros_like(topo.X, bool), 0.0, None)]
    names = ["плата шляпы", "плата диска", "плата 4"]
    for i, s in enumerate(sorted(P.get("slabs") or [], key=lambda q: float(q["h"]))):
        b, t = float(s["h"]), float(s["h"]) + float(s["t"])
        levels = sorted({round(float(q["h"]), 3) for q in sheets if "h" in q and not q.get("cut")})
        top = np.zeros_like(topo.X, bool)
        bot = np.zeros_like(topo.X, bool)
        for lv in levels:
            m = topo.copper(sheets, "s", level=lv, tcu=tcu)
            m &= topo.mask({"rect": s["rect"]})
            if abs(lv - t) < 0.06:
                top |= m
            elif abs(lv + tcu - b) < 0.06:
                bot |= m
        res.append((names[min(i, 2)], s["rect"], float(s["t"]), top, bot, b, t))
    return res


rows = []
for it in items:
    tag, _, cap = it.partition(":")
    P, _m = topo.load_params(tag)
    rows.append((tag, cap or tag, P, boards_of(P)))

ncol = max(len(r[3]) for r in rows) * 2
fig, axs = plt.subplots(len(rows), ncol, figsize=(2.9 * ncol, 3.4 * len(rows) + 0.8), squeeze=False)
for ri, (tag, cap, P, bl) in enumerate(rows):
    n2 = 0
    for bi, (nm, rc, t, top, bot, zb, ztp) in enumerate(bl):
        kind = "двусторонняя" if (top.any() and bot.any()) else "односторонняя"
        for side, m in (("сверху", top), ("снизу", bot)):
            ax = axs[ri][2 * bi + (0 if side == "сверху" else 1)]
            img = np.ones(topo.X.shape + (3,))
            inb = topo.mask({"rect": rc})
            img[inb] = FR
            img[m] = CU
            ax.imshow(img, origin="lower", extent=topo.EXT, interpolation="nearest")
            x1, x2, y1, y2 = rc
            ax.add_patch(Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec="#2e6b2e", lw=0.8))
            for p in P.get("pins") or []:
                h1, h2 = float(p.get("h1", 0)), float(p["h2"])
                touches = (bi == 0 and h1 < 0.05) or (bi > 0 and (abs(h2 - ztp) < 0.1 or abs(h1 - zb) < 0.1 or abs(h1 - ztp) < 0.1 or (h1 < zb and h2 > ztp)))
                if touches:
                    ax.add_patch(Circle((float(p["x"]), float(p["y"])), max(float(p.get("r", 0.5)) + 0.1, 0.6), fc="k", ec="k", lw=0))
            ax.add_patch(Circle((float(P.get("xf", 0)), float(P.get("yf", 0))), 0.8, fc="#d01c1c", ec="k", lw=0.3))
            V = max(abs(v) for v in rc) + 3
            ax.set_xlim(-V, V)
            ax.set_ylim(-V, V)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
            sz = "%g×%g" % (round(x2 - x1, 1), round(y2 - y1, 1))
            ax.set_title("%s\n%s×%s мм, медь %s%s" % (nm, sz.replace(".", ","), ("%g" % t).replace(".", ","), side,
                         "" if m.any() else ": нет"), fontsize=7.5)
            if side == "сверху":
                ax.text(0.02, 0.02, kind, transform=ax.transAxes, fontsize=8, color="#a01010" if kind == "двусторонняя" else "#1f4e9c",
                        bbox=dict(fc="white", ec="none", alpha=0.8))
        n2 = 2 * (bi + 1)
    for k in range(n2, ncol):
        axs[ri][k].axis("off")
    n_two = sum(1 for b in bl if b[3].any() and b[4].any())
    axs[ri][0].annotate("%s: плат %d, двусторонних %d, односторонних %d" % (cap, len(bl), n_two, len(bl) - n_two),
                        (0, 1.32), xycoords="axes fraction", fontsize=10, fontweight="bold")
fig.suptitle("Платы антенны: медь сверху и снизу каждой платы (оранжевая медь, зелёный FR4, чёрные точки штыри, красная питание)",
             fontsize=10, y=0.995)
fig.tight_layout(rect=(0, 0, 1, 0.96))
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out, dpi=130)
print(out)
