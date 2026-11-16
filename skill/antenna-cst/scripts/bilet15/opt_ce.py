# -*- coding: utf-8 -*-
"""Прототип на керамике eps 25 (геометрия слоёв по отчёту): подгонка длин патчей под 1,5 ГГц и
согласование фидера (вставка ins, четвертьволновый трансформатор wt x lt, линия 50 Ом w50).
Цель: КСВН минимален в окне f0 +- 0,5 %, затем фактическая полоса КСВН <= 1,4.
  opt_ce.py tag [k=v ...]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

TAG = sys.argv[1]
A = {k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])}
F0 = A.get("f0", 1.5)
FIX = dict(feed="ms", Bx=A.get("Bx", 18.0), By=A.get("By", 32.0), fmin=1.2, fmax=1.8, Wx1=12.45, Wx2=12.45,
           w=A.get("w50", 0.08), gi=0.3)
X = ["Ly1", "Ly2", "ins", "wt", "lt"]
x0 = np.array([A.get(k, v) for k, v in zip(X, [19.5, 19.5, 3.0, 0.5, 5.0])])
LO = np.array([14, 14, 0, 0.05, 1.0])
HI = np.array([26, 26, 8, 6, 12])
LOG = dl.ROOT / ("%s.log" % TAG)
BEST = dl.ROOT / ("%s_best.json" % TAG)
best = [1e9, None]
n = [0]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def cost(x):
    x = np.clip(x, LO, HI)
    P = dict(FIX)
    P.update({k: round(float(v), 3) for k, v in zip(X, x)})
    P["yp"] = (FIX["By"] / 2 - max(P["Ly1"], P["Ly2"]) / 2 - 1.5)      # патчи у дальнего края, фидер длиннее
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        dl.run(DE, P, tag, mesh="fd", log=log)
    except Exception as e:
        log("  ошибка", tag, e)
        return 1e3
    d = np.load(dl.ROOT / "runs" / tag / "data.npz")
    f, s = d["f"], d["s11"]
    g = np.abs(s)
    v = (1 + g) / (1 - np.minimum(g, 0.999))
    sel = (f >= F0 * 0.995) & (f <= F0 * 1.005)
    J = float(v[sel].max())
    log("  %s x=%s J=%.3f" % (tag, " ".join("%.3f" % q for q in x), J))
    if J < best[0]:
        best[0] = J
        best[1] = dict(tag=tag, P=P, J=J)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
    return J


if __name__ == "__main__":
    DE = dl.start_de()
    log("старт", TAG, dict(zip(X, x0)), FIX)
    step = np.array([1.0, 1.0, 1.0, 0.3, 2.0])
    sim = [x0] + [x0 + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 45)), xatol=0.02, fatol=0.002))
    log("итог", r.fun, r.x, "лучший", best[1]["tag"] if best[1] else None)
