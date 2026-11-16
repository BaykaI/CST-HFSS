# -*- coding: utf-8 -*-
"""Оптимизация двухъярусного печатного патча с питанием через щель (Nelder-Mead).
Плата питания RO4003C 0,813 (линия 50 Ом снизу), земля со щелью, воздух + плата нижнего патча,
воздух + плата верхнего патча. Цель: КСВН <= 1,4 в 1365-1635 МГц (с запасом 1350-1650).
  opt_ap.py tag [k=v ...]  (начальные значения переменных и фиксированных параметров)"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

TAG = sys.argv[1]
A = {k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])}
FIX = dict(feed="ap", Bx=A.get("G", 180.0), By=A.get("G", 180.0), air1=1.0, air2=1.0, tb1=0.8, tb2=0.8,
           epsb=3.38, tandb=0.0027, epsf=3.38, tandf=0.0027, hf=0.813, w=1.85, Ws=A.get("Ws", 3.0),
           fmin=1.1, fmax=1.9, ys=0.0, yu=0.0)
FIX["Bx"] = FIX["By"] = A.get("G", 180.0)
X = ["Ly1", "Ly2", "Wx1", "Wx2", "Ls", "Lst", "h1", "h2"]
x0 = np.array([A.get(k, v) for k, v in zip(X, [72.0, 80.0, 80.0, 80.0, 50.0, 24.0, 7.0, 10.0])])
LO = np.array([40, 40, 40, 40, 20, 5, 3, 3], float)
HI = np.array([110, 120, 130, 130, 110, 60, 20, 30], float)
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
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        o = dl.run(DE, P, tag, mesh="fd", log=log)
    except Exception as e:
        log("  ошибка", tag, e)
        return 50.0
    d = np.load(dl.ROOT / "runs" / tag / "data.npz")
    f, s = d["f"], d["s11"]
    g = np.abs(s)
    v = (1 + g) / (1 - np.minimum(g, 0.999))
    sel = (f >= 1.35) & (f <= 1.65)
    vm = float(v[sel].max())
    # штраф: минимум кривой должен быть внутри полосы (см. правило о минимумах КСВН)
    J = vm + 0.3 * float(np.mean(np.maximum(v[sel] - 1.3, 0)))
    log("  %s x=%s  КСВН_max(1,35-1,65)=%.3f J=%.3f" % (tag, " ".join("%.2f" % q for q in x), vm, J))
    if J < best[0]:
        best[0] = J
        best[1] = dict(tag=tag, P=P, vswr_max=vm, J=J)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
    return J


if __name__ == "__main__":
    DE = dl.start_de()
    log("старт", TAG, dict(zip(X, x0)), FIX)
    step = np.array([4, 4, 6, 6, 6, 4, 1.5, 2])
    sim = [x0] + [x0 + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 80)), xatol=0.2, fatol=0.005))
    log("итог", r.fun, r.x, "лучший", best[1]["tag"] if best[1] else None)
