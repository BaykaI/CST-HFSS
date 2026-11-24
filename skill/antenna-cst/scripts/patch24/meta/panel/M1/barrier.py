# -*- coding: utf-8 -*-
"""Барьер по f_v: по всем прогонам (fit_all.json, невязка < 0,06, Q_g < 30) - наибольшая f_v и центр при данном Q_g,
наибольшее s = Q_g d/f. Для одной пары при центре 2,45 нужно f_v = 2,45 (1 + 1/(2 Q_g))."""
import json

import numpy as np

F = json.load(open(r"C:\WORK\patch24\meta\panel\M1\fit_all.json", encoding="utf-8"))
rows = []
for t, o in F.items():
    if o["res"] > 0.06 or o["qu"] > 40 or o["qv"] > 40 or t.startswith("T"):
        continue
    Q = np.sqrt(o["qu"] * o["qv"])
    fc = np.sqrt(o["fu"] * o["fv"])
    s = Q * (o["fv"] - o["fu"]) / fc
    rows.append((Q, o["fv"], fc, s, t, o["fu"]))
rows.sort()
print("%-18s %5s %6s %6s %5s | нужно f_v для центра 2,45" % ("тег", "Q_g", "f_v", "центр", "s"))
for Q, fv, fc, s, t, fu in rows:
    print("%-18s %5.1f %6.3f %6.3f %5.2f | %.3f" % (t, Q, fv, fc, s, 2.45 * (1 + 1 / (2 * Q))))
print("\nПо интервалам Q_g: наибольшая f_v, наибольший центр, наибольший s (прогоны с МП)")
for lo, hi in ((6, 8), (8, 9), (9, 10), (10, 11), (11, 12.5), (12.5, 16)):
    sel = [r for r in rows if lo <= r[0] < hi and r[4] != "b0"]
    if not sel:
        continue
    print("  Q_g %4.1f-%4.1f (n %2d): f_v max %.3f (%s), центр max %.3f (%s), s max %.2f (%s); нужно f_v >= %.3f" % (
        lo, hi, len(sel), max(sel, key=lambda r: r[1])[1], max(sel, key=lambda r: r[1])[4],
        max(sel, key=lambda r: r[2])[2], max(sel, key=lambda r: r[2])[4],
        max(sel, key=lambda r: r[3])[3], max(sel, key=lambda r: r[3])[4], 2.45 * (1 + 1 / (2 * hi))))
