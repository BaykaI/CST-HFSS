# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"C:\WORK\prod\viv24")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import dxfgeom as dg

fig, axs = plt.subplots(1, 3, figsize=(18, 11))
K = dg.load_layer("KeepOut")
for ax, nm, col in zip(axs, ("Top", "Bottom", "both"), ("#c8792e", "#1f5fbf", None)):
    for lp in K["loops"]:
        a = np.array(lp + lp[:1]); ax.plot(a[:, 0], a[:, 1], "k-", lw=1)
    for nn, cc in ((("Top", "#c8792e"), ("Bottom", "#1f5fbf")) if nm == "both" else ((nm, col),)):
        L = dg.load_layer(nn)
        for lp, d in zip(L["loops"], L["depth"]):
            a = np.array(lp + lp[:1])
            if nm == "both":
                ax.plot(a[:, 0], a[:, 1], "-", color=cc, lw=0.8)
            else:
                ax.fill(a[:, 0], a[:, 1], fc=cc if d % 2 == 0 else "white", ec="k", lw=0.3, alpha=1 if d % 2 else 0.8)
    ax.set_aspect("equal"); ax.set_title(nm); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(r"C:\WORK\prod\viv24\tmp\dxf_layers.png", dpi=80)
# zoom feed
fig, axs = plt.subplots(1, 2, figsize=(16, 8))
for ax, (x0, x1, y0, y1) in zip(axs, ((-12, 12, -1, 20), (-12, 12, 0, 60))):
    for nn, cc in (("Top", "#c8792e"), ("Bottom", "#1f5fbf")):
        L = dg.load_layer(nn)
        for lp, d in zip(L["loops"], L["depth"]):
            a = np.array(lp + lp[:1])
            ax.plot(a[:, 0], a[:, 1], "-", color=cc, lw=1.0)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(r"C:\WORK\prod\viv24\tmp\dxf_feed.png", dpi=80)
