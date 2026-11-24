# -*- coding: utf-8 -*-
"""Оценка влияния бесконечного тонкого листа (кольца + FR4) над землёй на ДН патча b0.
Модель линии передачи (TEN): лист проводимости Y = jB*Y0 на высоте hm над землёй (z = 0).
Для любой точки источника ниже листа поле в направлении theta умножается на
    R = 1 / (1 + j*y*sin(x)*exp(-j*x)),  x = k*hm*cos(theta),
    y_TE = jB/cos(theta) (E_phi),  y_TM = jB*cos(theta) (E_theta).
Задние излучения (конечная земля 55) считаются неизменными по абсолютной величине (R(90°) = 1).
Применяется к измеренным Et, Ep варианта b0 (верхняя полусфера), даёт D_tot, eta_up, КЭ, ширину ДН.
B > 0 - ёмкостный лист (кольца ниже резонанса), B < 0 - индуктивный (выше резонанса / сетка).
  prs_tl.py [tag=b0]"""
import sys
import numpy as np

tag = sys.argv[1] if len(sys.argv) > 1 else "b0"
d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
th, ph, ng = d["theta"].astype(float), d["phi"].astype(float), int(d["ng"])
ffq = d["ff_freqs"]


def circ(Et, Ep):
    return (Et + 1j * Ep) / np.sqrt(2), (Et - 1j * Ep) / np.sqrt(2)


def ell(Et, Ep):
    a, b = [np.abs(x) for x in circ(Et, Ep)]
    return (a - b) / (a + b + 1e-30)


def hpbw(tf, g):
    gd = 10 * np.log10(np.maximum(g, 1e-15))
    im = int(np.argmin(np.abs(tf)))
    lvl = gd[im] - 3
    l = r = np.nan
    for i in range(im, 0, -1):
        if gd[i - 1] < lvl:
            l = tf[i - 1] + (lvl - gd[i - 1]) * (tf[i] - tf[i - 1]) / (gd[i] - gd[i - 1]); break
    for i in range(im, len(gd) - 1):
        if gd[i + 1] < lvl:
            r = tf[i] + (lvl - gd[i]) * (tf[i + 1] - tf[i]) / (gd[i + 1] - gd[i]); break
    return r - l


tt = np.unique(th[:ng]); pp = np.unique(th[:0]) if False else np.unique(ph[:ng])
idx = np.zeros((len(tt), len(pp)), int)
for a, t in enumerate(tt):
    for b, p in enumerate(pp):
        idx[a, b] = np.where((th[:ng] == t) & (ph[:ng] == p))[0][0]
tr = np.radians(tt)


def model(fq, hm, B45, eps_loss=0.0):
    k = int(np.argmin(np.abs(ffq - fq)))
    Et, Ep = d["Et"][k].copy(), d["Ep"][k].copy()
    P = np.abs(Et) ** 2 + np.abs(Ep) ** 2
    D0 = d["grz"][k] / d["tot"][k]
    # проводимость листа на частоте: ёмкость ~ f, индуктивность ~ 1/f
    B = B45 * (fq / 2.45) if B45 >= 0 else B45 * (2.45 / fq)
    k0 = 2 * np.pi * fq / 299.792458        # 1/мм
    c = np.maximum(np.cos(np.radians(th)), 1e-3)
    x = k0 * hm * c
    yTE = 1j * B / c + eps_loss
    yTM = 1j * B * c + eps_loss
    RTE = 1 / (1 + 1j * yTE * np.sin(x) * np.exp(-1j * x))
    RTM = 1 / (1 + 1j * yTM * np.sin(x) * np.exp(-1j * x))
    Et2, Ep2 = Et * RTM, Ep * RTE
    P2 = np.abs(Et2) ** 2 + np.abs(Ep2) ** 2
    # верхняя полусфера: старая и новая мощность (в единицах полной старой мощности)
    def up(Pp):
        M = D0 * Pp[idx] / P[0]
        return 0.5 * np.trapezoid(M.mean(axis=1) * np.sin(tr), tr)
    eu_old = up(P)
    eu_new = up(P2)
    Pnew = eu_new + (1 - eu_old)
    Dn = D0 * P2[0] / P[0] / Pnew
    ER, EL = circ(Et2[0], Ep2[0])
    DRn = Dn * np.abs(ER) ** 2 / P2[0]
    r = ell(Et2[:ng], Ep2[:ng])
    k45 = float(r[th[:ng] == 45].min())
    bw = []
    for p0 in (0, 45, 90, 135):
        i1 = np.where((np.arange(len(th)) >= ng) & (ph == p0))[0]
        i2 = np.where((np.arange(len(th)) >= ng) & (ph == p0 + 180))[0]
        i1 = i1[np.argsort(th[i1])]; i2 = i2[np.argsort(th[i2])]
        tf = np.concatenate([-th[i2][::-1], th[i1][1:]])
        gf = np.concatenate([P2[i2][::-1], P2[i1][1:]])
        bw.append(hpbw(tf, gf))
    return dict(D=10 * np.log10(Dn), DR=10 * np.log10(DRn), dD=10 * np.log10(Dn / D0), eta=eu_new / Pnew,
                Prad=Pnew, k45=k45, ax=float(r[0]), bw=bw, R0=float(np.abs(RTE[0]) ** 2))


