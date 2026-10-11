# -*- coding: utf-8 -*-
"""Проверка синтеза на мелкой сетке (θ 0.25°, φ 0.5°; диаграммы элементов интерполируются в (u, v) после
снятия геометрической фазы) + Monte-Carlo (σA, σφ после калибровки, температурный ε).
  synth_check.py <ph|att>"""
import math
import os
import sys

import numpy as np
from scipy.interpolate import LinearNDInterpolator

kind = sys.argv[1]
sys.argv = [sys.argv[0]] + (["att=1"] if kind == "att" else [])
sys.path.insert(0, r"C:\WORK\viv")
import synth as sy
sm = sy.sm
X = np.load(r"C:\WORK\viv\work\synth_%s%s.npz" % (kind, os.environ.get("SYNTH_TAG", "")))
tf, pf = np.meshgrid(np.arange(0, 90.01, 0.25), np.arange(0, 360, 0.5), indexing="ij")
tf, pf = tf.ravel(), pf.ravel()
uf, vf = np.sin(np.radians(tf)) * np.cos(np.radians(pf)), np.sin(np.radians(tf)) * np.sin(np.radians(pf))
FINE = {}
for k, (e1, e2, cc) in sy.PAT.items():
    kk = 2 * math.pi * sm.FR[k] / sm.C0
    geo = np.exp(1j * kk * (np.outer(sm.xi, sm.u) + np.outer(sm.yj, sm.v)))
    geof = np.exp(1j * kk * (np.outer(sm.xi, uf) + np.outer(sm.yj, vf)))
    vals = np.concatenate([(e1 / geo).T, (e2 / geo).T], 1)          # [P, 128]
    # точки сетки φ=0..355 при θ=90 и полюс - добавить периодичность через (u, v) естественно
    ip = LinearNDInterpolator(np.c_[sm.u, sm.v], np.c_[vals.real, vals.imag])
    r = ip(np.c_[uf, vf])
    ok = ~np.isnan(r[:, 0])
    g = r[ok, :128] + 1j * r[ok, 128:]
    FINE[k] = (g[:, :64].T * geof[:, ok], g[:, 64:].T * geof[:, ok], cc, uf[ok], vf[ok])


def pat(a, k):
    e1, e2, cc, uu, vv = FINE[k]
    return cc * (abs(a @ e1) ** 2 + abs(a @ e2) ** 2), uu, vv


def sll(a, k):
    G, uu, vv = pat(a, k)
    i = np.argmax(G)
    main = (abs(uu - uu[i]) < sy.DU) & (abs(vv - vv[i]) < sy.DU)
    return 10 * np.log10(G[~main].max() / G[i]), 10 * np.log10(G[i])


rng = np.random.default_rng(3)
print("мелкая сетка: %d точек" % len(FINE[1][3]))
for b in ((0, 0), (30, 0), (30, 90), (30, 45)):
    F, (m, ma) = sy.setup(b)
    x = X["%d_%d" % b]
    att = x[64:] ** 2 if kind == "att" else np.zeros(64)
    adv = [np.array([float(sm._advF[k](mi)) for mi in m]) for k in range(3)]
    row0, row1, mc, tmp = [], [], [], []
    for f in F:
        k = f["k"]
        a0 = f["aA"]
        w = 10 ** (-att / 20) * np.exp(1j * x[:64] * f["s"])
        s0, g0 = sll(a0, k)
        s1, g1 = sll(a0 * w, k)
        row0.append(s0)
        row1.append((s1, g1 - g0))
        S = []
        for _ in range(100):
            e = 10 ** (rng.normal(0, 0.5, 64) / 20) * np.exp(1j * np.radians(rng.normal(0, 2, 64)))
            S.append(sll(a0 * w * e, k)[0])
        mc.append(np.percentile(S, 90))
        tmp.append(max(sll(a0 * w * np.exp(1j * sm.ADV_SIGN * ep * (adv[k] + x[:64] * f["s"])), k)[0] for ep in (-0.02, 0.02)))
    print("луч %-8s номинал %s | синтез %s дБ, ΔG %s | MC(σA0.5,σφ2°) 90%% %s | ε±2%% %s" % (
        b, " ".join("%5.1f" % s for s in row0), " ".join("%5.1f" % s for s, _ in row1),
        " ".join("%+.2f" % g for _, g in row1), " ".join("%5.1f" % s for s in mc), " ".join("%5.1f" % s for s in tmp)),
        flush=True)
