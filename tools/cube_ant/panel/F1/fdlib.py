# -*- coding: utf-8 -*-
"""Общие функции ветки F1: чтение FD (fdcheck/<имя>/res.npz) и TD (runs/<тег>/s11.npz), K_стU, метрики полос,
цепные оценки (последовательная ёмкость ввода), билинейная (дробно-линейная) модель по ёмкости перемычки."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
RUNS = ROOT / "runs"
F1 = ROOT / "panel" / "F1"
B8, B3 = (0.880, 0.960), (1.710, 1.880)
FC = {"B8": 0.920, "B3": 1.795}
FG = np.round(np.arange(0.800, 2.0005, 0.001), 4)


def load_s(name):
    """f, s11 расчёта: FD по имени папки в fdcheck или TD по тегу в runs."""
    p = FD / name / "res.npz"
    if p.exists():
        z = np.load(p)
        return np.asarray(z["f"], float), np.asarray(z["s11"], complex), "FD"
    z = np.load(RUNS / name / "s11.npz")
    return np.asarray(z["f"], float), np.asarray(z["s11"], complex), "TD"


def zg(name, fg=FG):
    f, s, _ = load_s(name)
    Z = 50 * (1 + s) / (1 - s)
    return np.interp(fg, f, Z.real) + 1j * np.interp(fg, f, Z.imag)


def kv(Z):
    g = np.abs((Z - 50) / (Z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.99999))


def bands(Z, f=FG):
    """Наибольший K_стU в полосах (с краями), края, минимумы в окне полоса +-0,12 ГГц, полоса K <= 1,5 вокруг центра."""
    k = kv(Z)
    out = {}
    for nm, (a, b) in (("B8", B8), ("B3", B3)):
        s = (f >= a - 1e-9) & (f <= b + 1e-9)
        ke = np.interp([a, b], f, k)
        kmax = max(float(k[s].max()), float(ke.max()))
        w = np.where((f > a - 0.12) & (f < b + 0.12))[0]
        mins = [(float(f[i]), float(k[i])) for i in w[1:-1] if k[i] < k[i - 1] and k[i] <= k[i + 1] and k[i] < 2.5]
        i0 = int(np.argmin(np.abs(f - FC[nm])))
        b15 = None
        if k[i0] <= 1.5:
            lo = hi = i0
            while lo > 0 and k[lo - 1] <= 1.5:
                lo -= 1
            while hi < len(f) - 1 and k[hi + 1] <= 1.5:
                hi += 1
            b15 = (float(f[lo]), float(f[hi]))
        out[nm] = dict(kmax=kmax, e1=float(ke[0]), e2=float(ke[1]), mins=mins, b15=b15)
    return out


def fmt(b):
    def one(nm):
        d = b[nm]
        mm = ", ".join("%.0f (%.2f)" % (1000 * x, v) for x, v in d["mins"]) or "нет"
        bb = "%.0f-%.0f" % (1000 * d["b15"][0], 1000 * d["b15"][1]) if d["b15"] else "нет"
        return "%s %.2f (края %.2f/%.2f; мин %s; <=1,5 %s)" % (nm, d["kmax"], d["e1"], d["e2"], mm, bb)
    return one("B8") + " | " + one("B3")


def zser(D, f=FG):
    """Добавка к Z при изменении последовательной ёмкости: D = 1/C_new - 1/C_old (1/пФ)."""
    w = 2 * np.pi * f * 1e9
    return D * 1e12 / (1j * w)


def mobius_fit(ys, Zs):
    """По трём (и более) значениям нагрузки y (комплексные массивы по частоте) и Z (массивы) подобрать на каждой частоте
    Z = (a + b y) / (1 + c y). Для трёх точек решение точное, для большего числа - МНК линейной формы a + b y - c y Z = Z."""
    ys = [np.asarray(y, complex) for y in ys]
    Zs = [np.asarray(z, complex) for z in Zs]
    n = len(ys)
    nf = len(Zs[0])
    A = np.zeros((nf, n, 3), complex)
    rhs = np.zeros((nf, n), complex)
    for i in range(n):
        A[:, i, 0] = 1.0
        A[:, i, 1] = ys[i]
        A[:, i, 2] = -ys[i] * Zs[i]
        rhs[:, i] = Zs[i]
    coef = np.zeros((nf, 3), complex)
    for j in range(nf):
        coef[j] = np.linalg.lstsq(A[j], rhs[j], rcond=None)[0]
    return coef


def mobius_eval(coef, y):
    a, b, c = coef[:, 0], coef[:, 1], coef[:, 2]
    return (a + b * y) / (1 + c * y)


def res_list(Z, f=FG, lo=0.8, hi=2.0):
    """Резонансы X = 0 (посл/пар) и пики R."""
    R, X = Z.real, Z.imag
    out = []
    for i in range(len(f) - 1):
        if lo <= f[i] <= hi and X[i] * X[i + 1] < 0:
            t = X[i] / (X[i] - X[i + 1])
            out.append((round(float(f[i] + t * (f[i + 1] - f[i])), 4), round(float(R[i] + t * (R[i + 1] - R[i])), 1),
                        "посл" if X[i + 1] > X[i] else "пар"))
    pk = [(round(float(f[i]), 4), round(float(R[i]), 0)) for i in range(1, len(f) - 1)
          if lo <= f[i] <= hi and R[i] > R[i - 1] and R[i] >= R[i + 1] and R[i] > 20]
    return out, pk


def fdmeta(name):
    p = FD / name / "metrics.json"
    return json.load(open(p, encoding="utf-8")) if p.exists() else None
