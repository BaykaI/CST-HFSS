# -*- coding: utf-8 -*-
"""Чувствительность к размерам по готовым точкам оптимизатора o8 (цепь best4 фиксирована); синфазный резонанс при
реактивных делителях; потери в проводниках линии (правило приращения индуктивности)."""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
import lib
from a10_real import cp_metrics, bands

t0 = time.time()
ROOT = Path(r"C:\WORK\starlink_mini\cst\runs")
net = lib.best_net()
X = ["t_d", "Ls", "xo", "lstA", "D1", "D2", "t_a"]
ref = json.load(open(r"C:\WORK\starlink_mini\cst\results\best4.json", encoding="utf-8"))["P"]

print("D. Точки оптимизатора o8 вблизи лучшей (o8_056), цепь best4 фиксирована (не переподбирается):")
rows = []
for k in range(1, 59):
    tag = "o8_%03d" % k
    d = ROOT / tag
    if not (d / "metrics.json").exists():
        continue
    P = json.load(open(d / "metrics.json", encoding="utf-8"))["params"]
    dx = np.array([P[x] - ref[x] for x in X])
    if np.abs(dx).max() > 0.16:
        continue
    f, S, T = lib.load(tag)
    Sn, Tn = lib.embed(S, T, net, f)
    m = cp_metrics(f, Sn, Tn)
    m0 = cp_metrics(f, S, T)
    rows.append((np.abs(dx).max(), tag, dx, m["kR"], m["kL"], m0["kR"], m0["kL"]))
rows.sort(key=lambda r: r[0])
print("   тег     макс|Δ| | Δ: " + " ".join("%6s" % x for x in X) + " | K приём/передача с цепью best4 | без цепи")
for mx, tag, dx, kR, kL, k0R, k0L in rows:
    print("   %s  %.3f  | " % (tag, mx) + " ".join("%+6.3f" % q for q in dx) + " |   %.2f / %.2f   |  %.2f / %.2f" % (kR, kL, k0R, k0L))
if len(rows) > 1:
    a = np.array([[r[3], r[4]] for r in rows[1:]])
    print("   соседние точки (без самой лучшей): K приём %.2f..%.2f (медиана %.2f), передача %.2f..%.2f (медиана %.2f)" % (
        a[:, 0].min(), a[:, 0].max(), np.median(a[:, 0]), a[:, 1].min(), a[:, 1].max(), np.median(a[:, 1])))

# ---------------------------------------------------------------- синфазный резонанс
print()
print("E. Реактивные (без развязки) делители 180°: синфазная составляющая пары отражается обратно (|r| = 1, фаза -2βL).")
lam_g = 299.792458 / (12.6 * math.sqrt(3.66))
V = np.array([lib.VA, lib.VB, lib.CA, lib.CB])
for tag in ("o8_056", "s4_t55_p090", "s4_t55_p000", "s4_t45_p090", "s4_t45_p000"):
    if not (ROOT / tag / "data.npz").exists():
        continue
    f, S, T = lib.load(tag)
    rx, tx = bands(f)
    Sn, Tn = lib.embed(S, T, net, f)
    Sb = np.einsum("ai,fij,bj->fab", V, Sn, V)
    Tb = np.einsum("fmj,bj->fmb", Tn, V)
    Sdd, Sdc, Scd, Scc = Sb[:, :2, :2], Sb[:, :2, 2:], Sb[:, 2:, :2], Sb[:, 2:, 2:]
    Td, Tc = Tb[:, :, :2], Tb[:, :, 2:]
    # собственные числа синфазного блока
    ev = np.abs(np.linalg.eigvals(Scc))
    conv = np.sqrt((np.abs(Scd) ** 2).sum(axis=(1, 2)) / 2)
    print("  %s: |собств. числа| синфазного блока в 10,7-14,5: %.3f..%.3f; преобразование дифф. -> синф. (ср.кв. по входам): приём до %.3f, передача до %.3f" % (
        tag, ev[(f >= 10.7) & (f <= 14.5)].min(), ev[(f >= 10.7) & (f <= 14.5)].max(), conv[rx].max(), conv[tx].max()))
    beta = 2 * math.pi / lam_g * f / 12.6
    base = None
    worst = []
    I2 = np.eye(2)[None]
    for L in np.linspace(0, lam_g / 2, 61)[:-1]:
        r = np.exp(-2j * beta * L)
        Rm = r[:, None, None] * I2
        M = np.linalg.inv(I2 - Scc @ Rm)
        Se = Sdd + Sdc @ Rm @ M @ Scd
        Te = Td + Tc @ Rm @ M @ Scd
        out = {}
        for s in (1, -1):
            a = np.array([1, s * 1j]) / math.sqrt(2)
            b = Se @ a
            t = Te @ a
            e = np.sqrt((np.abs(b) ** 2).sum(axis=1)); rad = (np.abs(t) ** 2).sum(axis=1)
            ER = (t[:, 1] + 1j * t[:, 0]) / math.sqrt(2); EL = (t[:, 1] - 1j * t[:, 0]) / math.sqrt(2)
            out[s] = (e, rad, ER, EL)
        band = (f >= 10.7) & (f <= 14.5)
        sR = 1 if np.mean(np.abs(out[1][2][band]) ** 2 - np.abs(out[1][3][band]) ** 2) >= 0 else -1
        eR, radR = out[sR][0], out[sR][1]; eL, radL = out[-sR][0], out[-sR][1]
        worst.append((L, lib.vs(eR)[rx].max(), lib.vs(eL)[tx].max(), (1 - eR ** 2 - radR)[rx].max(), (1 - eL ** 2 - radL)[tx].max(), radR[rx].min(), radL[tx].min()))
    w = np.array(worst)
    m = cp_metrics(f, Sn, Tn)
    print("     с развязкой (как в обработке): K приём %.2f, передача %.2f" % (m["kR"], m["kL"]))
    print("     без развязки, по 60 значениям длины плеча L (0..λ/2): K приём %.2f..%.2f (медиана %.2f), передача %.2f..%.2f (медиана %.2f); "
          "макс. потери в полосе приёма до %.2f, передачи до %.2f; мин. излучённая доля приём %.2f, передача %.2f" % (
              w[:, 1].min(), w[:, 1].max(), np.median(w[:, 1]), w[:, 2].min(), w[:, 2].max(), np.median(w[:, 2]),
              w[:, 3].max(), w[:, 4].max(), w[:, 5].min(), w[:, 6].min()))
    print("     доля длин L, при которых K хуже расчётного с развязкой более чем на 0,3: приём %.0f %%, передача %.0f %%" % (
        100 * np.mean(w[:, 1] > m["kR"] + 0.3), 100 * np.mean(w[:, 2] > m["kL"] + 0.3)))
print("время %.1f с" % (time.time() - t0))
