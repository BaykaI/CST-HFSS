# -*- coding: utf-8 -*-
"""Разбор дальнего поля вариантов МП (линза направленности). Только чтение runs/<тег>/data.npz.
  ffan.py tag1 tag2 ...
Для каждой частоты: D полная и D_R в зените, доля мощности в верхней полусфере (eta_up),
D_up = D/eta_up (если бы назад ничего не уходило), ширина ДН по уровню -3 дБ (полная мощность) в сечениях,
дисбаланс E/H в сечениях мод (phi 45/135), КЭ при theta 30/45/60 (мин по phi)."""
import sys
import numpy as np

R = r"C:\WORK\patch24\meta\runs\%s\data.npz"


def circ(Et, Ep):
    return (Et + 1j * Ep) / np.sqrt(2), (Et - 1j * Ep) / np.sqrt(2)


def ell(Et, Ep):
    a, b = [np.abs(x) for x in circ(Et, Ep)]
    return (a - b) / (a + b + 1e-30)


def hpbw(tf, g):
    gd = 10 * np.log10(np.maximum(g, 1e-15))
    im = int(np.argmin(np.abs(tf)))          # от зенита
    lvl = gd[im] - 3
    l = r = np.nan
    for i in range(im, 0, -1):
        if gd[i - 1] < lvl:
            l = tf[i - 1] + (lvl - gd[i - 1]) * (tf[i] - tf[i - 1]) / (gd[i] - gd[i - 1]); break
    for i in range(im, len(gd) - 1):
        if gd[i + 1] < lvl:
            r = tf[i] + (lvl - gd[i]) * (tf[i + 1] - tf[i]) / (gd[i + 1] - gd[i]); break
    return r - l


def analyse(tag, verbose=True):
    d = np.load(R % tag)
    th, ph, ng = d["theta"].astype(float), d["phi"].astype(float), int(d["ng"])
    out = {}
    for k, fq in enumerate(d["ff_freqs"]):
        Et, Ep = d["Et"][k], d["Ep"][k]
        P = np.abs(Et) ** 2 + np.abs(Ep) ** 2
        ER, EL = circ(Et, Ep)
        D0 = d["grz"][k] / d["tot"][k]             # полная КНД в зените (лин.)
        i0 = 0
        DR0 = D0 * np.abs(ER[i0]) ** 2 / P[i0]
        Dmap = D0 * P[:ng] / P[i0]
        tg, pg = th[:ng], ph[:ng]
        # интеграл по верхней полусфере (сетка 5x5 град, трапеции по theta)
        tt = np.unique(tg); pp = np.unique(pg)
        M = np.zeros((len(tt), len(pp)))
        for a, t in enumerate(tt):
            for b, p in enumerate(pp):
                M[a, b] = Dmap[(tg == t) & (pg == p)][0]
        ring = M.mean(axis=1)                      # среднее по phi
        tr = np.radians(tt)
        w = np.sin(tr)
        eta_up = 0.5 * np.trapz(ring * w, tr)      # (1/4pi) * 2pi * int(D sin) dtheta
        # ширина ДН по сечениям (1 град)
        bw = {}
        for p0 in (0, 45, 90, 135):
            i1 = np.where((np.arange(len(th)) >= ng) & (ph == p0))[0]
            i2 = np.where((np.arange(len(th)) >= ng) & (ph == p0 + 180))[0]
            i1 = i1[np.argsort(th[i1])]; i2 = i2[np.argsort(th[i2])]
            tf = np.concatenate([-th[i2][::-1], th[i1][1:]])
            gf = np.concatenate([P[i2][::-1], P[i1][1:]])
            bw[p0] = hpbw(tf, gf)
        # дисбаланс E/H: в сечении phi=45 Et - мода u (E-плоскость), Ep - мода v (H-плоскость)
        def cut(p0, t0):
            i = np.where((np.arange(len(th)) >= ng) & (ph == p0) & (th == t0))[0][0]
            return Et[i], Ep[i]
        eh = {}
        for p0 in (45, 135, 225, 315):
            e0t, e0p = cut(p0, 0)
            r0 = np.abs(e0t) / np.abs(e0p)
            eh[p0] = [20 * np.log10(np.abs(cut(p0, t)[0]) / np.abs(cut(p0, t)[1]) / r0) for t in (30, 45, 60)]
        # КЭ на конусах
        r = ell(Et[:ng], Ep[:ng])
        kc = {t: float(r[tg == t].min()) for t in (30, 45, 60)}
        # доля RHCP в конусе 45 от всей излучённой
        PR = D0 * np.abs(ER[:ng]) ** 2 / P[i0]
        MR = np.zeros((len(tt), len(pp)))
        for a, t in enumerate(tt):
            for b, p in enumerate(pp):
                MR[a, b] = PR[(tg == t) & (pg == p)][0]
        selc = tt <= 45
        eta_R45 = 0.5 * np.trapz(MR.mean(axis=1)[selc] * w[selc], tr[selc])
        # D на краю: D(theta=90) среднее (скользящее излучение) -> индикатор утечки вдоль платы
        D90 = ring[-1]
        out[float(fq)] = dict(D=10 * np.log10(D0), DR=10 * np.log10(DR0), eta_up=eta_up,
                              Dup=10 * np.log10(D0 / eta_up), bw=bw, eh=eh, kc=kc, eta_R45=eta_R45,
                              D90=10 * np.log10(max(D90, 1e-9)), tot=float(d["tot"][k]),
                              ell0=float(r[0]))
    if verbose:
        print("== %s" % tag)
        print("  f      D_tot  D_R   eta_up  D_up  dBack  HPBW 0/45/90/135      E/H(45°) ф45/135 дБ   КЭ30 КЭ45 КЭ60  ось  P_R(<=45) D90 КПД")
        for fq, v in out.items():
            print("  %.3f  %5.2f  %5.2f  %.3f  %5.2f  %5.2f  %3.0f/%3.0f/%3.0f/%3.0f   %+5.1f %+5.1f      %5.2f %5.2f %5.2f  %4.2f  %.3f  %5.1f %.2f" % (
                fq, v["D"], v["DR"], v["eta_up"], v["Dup"], 10 * np.log10(1 - v["eta_up"] + 1e-9),
                v["bw"][0], v["bw"][45], v["bw"][90], v["bw"][135], v["eh"][45][1], v["eh"][135][1],
                v["kc"][30], v["kc"][45], v["kc"][60], v["ell0"], v["eta_R45"], v["D90"], v["tot"]))
    return out


if __name__ == "__main__":
    for t in sys.argv[1:]:
        analyse(t)
