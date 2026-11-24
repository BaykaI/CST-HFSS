# -*- coding: utf-8 -*-
"""Потери в цепи согласования при расчётном погонном затухании; длина цепи; проверка модели токового листа."""
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
import lib

net = lib.best_net()
F0 = 12.6
lam_g = 299.792458 / (F0 * math.sqrt(3.66))
print("длина волны в линии на 12,6 ГГц: %.2f мм; секции цепи: %s; всего %.2f мм на линию, %.1f мм на элемент (4 линии)" % (
    lam_g, ", ".join("%.1f Ом / %.2f мм" % (z, th / 360 * lam_g) for z, th in net), sum(th for _, th in net) / 360 * lam_g,
    4 * sum(th for _, th in net) / 360 * lam_g))
beta = 2 * math.pi / lam_g
for tag in ("o8_056", "s4_t55_p090"):
    f, S, T = lib.load(tag)
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    S0, T0 = lib.embed(S, T, net, f)
    for al in (0.027, 0.040):
        Sl, Tl = lib.embed(S, T, net, f, loss=(al / 8.686) / beta)
        out = []
        for s in (1, -1):
            d0 = lib.cp(S0, T0, s); d1 = lib.cp(Sl, Tl, s)
            out.append((10 * np.log10(d0["rad"] / d1["rad"]), lib.vs(d1["e"])))
        print("  %s, затухание %.3f дБ/мм: доп. потери в приёме %.2f..%.2f дБ, в передаче %.2f..%.2f дБ; K приём %.2f, передача %.2f" % (
            tag, al, min(out[0][0][rx].min(), out[1][0][rx].min()), max(out[0][0][rx].max(), out[1][0][rx].max()),
            min(out[0][0][tx].min(), out[1][0][tx].min()), max(out[0][0][tx].max(), out[1][0][tx].max()),
            max(out[0][1][rx].max(), out[1][1][rx].max()), max(out[0][1][tx].max(), out[1][1][tx].max())))
# шумовая температура от потерь перед МШУ
for L in (0.35, 0.5, 0.7, 1.0):
    print("  потери %.2f дБ перед МШУ при 290 К добавляют %.0f К к шумовой температуре" % (L, 290 * (10 ** (L / 10) - 1)))

# модель токового листа: S = diag(Г_E, Г_H) -> полное отражение для круговой поляризации
print("модель токового листа: проверка формулы полного отражения")
for th in (30, 45, 55, 60):
    c = math.cos(math.radians(th))
    gE = (c - 1) / (c + 1); gH = (1 / c - 1) / (1 / c + 1)
    for ph in (0, 30, 45, 90):
        r = math.radians(ph)
        Rm = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        Sx = Rm @ np.diag([gE, gH]) @ Rm.T
        a = np.array([1, 1j]) / math.sqrt(2)
        b = Sx @ a
        own = a @ b; leak = np.array([1, -1j]) / math.sqrt(2) @ b
        if ph in (0, 45):
            print("   theta=%d phi=%d: Г_E=%+.4f Г_H=%+.4f |e|=%.4f (свой вход %.4f, соседний %.4f) K=%.3f" % (
                th, ph, gE, gH, np.linalg.norm(b), abs(own), abs(leak), (1 + np.linalg.norm(b)) / (1 - np.linalg.norm(b))))
# оптимальность согласования по нормали: минимум по k = Z0/R худшего |e| при 55°
c = math.cos(math.radians(55))
ks = np.linspace(0.5, 2.0, 301)
e = np.sqrt((((c - ks) / (c + ks)) ** 2 + ((1 / c - ks) / (1 / c + ks)) ** 2) / 2)
print("   минимум |e|(55°) по опорному сопротивлению k = Z0/R: %.4f при k = %.3f" % (e.min(), ks[e.argmin()]))
# инвариант: расстояние между нагрузками R*cos и R/cos не меняется реактивной цепью
rho = (1 / c - c) / (1 / c + c)
print("   |Г| между нагрузками R·cos и R/cos: %.4f; лучшее симметричное размещение: th(arth(rho)/2) = %.4f" % (rho, math.tanh(math.atanh(rho) / 2)))
