# -*- coding: utf-8 -*-
"""Согласующие цепи на SMD (0402) для импеданса антенны: поиск топологии и номиналов.
Блоки (от порта к антенне): sL, sC — последовательно; pL, pC — параллельно на землю;
sR — последовательный LC в разрыв; pT — параллельный LC-контур на землю; sT — параллельный LC в разрыв; pR — последовательный LC на землю.
Потери: Q_L, Q_C. Цель — max КСВН в полосах B8 и B3."""
import itertools
import sys

import numpy as np
from scipy.optimize import differential_evolution, minimize

QL, QC = 40.0, 200.0
BANDS = ((0.880e9, 0.960e9), (1.710e9, 1.880e9))
NV = dict(sL=1, sC=1, pL=1, pC=1, sR=2, pT=2, sT=2, pR=2)


def zL(L, w):
    return w * L * 1e-9 / QL + 1j * w * L * 1e-9


def zC(C, w):
    return 1 / (w * C * 1e-12 * QC) + 1 / (1j * w * C * 1e-12)


def block(kind, v, w):
    """-> (тип 's'|'p', импеданс блока)"""
    if kind == "sL": return "s", zL(v[0], w)
    if kind == "sC": return "s", zC(v[0], w)
    if kind == "pL": return "p", zL(v[0], w)
    if kind == "pC": return "p", zC(v[0], w)
    if kind == "sR": return "s", zL(v[0], w) + zC(v[1], w)
    if kind == "pR": return "p", zL(v[0], w) + zC(v[1], w)
    zl, zc = zL(v[0], w), zC(v[1], w)
    return ("p" if kind == "pT" else "s"), zl * zc / (zl + zc)


def apply(topo, vals, Za, f):
    w = 2 * np.pi * f; Z = Za.copy(); i = len(vals)
    for kind in reversed(topo):                                  # от антенны к порту
        n = NV[kind]; v = vals[i - n:i]; i -= n
        t, zb = block(kind, v, w)
        Z = Z + zb if t == "s" else 1 / (1 / Z + 1 / zb)
    return Z


def vswr(Z):
    g = np.abs((Z - 50) / (Z + 50)); return (1 + g) / (1 - np.minimum(g, 0.999))


def bandpts(f, Za):
    m = np.zeros(len(f), bool)
    for lo, hi in BANDS:
        m |= (f >= lo) & (f <= hi)
    return f[m], Za[m]


def fit(topo, f, Za, seed=0):
    nv = sum(NV[k] for k in topo)
    lb = []
    for k in topo:                                               # границы: L 0,3..60 нГн, C 0,2..60 пФ (лог)
        for j in range(NV[k]):
            lb.append((np.log(0.3), np.log(60.0)) if (k[1] == "L" or (k[1] in "RT" and j == 0)) else (np.log(0.2), np.log(60.0)))
    cost = lambda lv: vswr(apply(topo, np.exp(lv), Za, f)).max()
    r = differential_evolution(cost, lb, seed=seed, popsize=12, maxiter=250, tol=1e-6, polish=True)
    return r.fun, np.exp(r.x)


def search(f, Za, nblk=(1, 2, 3), kinds=("sL", "sC", "pL", "pC", "sR", "pT", "sT", "pR"), maxparts=6, top=6):
    fb, Zb = bandpts(f, Za)
    out = []
    for n in nblk:
        for topo in itertools.product(kinds, repeat=n):
            if sum(NV[k] for k in topo) > maxparts:
                continue
            if any(topo[i][0] == topo[i + 1][0] and topo[i] in ("sL", "sC", "pL", "pC") and topo[i] == topo[i + 1] for i in range(n - 1)):
                continue
            c, v = fit(topo, fb, Zb)
            out.append((c, topo, v))
    out.sort(key=lambda t: t[0])
    return out[:top]


def fmt(topo, v):
    s, i = [], 0
    for k in topo:
        n = NV[k]; vv = v[i:i + n]; i += n
        if n == 1:
            s.append("%s %.2f%s" % (k, vv[0], "нГн" if k[1] == "L" else "пФ"))
        else:
            s.append("%s(L %.2f нГн, C %.2f пФ)" % (k, vv[0], vv[1]))
    return " → ".join(s)


