# -*- coding: utf-8 -*-
"""Независимая обработка 4-портовой ячейки (раскладка XD): идеальные делители 180°, мост 90°, цепь из отрезков линий."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\starlink_mini\cst\runs")
F0NET = 12.6
R2 = np.sqrt(2.0)
VA = np.array([1, -1, 0, 0]) / R2
VB = np.array([0, 0, 1, -1]) / R2
CA = np.array([1, 1, 0, 0]) / R2
CB = np.array([0, 0, 1, 1]) / R2


def load(tag):
    z = np.load(ROOT / tag / "data.npz")
    z = {k: z[k] for k in z.files}
    f = z["f"]
    S = np.array([[z["S%d1_%d1" % (i + 1, j + 1)] for j in range(4)] for i in range(4)]).transpose(2, 0, 1)
    T = np.array([[z["SZmax%d_%d1" % (m, j + 1)] for j in range(4)] for m in (1, 2)]).transpose(2, 0, 1)   # [f, (TE, TM), in]
    return f, S, T


def abcd_line(z0, th):
    return np.array([[np.cos(th), 1j * z0 * np.sin(th)], [1j * np.sin(th) / z0, np.cos(th)]])


def net_s(net, f, zref=50.0, loss_np_per_rad=0.0):
    """S-параметры каскада отрезков линий; net = [(z0, θ° на F0NET), ...] от НАГРУЗКИ к ИСТОЧНИКУ.
    Порт 1 - сторона источника, порт 2 - сторона нагрузки. loss: затухание (Нп на радиан электрической длины)."""
    n11 = np.zeros(len(f), complex); n21 = np.zeros(len(f), complex); n22 = np.zeros(len(f), complex)
    for i, fq in enumerate(f):
        M = np.eye(2, dtype=complex)
        for z0, th in reversed(list(net)):
            t = np.radians(th) * fq / F0NET
            g = t * (1 - 1j * loss_np_per_rad)          # γl = (α + jβ) l -> cos(βl - jαl) = cosh(γ l)
            M = M @ np.array([[np.cos(g), 1j * z0 * np.sin(g)], [1j * np.sin(g) / z0, np.cos(g)]])
        A, B, C, D = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
        den = A + B / zref + C * zref + D
        n11[i] = (A + B / zref - C * zref - D) / den
        n21[i] = 2 / den
        n22[i] = (-A + B / zref - C * zref + D) / den
    return n11, n21, n22


def embed(S, T, net, f, loss=0.0):
    n11, n21, n22 = net_s(net, f, loss_np_per_rad=loss)
    I = np.eye(S.shape[1])[None]
    M = np.linalg.inv(I - n22[:, None, None] * S)
    S2 = n11[:, None, None] * I + (n21 ** 2)[:, None, None] * (S @ M)
    T2 = n21[:, None, None] * (T @ M)
    return S2, T2


def vs(g):
    g = np.abs(g)
    return (1 + g) / (1 - np.minimum(g, 0.999))


def cp(S, T, s, vA=None, vB=None):
    """Возбуждение a = (vA + s*j*vB)/√2. Возвращает словарь: e (полное отражение), own, leak, rad, ER, EL."""
    vA = VA if vA is None else vA
    vB = VB if vB is None else vB
    if np.ndim(vA) == 1:
        vA = np.broadcast_to(vA, (S.shape[0], 4))
    if np.ndim(vB) == 1:
        vB = np.broadcast_to(vB, (S.shape[0], 4))
    a = (vA + s * 1j * vB) / R2
    ao = (vA - s * 1j * vB) / R2
    b = np.einsum("fij,fj->fi", S, a)
    e = np.sqrt((np.abs(b) ** 2).sum(axis=1))
    own = (a * b).sum(axis=1)
    leak = (ao * b).sum(axis=1)
    t = np.einsum("fmj,fj->fm", T, a)
    Ep, Et = t[:, 0], t[:, 1]
    ER, EL = (Et + 1j * Ep) / R2, (Et - 1j * Ep) / R2
    pin = (np.abs(a) ** 2).sum(axis=1)
    return dict(e=e, own=own, leak=leak, rad=np.abs(Et) ** 2 + np.abs(Ep) ** 2, ER=ER, EL=EL, pin=pin, b=b)


def ar_db(co, x):
    co, x = np.abs(co), np.abs(x)
    return 20 * np.log10((co + x) / np.maximum(np.abs(co - x), 1e-12))


def best_net():
    return [tuple(q) for q in json.load(open(r"C:\WORK\starlink_mini\cst\results\best4.json", encoding="utf-8"))["net"]]
