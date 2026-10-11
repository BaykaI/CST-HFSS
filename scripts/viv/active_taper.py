# -*- coding: utf-8 -*-
"""Активный КСВН решётки 8x8 при распределении Тейлора (по S-матрице)."""
import math
import sys
import numpy as np

sys.path.insert(0, r"C:\WORK\viv")
from taylor import taylor

NPZ = sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\viv\work\arr8q_S.npz"
z = np.load(NPZ)
f, S = z["f"], z["S"]
N, d, f0 = 8, float(sys.argv[2]) if len(sys.argv) > 2 else 12.0, 14.25
idx = np.arange(N * N)
xi = (idx % N - (N - 1) / 2) * d
yj = (idx // N - (N - 1) / 2) * d
k0 = 2 * math.pi * f0 * 1e9 / 299792458.0 * 1e-3
band = (f >= 13.5) & (f <= 15.0)
inner = (idx % N > 0) & (idx % N < N - 1) & (idx // N > 0) & (idx // N < N - 1)
print("распределение     | луч      | худший акт. КСВН: все (элемент) | внутренние | излучено, % подведённой")
for name, w in [("равномерное", [1.0] * N), ("Тейлор 25 дБ", taylor(N, 25, 4)), ("Тейлор 30 дБ", taylor(N, 30, 4))]:
    amp = np.array([w[k % N] * w[k // N] for k in idx])
    for th, ph in ((0, 0), (30, 0), (30, 90), (30, 45)):
        u = math.sin(math.radians(th)) * math.cos(math.radians(ph))
        v = math.sin(math.radians(th)) * math.sin(math.radians(ph))
        a = amp * np.exp(-1j * k0 * (xi * u + yj * v))
        b = np.einsum("fmn,n->fm", S, a)                  # отражённые волны на портах
        G = b / a[None, :]
        vs = (1 + abs(G)) / (1 - np.clip(abs(G), 0, .999))
        wv = vs[band].max(axis=0)
        eff = 1 - (abs(b[band]) ** 2).sum(axis=1) / (abs(a) ** 2).sum()   # доля не вернувшейся мощности
        print("%-17s | (%2d,%2d)  | %.2f (%2d)                        | %.2f       | %.1f..%.1f"
              % (name, th, ph, wv.max(), wv.argmax() + 1, wv[inner].max(), 100 * eff.min(), 100 * eff.max()))
