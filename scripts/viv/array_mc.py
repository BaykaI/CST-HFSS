# -*- coding: utf-8 -*-
"""Решётка 8x8: дискретные фазовращатели и случайные ошибки (Монте-Карло)
по диаграммам элементов в составе решётки (export_ff.py).

  array_mc.py <ff.npz> [taper=25,4] [trials=300]

Диаграмма: E = sum a_n E_n, реализованное усиление = cal * |E|^2 / sum|a_n|^2.
УБЛ - максимум вне главного лепестка по всей полусфере (сетка 2 x 5 град):
главный лепесток - точки ближе dU к максимуму в координатах u = sin(t)cos(p), v = sin(t)sin(p).
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv")
from taylor import taylor

z = np.load(sys.argv[1])
th, ph, Et, Ep, cal, fq = z["theta"], z["phi"], z["Et"], z["Ep"], float(z["cal"]), float(z["f"])
opts = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)
N, D = 8, 11.505
sl, nb = opts.get("taper", "25,4").split(",")
TR = int(opts.get("trials", 300))
w = np.array(taylor(N, float(sl), int(nb)))
idx = np.arange(N * N)
xi = (idx % N - (N - 1) / 2) * D
yj = (idx // N - (N - 1) / 2) * D
AMP = w[idx % N] * w[idx // N]
k0 = 2 * math.pi * fq * 1e9 / 299792458.0 * 1e-3
u = np.sin(np.radians(th)) * np.cos(np.radians(ph))
v = np.sin(np.radians(th)) * np.sin(np.radians(ph))
rng = np.random.default_rng(1)
# главный лепесток квадратной решётки в (u, v) - квадрат |du|, |dv| < первого нуля
# множителя решётки для заданного распределения (круг срезал бы углы лепестка по диагонали)
d_lam = D * k0 / (2 * math.pi)
uu = np.linspace(0.001, 0.8, 4000)
af = abs(np.exp(2j * math.pi * d_lam * np.outer(uu, np.arange(N))) @ w)
DU = float(uu[np.argmax(np.diff(af) > 0)]) * 1.02   # первый минимум
print("первый нуль по u: %.3f (граница главного лепестка)" % DU)


def pattern(a):
    Eth = a @ Et
    Eph = a @ Ep
    return cal * (abs(Eth) ** 2 + abs(Eph) ** 2) / (abs(a) ** 2).sum()


def cut_peak(G, p0):
    """Направление максимума в сечении phi = p0 (шаг 1°, параболическая интерполяция)."""
    m1 = ph == p0
    m2 = ph == (p0 + 180) % 360
    t = np.concatenate([-th[m2][::-1], th[m1]])
    g = np.concatenate([G[m2][::-1], G[m1]])
    o = np.argsort(t)
    t, g = t[o], 10 * np.log10(g[o])
    _, keep = np.unique(t, return_index=True)
    t, g = t[keep], g[keep]
    i = int(np.argmax(g))
    if 0 < i < len(g) - 1:
        den = g[i - 1] - 2 * g[i] + g[i + 1]
        return t[i] + (0.5 * (g[i - 1] - g[i + 1]) / den if den else 0.0)
    return t[i]


def metrics(G, u0, v0, t0=None, p0=None):
    i = np.argmax(G)
    main = (abs(u - u[i]) < DU) & (abs(v - v[i]) < DU)
    sll = 10 * np.log10(G[~main].max() / G[i])
    if p0 in (0, 90):
        err = cut_peak(G, p0) - t0                          # ошибка луча в плоскости, град
    else:
        err = math.degrees(math.hypot(u[i] - u0, v[i] - v0))  # по сетке, грубо
    return 10 * np.log10(G[i]), sll, err


def phases(t0, p0):
    u0 = math.sin(math.radians(t0)) * math.cos(math.radians(p0))
    v0 = math.sin(math.radians(t0)) * math.sin(math.radians(p0))
    return -k0 * (xi * u0 + yj * v0), u0, v0


def quant(phi, bits, offs):
    if bits is None:
        return phi
    q = 2 * math.pi / 2 ** bits
    return np.round((phi + offs) / q) * q - offs


BEAMS = [(0, 0), (15, 0), (30, 0), (15, 90), (30, 90), (30, 45)]
out = []


def run(label, bits, sphi, samp, randoff, trials):
    rows = []
    for t0, p0 in BEAMS:
        phi0, u0, v0 = phases(t0, p0)
        g_i, s_i, e_i = metrics(pattern(AMP * np.exp(1j * phi0)), u0, v0, t0, p0)
        gs, ss, es = [], [], []
        for k in range(trials):
            offs = rng.uniform(0, 2 * math.pi, N * N) if randoff else np.zeros(N * N)
            ph_e = quant(phi0, bits, offs) + np.radians(sphi) * rng.standard_normal(N * N)
            a_e = AMP * 10 ** (samp * rng.standard_normal(N * N) / 20)
            g, s, e = metrics(pattern(a_e * np.exp(1j * ph_e)), u0, v0, t0, p0)
            gs.append(g - g_i); ss.append(s); es.append(e - e_i)   # ошибка относительно идеального луча
        ss = np.array(ss)
        rows.append((t0, p0, g_i, s_i, np.mean(gs), np.mean(ss), np.percentile(ss, 90), np.max(np.abs(es))))
    print("\n%s" % label)
    print("  луч      | идеал: G, дБи  УБЛ, дБ | потери G, дБ | УБЛ ср. / 90%% | ошибка луча, град (макс.)")
    for t0, p0, g_i, s_i, dg, sm, s90, em in rows:
        print("  (%2d,%2d)  |  %5.1f  %6.1f       |  %5.2f       | %5.1f / %5.1f  | %.2f"
              % (t0, p0, g_i, s_i, dg, sm, s90, em))
    out.append((label, rows))


run("идеальные фазы (контроль)", None, 0, 0, False, 1)
for b in (3, 4, 5, 6):
    run("%d разряда, без начальной случайной фазы" % b, b, 0, 0, False, 1)
    run("%d разряда, со случайной начальной фазой" % b, b, 0, 0, True, 60)
for b, sp, sa in ((5, 3, 0.3), (5, 5, 0.5), (5, 8, 0.8), (6, 3, 0.3), (6, 5, 0.5)):
    run("%d разрядов + ошибки σφ=%g°, σA=%g дБ (+ случ. нач. фаза)" % (b, sp, sa), b, sp, sa, True, TR)
np.save(Path(sys.argv[1]).with_name("mc_results.npy"), np.array(out, dtype=object), allow_pickle=True)
