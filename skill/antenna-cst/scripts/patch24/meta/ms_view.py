# -*- coding: utf-8 -*-
"""Вид сверху: патч (контур, штырь питания, закоротка) и кольца метаповерхности.
  ms_view.py '<json параметров>' out.png [подпись]"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

P = dict(mslib.PL.DEFAULT)
P.update(mslib.BASE)
P.update(mslib.MS_DEFAULT)
P.update(json.loads(sys.argv[1]))
err = mslib.check_geom(P)
L, c, hd = P["Lx"], P["c"], P["hand"]
pts = [(-L / 2, -L / 2), (L / 2 - c, -L / 2), (L / 2, -L / 2 + c), (L / 2, L / 2), (-L / 2 + c, L / 2), (-L / 2, L / 2 - c)]
pts = [(x, hd * y) for x, y in pts]
fig, ax = plt.subplots(figsize=(5.2, 5.2))
G = P["G"]
ax.add_patch(plt.Rectangle((-G / 2, -G / 2), G, G, fc="#dddddd", ec="#888888", lw=0.8, label="земля %g" % G))
ax.add_patch(plt.Polygon(pts, fc="#f2c38a", ec="#b06d1f", lw=1.0, alpha=0.8, label="патч"))
ax.plot([P["xf"]], [0], "o", ms=5, color="#b06d1f")
Sm = P["Sm"]
ax.add_patch(plt.Rectangle((-Sm / 2, -Sm / 2), Sm, Sm, fc="none", ec="#2e7d32", lw=1.0, ls="--", label="плата МП %g" % Sm))
for nm, o, i, _ in mslib.ring_polys(P):
    ax.add_patch(plt.Polygon(o, fc="#c98a2b", ec="#7a4c10", lw=0.6, alpha=0.55))
    if i:
        ax.add_patch(plt.Polygon(i, fc="white", ec="#7a4c10", lw=0.6, alpha=0.9))
lim = max(G, Sm) / 2 + 3
ax.set_xlim(-lim, lim)
ax.set_ylim(-lim, lim)
ax.set_aspect("equal")
ax.grid(alpha=0.3)
ax.set_xlabel("x, мм")
ax.set_ylabel("y, мм")
ttl = sys.argv[3] if len(sys.argv) > 3 else ""
ax.set_title((ttl + ("\nОШИБКА: " + err if err else "")).strip(), fontsize=9)
ax.legend(loc="upper right", fontsize=7)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=110)
print("ok" if not err else err)
