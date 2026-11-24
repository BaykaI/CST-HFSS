# -*- coding: utf-8 -*-
"""Что нужно одной паре мод: при каком Q_g (и s = Q_g d/f) худший КЭ в 2,40-2,50 >= 0,70 / 0,75, и где тогда f_u, f_v.
C = sqrt(Qv/Qu)*1,02, Qu/Qv = 1,35 (как у патча и вариантов МП)."""
import numpy as np

f = np.linspace(2.0, 2.9, 9001)
sel = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)


def ke(rho):
    q = np.abs(1 + 1j * rho) / np.abs(1 - 1j * rho)
    return (1 - q) / (1 + q)


for Qg in (5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0):
    qu, qv = Qg * np.sqrt(1.35), Qg / np.sqrt(1.35)
    C = np.sqrt(qv / qu) * 1.02
    best = (-9, None)
    for fc in np.arange(2.43, 2.471, 0.0025):
        for s in np.arange(0.85, 1.31, 0.01):
            d = s * fc / Qg
            fu, fv = fc - d / 2, fc + d / 2
            rho = C * (1 + 1j * qu * (f / fu - fu / f)) / (1 + 1j * qv * (f / fv - fv / f))
            m = ke(rho)[sel].min()
            if m > best[0]:
                best = (m, (fc, s, fu, fv))
    m, (fc, s, fu, fv) = best
    # допуск центра для КЭ >= 0,70 при этом s
    tol = []
    for dc in np.arange(-0.04, 0.0401, 0.0025):
        d = s * (fc + dc) / Qg
        fu2, fv2 = fc + dc - d / 2, fc + dc + d / 2
        rho = C * (1 + 1j * qu * (f / fu2 - fu2 / f)) / (1 + 1j * qv * (f / fv2 - fv2 / f))
        if ke(rho)[sel].min() >= 0.70:
            tol.append(dc)
    print("Q_g %.1f: лучший худший КЭ %.3f при центре %.3f, s %.2f -> f_u %.3f f_v %.3f (d %.0f МГц) | "
          "центр для КЭ>=0,70: %s" % (Qg, m, fc, s, fu, fv, 1000 * (fv - fu),
                                      "%+.0f..%+.0f МГц" % (1000 * min(tol), 1000 * max(tol)) if tol else "нет"))
