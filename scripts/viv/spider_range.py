# -*- coding: utf-8 -*-
"""Паук + диапазон ФВ: фаза ФВ = фаза луча внутри квадранта (задержки квадрантов - идеальные ЛЗ) + компенсация длины.
Если сумма > R (533° с запасом на нагрев), элемент переходит на φ-360° (не ЛЗ: ошибка ∓360°((f/f0)^1.1-1) на краях).
2D-множитель решётки, Тейлор 25, элемент cos^1.2; худший УБЛ по 13.5/14.25/15 ГГц."""
import numpy as np
C = 299.792458; F0 = 14.25; FC = 9.49; D = 11.505
w = np.array([0.4128, 0.6108, 0.8445, 1.0, 1.0, 0.8445, 0.6108, 0.4128])
idx = np.arange(64); ix, iy = idx % 8, idx // 8
x = (ix - 3.5) * D; y = (iy - 3.5) * D; tw = w[ix] * w[iy]; quad = (ix >= 4) + 2 * (iy >= 4)
beta = lambda f: 2 * np.pi * f / C * np.sqrt(1 - (FC / f) ** 2)
uu, vv = np.meshgrid(np.linspace(-1, 1, 241), np.linspace(-1, 1, 241)); vis = uu ** 2 + vv ** 2 < 1
U, V = uu[vis], vv[vis]; el = (1 - U ** 2 - V ** 2) ** 0.6
E = lambda f: np.exp(1j * 2 * np.pi * f / C * (np.outer(U, x) + np.outer(V, y)))
EF = {f: E(f) for f in (13.5, 14.25, 15.0)}
def run(dL, R, beams=((0, 0), (30, 0), (30, 45))):
    worst, wraps, used = -99, 0, 0
    for th0, ph0 in beams:
        u0 = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)); v0 = np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
        t = 2 * np.pi * F0 / C * (x * u0 + y * v0)                 # опережение, нужное на F0
        tq = np.array([t[quad == q].min() for q in range(4)])      # задержка квадранта (ЛЗ)
        need = (t - tq[quad]) + beta(F0) * dL                      # ФВ: луч внутри квадранта + компенсация пути
        need -= np.array([need[quad == q].min() for q in range(4)])[quad]   # общий сдвиг квадранта -> в ЛЗ
        ps = np.where(need > R, need - 2 * np.pi, need); wraps += int((need > R).sum()); used = max(used, ps.max())
        for f, Ef in EF.items():
            s = f / F0
            ph = (tq[quad] + (need - ps) * 0) * s                  # ЛЗ квадранта ~ f
            tot = -(tq[quad] * s + (need - beta(F0) * dL + beta(F0) * dL) * 0)  # (для ясности ниже)
            # фактическая фаза: ЛЗ квадранта·s + ФВ·s^1.1 - путь β(f)·dL ; требуемая: t·s
            phase = tq[quad] * s + (ps + (need - ps) * 0) * s ** 1.1 - beta(f) * dL + 0 * ph + 0 * tot
            # общий сдвиг квадранта, перенесённый в ЛЗ:
            qshift = np.array([((t - tq[quad]) + beta(F0) * dL)[quad == q].min() for q in range(4)])[quad]
            phase = phase + qshift * s
            err = phase - t * s
            a = tw * np.exp(-1j * err) * np.exp(-1j * t * s)
            G = np.abs(Ef @ a) * el; G = 20 * np.log10(G / G.max())
            main = (np.abs(U - u0) < 0.3) & (np.abs(V - v0) < 0.3)
            worst = max(worst, G[~main].max())
    return worst, wraps, np.degrees(used)
for kf, H in ((1.0, 0), (2.0, 100.0), (2.2, 80.0)):
    rr = np.hypot(x, y); L = np.sqrt(H ** 2 + ((kf - 1) * rr) ** 2) if H else 0 * rr; dL = L - L.min()
    for R in (np.radians(533), np.radians(533 * 0.85)):
        wv, n, u = run(dL, R)
        print("веер ×%.1f H %3.0f (Δl %.1f мм) | диапазон %3.0f°: худший УБЛ %.1f дБ, переходов на −360° %d, макс. фаза ФВ %.0f°" % (
            kf, H, dL.max(), np.degrees(R), wv, n, u))
