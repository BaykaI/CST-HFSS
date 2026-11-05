# -*- coding: utf-8 -*-
"""Нормированные ДН (к максимуму основной поляризации на каждой частоте) в декартовых осях с уровнем -3 дБ и шириной луча."""
import json, sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
co, cx = (sys.argv[4], sys.argv[5]) if len(sys.argv) > 5 else ("R", "L")
NAME = {"R": "RHCP", "L": "LHCP"}
ff = json.load(open(src))
FR = [k for k in ff]


def cut(v, p0, comp):
    pts = v["pts"]; g = np.array(v[comp])
    a = [(t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 or t == 0] + [(-t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 + 180 and t > 0]
    a = np.array(sorted(a))
    return a[:, 0], a[:, 1]


def bw(th, g):
    im = np.argmax(g); lv = g[im] - 3
    i = im
    while i > 0 and g[i - 1] >= lv: i -= 1
    L = np.interp(lv, [g[i - 1], g[i]], [th[i - 1], th[i]]) if i > 0 else th[0]
    j = im
    while j < len(g) - 1 and g[j + 1] >= lv: j += 1
    R = np.interp(lv, [g[j + 1], g[j]], [th[j + 1], th[j]]) if j < len(g) - 1 else th[-1]
    return L, R


fig, ax = plt.subplots(len(FR), 2, figsize=(13, 3.2 * len(FR)), squeeze=False)
for i, k in enumerate(FR):
    v = ff[k]
    gmax = max(max(cut(v, 0, co)[1]), max(cut(v, 90, co)[1]))
    for j, p0 in enumerate((0, 90)):
        x = ax[i, j]
        th, gc = cut(v, p0, co); _, gx = cut(v, p0, cx)
        dc = 10 * np.log10(np.maximum(gc / gmax, 1e-5)); dx = 10 * np.log10(np.maximum(gx / gmax, 1e-5))
        x.plot(th, dc, "k-", lw=1.6, label="%s (основная)" % NAME[co])
        x.plot(th, dx, "k--", lw=1.1, label="%s (кросс)" % NAME[cx])
        x.axhline(-3, color="0.4", ls=":", lw=1.2)
        L, R = bw(th, dc)
        x.annotate("", (L, -3), (R, -3), arrowprops=dict(arrowstyle="<->", color="0.2"))
        x.text((L + R) / 2, -2.2, "%.0f°" % (R - L), ha="center", fontsize=9)
        x.set_xlim(-180, 180); x.set_xticks(range(-180, 181, 30)); x.set_ylim(-35, 1); x.set_yticks(range(-35, 1, 5)); x.grid(alpha=.3)
        x.set(xlabel="θ, град", ylabel="Уровень, дБ",
              title="%s ГГц, φ = %d° (θ<0 — φ = %d°)" % (("%.1f" % float(k)).replace(".", ","), p0, p0 + 180))
        x.legend(fontsize=8, loc="lower center")
fig.suptitle(title)
plt.tight_layout(rect=[0, 0, 1, 0.975])
plt.savefig(out, dpi=110)
