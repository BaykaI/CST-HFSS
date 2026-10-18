# -*- coding: utf-8 -*-
"""Разметка фото 7: витки (по пикселям меди), винты, ввод, навивка. -> photo_trace.png"""
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "Arial", "font.size": 12})
im = Image.open(r"C:\WORK\gnss_helix\photo\p7.jpg").convert("RGB")
x0, y0, x1, y1 = 1700, 1850, 2560, 2620
c = np.asarray(im.crop((x0, y0, x1, y1)))
a = np.asarray(im).astype(int)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
cop = (R > 140) & (R - G > 45) & (G - B > 5) & (B < 130)
pts = []
for x in range(1860, 2350, 12):
    col = cop[2080:2530, x - 2:x + 3].any(axis=1)
    i = 0
    while i < len(col):
        if col[i]:
            j = i
            while j + 1 < len(col) and col[j + 1]:
                j += 1
            if j - i >= 3:
                pts.append((x, 2080 + (i + j) / 2))
            i = j + 1
        else:
            i += 1
pts = np.array(pts)
fig, ax = plt.subplots(figsize=(9.5, 8.6), dpi=150)
ax.imshow(c, extent=(x0, x1, y1, y0))
ax.scatter(pts[:, 0], pts[:, 1], s=6, color="#00E5FF", zorder=3)
ax.plot([2097, 2097], [2100, 2520], color="white", lw=0.8, ls="--")
lab = [(2146, "верхний винт — конец (z ≈ 32,5)"), (2220, "виток 4"), (2299, "виток 3"), (2378, "виток 2"),
       (2465, "нижний винт — начало (z ≈ 2)")]
for y, t in lab:
    ax.annotate(t, (2097, y), (2390, y - 10), color="white", fontsize=11, weight="bold",
                arrowprops=dict(arrowstyle="-", color="white", lw=0.8),
                bbox=dict(fc="#102A35", ec="none", alpha=0.75, pad=2))
ax.annotate("ввод: жила в отверстии экрана,\nдужка ≈ 4,5 мм, затем ≈ 2 мм\nнад экраном до нижнего винта", (2340, 2470), (2200, 2585),
            color="white", fontsize=10.5, ha="center", arrowprops=dict(arrowstyle="->", color="white"),
            bbox=dict(fc="#C9783A", ec="none", alpha=0.85, pad=2))
ax.text(1715, 1875, "4 витка между винтами (≈ 80 пикс. = 7,5 мм на виток)\n"
        "ЛЕВАЯ навивка: каждый ближний виток слева выше, чем справа,\nна ≈ 30 пикс. (½ шага) → вверх излучает LHCP",
        color="white", fontsize=11, va="top", bbox=dict(fc="#102A35", ec="none", alpha=0.8, pad=4))
ax.set_xlim(x0, x1)
ax.set_ylim(y1, y0)
ax.axis("off")
fig.tight_layout()
fig.savefig(r"C:\WORK\gnss_helix\photo_trace.png")
print("ok")
