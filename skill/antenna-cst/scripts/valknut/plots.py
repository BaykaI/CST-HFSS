# -*- coding: utf-8 -*-
"""Графики валькнут-антенны: КСВН/S11/Zвх и нормированные ДН (декартовы, -3 дБ, основная и кросс по Людвигу-3).
python plots.py runs/<tag>/res.json <out_prefix> [f1 f2 ...]"""
import json
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

src, pre = sys.argv[1], sys.argv[2]
o = json.load(open(src, encoding="utf-8"))
f = np.array(o["f"])
s = np.array(o["s11_re"]) + 1j * np.array(o["s11_im"])
z = 50 * (1 + s) / (1 - s)
vswr = (1 + abs(s)) / (1 - abs(s))
band = [float(x) for x in o.get("band", [])] if o.get("band") else None

fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
ax[0].plot(f, np.minimum(vswr, 10), "k-", lw=1.6)
ax[0].axhline(2, color="0.4", ls=":", lw=1.2)
ax[0].set(xlabel="Частота, ГГц", ylabel="КСВН", ylim=(1, 10), title="КСВН (ограничен 10)")
ax[0].grid(alpha=.3)
ax[1].plot(f, z.real, "k-", lw=1.6, label="Re Zвх")
ax[1].plot(f, z.imag, "k--", lw=1.1, label="Im Zвх")
ax[1].axhline(50, color="0.4", ls=":", lw=1.2)
ax[1].set(xlabel="Частота, ГГц", ylabel="Ом", title="Входное сопротивление", ylim=(-200, 300))
ax[1].grid(alpha=.3); ax[1].legend(fontsize=9)
plt.tight_layout(); plt.savefig(pre + "_s11.png", dpi=120)

if "ff" not in o:
    sys.exit()
pts = np.array(o["pts"], float)
th, ph = pts[:, 0], pts[:, 1]
FR = sys.argv[3:] or list(o["ff"].keys())
fig, ax = plt.subplots(len(FR), 2, figsize=(13, 3.4 * len(FR)), squeeze=False)
info = []
for i, k in enumerate(FR):
    v = o["ff"][k]
    Et = np.array(v["Et_re"]) + 1j * np.array(v["Et_im"])
    Ep = np.array(v["Ep_re"]) + 1j * np.array(v["Ep_im"])
    e2 = abs(Et) ** 2 + abs(Ep) ** 2
    i0 = int(np.where((th == 0) & (ph == 0))[0][0])
    cal = v["grz"] / e2[i0]                     # реализованное усиление в зените -> масштаб
    # поляризация в зените: (Ex, Ey) = (Et, Ep) при phi = 0; большая ось эллипса
    ex, ey = Et[i0], Ep[i0]
    psi = 0.5 * np.angle(ex ** 2 + ey ** 2) if False else None
    best, psi = -1, 0.0
    for a in np.radians(np.arange(0, 180, 0.5)):
        c = abs(ex * np.cos(a) + ey * np.sin(a))
        if c > best:
            best, psi = c, a
    ar = abs(ex * np.cos(psi + np.pi / 2) + ey * np.sin(psi + np.pi / 2)) / best
    # Людвиг-3 вдоль psi
    P = np.radians(ph)
    co = Et * np.cos(P - psi) - Ep * np.sin(P - psi)
    cx = Et * np.sin(P - psi) + Ep * np.cos(P - psi)
    gco, gcx = cal * abs(co) ** 2, cal * abs(cx) ** 2
    gmax = max(gco.max(), 1e-12)
    info.append("%s ГГц: КУ реализ. макс %.1f дБи (в зените %.1f), поляризация в зените %.0f° от оси x, "
                "отношение осей %.2f, КПД полный %.2f, излуч. %.2f"
                % (k, 10 * np.log10(gmax), 10 * np.log10(v["grz"]), np.degrees(psi), ar,
                   v.get("tot") or 0, v.get("rad") or 0))
    for j, p0 in enumerate((0, 90)):
        x = ax[i, j]
        a1 = (ph == p0) & (np.arange(len(th)) < 4 * 181)
        a2 = (ph == p0 + 180) & (np.arange(len(th)) < 4 * 181)
        T = np.concatenate([-th[a2][::-1], th[a1][1:]])
        C = np.concatenate([gco[a2][::-1], gco[a1][1:]])
        X = np.concatenate([gcx[a2][::-1], gcx[a1][1:]])
        dc = 10 * np.log10(np.maximum(C / gmax, 1e-5))
        dx = 10 * np.log10(np.maximum(X / gmax, 1e-5))
        x.plot(T, dc, "k-", lw=1.6, label="основная")
        x.plot(T, dx, "k--", lw=1.1, label="кросс")
        x.axhline(-3, color="0.4", ls=":", lw=1.2)
        im = int(np.argmax(dc)); lv = dc[im] - 3
        L = im
        while L > 0 and dc[L - 1] >= lv:
            L -= 1
        R = im
        while R < len(dc) - 1 and dc[R + 1] >= lv:
            R += 1
        x.annotate("", (T[L], -3), (T[R], -3), arrowprops=dict(arrowstyle="<->", color="0.2"))
        x.text((T[L] + T[R]) / 2, -2.2, "%.0f°" % (T[R] - T[L]), ha="center", fontsize=9)
        x.set_xlim(-180, 180); x.set_xticks(range(-180, 181, 30)); x.set_ylim(-35, 1)
        x.grid(alpha=.3); x.legend(fontsize=8, loc="lower center")
        x.set(xlabel="θ, град", ylabel="Уровень, дБ",
              title="%s ГГц, φ = %d° (θ<0 — φ = %d°)" % (k.replace(".", ","), p0, p0 + 180))
plt.tight_layout(); plt.savefig(pre + "_dn.png", dpi=110)
print("\n".join(info))
