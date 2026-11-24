# -*- coding: utf-8 -*-
"""Баланс энергии, взаимность, пассивность на реальных данных. chk_data.py tag ..."""
import os, sys, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post

P_LAT = 12.3
C0 = 299.792458  # мм*ГГц


def gl_onset(theta, phi, nmax=2):
    """Наименьшая частота (ГГц), на которой высшая гармоника Флоке треугольной сетки становится распространяющейся."""
    a1 = np.array([P_LAT, 0.0]); a2 = np.array([P_LAT / 2, P_LAT * math.sqrt(3) / 2])
    area = a1[0] * a2[1] - a1[1] * a2[0]
    b1 = 2 * np.pi * np.array([a2[1], -a2[0]]) / area
    b2 = 2 * np.pi * np.array([-a1[1], a1[0]]) / area
    u = math.sin(math.radians(theta)) * np.array([math.cos(math.radians(phi)), math.sin(math.radians(phi))])
    best = (1e9, None)
    for m in range(-nmax, nmax + 1):
        for n in range(-nmax, nmax + 1):
            if m == 0 and n == 0:
                continue
            G = m * b1 + n * b2
            # |k u + G| = k  ->  k^2 (|u|^2 - 1) + 2 k u.G + |G|^2 = 0
            A = u @ u - 1.0; B = 2 * (u @ G); Cc = G @ G
            if abs(A) < 1e-12:
                continue
            disc = B * B - 4 * A * Cc
            if disc < 0:
                continue
            ks = [(-B + s * math.sqrt(disc)) / (2 * A) for s in (1, -1)]
            ks = [k for k in ks if k > 0]
            if ks:
                fk = min(ks) * C0 / (2 * np.pi)
                if fk < best[0]:
                    best = (fk, (m, n))
    return best


def mats(z, n):
    S = np.array([[post.g(z, i + 1, j + 1) for j in range(n)] for i in range(n)]).transpose(2, 0, 1)
    T = np.array([[post.fl(z, m, j + 1) for j in range(n)] for m in (1, 2)]).transpose(2, 0, 1)
    return S, T


for tag in sys.argv[1:]:
    z, m = post.load(tag)
    f = z["f"]
    n = post.nports(z)
    p = m["params"]
    th, ph = p.get("theta", 0.0), p.get("phi", 0.0)
    S, T = mats(z, n)
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5); bands = rx | tx
    print("=" * 100)
    print("%s: портов %d, θ=%g φ=%g, раскладка %s" % (tag, n, th, ph, p.get("lay")))
    fg, mn = gl_onset(th, ph)
    print("  порог появления высшей гармоники Флоке: %.3f ГГц (индексы %s)" % (fg, mn))
    # взаимность
    rec = np.abs(S - S.transpose(0, 2, 1)).max(axis=(1, 2))
    print("  взаимность max|S - S^T|: вся полоса %.4f (на %.3f ГГц), в рабочих полосах %.4f" % (
        rec.max(), f[rec.argmax()], rec[bands].max()))
    if n == 4:
        Pm = np.zeros((4, 4)); Pm[0, 1] = Pm[1, 0] = Pm[2, 3] = Pm[3, 2] = 1
        c2 = np.abs(S - Pm @ S @ Pm).max(axis=(1, 2))
        rc2 = np.abs(S.transpose(0, 2, 1) - Pm @ S @ Pm).max(axis=(1, 2))
        print("  симметрия C2 max|S - PSP|: %.4f (в полосах %.4f);  взаимность+C2 max|S^T - PSP|: %.4f (в полосах %.4f)" % (
            c2.max(), c2[bands].max(), rc2.max(), rc2[bands].max()))
    # пассивность: собственные значения I - M^H M
    M = np.concatenate([S, T], axis=1)
    L = np.eye(n)[None] - np.matmul(M.conj().transpose(0, 2, 1), M)
    ev = np.linalg.eigvalsh(L)
    i0 = ev[:, 0].argmin(); i1 = ev[:, -1].argmax()
    print("  пассивность, собств. значения матрицы потерь I - S^H S - T^H T: мин %.4f на %.3f ГГц (в полосах мин %.4f), макс %.4f на %.3f ГГц (в полосах макс %.4f)" % (
        ev[i0, 0], f[i0], ev[bands, 0].min(), ev[i1, -1], f[i1], ev[bands, -1].max()))
    neg = ev[:, 0] < -1e-3
    if neg.any():
        fn = f[neg]
        print("    отрицательные (< -0,001) на %d частотах: %.3f..%.3f ГГц" % (neg.sum(), fn.min(), fn.max()))
    # потери по столбцам
    col = 1 - (np.abs(M) ** 2).sum(axis=1)
    print("  потери по столбцам (возбуждён один порт): мин %s  макс %s" % (
        np.round(col.min(axis=0), 4), np.round(col.max(axis=0), 4)))
    print("     в полосах: мин %s  макс %s" % (np.round(col[bands].min(axis=0), 4), np.round(col[bands].max(axis=0), 4)))
    o, _ = post.analyze(tag)
    print("  sR = %+d; <|ER|^2-|EL|^2> для s=+1 по 10,7-14,5: см. ниже" % o["sR"])
    for nm in ("R", "L"):
        ls = o["loss_" + nm]
        print("  потери %s: вся полоса %.4f..%.4f (макс на %.3f ГГц); приём %.4f..%.4f; передача %.4f..%.4f" % (
            nm, ls.min(), ls.max(), f[ls.argmax()], ls[rx].min(), ls[rx].max(), ls[tx].min(), ls[tx].max()))
    # выше порога дифракционного лепестка
    if fg < f[-1]:
        hi = f > fg
        print("  выше порога (%.3f ГГц): потери R %.4f..%.4f, L %.4f..%.4f" % (
            fg, o["loss_R"][hi].min(), o["loss_R"][hi].max(), o["loss_L"][hi].min(), o["loss_L"][hi].max()))
    print("  K полное без цепи: приём R %.3f, передача L %.3f; КЭ мин: приём R %.3f, передача L %.3f; sig макс: приём %.4f передача %.4f" % (
        post.vs(o["eR"])[rx].max(), post.vs(o["eL"])[tx].max(), o["KE_R"][rx].min(), o["KE_L"][tx].min(),
        o["sigR"][rx].max(), o["sigL"][tx].max()))
