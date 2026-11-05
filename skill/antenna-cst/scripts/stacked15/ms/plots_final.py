# -*- coding: utf-8 -*-
"""Итоговые графики: КСВН и коэффициент эллиптичности (исходник и новый вариант), ДН нового варианта в декартовых осях."""
import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
D = r"C:\WORK\stacked15"
plt.rcParams.update({"font.size": 10})

# исходник
r = json.load(open(D + r"\res2.json"))
f0 = np.array(r["f"]); s0 = abs(np.array([complex(*z) for z in r["s"]])); v0 = (1 + s0) / (1 - s0)
pr = {("Theta" if "(Theta)" in k else "Phi"): v for k, v in r.items() if k.startswith("1D") and "(Abs)" not in k}
fp0 = np.array(pr["Theta"][0]); Et = np.array([complex(*z) for z in pr["Theta"][1]]); Ep = np.array([complex(*z) for z in pr["Phi"][1]])
ER, EL = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
k0 = abs(ER - EL) / (ER + EL)                                        # коэффициент эллиптичности (малая/большая ось)
z = np.load(D + r"\ms\final_fine.npz")
f1, v1, fp1, ar1 = z["f"], z["vswr"], z["fp"], z["ar"]
k1 = 10 ** (-ar1 / 20)

fig, ax = plt.subplots(1, 2, figsize=(13, 4.3))
for x in ax:
    x.axvspan(4.9, 5.3, color="0.92")
    x.grid(alpha=.3)
    x.set_xlim(4.6, 5.6)
    x.set_xlabel("Частота, ГГц")
ax[0].plot(f0, v0, "k--", label="исходный вариант")
ax[0].plot(f1, v1, "k-", lw=1.8, label="с метаповерхностью")
ax[0].axhline(1.5, c="gray", ls=":")
ax[0].set_ylim(1, 3)
ax[0].set(ylabel="КСВН", title="КСВН (серая полоса — 4,9–5,3 ГГц)")
ax[0].legend()
ax[1].plot(fp0, k0, "k--", label="исходный вариант")
ax[1].plot(fp1, k1, "k-", lw=1.8, label="с метаповерхностью")
ax[1].axhline(0.7, c="gray", ls=":")
for x in (4.9, 5.0, 5.1):
    ax[1].plot(x, np.interp(x, fp1, k1), "ko", mfc="w")
    ax[1].annotate("%.2f" % np.interp(x, fp1, k1), (x, np.interp(x, fp1, k1)), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=9)
ax[1].set_ylim(0, 1)
ax[1].set(ylabel="Коэффициент эллиптичности", title="Коэффициент эллиптичности на оси (θ = 0)")
ax[1].legend(loc="lower right")
plt.tight_layout()
plt.savefig(D + r"\ms\КСВН_эллиптичность_итог.png", dpi=130)
plt.close()

ff = json.load(open(D + r"\ms\ff_final.json"))


def cut(v, p0, comp):
    pts = v["pts"]; g = np.array(v[comp])
    a = [(t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 or t == 0] + [(-t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 + 180 and t > 0]
    a = np.array(sorted(a))
    return a[:, 0], 10 * np.log10(np.maximum(a[:, 1], 1e-4))


FR = ["4.9", "5", "5.1"]
fig, ax = plt.subplots(3, 2, figsize=(13, 10))
for i, k in enumerate(FR):
    for j, p0 in enumerate((0, 90)):
        x = ax[i, j]
        th, gr = cut(ff[k], p0, "R"); _, gl = cut(ff[k], p0, "L")
        x.plot(th, gr, "k-", lw=1.6, label="RHCP (основная)")
        x.plot(th, gl, "k--", lw=1.2, label="LHCP (кросс)")
        x.set_xlim(-180, 180); x.set_xticks(range(-180, 181, 30)); x.set_ylim(-30, 10); x.grid(alpha=.3)
        x.set(xlabel="θ, град", ylabel="Реализованный КУ, дБи",
              title="%s ГГц, сечение φ = %d° (θ<0 — φ = %d°)" % (("%.1f" % float(k)).replace(".", ","), p0, p0 + 180))
        x.legend(fontsize=8, loc="lower center")
fig.suptitle("Вариант с метаповерхностью: ДН")
plt.tight_layout()
plt.savefig(D + r"\ms\ДН_итог.png", dpi=120)
for k in FR:
    v = ff[k]; th, gr = cut(v, 0, "R"); _, gr90 = cut(v, 90, "R")
    def bw(th, g):
        im = np.argmax(g); lv = g[im] - 3
        L = next((th[i] for i in range(im, 0, -1) if g[i - 1] < lv), th[0]); R = next((th[i] for i in range(im, len(g) - 1) if g[i + 1] < lv), th[-1])
        return R - L
    print(k, "ширина ДН по -3 дБ phi0/phi90: %.0f/%.0f°, макс КУ %.2f дБи" % (bw(th, gr), bw(th, gr90), max(gr.max(), gr90.max())))
