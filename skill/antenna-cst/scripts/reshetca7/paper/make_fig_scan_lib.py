# -*- coding: utf-8 -*-
"""Общее для рисунков сечений ДН: ширина луча по уровню −3 дБ вокруг направления θ0 на сетке θ = −90…90° с шагом 1°."""
import numpy as np

X = np.arange(-90, 91, 1.0)


def width3(y, th0):
    """ширина связной области выше (максимум − 3 дБ), содержащей θ0, с интерполяцией краёв; 0 — если в θ0 провал"""
    c = 90 + int(round(th0))
    lev = y.max() - 3
    if y[c] < lev:
        return 0.0
    j = c
    while j > 0 and y[j - 1] >= lev:
        j -= 1
    k = c
    while k < len(y) - 1 and y[k + 1] >= lev:
        k += 1
    xl = X[j] - (y[j] - lev) / max(y[j] - y[j - 1], 1e-9) if j > 0 else X[j]
    xr = X[k] + (y[k] - lev) / max(y[k] - y[k + 1], 1e-9) if k < len(y) - 1 else X[k]
    return float(xr - xl)
