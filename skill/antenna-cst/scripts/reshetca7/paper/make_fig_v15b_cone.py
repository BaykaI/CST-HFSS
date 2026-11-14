# -*- coding: utf-8 -*-
"""v15: луч-«серп» — ДН широкого луча (укороченный излучатель, отклонение 20° в H-плоскости) по полноволновому расчёту
на 33 ГГц в проекции u = sinθ·cosφ, v = sinθ·sinφ: (а) таблица фаз, подобранная без правила конуса
(work/fw15_H20_out), (б) таблица фаз с правилом конуса (work/fw16_H20_out). Окружность — 35° от оси луча.
-> paper/fig/fig_v15b_cone.png, paper/fig_v15b_cone.json (уровень вне конуса на 33/34/35 ГГц)"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = r"C:\WORK\reshetca7"
TH = np.arange(0, 181, 1.0)
PH = np.arange(0, 360, 3.0)


def pattern(name, f):                       # как в fwset_check.py
    S = json.load(open(os.path.join(BASE, "work", "%s_out" % name, "summary.json"), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)


def angdist(t0, p0):
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    c = np.sin(th) * np.sin(np.radians(t0)) * np.cos(ph - np.radians(p0)) + np.cos(th) * np.cos(np.radians(t0))
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


T0, P0, R = 20.0, 0.0, 35.0
RUNS = [("fw15_H20", "а) без ограничения вне 35°"), ("fw16_H20", "б) с ограничением вне 35°")]
ang = angdist(T0, P0)
up = TH <= 90
info = {}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, axs = plt.subplots(1, 2, figsize=(6.3, 3.35))
for ax, (nm, title) in zip(axs, RUNS):
    info[nm] = {}
    for f in ("33", "34", "35"):
        D = pattern(nm, f)
        pk = D[up].max()
        m = up[:, None] & (ang > R)
        i, j = np.unravel_index(np.argmax(np.where(m, D, -1e9)), D.shape)
        info[nm][f] = {"out_cone": float(D[i, j] - pk), "theta": float(TH[i]), "phi": float(PH[j])}
    D = pattern(nm, "33")
    pk = D[up].max()
    Dn = (D - pk)[up]
    th, ph = np.meshgrid(np.radians(TH[up]), np.radians(np.r_[PH, 360.0]), indexing="ij")
    Dn = np.c_[Dn, Dn[:, :1]]
    u, v = np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph)
    ax.contourf(u, v, Dn, levels=[-6, -3, 1], colors=["0.82", "0.55"])
    cs = ax.contour(u, v, Dn, levels=[-10, -6, -3], colors="k", linestyles=[":", "--", "-"], linewidths=[0.8, 0.8, 1.2])
    q = np.linspace(0, 2 * np.pi, 361)
    ax.plot(np.cos(q), np.sin(q), color="k", lw=0.6)
    # окружность 35° вокруг оси луча
    b = np.array([np.sin(np.radians(T0)), 0.0, np.cos(np.radians(T0))])
    e1 = np.array([np.cos(np.radians(T0)), 0.0, -np.sin(np.radians(T0))])
    e2 = np.array([0.0, 1.0, 0.0])
    cc = np.cos(np.radians(R)) * b[:, None] + np.sin(np.radians(R)) * (np.outer(e1, np.cos(q)) + np.outer(e2, np.sin(q)))
    vis = cc[2] >= 0
    ax.plot(np.where(vis, cc[0], np.nan), np.where(vis, cc[1], np.nan), color="k", lw=1.0, ls="-.")
    ax.plot(np.sin(np.radians(T0)), 0, "k+", ms=8, mew=1.3)
    s = info[nm]["33"]
    us, vs = np.sin(np.radians(s["theta"])) * np.cos(np.radians(s["phi"])), np.sin(np.radians(s["theta"])) * np.sin(np.radians(s["phi"]))
    ax.plot(us, vs, "kx", ms=7, mew=1.3)
    ax.annotate(("%.1f дБ" % s["out_cone"]).replace(".", ",").replace("-", "−"), (us, vs), xytext=(-0.98, 0.86 if vs > 0 else -0.92),
                fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.6, color="k"), bbox=dict(fc="w", ec="none", pad=0.6))
    ax.set_aspect("equal")
    ax.set_xlim(-1.05, 1.05)
    ax.set_ylim(-1.05, 1.05)
    ax.set_xticks([-1, -0.5, 0, 0.5, 1])
    ax.set_yticks([-1, -0.5, 0, 0.5, 1])
    fm = lambda v_, _: ("%g" % v_).replace(".", ",").replace("-", "−")
    ax.xaxis.set_major_formatter(fm)
    ax.yaxis.set_major_formatter(fm)
    ax.set_xlabel("u = sin θ cos φ")
    ax.set_title(title, fontsize=8.5, pad=3)
axs[0].set_ylabel("v = sin θ sin φ")
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
h = [Patch(fc="0.55", ec="k", lw=0.4, label="выше −3 дБ"), Patch(fc="0.82", ec="k", lw=0.4, label="−6…−3 дБ"),
     Line2D([], [], color="k", ls=":", lw=0.8, label="−10 дБ"), Line2D([], [], color="k", ls="-.", lw=1.0, label="35° от оси луча"),
     Line2D([], [], color="k", marker="+", ls="", ms=7, label="направление луча"),
     Line2D([], [], color="k", marker="x", ls="", ms=6, label="максимум вне 35°")]
fig.legend(handles=h, loc="lower center", ncol=3, fontsize=6.8, frameon=False, bbox_to_anchor=(0.5, -0.01))
fig.tight_layout(rect=(0, 0.11, 1, 1), w_pad=1.0)
fig.savefig(os.path.join(BASE, "paper", "fig", "fig_v15b_cone.png"), dpi=300)
json.dump(info, open(os.path.join(BASE, "paper", "fig_v15b_cone.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(info, ensure_ascii=False))
