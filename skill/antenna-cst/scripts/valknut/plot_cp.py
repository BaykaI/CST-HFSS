# -*- coding: utf-8 -*-
"""КСВН(f), коэффициент эллиптичности на оси (f) и КЭ(θ) в плоскостях φ=0/90/45/135 для прогона runs/<tag>.
python plot_cp.py <tag> <out.png>"""
import json, sys
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
tag, out = sys.argv[1], sys.argv[2]
o = json.load(open(r"runs\%s\res.json" % tag, encoding="utf-8"))
f = np.array(o["f"]); s = np.array(o["s11_re"]) + 1j * np.array(o["s11_im"]); v = (1 + abs(s)) / (1 - abs(s))
pts = np.array(o["pts"], float)
FR = sorted(o["ff"], key=float)
def ke(fk):
    d = o["ff"][fk]
    Et = np.array(d["Et_re"]) + 1j * np.array(d["Et_im"]); Ep = np.array(d["Ep_re"]) + 1j * np.array(d["Ep_im"])
    R, L = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
    return (R - L) / (R + L + 1e-30)        # >0 - правая, коэффициент эллиптичности со знаком
fig = plt.figure(figsize=(16, 9))
ax1 = fig.add_subplot(2, 2, 1); ax2 = fig.add_subplot(2, 2, 2); ax3 = fig.add_subplot(2, 2, 3); ax4 = fig.add_subplot(2, 2, 4)
for x in (ax1, ax2):
    x.axvspan(2.40, 2.4835, color="0.9", label="Wi-Fi 2,4")
    x.grid(alpha=.3); x.set_xlabel("Частота, ГГц")
ax1.plot(f, np.minimum(v, 5), "k-", lw=1.8)
ax1.axhline(2, c="gray", ls=":"); ax1.axhline(1.5, c="gray", ls=":")
ax1.set(xlim=(2.0, 3.0), ylim=(1, 4), ylabel="КСВН", title="КСВН")
on = int(np.where((pts[:, 0] == 0) & (pts[:, 1] == 0))[0][0])
fk_ = [float(k) for k in FR]; k0 = [ke(k)[on] for k in FR]
ax2.plot(fk_, k0, "ko-", mfc="w", lw=1.8)
for x_, y_ in zip(fk_, k0):
    ax2.annotate(("%.2f" % y_).replace(".", ","), (x_, y_), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=9)
ax2.axhline(0.7, c="gray", ls=":")
ax2.set(xlim=(2.3, 2.65), ylim=(0, 1.05), ylabel="КЭ (правая)", title="Коэффициент эллиптичности на оси (θ = 0)")
sty = ["-", "--", "-.", ":", (0, (5, 1)), (0, (8, 2, 1, 2))]
for x, (p0, ttl) in zip((ax3, ax4), ((0, "φ = 0° / 180°"), (90, "φ = 90° / 270°"))):
    for n, fk in enumerate(FR):
        k = ke(fk)
        a = np.where(pts[:, 1] == p0)[0][:181]; b = np.where(pts[:, 1] == p0 + 180)[0][:181]
        th = np.concatenate([-pts[b[::-1], 0], pts[a[1:], 0]]); kk = np.concatenate([k[b[::-1]], k[a[1:]]])
        m = abs(th) <= 90
        x.plot(th[m], kk[m], color="k", ls=sty[n % 6], lw=1.5, label="%s ГГц" % ("%.2f" % float(fk)).replace(".", ","))
    x.axhline(0.7, c="gray", ls=":"); x.axvspan(-30, 30, color="0.93")
    x.set(xlim=(-90, 90), ylim=(0, 1.02), xlabel="θ, град", ylabel="КЭ (правая)",
          title="КЭ по углу, сечение %s (серым — конус ±30°)" % ttl)
    x.set_xticks(range(-90, 91, 15)); x.grid(alpha=.3); x.legend(fontsize=8, loc="lower center")
for x in (ax1, ax2, ax3, ax4):
    x.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda t, _: ("%g" % t).replace(".", ",")))
    x.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda t, _: ("%g" % t).replace(".", ",")))
fig.suptitle("Валькнут-метаповерхность, правая круговая поляризация (%s)" % tag)
plt.tight_layout(); plt.savefig(out, dpi=110)
