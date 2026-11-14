# -*- coding: utf-8 -*-
"""Законы амплитудного распределения для раскрыва с элементами в узлах квадратной сетки (pos - N×2, мм; d - шаг).
Все законы нормированы на максимум 1. Радиальные - по r от центра (R = r_max + d/2, как в layouts.grid),
раздельные - произведение одномерных окон по номеру столбца и строки."""
import numpy as np


def radial(pos, d):
    r = np.hypot(pos[:, 0], pos[:, 1])
    return r, r.max() + d / 2


def cosn_ped(pos, d, p=0.4, n=2):
    r, R = radial(pos, d)
    a = p + (1 - p) * np.cos(np.pi * r / (2 * R)) ** n
    return a / a.max()


def gauss(pos, d, edge_db=-10.0):
    """Гауссов спад: уровень edge_db (по мощности) на r = R."""
    r, R = radial(pos, d)
    a = 10 ** (edge_db / 20 * (r / R) ** 2)
    return a / a.max()


def edge_boost(pos, d, beta=0.5):
    r, R = radial(pos, d)
    a = 1 + beta * (r / r.max()) ** 2
    return a / a.max()


def idx(pos, d):
    """Номера столбцов/строк 0..M-1 и M - число различных координат по осям."""
    xs = np.unique(np.round(pos[:, 0], 3))
    ys = np.unique(np.round(pos[:, 1], 3))
    ix = np.searchsorted(xs, np.round(pos[:, 0], 3))
    iy = np.searchsorted(ys, np.round(pos[:, 1], 3))
    return ix, iy, len(xs), len(ys)


def chebwin(M, sll_db):
    """Окно Дольфа-Чебышёва (scipy) с уровнем боковых лепестков −sll_db."""
    import warnings
    from scipy.signal import windows
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        w = windows.chebwin(M, sll_db)
    return w / w.max()


def taylorwin(M, nbar=3, sll_db=25.0):
    from scipy.signal import windows
    w = windows.taylor(M, nbar=nbar, sll=sll_db, norm=False)
    return w / w.max()


def binomial(M):
    from math import comb
    w = np.array([comb(M - 1, k) for k in range(M)], float)
    return w / w.max()


def hann_ped(M, p=0.3):
    x = (np.arange(M) - (M - 1) / 2) / (M / 2)       # края на ±(1 − 1/M)
    w = p + (1 - p) * np.cos(np.pi * x / 2) ** 2
    return w / w.max()


def separable(pos, d, win):
    ix, iy, Mx, My = idx(pos, d)
    wx, wy = win(Mx), win(My)
    a = wx[ix] * wy[iy]
    return a / a.max()


def catalog(pos, d):
    """Набор законов: имя -> амплитуды."""
    L = {"равномерный": np.ones(len(pos))}
    for n in (1, 2, 3):
        for p in (0.0, 0.2, 0.4, 0.6, 0.8):
            L["cos^%d, пьедестал %.1f" % (n, p)] = cosn_ped(pos, d, p, n)
    for e in (-3, -6, -10, -15, -20):
        L["Гаусс, край %d дБ" % e] = gauss(pos, d, e)
    for s in (15, 20, 25, 30, 35):
        L["Дольф-Чебышёв %d дБ (разд.)" % s] = separable(pos, d, lambda M, s=s: chebwin(M, s))
    for s in (20, 25, 30):
        L["Тейлор nbar=3, %d дБ (разд.)" % s] = separable(pos, d, lambda M, s=s: taylorwin(M, 3, s))
    L["биномиальный (разд.)"] = separable(pos, d, binomial)
    for p in (0.2, 0.4):
        L["cos² пьедестал %.1f (разд.)" % p] = separable(pos, d, lambda M, p=p: hann_ped(M, p))
    for b in (0.3, 0.6):
        L["подъём к краю +%d %%" % (100 * b)] = edge_boost(pos, d, b)
    return L
