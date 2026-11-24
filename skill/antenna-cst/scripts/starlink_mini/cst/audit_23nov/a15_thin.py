# -*- coding: utf-8 -*-
"""Сравнение отражений линейных каналов при сканировании с моделями: токовый лист (cos, 1/cos) и тонкий лист над экраном (cos^3, cos)."""
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
import lib

ROOT = Path(r"C:\WORK\starlink_mini\cst\runs")
net = lib.best_net()
V = np.array([lib.VA, lib.VB])
print("Модели (согласование по нормали, только активная часть):")
for th in (30, 45, 55, 60):
    c = math.cos(math.radians(th))
    w = (1 - c) / (1 + c)
    gE3 = (1 - c ** 3) / (1 + c ** 3); gH1 = (1 - c) / (1 + c)
    e3 = math.sqrt((gE3 ** 2 + gH1 ** 2) / 2)
    print("  theta=%d: токовый лист |Г_E|=|Г_H|=%.3f, полное %.3f (K %.2f) | тонкий лист над экраном: |Г_E|=%.3f (R~cos^3), |Г_H|=%.3f (R~cos), полное %.3f (K %.2f)" % (
        th, w, w, (1 + w) / (1 - w), gE3, gH1, e3, (1 + e3) / (1 - e3)))
print()
print("Расчёт CST (вариант best4): модули отражения линейных каналов после идеальных делителей, E - канал с полем в плоскости сканирования")
for tag, th, ph in (("s4_t45_p090", 45, 90), ("s4_t45_p000", 45, 0), ("s4_t55_p090", 55, 90), ("s4_t55_p000", 55, 0), ("s4_t30_p090", 30, 90), ("s4_t30_p000", 30, 0)):
    if not (ROOT / tag / "data.npz").exists():
        print("  %s: нет данных" % tag)
        continue
    f, S, T = lib.load(tag)
    for label, SS, TT in (("без цепи", S, T), ("с цепью", *lib.embed(S, T, net, f))):
        Se = np.einsum("ai,fij,bj->fab", V, SS, V)
        # канал A: щель вдоль x, поле вдоль y -> E-плоскость при phi = 90; канал B - E-плоскость при phi = 0
        iE, iH = (0, 1) if ph == 90 else (1, 0)
        row = "  %s th=%d ph=%2d %-8s:" % (tag, th, ph, label)
        for fq in (10.7, 11.7, 12.7, 14.0, 14.25, 14.5):
            i = int(np.argmin(np.abs(f - fq)))
            row += " %5.2f: E %.2f H %.2f |" % (fq, abs(Se[i, iE, iE]), abs(Se[i, iH, iH]))
        d = lib.cp(SS, TT, 1)
        sel = (f >= 10.7) & (f <= 14.5)
        row += " полное |e| %.2f..%.2f" % (d["e"][sel].min(), d["e"][sel].max())
        print(row)
