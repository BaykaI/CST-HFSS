# -*- coding: utf-8 -*-
"""Пробные регрессии частот (раздельные коэффициенты u и v), остатки по прогонам."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sur_fit import F1, F2, F0  # noqa: E402


def design(r, m, kind):
    X = r["X"]
    U, G, B = X[m]["U"], X[m]["G"], X[m]["B"]
    gm, tm = X["gm"], X["tm"]
    if kind == "UB":
        return [U, B]
    if kind == "UGB":
        return [U, G, B]
    if kind == "UGB1":
        return [U, G, B, 1.0]
    if kind == "UGBg":
        return [U, G, B, U * gm, 1.0]
    raise ValueError(kind)


def fitm(rows, m, kind):
    A = np.array([design(r, m, kind) for r in rows])
    y = np.array([(r["f" + m] ** 2 / F0[m] ** 2 - 1) for r in rows])
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return c


def predm(r, m, c, kind):
    return F0[m] * np.sqrt(max(1 + np.dot(design(r, m, kind), c), 0.05))


for kind in ("UB", "UGB", "UGB1", "UGBg"):
    out = []
    for m in ("u", "v"):
        c = fitm(F1, m, kind)
        fit = np.array([1000 * (predm(r, m, c, kind) - r["f" + m]) for r in F1])
        loo = []
        for i in range(len(F1)):
            cc = fitm(F1[:i] + F1[i + 1:], m, kind)
            loo.append(1000 * (predm(F1[i], m, cc, kind) - F1[i]["f" + m]))
        loo = np.array(loo)
        ext = [1000 * (predm(r, m, c, kind) - r["f" + m]) for r in F2]
        out.append((m, np.sqrt(np.mean(fit ** 2)), np.sqrt(np.mean(loo ** 2)), np.abs(loo).max(), ext, c, loo))
    print("%-5s " % kind + " | ".join("%s: подг %5.1f LOO %5.1f макс %5.1f rot45 %s коэф %s" % (
        m, a, b, cmax, " ".join("%+.0f" % v for v in e), " ".join("%.3g" % v for v in c)) for m, a, b, cmax, e, c, _ in out))
    if kind == "UGB1":
        print("   остатки LOO (МГц) u/v:")
        for i, r in enumerate(F1):
            print("   %-18s %+6.0f %+6.0f   данные %.3f %.3f" % (r["tag"], out[0][6][i], out[1][6][i], r["fu"], r["fv"]))
