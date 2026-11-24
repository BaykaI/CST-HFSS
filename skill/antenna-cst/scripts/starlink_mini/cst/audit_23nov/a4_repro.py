# -*- coding: utf-8 -*-
"""Воспроизведение чисел scan_s4.json независимой обработкой; поиск резонансов, потери, запас до ослепления."""
import sys

import numpy as np

sys.dont_write_bytecode = True
import lib

net = lib.best_net()
print("цепь (от нагрузки к источнику):", ["%.2f Ом / %.2f° на 12,6 ГГц" % q for q in net])
for tag in sys.argv[1:]:
    f, S, T = lib.load(tag)
    rx = (f >= 10.7) & (f <= 12.7)
    tx = (f >= 14.0) & (f <= 14.5)
    print("=====", tag)
    for label, SS, TT in (("без цепи", S, T), ("с цепью", *lib.embed(S, T, net, f))):
        res = {s: lib.cp(SS, TT, s) for s in (1, -1)}
        band = (f >= 10.7) & (f <= 14.5)
        sR = 1 if np.mean(np.abs(res[1]["ER"][band]) ** 2 - np.abs(res[1]["EL"][band]) ** 2) >= 0 else -1
        R, L = res[sR], res[-sR]
        arR = lib.ar_db(R["ER"], R["EL"]); arL = lib.ar_db(L["EL"], L["ER"])
        lossR = 1 - R["e"] ** 2 - R["rad"]; lossL = 1 - L["e"] ** 2 - L["rad"]
        iR = np.where(rx)[0][np.argmax(R["e"][rx])]; iL = np.where(tx)[0][np.argmax(L["e"][tx])]
        print("  %-9s sR=%+d | K приём (вход R) %.3f на %.3f ГГц, K передача (вход L) %.3f на %.3f ГГц | КЭ %.3f / %.3f | AR %.2f / %.2f дБ | потери до %.1f / %.1f %%" % (
            label, sR, lib.vs(R["e"])[rx].max(), f[iR], lib.vs(L["e"])[tx].max(), f[iL],
            10 ** (-arR[rx].max() / 20), 10 ** (-arL[tx].max() / 20), arR[rx].max(), arL[tx].max(),
            100 * lossR[rx].max(), 100 * lossL[tx].max()))
        # составляющие полного отражения в полосах
        for nm, d, sel in (("R/приём", R, rx), ("L/передача", L, tx)):
            i = np.where(sel)[0][np.argmax(d["e"][sel])]
            sig2 = d["e"][i] ** 2 - abs(d["own"][i]) ** 2 - abs(d["leak"][i]) ** 2
            print("     %-11s худшая точка %.3f ГГц: |e| %.3f (свой вход %.3f, соседний вход %.3f, синфазная в нагрузках делителей %.3f)" % (
                nm, f[i], d["e"][i], abs(d["own"][i]), abs(d["leak"][i]), np.sqrt(max(sig2, 0))))
        if label == "с цепью":
            print("     по частоте (вход L: |e|, K, излуч., потери, AR дБ | вход R: |e|, K, излуч., потери, AR):")
            for fq in (10.0, 10.7, 11.2, 11.7, 12.2, 12.7, 13.0, 13.4, 13.7, 14.0, 14.1, 14.2, 14.3, 14.4, 14.5, 14.6, 14.7, 14.8, 14.9, 15.0, 15.1, 15.2, 15.3, 15.4, 15.5):
                i = int(np.argmin(np.abs(f - fq)))
                print("       %6.2f | L: %.3f %5.2f %.3f %.3f %5.1f | R: %.3f %5.2f %.3f %.3f %5.1f" % (
                    f[i], L["e"][i], lib.vs(L["e"])[i], L["rad"][i], lossL[i], arL[i], R["e"][i], lib.vs(R["e"])[i], R["rad"][i], lossR[i], arR[i]))
            # экстремумы
            for nm, d, ls in (("L", L, lossL), ("R", R, lossR)):
                e = d["e"]
                pk = [i for i in range(1, len(f) - 1) if e[i] > e[i - 1] and e[i] >= e[i + 1] and e[i] > 0.3]
                mn = [i for i in range(1, len(f) - 1) if e[i] < e[i - 1] and e[i] <= e[i + 1]]
                print("     вход %s: максимумы |e|: %s" % (nm, ", ".join("%.3f ГГц (%.3f)" % (f[i], e[i]) for i in pk)))
                print("     вход %s: минимумы  |e|: %s" % (nm, ", ".join("%.3f ГГц (%.3f)" % (f[i], e[i]) for i in mn)))
                j = int(np.argmax(ls))
                print("     вход %s: максимум потерь %.3f на %.3f ГГц; минимум излучённой мощности %.3f на %.3f ГГц" % (
                    nm, ls[j], f[j], d["rad"].min(), f[int(np.argmin(d["rad"]))]))
