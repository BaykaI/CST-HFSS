"""Comparison of cross-shaped aperture variants on the 8 x 8 grid (dx=12, dy=10 mm):
array factor x embedded pattern of a central element of the full-wave 28-element cross.
Ideal phases (element phase shifters), equal amplitudes; realized gain normalised like cascade.py."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cascade import RadArray, RES, F0, C0, beam_stats

arr = RadArray("cross2")
cen = [i for i, (x, y) in enumerate(arr.xy) if abs(x) < 7 and abs(y) < 6]          # 4 central elements
k0 = 2 * np.pi * F0 / C0
th, ph = np.radians(arr.th)[:, None], np.radians(arr.ph)[None, :]
u, v = np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph)
Eref = np.zeros_like(arr.E[F0][0])
for i in cen:                          # remove each element's position phase and average
    Eref += arr.E[F0][i] * np.exp(-1j * k0 * (arr.xy[i, 0] * u + arr.xy[i, 1] * v))[None] / len(cen)
shapes = {"крест, плечи 2 ряда (28)": (3, 4), "крест, плечи 4 ряда (48)": (2, 5), "полная 8x8 (64)": (0, 7)}
res = {}
fig, axs = plt.subplots(1, 3, figsize=(16, 4.6))
for (name, (lo, hi)), a in zip(shapes.items(), axs):
    xy = np.array([((ix - 3.5) * 12.0, (iy - 3.5) * 10.0) for iy in range(8) for ix in range(8)
                   if lo <= ix <= hi or lo <= iy <= hi])
    res[name] = {}
    for sc in ((0, 0), (30, 0), (30, 90), (30, 45)):
        u0 = np.sin(np.radians(sc[0])) * np.cos(np.radians(sc[1])); v0 = np.sin(np.radians(sc[0])) * np.sin(np.radians(sc[1]))
        AF = np.exp(1j * k0 * (xy[:, 0, None, None] * (u - u0) + xy[:, 1, None, None] * (v - v0))).sum(0)
        E = Eref * AF[None]
        G = 10 * np.log10(np.maximum(arr.C * (abs(E[0]) ** 2 + abs(E[1]) ** 2) / len(xy), 1e-12))
        st = beam_stats(arr, G)
        res[name][f"{sc[0]},{sc[1]}"] = st
        if sc == (30, 45):
            ip = int(round(45 / arr.dph)); ipo = int(round(225 / arr.dph)); m90 = arr.th <= 90
            a.plot(np.concatenate([-arr.th[m90][::-1], arr.th[m90]]), np.concatenate([G[m90, ipo][::-1], G[m90, ip]]))
            a.set_title(f"{name}: луч 30°, φ=45°"); a.set_xlim(-90, 90); a.set_ylim(-10, None); a.grid(True)
            a.set_xlabel("θ, град (сечение φ=45°)")
    print(name, {k: (round(v["G"], 1), round(v["SLL"], 1)) for k, v in res[name].items()})
plt.tight_layout(); plt.savefig(os.path.join(RES, "FIG_shapes_compare.png"), dpi=110)
json.dump(res, open(os.path.join(RES, "shapes_compare.json"), "w"), ensure_ascii=False)
