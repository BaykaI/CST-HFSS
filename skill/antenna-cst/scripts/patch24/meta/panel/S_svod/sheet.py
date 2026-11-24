# -*- coding: utf-8 -*-
"""Сводный лист раскладок очереди: view/<тег>.png -> view/_queue_sheet.png (порядок как в queue.json)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.image as mpimg  # noqa: E402

HERE = Path(__file__).resolve().parent
Q = json.load(open(HERE / "queue.json", encoding="utf-8"))
n = len(Q)
cols = 4
rows = (n + cols - 1) // cols
fig, axs = plt.subplots(rows, cols, figsize=(4.2 * cols, 4.2 * rows))
for k, ax in enumerate(axs.flat):
    ax.axis("off")
    if k < n:
        tag = Q[k][0]
        ax.imshow(mpimg.imread(HERE / "view" / (tag + ".png")))
        ax.set_title("%d. %s" % (k + 1, tag), fontsize=10)
fig.tight_layout()
fig.savefig(HERE / "view" / "_queue_sheet.png", dpi=90)
print("ok", HERE / "view" / "_queue_sheet.png")
