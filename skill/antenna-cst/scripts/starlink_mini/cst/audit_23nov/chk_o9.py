# -*- coding: utf-8 -*-
"""Независимое воспроизведение J_общ запуска o9 (net=0, scan=55, sphi=90, starg=2.0, wk0=3, k0lim=1.5, wa=0.1, wmin=2)
по формулам, выведенным заново (свои расчёты e и КЭ, без post.analyze), и сравнение с журналом."""
import os, sys, json, re
import numpy as np
R = r"C:\WORK\starlink_mini\cst\runs"
r2 = np.sqrt(2)
vA = np.array([1, -1, 0, 0]) / r2; vB = np.array([0, 0, 1, -1]) / r2
aR = (vA - 1j * vB) / r2; aL = (vA + 1j * vB) / r2          # XD: RHCP это s = -1 (симметрия C4)


def load(tag):
    z = np.load(os.path.join(R, tag, "data.npz"))
    f = z["f"]
    S = np.array([[z["S%d1_%d1" % (i, j)] for j in range(1, 5)] for i in range(1, 5)]).transpose(2, 0, 1)
    T = np.array([[z["SZmax%d_%d1" % (mm, j)] for j in range(1, 5)] for mm in (1, 2)]).transpose(2, 0, 1)
    return f, S, T


def cp(f, S, T, a):
    b = S @ a
    e = np.linalg.norm(b, axis=1)
    E = T @ a                                 # [TE, TM] = [Eφ, Eθ]
    Ep, Et = E[:, 0], E[:, 1]
    p = np.abs(Et) ** 2 + np.abs(Ep) ** 2
    q = np.abs(Et ** 2 + Ep ** 2)
    ke = np.sqrt(np.maximum(p - q, 0) / np.maximum(p + q, 1e-30))          # отношение осей эллипса
    return e, ke


def K(e):
    return (1 + e) / (1 - np.minimum(e, 0.999))


def J_norm(tag):
    f, S, T = load(tag)
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    eR, keR = cp(f, S, T, aR); eL, keL = cp(f, S, T, aL)
    vR, vL = K(eR)[rx].max(), K(eL)[tx].max()
    arR, arL = -20 * np.log10(np.maximum(keR[rx].min(), 1e-12)), -20 * np.log10(np.maximum(keL[tx].min(), 1e-12))
    out = 0.0
    for g in (eR, eL):
        for i in range(1, len(f) - 1):
            if g[i] < g[i - 1] and g[i] <= g[i + 1] and g[i] < 0.3:
                out += max(0, 10.7 - f[i]) + max(0, f[i] - 14.5)
    return vR, vL, arR, arL, out, max(vR, vL) + 0.1 * (max(0, arR - 3.74) + max(0, arL - 3.74)) + 2.0 * out


def J_scan(tag):
    f, S, T = load(tag)
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    eR, keR = cp(f, S, T, aR); eL, keL = cp(f, S, T, aL)
    sR, sL = K(eR)[rx].max(), K(eL)[tx].max()
    aRr, aLl = -20 * np.log10(np.maximum(keR[rx].min(), 1e-12)), -20 * np.log10(np.maximum(keL[tx].min(), 1e-12))
    return sR, sL, keR[rx].min(), keL[tx].min(), 1.5 * max(sR, sL) / 2.0 + 0.1 * (max(0, aRr - 3.74) + max(0, aLl - 3.74))


logl = open(r"C:\WORK\starlink_mini\cst\o9.log", encoding="utf-8").read().splitlines()
for line in logl:
    mm = re.search(r"\s(o9_\d{3}) x=.* J=([0-9.]+)", line)
    if not mm:
        continue
    tag, Jlog = mm.group(1), float(mm.group(2))
    if not os.path.exists(os.path.join(R, tag + "s", "data.npz")):
        continue
    vR, vL, arR, arL, out, Jn = J_norm(tag)
    sR, sL, k1, k2, Js = J_scan(tag + "s")
    Jt = max(Jn, Js) + 3.0 * max(0.0, Jn - 1.5)
    print("%s: нормаль K %.3f/%.3f, КЭ %.3f/%.3f, out %.3f, J_норм %.3f | скан K %.3f/%.3f, КЭ %.3f/%.3f, Jс %.3f | J_общ свой расчёт %.3f, в журнале %.3f, разность %+.4f" % (
        tag, vR, vL, 10 ** (-arR / 20), 10 ** (-arL / 20), out, Jn, sR, sL, k1, k2, Js, Jt, Jlog, Jt - Jlog))
