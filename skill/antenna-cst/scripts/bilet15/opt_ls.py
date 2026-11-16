# -*- coding: utf-8 -*-
"""Подгонка двухъярусного патча с питанием через щель под ТЗ билета 15: КСВН <= 1,4 в 1365-1635 МГц.
Наименьшие квадраты (scipy least_squares, trf) по |Г| в 31 точке 1350-1650 МГц, расчёт TD (грубая гекса-сетка).
Затем при необходимости Nelder-Mead по max КСВН.
  opt_ls.py tag [k=v ...] [mode=ls|nm] [mesh=td]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import least_squares, minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

TAG = sys.argv[1]
A = {}
for a in sys.argv[2:]:
    k, v = a.split("=", 1)
    A[k] = v
MODE = A.pop("mode", "ls")
MESHN = A.pop("mesh", "td")
A = {k: float(v) for k, v in A.items()}
FIX = dict(feed="ap", air1=1.0, air2=1.0, tb1=0.8, tb2=0.8, epsb=3.38, tandb=0.0027,
           epsf=3.38, tandf=0.0027, hf=0.813, w=1.85, fmin=1.1, fmax=1.9, ys=0.0, yu=0.0)
FIX["Bx"] = FIX["By"] = A.get("G", 180.0)
X = ["Ly1", "Ly2", "Wx1", "Wx2", "Ls", "Lst", "h1", "h2", "Ws"]
DEF = [74.0, 74.0, 80.0, 82.0, 66.0, 28.0, 7.0, 14.0, 3.0]
x0 = np.array([A.get(k, v) for k, v in zip(X, DEF)])
LO = np.array([40, 40, 40, 40, 20, 5, 2.5, 3, 0.8], float)
HI = np.array([110, 120, 140, 140, 120, 60, 25, 35, 15], float)
STEP = np.array([3, 3, 5, 5, 4, 3, 1, 1.5, 0.8])
if "lt" in A:          # ступенчатый трансформатор в линии питания
    X += ["wt", "lt"]
    x0 = np.append(x0, [A.get("wt", 1.85), A["lt"]])
    LO = np.append(LO, [0.4, 2.0])
    HI = np.append(HI, [8.0, 60.0])
    STEP = np.append(STEP, [0.8, 5.0])
FB = np.linspace(A.get("fa", 1.35), A.get("fb", 1.65), 31 if MODE == "ls" else 57)
LOG = dl.ROOT / ("%s.log" % TAG)
BEST = dl.ROOT / ("%s_best.json" % TAG)
best = [1e9, None]
n = [0]
cache = {}


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def evaluate(x):
    x = np.clip(np.round(x, 3), LO, HI)
    key = tuple(x)
    if key in cache:
        return cache[key]
    P = dict(FIX)
    P.update({k: float(v) for k, v in zip(X, x)})
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        dl.run(DE, P, tag, mesh=MESHN, log=lambda *a: None)
        d = np.load(dl.ROOT / "runs" / tag / "data.npz")
        g = np.interp(FB, d["f"], np.abs(d["s11"]))
    except Exception as e:
        log("  ошибка", tag, e)
        g = np.full(len(FB), 0.95)
    v = (1 + g) / (1 - np.minimum(g, 0.999))
    vm = float(v.max())
    log("  %s x=%s  КСВН_max=%.3f  среднее|Г|=%.3f" % (tag, " ".join("%.2f" % q for q in x), vm, g.mean()))
    if vm < best[0]:
        best[0] = vm
        best[1] = dict(tag=tag, P=P, vswr_max=vm)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "КСВН_max %.3f" % vm)
    cache[key] = (g, vm)
    return g, vm


def resid(x):
    g, _ = evaluate(x)
    return np.concatenate([A.get("wl2", 1.0) * g, A.get("wpen", 3.0) * np.maximum(g - A.get("gth", 0.15), 0)])


if __name__ == "__main__":
    DE = dl.start_de()
    log("старт", TAG, MODE, MESHN, dict(zip(X, x0)), FIX)
    if MODE == "ls":
        r = least_squares(resid, x0, bounds=(LO, HI), method="trf", diff_step=A.get("ds", 0.03), x_scale=x0 * 0.05,
                          max_nfev=int(A.get("maxit", 25)), verbose=0)
        log("итог ls", r.status, r.x)
    else:
        step = STEP * A.get("sc", 1.0)
        sim = [x0] + [x0 + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
        r = minimize(lambda x: evaluate(x)[1], x0, method="Nelder-Mead",
                     options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 150)), xatol=0.05, fatol=0.002))
        log("итог nm", r.fun, r.x)
    log("лучший", best[1]["tag"] if best[1] else None, best[0])
