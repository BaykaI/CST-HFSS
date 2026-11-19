# -*- coding: utf-8 -*-
"""Объёмная ДН (КУ, дБи) по выгрузке FF3D.  lpda_ff3d.py tag [freq]   (python 3.12)"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import cm
from matplotlib.colors import Normalize

TAG = sys.argv[1]
FQ = sys.argv[2] if len(sys.argv) > 2 else "10"
ROOT = Path(r"C:\Users\koste\HFSS\LPDA_X")
raw = np.array(json.load(open(ROOT / "res" / TAG / "ff3d_raw.json"))[FQ], float)
cols = raw[:, :-1]; g = raw[:, -1]
nu = [len(np.unique(np.round(cols[:, k], 6))) for k in range(cols.shape[1])]
k_ph = [k for k, n in enumerate(nu) if n == 121][0]
k_th = [k for k, n in enumerate(nu) if n == 61][0]
ph_u = np.unique(np.round(cols[:, k_ph], 6)); th_u = np.unique(np.round(cols[:, k_th], 6))
if ph_u.max() < 7:                                       # радианы -> градусы
    ph_u, th_u = np.degrees(ph_u), np.degrees(th_u)
    cols[:, k_ph], cols[:, k_th] = np.degrees(cols[:, k_ph]), np.degrees(cols[:, k_th])
G = np.full((len(th_u), len(ph_u)), np.nan)
it = np.abs(cols[:, k_th][:, None] - th_u[None, :]).argmin(1)
ip = np.abs(cols[:, k_ph][:, None] - ph_u[None, :]).argmin(1)
G[it, ip] = g
DR = 30.0
gmax = np.nanmax(G)
rr = np.clip(G - gmax + DR, 0, None) / DR
T, P = np.meshgrid(np.radians(th_u), np.radians(ph_u), indexing="ij")
X, Y, Z = rr * np.sin(T) * np.cos(P), rr * np.sin(T) * np.sin(P), rr * np.cos(T)
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 12, "savefig.dpi": 300})
fig = plt.figure(figsize=(8, 7))
ax = fig.add_subplot(111, projection="3d")
nrm = Normalize(gmax - DR, gmax)
ax.plot_surface(X, Y, Z, facecolors=cm.jet(nrm(np.nan_to_num(G, nan=gmax - DR))), rstride=1, cstride=1, linewidth=0,
                antialiased=True, shade=False)
for v, lab in (((1.15, 0, 0), "x"), ((0, 1.15, 0), "y"), ((0, 0, 1.25), "z")):
    ax.quiver(0, 0, 0, *v, color="black", lw=1.2, arrow_length_ratio=0.08)
    ax.text(v[0] * 1.06, v[1] * 1.06, v[2] * 1.06, lab, fontsize=14, style="italic")
ax.set_box_aspect((1, 1, 1)); ax.set_axis_off()
ax.set_xlim(-1, 1); ax.set_ylim(-1, 1); ax.set_zlim(-0.6, 1.3)
ax.view_init(elev=22, azim=-58)
m = cm.ScalarMappable(norm=nrm, cmap="jet"); m.set_array([])
cb = fig.colorbar(m, ax=ax, shrink=0.6, pad=0.02)
cb.set_label("КУ, дБи")
cb.ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: ("%.0f" % v).replace("-", "−")))
fig.tight_layout()
out = ROOT / "fig" / TAG / "ff3d.png"
fig.savefig(out, bbox_inches="tight"); plt.close(fig)
print("ok", out, "max %.2f дБи" % gmax, "phi col", k_ph, "theta col", k_th)
