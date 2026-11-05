import json, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Circle
D = r'C:\WORK\stacked15'
ff = json.load(open(D + r"\ms\ff_final3.json"))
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
fig.suptitle("Новая конструкция: ДН"); plt.tight_layout(); plt.savefig(D + r"\ms\ДН_новая_5,0.png", dpi=110); plt.close()

Lp, c, ls, ws, wF, wl, p, g, s, G = 12.48, 4.624, 2.926, 0.969, 2.632, 2.219, 7.847, 1.238, 1.58, 60.0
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
plt.tight_layout(); plt.savefig(D + r"\ms\Эскиз_новая_5,0.png", dpi=120)
