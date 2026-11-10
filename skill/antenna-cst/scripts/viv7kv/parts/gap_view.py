# -*- coding: utf-8 -*-
"""Как держится зазор развязки (разомкнутая рамка): ребро корпуса в зазоре + ПЭ-штифт через перекладину + крышка.
python gap_view.py <tag> -> img/gap_fix.png"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import render as R  # noqa: E402

plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]
D = Path(__file__).parent
tag = sys.argv[1]
I = json.load(open(D / ("parts_%s.json" % tag), encoding="utf-8"))
d = I["_P"]["dcx"]
yb, wl = d["yb"], d["wl"]
px, py = d["pin"]
gap = d["gap_to_tube"]
ACC, INK, MUT = "#c0392b", "#1d2733", "#5b6675"
base = [("p1_lapa_prav", "metal"), ("p2_lapa_lev", "metal"), ("p3_trubka", "brass"), ("p4_pe", "pe"),
        ("p4_core", "copper"), ("p4_jacket", "jacket"), ("p4_braid_asm", "braid")]
foc = (-6, yb + 3, 4)
img1, pj1 = R.render(base + [("p5_korpus", "body")] + [("p6_kryshka", "lid", 1.0, (0, 0, 22))],
                     view=(0.4, -0.75, 0.52), up=(0, 0, 1), focus=foc, zoom=5.0, size=(1100, 820))
img2, pj2 = R.render(base + [("p5_korpus", "body")], view=(0.25, -0.35, 0.9), focus=(-7, yb + 3, 0), zoom=9.0,
                     size=(1100, 820))
fig = plt.figure(figsize=(16, 7.6), dpi=110)
fig.text(0.015, 0.965, "Как держится зазор развязки по постоянному току", fontsize=22, weight="bold", color=INK, va="top")
fig.text(0.015, 0.905, "Левая перекладина не доходит до трубки на %.0f мм; положение металла задаёт корпус вкладыша "
         "(ПЭ), а не пайка" % gap, fontsize=13, color=MUT, va="top")
for k, (img, pj, marks, cap) in enumerate((
        (img1, pj1, [((-6.9, yb + wl / 2, 0), "ребро корпуса %.0f мм\nв зазоре (сплошной ПЭ)" % gap, (-260, 120)),
                     ((px, py, 3.5), "ПЭ-штифт Ø3 корпуса\nсквозь перекладину", (-230, -120)),
                     ((px, py, 22 + 6.5), "в крышке — ответное\nотверстие под штифт", (200, -90)),
                     ((4.6, yb + 3, 1.5), "правая перекладина\nприпаяна к трубке", (200, 120))],
         "крышка поднята; зазор и штифт в корпусе"),
        (img2, pj2, [((-6.9, yb + wl / 2, 1.5), "ребро %.0f мм" % gap, (-90, -150)),
                     ((px, py, 1.5), "штифт", (-160, 100)),
                     ((-12, yb + wl, 1.5), "гнездо перекладины\n(±0,1 мм, на смазке)", (-200, -120))],
         "вид сверху на корпус с уложенным металлом"))):
    ax = fig.add_axes([0.01 + 0.495 * k, 0.03, 0.48, 0.82])
    ax.imshow(img)
    ax.set_xlim(0, img.shape[1])
    ax.set_ylim(img.shape[0], 0)
    ax.axis("off")
    ax.set_title(cap, fontsize=12, color=MUT)
    for p, txt, (dx, dy) in marks:
        x, y = pj(p)
        ax.annotate(txt, (x, y), (x + dx, y + dy), fontsize=11.5, color=INK, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=ACC, lw=1.0),
                    arrowprops=dict(arrowstyle="-|>", color=ACC, lw=1.4, shrinkA=2, shrinkB=3, mutation_scale=14))
out = D / "img" / "gap_fix.png"
fig.savefig(out, dpi=110)
print(out)