if __name__ == "__main__":
    print("Исходный %s: модель бесконечного листа над землёй (hm - высота листа колец над землёй, мм)" % tag)
    base = {f: model(f, 30, 0.0) for f in (2.40, 2.45, 2.50)}
    for f, v in base.items():
        print("  f %.2f без листа: D %.2f D_R %.2f eta %.3f КЭ45 %.2f ось %.2f HPBW %s" % (
            f, v["D"], v["DR"], v["eta"], v["k45"], v["ax"], "/".join("%.0f" % b for b in v["bw"])))
    Bs = [-2.0, -1.0, -0.5, -0.25, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0]
    hms = [12, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60]
    for f in (2.45,):
        print("\n f = %.2f: прирост D_tot, дБ (строки hm, столбцы B)" % f)
        print("  hm  " + " ".join("%6.2f" % b for b in Bs))
        for hm in hms:
            print("  %3d " % hm + " ".join("%+6.2f" % model(f, hm, b)["dD"] for b in Bs))
        print("\n f = %.2f: доля мощности вверх eta_up" % f)
        for hm in hms:
            print("  %3d " % hm + " ".join("%6.3f" % model(f, hm, b)["eta"] for b in Bs))
        print("\n f = %.2f: КЭ мин при theta 45 (было %.2f)" % (f, base[f]["k45"]))
        for hm in hms:
            print("  %3d " % hm + " ".join("%6.2f" % model(f, hm, b)["k45"] for b in Bs))
        print("\n f = %.2f: P_изл/P_изл0 (меняет сопротивление излучения, согласование)" % f)
        for hm in hms:
            print("  %3d " % hm + " ".join("%6.2f" % model(f, hm, b)["Prad"] for b in Bs))
        print("\n f = %.2f: HPBW phi0/45/90/135" % f)
        for hm in hms:
            print("  %3d " % hm + " ".join("%3.0f/%3.0f" % tuple(np.array(model(f, hm, b)["bw"])[[1, 3]]) for b in Bs))
    # полоса: прирост на 2,40/2,45/2,50 для нескольких точек
    print("\n Прирост D_tot по частотам 2,40/2,45/2,50 (дБ) и КЭ45:")
    for hm, b in [(20, 0.5), (20, 1.0), (25, 0.5), (25, 1.0), (30, 0.5), (30, 1.0), (35, -0.5), (40, -0.5), (45, -0.5), (45, -1.0),
                  (48, -0.5), (48, -1.0), (50, -1.0), (55, -2.0), (60, 2.0)]:
        r = [model(f, hm, b) for f in (2.40, 2.45, 2.50)]
        print("  hm %2d B %+5.2f: dD %s | КЭ45 %s | eta %s | Prad %s" % (
            hm, b, "/".join("%+.2f" % v["dD"] for v in r), "/".join("%.2f" % v["k45"] for v in r),
            "/".join("%.3f" % v["eta"] for v in r), "/".join("%.2f" % v["Prad"] for v in r)))
