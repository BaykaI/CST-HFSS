# -*- coding: utf-8 -*-
"""Эффективная матрица 2x2 (после идеальных делителей 180°) при сканировании; сравнение с моделью токового листа.
Симметрия по нормали как оценка ошибки сетки; синфазный блок."""
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
import lib

net = lib.best_net()
t2 = math.tan(math.radians(55 / 2)) ** 2
print("модель токового листа, 55°: |Г_E| = |Г_H| = tg^2(27,5°) = %.4f, K = %.3f, потери на отражение %.3f дБ" % (
    t2, (1 + t2) / (1 - t2), -10 * math.log10(1 - t2 ** 2)))
for th in (15, 30, 45, 55, 60):
    q = math.tan(math.radians(th / 2)) ** 2
    print("   theta=%2d°: tg^2(theta/2) = %.4f, K = %.3f, доля отражённой мощности %.4f (%.2f дБ)" % (th, q, (1 + q) / (1 - q), q * q, -10 * math.log10(1 - q * q)))

for tag in sys.argv[1:]:
    f, S, T = lib.load(tag)
    print("=====", tag)
    if tag.startswith("o8"):
        # симметрия C2: порты 1<->2, 3<->4
        d = [np.abs(S[:, 0, 0] - S[:, 1, 1]), np.abs(S[:, 2, 2] - S[:, 3, 3]), np.abs(S[:, 2, 0] - S[:, 3, 1]), np.abs(S[:, 3, 0] - S[:, 2, 1]),
             np.abs(S[:, 0, 1] - S[:, 1, 0]), np.abs(S[:, 2, 3] - S[:, 3, 2])]
        nm = ["S11-S22", "S33-S44", "S31-S42", "S41-S32", "S12-S21", "S34-S43"]
        band = (f >= 10.7) & (f <= 14.5)
        print("  нарушение симметрии C2 и взаимности по нормали (оценка ошибки дискретизации снизу), макс. в 10,7-14,5 ГГц:")
        for n_, q in zip(nm, d):
            print("     |%s| макс %.4f (на %.3f ГГц), среднее %.4f" % (n_, q[band].max(), f[band][np.argmax(q[band])], q[band].mean()))
        # C4 нарушается треугольной сеткой: S11 vs S33
        q = np.abs(S[:, 0, 0] - S[:, 2, 2])
        print("     |S11-S33| макс %.4f (отличие пар A и B из-за сетки решётки и ошибок)" % q[band].max())
    for label, SS, TT in (("без цепи", S, T), ("с цепью", *lib.embed(S, T, net, f))):
        V = np.array([lib.VA, lib.VB, lib.CA, lib.CB])            # строки: дифф. A, дифф. B, синф. A, синф. B
        Se = np.einsum("ai,fij,bj->fab", V, SS, V)
        Te = np.einsum("fmj,bj->fmb", TT, V)
        print("  %s: эффективная матрица в базисе (dA, dB, cA, cB): |.|, в скобках фаза" % label)
        for fq in (10.7, 11.7, 12.7, 14.0, 14.25, 14.5):
            i = int(np.argmin(np.abs(f - fq)))
            M = Se[i]
            e2 = np.linalg.norm(M[:, :2], axis=0)        # полное отражение при возбуждении dA, dB
            print("    f=%5.2f: dA->dA %.3f(%4.0f°) dB->dB %.3f(%4.0f°) dB->dA %.3f dA->dB %.3f | dA->cA %.3f dA->cB %.3f dB->cA %.3f dB->cB %.3f | "
                  "cA->cA %.3f cB->cA %.3f cA->cB %.3f cB->cB %.3f | фаза(dAdA/dBdB) %4.0f°" % (
                      f[i], abs(M[0, 0]), np.degrees(np.angle(M[0, 0])), abs(M[1, 1]), np.degrees(np.angle(M[1, 1])), abs(M[0, 1]), abs(M[1, 0]),
                      abs(M[2, 0]), abs(M[3, 0]), abs(M[2, 1]), abs(M[3, 1]), abs(M[2, 2]), abs(M[2, 3]), abs(M[3, 2]), abs(M[3, 3]),
                      np.degrees(np.angle(M[0, 0] / M[1, 1]))))
        # излучение синфазных мод
        for fq in (11.7, 14.25):
            i = int(np.argmin(np.abs(f - fq)))
            pr = (np.abs(Te[i]) ** 2).sum(axis=0)
            pref = (np.abs(Se[i]) ** 2).sum(axis=0)
            print("    f=%5.2f: излучённая доля мощности при возбуждении dA %.3f dB %.3f cA %.3f cB %.3f; отражённая (во все 4 порта) %.3f %.3f %.3f %.3f; потери %.3f %.3f %.3f %.3f" % (
                f[i], pr[0], pr[1], pr[2], pr[3], pref[0], pref[1], pref[2], pref[3], *(1 - pr - pref)))
        # полное отражение для КП возбуждений
        for s in (1, -1):
            d = lib.cp(SS, TT, s)
            sel = (f >= 10.7) & (f <= 14.5)
            print("    s=%+d: |e| в 10,7-14,5: мин %.3f макс %.3f; в 14,0-14,5: %.3f..%.3f" % (
                s, d["e"][sel].min(), d["e"][sel].max(), d["e"][(f >= 14.0) & (f <= 14.5)].min(), d["e"][(f >= 14.0) & (f <= 14.5)].max()))
