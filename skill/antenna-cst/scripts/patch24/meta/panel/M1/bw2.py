# -*- coding: utf-8 -*-
"""Двухмодовая модель: полоса КЭ>=0,7 от Q*d/f при равных и неравных Q (C = sqrt(Qv/Qu))."""
import numpy as np


def ke(rho):
    q = np.abs(1 + 1j * rho) / np.abs(1 - 1j * rho)
    return (1 - q) / (1 + q)


def band(f, k, f0=2.45):
    ok = k >= 0.7
    i0 = int(np.argmax(k))
    if not ok[i0]:
        return 0.0, None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(f) - 1 and ok[hi + 1]:
        hi += 1
    return f[hi] - f[lo], (f[lo], f[hi])


f = np.linspace(2.0, 2.9, 9001)
fc = 2.45
print("Равные Q, C = 1: ширина КЭ>=0,7 (МГц) в зависимости от s = Q*d/f")
for Q in (7.0, 7.5, 8.0, 8.5, 9.0, 10.0, 11.6):
    row = []
    for s in (0.6, 0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3):
        d = s * fc / Q
        fu = fc * np.exp(-0.5 * np.log((fc + d / 2) / (fc - d / 2)))
        fu, fv = fc - d / 2, fc + d / 2
        rho = (1 + 1j * Q * (f / fu - fu / f)) / (1 + 1j * Q * (f / fv - fv / f))
        w, b = band(f, ke(rho))
        row.append(w * 1000)
    print("Q %4.1f: " % Q + " ".join("%5.0f" % x for x in row))
print("s:      " + " ".join("%5.2f" % s for s in (0.6, 0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3)))

print("\nНеравные Q (Qu/Qv = 1,35, как у патча и вариантов МП), C = sqrt(Qv/Qu); s = Qg*d/f")
for Qg in (7.0, 7.5, 8.0, 8.5, 9.0, 10.0, 11.6):
    qu, qv = Qg * np.sqrt(1.35), Qg / np.sqrt(1.35)
    C = np.sqrt(qv / qu)
    row = []
    best = (0, 0, None)
    for s in (0.6, 0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3):
        d = s * fc / Qg
        # центр (точка КП) при C = sqrt(Qv/Qu): f0-fu = f/(2 C Qu), fv-f0 = C f/(2 Qv) -> симметрично
        fu, fv = fc - d / 2, fc + d / 2
        rho = C * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
        w, b = band(f, ke(rho))
        row.append(w * 1000)
        if w > best[0]:
            best = (w, s, b)
    print("Qg %4.1f: " % Qg + " ".join("%5.0f" % x for x in row) + "   лучшая %.0f МГц при s %.2f полоса %.3f-%.3f" % (
        best[0] * 1000, best[1], best[2][0], best[2][1]))

print("\nСколько нужно, чтобы 2,40-2,50 целиком: минимальный КЭ в 2,40-2,50 при центре 2,45")
sel = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)
for Qg in (7.0, 7.5, 8.0, 8.5, 9.0, 9.5, 10.0):
    qu, qv = Qg * np.sqrt(1.35), Qg / np.sqrt(1.35)
    C = np.sqrt(qv / qu)
    row = []
    for s in (0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2):
        d = s * fc / Qg
        fu, fv = fc - d / 2, fc + d / 2
        rho = C * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
        row.append(ke(rho)[sel].min())
    print("Qg %4.1f: " % Qg + " ".join("%5.2f" % x for x in row))
print("s:       " + " ".join("%5.2f" % s for s in (0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.15, 1.2)))

print("\nДопуск на центр: минимальный КЭ в 2,40-2,50 при сдвиге центра (s оптимальное по ширине)")
for Qg in (7.0, 7.5, 8.0, 8.5):
    qu, qv = Qg * np.sqrt(1.35), Qg / np.sqrt(1.35)
    C = np.sqrt(qv / qu)
    row = []
    for dc in (-0.03, -0.02, -0.01, 0.0, 0.01, 0.02, 0.03):
        bestk = 0
        for s in np.arange(0.8, 1.31, 0.02):
            d = s * (fc + dc) / Qg
            fu, fv = fc + dc - d / 2, fc + dc + d / 2
            rho = C * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
            bestk = max(bestk, ke(rho)[sel].min())
        row.append(bestk)
    print("Qg %4.1f: " % Qg + " ".join("%5.2f" % x for x in row))
print("сдвиг центра, МГц: -30 -20 -10 0 +10 +20 +30")