if __name__ == "__main__":
    tag = sys.argv[1]
    d = np.load(r"C:\WORK\gsm80\dip\runs\%s\s11.npz" % tag); f = d["f"] * 1e9; s = d["s11"]
    Za = 50 * (1 + s) / (1 - s)
    for c, topo, v in search(f, Za, nblk=tuple(int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1,2,3").split(","))):
        fb, Zb = bandpts(f, Za); vv = vswr(apply(topo, v, Zb, fb))
        print("%.3f  B8 %.2f  B3 %.2f  деталей %d :: %s" % (c, vv[fb < 1.3e9].max(), vv[fb > 1.3e9].max(),
              sum(NV[k] for k in topo), fmt(topo, v)), flush=True)


# --- стандартные номиналы (магазин): C — E24 (пФ, ниже 1 пФ шаг 0,1), L — E12 (нГн, Murata LQG15HS) ---
_E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0, 3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]
_E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]
STD_C = np.array([0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9] + _E24 + [10 * v for v in _E24] + [100.0])
STD_L = np.array(_E12 + [10 * v for v in _E12] + [100.0])


def kinds_of(topo):
    """тип каждого номинала по порядку: 'L' или 'C'"""
    out = []
    for k in topo:
        out += ["L"] if k[1] == "L" else ["C"] if k[1] == "C" else ["L", "C"]
    return out


def snap(topo, vals, f, Za, ncand=3):
    """Лучшая комбинация стандартных номиналов рядом с непрерывным оптимумом -> (max КСВН, значения)."""
    cand = []
    for kd, v in zip(kinds_of(topo), vals):
        S = STD_L if kd == "L" else STD_C
        i = np.argsort(np.abs(np.log(S / v)))[:ncand]
        cand.append(S[np.sort(i)])
    best = (np.inf, None)
    for combo in itertools.product(*cand):
        c = vswr(apply(topo, np.array(combo), Za, f)).max()
        if c < best[0]:
            best = (c, np.array(combo))
    return best


# --- пробка L||C (0402) в разрыве плеча: двухпорт CST, порт 2 нагружается пробкой ---
def s2z(S):
    I = np.eye(2)
    return np.array([50 * (I + s) @ np.linalg.inv(I - s) for s in S])


def zin_trap(Z, f, Lt, Ct):
    w = 2 * np.pi * f
    zl, zc = zL(Lt, w), zC(Ct, w)
    ZL = zl * zc / (zl + zc)
    return Z[:, 0, 0] - Z[:, 0, 1] * Z[:, 1, 0] / (Z[:, 1, 1] + ZL)


def fit_trap(topo, f, Z2, seed=0, x0=None):
    """Подбор пробки (Lt, Ct) + цепи topo по max КСВН. -> (cost, [Lt, Ct, ...цепь])"""
    nv = sum(NV[k] for k in topo)
    lb = [(np.log(0.5), np.log(60.0)), (np.log(0.2), np.log(30.0))]
    for k in topo:
        for j in range(NV[k]):
            lb.append((np.log(0.3), np.log(60.0)) if (k[1] == "L" or (k[1] in "RT" and j == 0)) else (np.log(0.2), np.log(60.0)))
    def cost(lv):
        v = np.exp(lv); Za = zin_trap(Z2, f, v[0], v[1])
        return vswr(apply(topo, v[2:], Za, f)).max()
    if x0 is None:
        r = differential_evolution(cost, lb, seed=seed, popsize=15, maxiter=400, tol=1e-7, polish=True)
    else:
        r = minimize(cost, np.log(x0), method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-4, fatol=1e-5))
    return r.fun, np.exp(r.x)


def snap_trap(topo, vals, f, Z2, ncand=3):
    kinds = ["L", "C"] + kinds_of(topo)
    cand = []
    for kd, v in zip(kinds, vals):
        S = STD_L if kd == "L" else STD_C
        i = np.argsort(np.abs(np.log(S / v)))[:ncand]
        cand.append(S[np.sort(i)])
    best = (np.inf, None)
    for combo in itertools.product(*cand):
        c = np.array(combo); Za = zin_trap(Z2, f, c[0], c[1])
        cc = vswr(apply(topo, c[2:], Za, f)).max()
        if cc < best[0]:
            best = (cc, c)
    return best
