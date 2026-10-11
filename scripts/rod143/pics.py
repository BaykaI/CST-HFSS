# -*- coding: utf-8 -*-
"""КСВН и ДН точки: pics.py <tag>  ->  C:\\WORK\\rod143\\pics\\<tag>_vswr.png, <tag>_dn.png"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

tag = sys.argv[1]
d = Path(r"C:\WORK\rod143\runs") / tag
out = Path(r"C:\WORK\rod143\pics"); out.mkdir(exist_ok=True)
R = np.load(d / "res.npz"); m = json.load(open(d / "metrics.json", encoding="utf-8")); P = m["params"]
ru = lambda s: s.replace(".", ",")
f = R["f"]; g = np.abs(R["s11"]); v = (1 + g) / (1 - np.minimum(g, 0.999))

fig, a = plt.subplots(figsize=(10, 4.8))
a.axvspan(13.9, 14.7, color="#e6e6e6", lw=0)
a.plot(f, v, lw=2.2, color="#1f5fbf")
a.axhline(1.2, color="#c0392b", ls="--", lw=1.2, label="КСВН 1,2")
sel = (f >= 13.9) & (f <= 14.7)
a.set_xlim(f.min(), f.max()); a.set_ylim(1, max(2.0, float(v.max()) + 0.05)); a.grid(alpha=0.3)
a.set_xlabel("Частота, ГГц"); a.set_ylabel("КСВН")
a.set_title(ru("Стержень ABS в переходе 16×8 → Ø16: КСВН макс. в 13,9–14,7 ГГц %.3f (14,3 ГГц: %.3f)" % (v[sel].max(), np.interp(14.3, f, v))), fontsize=11)
a.text(14.3, a.get_ylim()[1] * 0.97, "рабочая полоса", ha="center", va="top", fontsize=9, color="#555")
a.legend(loc="upper right", fontsize=9, frameon=False)
fig.tight_layout(); fig.savefig(out / (tag + "_vswr.png"), dpi=120); plt.close(fig)

th = np.array(R["th"], float)
C = {"13.9": "#1f5fbf", "14.3": "#2e9e5b", "14.7": "#c0392b"}
fig = plt.figure(figsize=(13, 6.4))
for k, (ph, name) in enumerate(((90, "E-плоскость (yz)"), (0, "H-плоскость (xz)"))):
    ax = fig.add_subplot(1, 2, k + 1, projection="polar")
    ax.set_theta_zero_location("N"); ax.set_theta_direction(-1)
    for fr, col in C.items():
        gg = np.array(R["p%s_%d" % (fr.replace(".", "_"), ph)])
        ang = np.r_[-th[::-1], th[1:]]; val = np.r_[gg[::-1], gg[1:]]
        ax.plot(np.radians(ang), np.clip(val, -25, 20), lw=1.8, color=col, label=ru("%s ГГц: %.1f дБи" % (fr, gg[0])))
    ax.set_ylim(-25, 18); ax.set_yticks([-20, -10, 0, 10]); ax.set_yticklabels(["−20", "−10", "0", "10 дБи"], fontsize=8)
    ax.set_rlabel_position(100); ax.tick_params(labelsize=8)
    ax.set_title(name, fontsize=11, pad=14)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=3, fontsize=8, frameon=False)
fig.suptitle(ru(("Реализованное усиление (с потерями ABS ε 2,4, tgδ 0,0055). Ступенька Ø%.1f×%.1f, посадка %.1f мм, " + ("конус у фланца Ø16→Ø%.1f на %.1f мм, " % (2 * P.get("R1", 8), P.get("L1", 0)) if P.get("L1", 0) > 0 else "") + "конус %.1f мм")
                % (2 * P["Rtr"], P["Ltr"], P["Lin"], P["Lc"])), fontsize=11)
fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(out / (tag + "_dn.png"), dpi=110); plt.close(fig)
print(out / (tag + "_vswr.png"), out / (tag + "_dn.png"))
