# -*- coding: utf-8 -*-
"""v15: излучатели в треугольной сетке 37 (шаг 7,2 мм): сектор узкого луча E/H/диагональ (УБЛ <= -10 дБ и
активный КСВН <= 1,5, у излучателя с головкой — только по УБЛ) и КНД по нормали (среднее 33–35 ГГц).
Данные: итог/scan_pp_hex37_d7p2_{G,K,U,U10,U5,D,GD}.json -> paper/fig/fig_v15b_rads.png, paper/fig_v15b_rads.json"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = r"C:\WORK\reshetca7"
RADS = [("G", "ступенчато-конусный"), ("K", "конусный"), ("U", "укороченный (конус 16 мм)"),
        ("U10", "укороченный, конус 10 мм"), ("U5", "укороченный, конус 5 мм"), ("D", "с головкой*"),
        ("GD", "гибрид: 7 с головкой + 30 ст.-кон.")]


def sector(n, vswr=True):
    out = {}
    for p in "EHD":
        s, vm = 0, 0.0
        for r in sorted(n[p]["rows"], key=lambda r: r["th0"]):
            if r["worst"] > -10 or (vswr and r["vswr"] > 1.5):
                break
            s, vm = r["th0"], max(vm, r["vswr"])
        out[p] = s
    return out


res = {}
for k, nm in RADS:
    d = json.load(open(os.path.join(BASE, "итог", "scan_pp_hex37_d7p2_%s.json" % k), encoding="utf-8"))["narrow"]
    sec = sector(d, vswr=(k != "D"))
    s_all = sector(d, vswr=False)
    vs = max(r["vswr"] for p in "EHD" for r in d[p]["rows"] if r["th0"] <= s_all[p])
    res[k] = {"name": nm, "sector": sec, "sector_sll": s_all, "vswr": vs,
              "D0": float(np.mean([d["E"]["rows"][0]["D"][f] for f in ("33", "34", "35")]))}
    print(k, res[k])
json.dump(res, open(os.path.join(BASE, "paper", "fig_v15b_rads.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, (ax, bx) = plt.subplots(1, 2, figsize=(6.3, 3.1), sharey=True, gridspec_kw={"width_ratios": [3.2, 1]})
y = np.arange(len(RADS))[::-1]
h = 0.26
STY = {"E": dict(fc="white", ec="k", hatch=""), "H": dict(fc="0.55", ec="k", hatch=""), "D": dict(fc="white", ec="k", hatch="/////")}
LAB = {"E": "E-плоскость", "H": "H-плоскость", "D": "диагональ"}
for j, p in enumerate("EHD"):
    v = [res[k]["sector"][p] for k, _ in RADS]
    ax.barh(y + (1 - j) * h, v, height=h * 0.92, lw=0.6, label=LAB[p], **STY[p])
    for yy, vv in zip(y + (1 - j) * h, v):
        ax.text(vv + 0.6, yy, "%d" % vv, va="center", fontsize=6.3)
ax.axvline(20, color="0.35", lw=0.8, ls="--")
ax.text(20.4, y[0] + 0.55, "±20°", fontsize=6.5, color="0.25", va="center")
ax.set_yticks(y)
ax.set_yticklabels([nm for _, nm in RADS], fontsize=7)
ax.set_xlim(0, 50)
ax.set_ylim(-0.6, len(RADS) - 0.1)
ax.set_xlabel("сектор узкого луча, град")
ax.grid(axis="x", lw=0.3, color="0.85")
ax.set_axisbelow(True)
ax.legend(fontsize=6.5, loc="lower right", frameon=True, framealpha=0.95, edgecolor="0.7")
dv = [res[k]["D0"] for k, _ in RADS]
bx.plot(dv, y, "ko", ms=4.5, mfc="white", mew=0.9)
for yy, vv in zip(y, dv):
    bx.text(vv, yy + 0.22, ("%.1f" % vv).replace(".", ","), ha="center", fontsize=6.3)
bx.set_xlim(23.2, 25.2)
bx.set_xticks([23.5, 24.0, 24.5, 25.0])
bx.set_xticklabels(["23,5", "24", "24,5", "25"])
bx.set_xlabel("КНД, дБи")
bx.grid(axis="x", lw=0.3, color="0.85")
fig.tight_layout(w_pad=0.6)
fig.savefig(os.path.join(BASE, "paper", "fig", "fig_v15b_rads.png"), dpi=300)
