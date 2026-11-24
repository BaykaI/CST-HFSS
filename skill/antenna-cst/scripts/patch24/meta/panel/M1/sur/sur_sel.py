# -*- coding: utf-8 -*-
"""Отбор признаков перебором подмножеств (до KMAX) по LOO для каждой величины семейства F1.
  sur_sel.py [KMAX]
Величины: y_fu = (fu/fu0)^2 - 1, y_fv = (fv/fv0)^2 - 1, y_qu = ln(Qu/Qu0), y_qv = ln(Qv/Qv0), |C|, argC, D_полн.
Результат: sur_sel.json (лучшие наборы и коэффициенты на всём F1) и печать."""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sur_fit import F1, F2, F0, Q0, K0  # noqa: E402

KMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 4


def cand(X, m):
    """Словарь кандидатов-признаков для моды m (m = 'u'/'v'; для общих величин m = 'uv')."""
    o = {}
    H = X["Hg"]
    s2 = np.sin(K0 * H) ** 2
    if m in ("u", "v"):
        f = X[m]
        o.update(U=f["U"], G=f["G"], B=f["B"], R=f["R"], L=f["L"] / 60.0,
                 GL=f["G"] * f["L"] / 60.0, UL=f["U"] * f["L"] / 60.0, Gt=f["G"] * X["tm"], Ut=f["U"] * X["tm"],
                 Gg=f["G"] * X["gm"] / 10, R2=f["R"] ** 2, Rs=f["R"] * s2, tm=X["tm"], tmL=X["tm"] * f["L"] / 60.0,
                 Bg=f["B"] * X["gm"] / 10, gm=X["gm"] / 10, s2=s2, nr=X["nr"] / 10.0,
                 Gx=X["u" if m == "v" else "v"]["G"], Ux=X["u" if m == "v" else "v"]["U"])
    else:
        o.update(Ru=X["u"]["R"], Rv=X["v"]["R"], Gu=X["u"]["G"], Gv=X["v"]["G"], Uu=X["u"]["U"], Uv=X["v"]["U"],
                 B=X["u"]["B"], gm=X["gm"] / 10, tm=X["tm"], s2=s2, span=X["span"] / 60, nr=X["nr"] / 10.0,
                 Sm=X["Sm"] / 60.0, Lu=X["u"]["L"] / 60, Lv=X["v"]["L"] / 60)
    return o


TARGETS = {
    "fu": (lambda r: (r["fu"] / F0["u"]) ** 2 - 1, "u"),
    "fv": (lambda r: (r["fv"] / F0["v"]) ** 2 - 1, "v"),
    "qu": (lambda r: np.log(r["Qu"] / Q0["u"]), "u"),
    "qv": (lambda r: np.log(r["Qv"] / Q0["v"]), "v"),
    "Ca": (lambda r: r["Ca"], "uv"),
    "Cph": (lambda r: r["Cph"], "uv"),
    "D": (lambda r: r["Dtot"], "uv"),
}


def loo(A, y):
    n = len(y)
    e = np.zeros(n)
    for i in range(n):
        m = np.ones(n, bool)
        m[i] = False
        c, *_ = np.linalg.lstsq(A[m], y[m], rcond=None)
        e[i] = A[i] @ c - y[i]
    return e


def select(name, rows=F1, kmax=KMAX, const=True):
    fy, m = TARGETS[name]
    y = np.array([fy(r) for r in rows])
    C = [cand(r["X"], m) for r in rows]
    keys = list(C[0].keys())
    M = np.array([[c[k] for k in keys] for c in C])
    best = []
    for k in range(1, kmax + 1):
        for sub in itertools.combinations(range(len(keys)), k):
            A = M[:, sub]
            if const:
                A = np.hstack([A, np.ones((len(y), 1))])
            if np.linalg.matrix_rank(A) < A.shape[1]:
                continue
            e = loo(A, y)
            best.append((float(np.sqrt(np.mean(e ** 2))), [keys[j] for j in sub]))
    best.sort(key=lambda t: t[0])
    return y, keys, best[:8]


def coefs(name, feats, rows=F1, const=True):
    fy, m = TARGETS[name]
    y = np.array([fy(r) for r in rows])
    A = np.array([[cand(r["X"], m)[k] for k in feats] for r in rows])
    if const:
        A = np.hstack([A, np.ones((len(y), 1))])
    c, *_ = np.linalg.lstsq(A, y, rcond=None)
    return c


def to_phys(name, val, r=None):
    """Перевод ошибки y в физические единицы (МГц для частот, % для Q)."""
    if name == "fu":
        return 1000 * F0["u"] * val / 2
    if name == "fv":
        return 1000 * F0["v"] * val / 2
    if name in ("qu", "qv"):
        return 100 * val
    return val


def nested(name, kmax, rows=F1):
    """Честная оценка: отбор признаков внутри каждого LOO-фолда."""
    fy, m = TARGETS[name]
    err = []
    for i in range(len(rows)):
        tr = rows[:i] + rows[i + 1:]
        _, _, best = select(name, tr, kmax)
        c = coefs(name, best[0][1], tr)
        x = np.array([cand(rows[i]["X"], m)[k] for k in best[0][1]] + [1.0])
        err.append(float(x @ c - fy(rows[i])))
    return np.array(err)


def predict(name, X, sel):
    m = TARGETS[name][1]
    s = sel[name]
    x = np.array([cand(X, m)[k] for k in s["feats"]] + [1.0])
    return float(x @ np.array(s["coef"]))


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "nested":
    for name in ("fu", "fv", "qu", "qv", "Cph", "D"):
        e = nested(name, KMAX)
        print("%-4s вложенная LOO (k<=%d): СКО %.1f, макс %.1f физ." % (name, KMAX, to_phys(name, np.sqrt(np.mean(e ** 2))),
                                                                       to_phys(name, np.abs(e).max())))
    sys.exit()

if __name__ == "__main__":
    out = {}
    for name in TARGETS:
        y, keys, best = select(name)
        sd = float(np.std(y))
        print("%-4s разброс %.4g (%.1f физ.)" % (name, sd, to_phys(name, sd)))
        for rms, fs in best[:5]:
            print("     LOO %.4g (%.1f физ.)  %s" % (rms, to_phys(name, rms), "+".join(fs)))
        c = coefs(name, best[0][1])
        out[name] = dict(feats=best[0][1], coef=[float(v) for v in c], loo=best[0][0],
                         alt=[dict(feats=fs, loo=r) for r, fs in best[1:5]])
    json.dump(out, open(os.path.join(HERE, "sur_sel.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
