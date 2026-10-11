# -*- coding: utf-8 -*-
"""График: УБЛ от числа разрядов фазовращателя + пример лепестков квантования."""
import math
import re
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, r"C:\WORK\viv")
from taylor import taylor

txt = open(r"C:\WORK\viv\mc25.txt", encoding="utf-8", errors="replace").read()


def block(name):
    b = [x for x in txt.split("\n\n") if x.strip().startswith(name)][0]
    rows = [l for l in b.splitlines() if l.strip().startswith("(")]
    sm = max(float(r.split("|")[3].split("/")[0]) for r in rows)
    s9 = max(float(r.split("|")[3].split("/")[1]) for r in rows)
    return sm, s9


ideal = block("идеальные")[0]
bits = [3, 4, 5, 6]
no = [block("%d разряда, без" % b if b < 5 else "%d разряда, без" % b)[0] for b in bits]
wm = [block("%d разряда, со" % b)[0] for b in bits]
w9 = [block("%d разряда, со" % b)[1] for b in bits]

fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 5.6), dpi=130)
ax.plot(bits, no, "o-", color="#c92a2a", lw=2, label="без начальной случайной фазы")
ax.plot(bits, wm, "s-", color="#1c7ed6", lw=2, label="со случайной начальной фазой: среднее")
ax.plot(bits, w9, "s--", color="#1c7ed6", lw=1.3, label="со случайной начальной фазой: 90 %")
ax.axhline(ideal, color="#212529", ls=":", lw=1.3, label="идеальные фазы: %.1f дБ" % ideal)
ax.axhline(-23, color="#2b8a3e", ls="--", lw=1.3, label="требование −23 дБ")
for (lab, key, col) in (("5 разр. + σφ 5°, σA 0,5 дБ", "5 разрядов + ошибки σφ=5°", "#e8590c"),
                        ("6 разр. + σφ 3°, σA 0,3 дБ", "6 разрядов + ошибки σφ=3°", "#7048e8")):
    sm, s9 = block(key)
    b = int(key[0])
    ax.errorbar([b + 0.08], [sm], yerr=[[0], [s9 - sm]], fmt="D", color=col, capsize=4, label=lab + ": %.1f / %.1f" % (sm, s9))
ax.set_xticks(bits); ax.set_xlabel("число разрядов фазовращателя")
ax.set_ylabel("худший УБЛ по лучам 0…30°, дБ (вся полусфера)")
ax.set_ylim(-26, -12); ax.grid(alpha=.35); ax.legend(fontsize=8.3, loc="upper right")
ax.set_title("УБЛ решётки 8×8 (Тейлор 25 дБ) и дискретность фазы", fontsize=11)

# пример: сечение луча 30° E
z = np.load(r"C:\WORK\viv\work\arr8eA_ff_ff.npz")
th, ph, Et, Ep, cal = z["theta"], z["phi"], z["Et"], z["Ep"], float(z["cal"])
N, D = 8, 11.505
idx = np.arange(N * N); xi = (idx % N - 3.5) * D; yj = (idx // N - 3.5) * D
w = np.array(taylor(N, 25, 4)); amp = w[idx % N] * w[idx // N]
k0 = 2 * math.pi * 14.25e9 / 299792458.0 * 1e-3
phi0 = -k0 * xi * math.sin(math.radians(30))
q = 2 * math.pi / 16
rng = np.random.default_rng(7)
off = rng.uniform(0, 2 * math.pi, N * N)
m1 = ph == 0; m2 = ph == 180
for lab, p, col, lw in (("идеальные фазы", phi0, "#212529", 2.2),
                        ("4 разряда, без случайной фазы", np.round(phi0 / q) * q, "#c92a2a", 1.5),
                        ("4 разряда, со случайной фазой", np.round((phi0 + off) / q) * q - off, "#1c7ed6", 1.5)):
    a = amp * np.exp(1j * p)
    G = cal * (abs(a @ Et) ** 2 + abs(a @ Ep) ** 2) / (abs(a) ** 2).sum()
    t = np.concatenate([-th[m2][::-1], th[m1]]); g = np.concatenate([G[m2][::-1], G[m1]])
    o = np.argsort(t); t, g = t[o], g[o]
    _, k = np.unique(t, return_index=True)
    bx.plot(t[k], 10 * np.log10(g[k]), color=col, lw=lw, label=lab)
bx.set_xlim(-90, 90); bx.set_ylim(-10, 25); bx.set_xticks(range(-90, 91, 30)); bx.grid(alpha=.35)
bx.set_xlabel("θ, град"); bx.set_ylabel("реализованное усиление, дБи"); bx.legend(fontsize=8.5)
bx.set_title("луч 30° в E-плоскости, 14,25 ГГц: лепестки квантования", fontsize=11)
fig.tight_layout(); fig.savefig(r"C:\WORK\viv\phase_bits.png")
print("ok")
