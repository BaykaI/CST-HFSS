# -*- coding: utf-8 -*-
"""Графики ячейки метаповерхности: поглощение TE/TM, переход в кросс-поляризацию, фаза отражения на поверхности.
python mplots.py <out.png> <tag1> [tag2 ...]  (несколько тегов - разные углы падения на одном рисунке)"""
import json
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

out, tags = sys.argv[1], sys.argv[2:]
LS = ["-", "--", "-.", ":"]
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6))
for n, tag in enumerate(tags):
    o = json.load(open(r"C:\WORK\valknut\mruns\%s\res.json" % tag, encoding="utf-8"))
    P = o["params"]
    S = {k: np.array(v["re"]) + 1j * np.array(v["im"]) for k, v in o["S"].items()}
    f = np.array(next(iter(o["S"].values()))["f"])
    lab = "θ = %g°" % P["th_s"]
    for m, nm, c in ((1, "TE", "k"), (2, "TM", "0.5")):
        co = S["SZmax(%d),Zmax(%d)" % (m, m)]
        cx = S["SZmax(%d),Zmax(%d)" % (3 - m, m)]
        A = 1 - abs(co) ** 2 - abs(cx) ** 2
        ax[0].plot(f, A, color=c, ls=LS[n], lw=1.5, label="%s, %s" % (nm, lab))
        ax[1].plot(f, 20 * np.log10(np.maximum(abs(cx), 1e-6)), color=c, ls=LS[n], lw=1.3, label="%s→%s, %s" % (nm, "TM" if m == 1 else "TE", lab))
        # фаза отражения, пересчитанная от порта (h + Lair) к поверхности рисунка
        k0 = 2 * np.pi * f * 1e9 / 299792458.0 * np.cos(np.radians(P["th_s"]))
        G = co * np.exp(2j * k0 * P["Lair"] * 1e-3)
        ax[2].plot(f, np.degrees(np.angle(G)), color=c, ls=LS[n], lw=1.3, label="%s, %s" % (nm, lab))
ax[0].axhline(0.9, color="0.6", ls=":", lw=1)
ax[0].set(xlabel="Частота, ГГц", ylabel="Поглощение", ylim=(0, 1.02), title="Поглощение (1 − |R|² по обеим поляризациям)")
ax[1].set(xlabel="Частота, ГГц", ylabel="дБ", ylim=(-60, 0), title="Переход в другую поляризацию при отражении")
ax[2].axhline(0, color="0.6", ls=":", lw=1)
ax[2].set(xlabel="Частота, ГГц", ylabel="град", ylim=(-180, 180), yticks=range(-180, 181, 45),
          title="Фаза отражения на поверхности")
for a in ax:
    a.grid(alpha=.3)
    a.legend(fontsize=8)
plt.tight_layout()
plt.savefig(out, dpi=115)
# сводка по пикам
for tag in tags:
    o = json.load(open(r"C:\WORK\valknut\mruns\%s\res.json" % tag, encoding="utf-8"))
    S = {k: np.array(v["re"]) + 1j * np.array(v["im"]) for k, v in o["S"].items()}
    f = np.array(next(iter(o["S"].values()))["f"])
    for m, nm in ((1, "TE"), (2, "TM")):
        A = 1 - abs(S["SZmax(%d),Zmax(%d)" % (m, m)]) ** 2 - abs(S["SZmax(%d),Zmax(%d)" % (3 - m, m)]) ** 2
        i = int(np.argmax(A))
        ok = A >= 0.9
        a, b = i, i
        while a > 0 and ok[a - 1]:
            a -= 1
        while b < len(f) - 1 and ok[b + 1]:
            b += 1
        bw = (f[b] - f[a]) * 1e3 if ok[i] else 0
        cxm = 20 * np.log10(abs(S["SZmax(%d),Zmax(%d)" % (3 - m, m)]).max())
        print("%s θ=%g %s: макс %.3f на %.3f ГГц, полоса A>=0,9: %.0f МГц, кросс макс %.1f дБ" % (
            tag, o["params"]["th_s"], nm, A[i], f[i], bw, cxm))
