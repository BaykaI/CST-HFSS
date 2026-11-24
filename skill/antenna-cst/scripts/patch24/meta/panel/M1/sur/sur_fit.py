# -*- coding: utf-8 -*-
"""Суррогат МП-1: модели частот мод u, v и добротностей по признакам sur_feat; перекрёстная проверка (LOO).
  sur_fit.py [freq|q|all]
Модели частот (общие коэффициенты для u и v):
  S  статика:      f^2 = f0^2 (1 - a U - c G - b B)
  D  связанные:    2x2 в f^2: [[fp^2, k fp F], [k fp F, F^2]], fp^2 = f0^2 (1 - s U - b B), k^2 = a U,
                   F = F0 (60/L)^g (L - протяжённость меди вдоль диагонали моды), берётся ветвь патча
  D2 как D, плюс F зависит от заполнения am/pm: F = F0 (60/L)^g (0,85 pm/am)^e
Добротность (после выбора модели частот): 1/Q = (1-eta)/(Q0 (1 + cs s U)) + eta/Qms, Qms = q0 / sin^2(k H)^n,
  eta - доля моды МП в собственном векторе ветви патча."""
import json
import os
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sur_cache import load_all  # noqa: E402

D = load_all()
B0 = [r for r in D if r["tag"] == "b0"][0]
F0 = {"u": B0["fu"], "v": B0["fv"]}
Q0 = {"u": B0["Qu"], "v": B0["Qv"]}
K0 = 2 * np.pi * 2.45 / 299.792458

EXCL = {"c4_dup1", "c4_dup2"}


def in_F1(r):
    p = r["p"]
    if r["p"]["ms"] != 1 or r["tag"] in EXCL:
        return False
    if (p.get("cscale") or 0) > 0 or (p.get("pmy") or 0) not in (0, p["pm"]) or (p.get("amy") or 0) not in (0, p["am"]):
        return False
    if (p.get("rot") or 0) not in (0, 90) or not (3 <= p["gm"] <= 13) or p["pm"] > 17.5:
        return False
    return r.get("res2", 9) < 0.06


def in_F2(r):
    p = r["p"]
    return r["p"]["ms"] == 1 and (p.get("rot") or 0) == 45 and r.get("res2", 9) < 0.07


F1 = [r for r in D if in_F1(r)]
F2 = [r for r in D if in_F2(r)]


def branch(fp2, F2_, k2):
    """Ветвь патча 2x2 в квадратах частот; доля моды МП eta."""
    c = k2 * fp2 * F2_
    m = 0.5 * (fp2 + F2_)
    d = np.sqrt((0.5 * (F2_ - fp2)) ** 2 + c)
    lo, hi = m - d, m + d
    lam = np.where(F2_ >= fp2, lo, hi)
    # собственный вектор (x_p, x_m): (fp2 - lam) x_p + sqrt(c) x_m = 0
    xm = (lam - fp2) / np.sqrt(np.maximum(c, 1e-30))
    eta = xm ** 2 / (1 + xm ** 2)
    return lam, eta


def fF(X, m, th, form):
    if form == "S":
        return None
    L = X[m]["L"]
    F = th["F0"] * (60.0 / L) ** th["g"]
    if form == "D2":
        F = F * (0.85 * X["pm"] / X["am"]) ** th["e"]
    return F


def pred_f(X, m, th, form):
    f0 = F0[m]
    U, G, B = X[m]["U"], X[m]["G"], X[m]["B"]
    if form == "S":
        return f0 * np.sqrt(max(1 - th["a"] * U - th["c"] * G - th["b"] * B, 0.05)), 0.0
    fp2 = f0 ** 2 * (1 - th["s"] * U - th["c"] * G - th["b"] * B)
    F = fF(X, m, th, form)
    lam, eta = branch(fp2, F ** 2, th["a"] * U)
    return float(np.sqrt(max(lam, 0.1))), float(eta)


PAR = {"S": ["a", "c", "b"], "D": ["a", "s", "c", "b", "F0", "g"], "D2": ["a", "s", "c", "b", "F0", "g", "e"]}
X0 = dict(a=1.0, s=1.0, c=0.0, b=1.0, F0=2.8, g=1.0, e=0.5)
LB = dict(a=0, s=0, c=0, b=0, F0=1.5, g=0, e=0)
UB = dict(a=50, s=50, c=10, b=200, F0=6, g=4, e=4)


def fit_freq(rows, form, fixc=False):
    names = [n for n in PAR[form] if not (fixc and n == "c")]

    def res(x):
        th = dict(X0); th["c"] = 0.0; th.update(zip(names, x))
        out = []
        for r in rows:
            for m in ("u", "v"):
                out.append(1000 * (pred_f(r["X"], m, th, form)[0] - r["f" + m]))
        return np.array(out)
    best = None
    starts = [X0]
    if form != "S":
        starts = [dict(X0, F0=f, g=g) for f in (2.7, 3.0, 3.5) for g in (0.5, 1.5)]
    for st in starts:
        x0 = [st[n] for n in names]
        r = least_squares(res, x0, bounds=([LB[n] for n in names], [UB[n] for n in names]))
        if best is None or r.cost < best.cost:
            best = r
    th = dict(X0); th["c"] = 0.0; th.update(zip(names, best.x))
    return th, np.sqrt(np.mean(best.fun ** 2))


def loo_freq(rows, form, fixc=False):
    err = []
    for i in range(len(rows)):
        tr = rows[:i] + rows[i + 1:]
        th, _ = fit_freq(tr, form, fixc)
        r = rows[i]
        err.append([1000 * (pred_f(r["X"], m, th, form)[0] - r["f" + m]) for m in ("u", "v")])
    return np.array(err)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "freq"
    print("F1: %d прогонов, F2 (rot 45): %d; b0 fu %.3f fv %.3f Qu %.1f Qv %.1f" % (
        len(F1), len(F2), F0["u"], F0["v"], Q0["u"], Q0["v"]))
    if what in ("freq", "all"):
        for form, fixc in (("S", True), ("S", False), ("D", True), ("D", False), ("D2", True)):
            th, rms = fit_freq(F1, form, fixc)
            e = loo_freq(F1, form, fixc)
            ext = [[1000 * (pred_f(r["X"], m, th, form)[0] - r["f" + m]) for m in ("u", "v")] for r in F2]
            print("%-3s c%s | подгонка СКО %5.1f МГц | LOO СКО u %5.1f v %5.1f, макс %5.1f | rot45 (вне обучения) %s | %s" % (
                form, "=0" if fixc else "  ", rms, np.sqrt(np.mean(e[:, 0] ** 2)), np.sqrt(np.mean(e[:, 1] ** 2)),
                np.abs(e).max(), " ".join("%+.0f/%+.0f" % tuple(v) for v in ext),
                " ".join("%s=%.3g" % (k, th[k]) for k in PAR[form] if not (fixc and k == "c"))))
