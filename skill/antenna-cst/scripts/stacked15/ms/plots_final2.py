# -*- coding: utf-8 -*-
"""Итог: КСВН и коэф. эллиптичности (исходник, пластины, кольца), ДН варианта с кольцами, эскиз."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
D = r"C:\WORK\stacked15"
r = json.load(open(D + r"\res2.json"))
f0 = np.array(r["f"]); s0 = abs(np.array([complex(*z) for z in r["s"]])); v0 = (1 + s0) / (1 - s0)
pr = {("Theta" if "(Theta)" in k else "Phi"): v for k, v in r.items() if k.startswith("1D") and "(Abs)" not in k}
fp0 = np.array(pr["Theta"][0]); Et = np.array([complex(*z) for z in pr["Theta"][1]]); Ep = np.array([complex(*z) for z in pr["Phi"][1]])
k0 = abs(abs(Et + 1j * Ep) - abs(Et - 1j * Ep)) / (abs(Et + 1j * Ep) + abs(Et - 1j * Ep))   # (|ER|-|EL|)/(|ER|+|EL|)
A = np.load(D + r"\ms\final_fine.npz"); B = np.load(D + r"\ms\final2_fine.npz")
fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
for x in ax:
    x.axvspan(4.9, 5.3, color="0.92"); x.grid(alpha=.3); x.set_xlim(4.6, 5.6); x.set_xlabel("Частота, ГГц")
for (f, v), st, lab in (((f0, v0), "k:", "исходный"), ((A["f"], A["vswr"]), "k--", "пластины"), ((B["f"], B["vswr"]), "k-", "кольца + щель + язычок")):
    ax[0].plot(f, v, st, lw=1.8 if st == "k-" else 1.2, label=lab)
ax[0].axhline(1.5, c="gray", ls=":"); ax[0].set_ylim(1, 3); ax[0].set(ylabel="КСВН", title="КСВН (серая полоса — 4,9–5,3 ГГц)"); ax[0].legend()
kB = 10 ** (-B["ar"] / 20)
for (f, k), st, lab in (((fp0, k0), "k:", "исходный"), ((A["fp"], 10 ** (-A["ar"] / 20)), "k--", "пластины"), ((B["fp"], kB), "k-", "кольца + щель + язычок")):
    ax[1].plot(f, k, st, lw=1.8 if st == "k-" else 1.2, label=lab)
ax[1].axhline(0.7, c="gray", ls=":")
for x in (4.9, 5.0, 5.1, 5.2, 5.3):
    y = np.interp(x, B["fp"], kB); ax[1].plot(x, y, "ko", mfc="w")
    ax[1].annotate("%.2f" % y, (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=9)
ax[1].set_ylim(0, 1.05); ax[1].set(ylabel="Коэффициент эллиптичности", title="Коэффициент эллиптичности на оси (θ = 0)"); ax[1].legend(loc="lower right")
plt.tight_layout(); plt.savefig(D + r"\ms\КСВН_эллиптичность_кольца.png", dpi=130); plt.close()

ff = json.load(open(D + r"\ms\ff_final2.json"))
def cut(v, p0, comp):
    pts = v["pts"]; g = np.array(v[comp])
    a = [(t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 or t == 0] + [(-t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 + 180 and t > 0]
    a = np.array(sorted(a)); return a[:, 0], 10 * np.log10(np.maximum(a[:, 1], 1e-4))
FR = ["4.9", "5", "5.1", "5.2", "5.3"]
fig, ax = plt.subplots(len(FR), 2, figsize=(13, 3.2 * len(FR)))
for i, k in enumerate(FR):
    for j, p0 in enumerate((0, 90)):
        x = ax[i, j]; th, gr = cut(ff[k], p0, "R"); _, gl = cut(ff[k], p0, "L")
        x.plot(th, gr, "k-", lw=1.6, label="RHCP (основная)"); x.plot(th, gl, "k--", lw=1.2, label="LHCP (кросс)")
        x.set_xlim(-180, 180); x.set_xticks(range(-180, 181, 30)); x.set_ylim(-30, 10); x.grid(alpha=.3)
        x.set(xlabel="θ, град", ylabel="Реализ. КУ, дБи", title="%s ГГц, φ = %d° (θ<0 — φ = %d°)" % (("%.1f" % float(k)).replace(".", ","), p0, p0 + 180))
        x.legend(fontsize=8, loc="lower center")
fig.suptitle("Вариант с кольцами: ДН"); plt.tight_layout(); plt.savefig(D + r"\ms\ДН_кольца.png", dpi=110); plt.close()

Lp, c, ls, ws, wF, wl, p, g, s, G = 12.229, 4.523, 2.772, 0.944, 2.583, 2.111, 7.674, 1.274, 1.525, 60.0
fig, a = plt.subplots(figsize=(8.5, 8.5))
a.add_patch(Rectangle((-G / 2, -G / 2), G, G, fc="#d9ead3", ec="k"))
for i in range(4):
    for j in range(4):
        xc, yc, o = (i - 1.5) * p, (j - 1.5) * p, (p - g) / 2
        a.add_patch(Rectangle((xc - o, yc - o), 2 * o, 2 * o, fc="#e6a23c", ec="#7a4a00", alpha=0.8))
        a.add_patch(Rectangle((xc - o + s, yc - o + s), 2 * (o - s), 2 * (o - s), fc="#d9ead3", ec="#7a4a00"))
h = Lp / 2
a.add_patch(Polygon([(-h + c, -h), (h, -h), (h, h - c), (h - c, h), (-h, h), (-h, -h + c)], fc="none", ec="#b03030", lw=2.2, ls="--"))
k = 0.70710678; u = np.array([k, -k]) * ls / 2; n = np.array([k, k]) * ws / 2
a.add_patch(Polygon([u + n, u - n, -u - n, -u + n], fc="none", ec="#b03030", lw=1.5))
a.add_patch(Rectangle((-wF / 2, -h - wl), wF, wl, fc="none", ec="#b03030", lw=1.5, ls="--"))
a.add_patch(Circle((0, -(h + wl - wF / 2)), 0.65, fc="k"))
a.text(-29, 27.5, "земля 60×60; FR-4 1,5 + 1,5 мм", fontsize=9)
a.text(-29, -28.5, "кольца: шаг %.2f, зазор %.2f, ширина %.2f мм (верх)\nпатч %.2f, срез %.2f, щель %.2f×%.2f, язычок %.2f×%.2f мм (нижняя плата)"
       % (p, g, s, Lp, c, ls, ws, wF, wl), fontsize=9, color="#7a1010")
a.set_xlim(-32, 32); a.set_ylim(-32, 32); a.set_aspect("equal"); a.set_title("Вид сверху (пунктир — патч под кольцами, точка — штырь)")
plt.tight_layout(); plt.savefig(D + r"\ms\Эскиз_кольца.png", dpi=120)
