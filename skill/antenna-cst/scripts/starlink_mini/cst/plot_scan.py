# -*- coding: utf-8 -*-
"""Скан: полное отражение на мост |Г_R|²+|развязка|² (приём) и для L (передача), AR, потери по θ в каждой плоскости φ.
  plot_scan.py prefix normal_tag out.png"""
import glob
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import post  # noqa: E402

pre, norm, out = sys.argv[1], sys.argv[2], sys.argv[3]
runs = {}
for d in glob.glob(r"C:\WORK\starlink_mini\cst\runs\%s_t*" % pre):
    m = re.search(r"_t(\d+)_p(\d+)$", d)
    if m and os.path.exists(os.path.join(d, "metrics.json")):
        runs[(int(m.group(1)), int(m.group(2)))] = os.path.basename(d)
phis = sorted(set(p for t, p in runs))
fig, axs = plt.subplots(2, len(phis), figsize=(3.4 * len(phis), 7.5), dpi=120, sharey="row", squeeze=False)
summary = {}
for j, ph in enumerate(phis):
    items = [((0, ph), norm)] + sorted((k, v) for k, v in runs.items() if k[1] == ph)
    for (th, _), tag in items:
        o, mm = post.analyze(tag)
        f = o["f"]
        eR = np.sqrt(np.abs(o["gR"]) ** 2 + np.abs(o["iso"]) ** 2)
        eL = np.sqrt(np.abs(o["gL"]) ** 2 + np.abs(o["iso"]) ** 2)
        rx, tx = (f >= 10.7) & (f <= 12.7), (f >= 14.0) & (f <= 14.5)
        axs[0][j].plot(f[rx], post.vs(eR)[rx], label="θ %d°" % th)
        axs[0][j].plot(f[tx], post.vs(eL)[tx], color=axs[0][j].lines[-1].get_color())
        if "AR_R" in o:
            axs[1][j].plot(f[rx], o["AR_R"][rx], color=axs[0][j].lines[-1].get_color())
            axs[1][j].plot(f[tx], o["AR_L"][tx], color=axs[0][j].lines[-1].get_color())
        summary["%d,%d" % (th, ph)] = dict(vR=float(post.vs(eR)[rx].max()), vL=float(post.vs(eL)[tx].max()),
                                         arR=float(o["AR_R"][rx].max()) if "AR_R" in o else None,
                                         arL=float(o["AR_L"][tx].max()) if "AR_L" in o else None)
    axs[0][j].set_title("φ = %d°" % ph)
    axs[0][j].axhline(3, color="#b03030", ls="--", lw=1)
    axs[0][j].axhline(2, color="#b03030", ls=":", lw=1)
    axs[1][j].axhline(3, color="#b03030", ls="--", lw=1)
    for a in (axs[0][j], axs[1][j]):
        a.grid(True, color="0.85")
        a.axvspan(10.7, 12.7, color="#dfe9f5", zorder=0)
        a.axvspan(14.0, 14.5, color="#f8e3d0", zorder=0)
        a.set_xlabel("f, ГГц")
    axs[0][j].legend(fontsize=7)
axs[0][0].set_ylabel("K_стU через мост (R в приёме, L в передаче)")
axs[0][0].set_ylim(1, 6)
axs[1][0].set_ylabel("AR, дБ")
axs[1][0].set_ylim(0, 15)
fig.suptitle("Скан ячейки Starlink Mini: полное отражение на мост и эллиптичность")
fig.tight_layout()
fig.savefig(out)
json.dump(summary, open(out.replace(".png", ".json"), "w", encoding="utf-8"), indent=1)
print("ok", len(runs), "точек")
