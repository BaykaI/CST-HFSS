# -*- coding: utf-8 -*-
"""Общее для расширения луча (wide_beam3.py, wide_quad3.py): ДН по основной поляризации, ширина по −3 дБ в сечениях,
УБЛ «по области»: главный лепесток - связная область вокруг оси выше (максимум − lev_db), внутри неё допускается
пульсация; УБЛ - наибольший уровень вне этой области. В отличие от synth.beam (монотонный спад от максимума), раздвоенный
или плоский луч с провалом не глубже lev_db не считается боковым лепестком."""
import numpy as np
from scipy import ndimage

from synth import TH, PHr, SIN, DA

X = np.r_[-TH[::-1][:-1], TH]
CUTS = {"E": 30, "H": 0, "D": 15}


def pattern(A, a, f):
    Et, Ep = A.field(a, f)
    Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * SIN).sum() * DA) + 1e-30)


def cut(D, ip):
    io = (ip + 60) % 120
    return np.r_[D[::-1, io][:-1], D[:, ip]]


def width_cut(y, lev):
    """Ширина связной области вокруг θ = 0 выше lev (интерполяция точек пересечения); (0, глубина провала) если центр ниже."""
    c = 180
    if y[c] < lev:
        return 0.0, float(lev - y[c])
    j = c
    while j > 0 and y[j - 1] >= lev:
        j -= 1
    k = c
    while k < len(y) - 1 and y[k + 1] >= lev:
        k += 1
    xl = X[j] - (y[j] - lev) / max(y[j] - y[j - 1], 1e-9) * (X[j] - X[j - 1]) if j > 0 else X[j]
    xr = X[k] + (y[k] - lev) / max(y[k] - y[k + 1], 1e-9) * (X[k + 1] - X[k]) if k < len(y) - 1 else X[k]
    return float(xr - xl), 0.0


def sll_region(D, lev_db=10.0):
    """УБЛ вне связной области вокруг оси выше (максимум − lev_db). -> (УБЛ, дБ; маска области в верхней полусфере)."""
    up = TH <= 90
    Du = D[up]
    pk = Du.max()
    mask = Du >= pk - lev_db
    npp = Du.shape[1]
    if not mask[0].any():                       # центр глубже lev_db от максимума: области нет, всё - боковые лепестки
        return float(0.0), np.zeros_like(Du, bool)
    lab, _ = ndimage.label(np.concatenate([mask, mask, mask], axis=1))     # период по φ - тройным повтором
    k = lab[0, npp]
    seen = (lab[:, :npp] == k) | (lab[:, npp:2 * npp] == k) | (lab[:, 2 * npp:] == k)
    rest = np.where(seen, -99.0, Du)
    return float(rest.max() - pk), seen


def ripple(D, pk, w):
    """Пульсация внутри луча: глубина самого глубокого внутреннего провала (локального минимума) в пределах ширины W/2 по
    каждому сечению, дБ от максимума; 0, если провалов нет (центр - максимум, спад монотонный)."""
    worst = 0.0
    for nm, ip in CUTS.items():
        y = cut(D, ip)
        half = w[nm] / 2
        for i in range(1, len(y) - 1):
            if abs(X[i]) < half and y[i] < y[i - 1] and y[i] < y[i + 1]:
                worst = max(worst, float(pk - y[i]))
    return worst


def evaluate(A, a, FR=("33", "34", "35")):
    """-> W (мин. по сечениям и частотам), УБЛ по области (макс. по частотам), КСВН, КНД по оси (среднее), провал, по частотам."""
    res = {"f": {}}
    W, sll, dip, D0 = 1e9, -99.0, 0.0, []
    for f in FR:
        D = pattern(A, a, f)
        pk = D[TH <= 90].max()
        w = {}
        for nm, ip in CUTS.items():
            w[nm], dd = width_cut(cut(D, ip), pk - 3)
            dip = max(dip, dd)
        s, _ = sll_region(D)
        res["f"][f] = {"w": w, "Dpk": float(pk), "D0": float(D[0, 0]), "sll": s, "ripple": ripple(D, pk, w)}
        W = min(W, min(w.values()))
        sll = max(sll, s)
        D0.append(float(D[0, 0]))
    res["W"], res["sll"], res["vswr"], res["D0"], res["dip"] = W, sll, float(A.vswr(a)), float(np.mean(D0)), dip
    res["ripple"] = max(res["f"][f]["ripple"] for f in FR)
    return res
