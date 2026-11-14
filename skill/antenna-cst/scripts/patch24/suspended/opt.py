# -*- coding: utf-8 -*-
"""Нелдер-Мид по параметрам патча с «квадратурным» замыкающим штырём (xsh = -hs*yf, ysh = 0).
Цель: максимум минимальной эллиптичности в конусе theta<=45 на 5 частотах полосы при КСВН <= 1.33
(превышение КСВН на 0.01 штрафуется как потеря 0.05 эллиптичности).
  opt.py <метка> maxfev=50 [k=v ... фиксированные] [vars=Lp,ct,dxy,yf,rpad,ha]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\patch24\suspended")
import cpatch as C

tag = sys.argv[1]
opts = dict(a.split("=", 1) for a in sys.argv[2:])
maxfev = int(opts.pop("maxfev", 50))
X = opts.pop("vars", "Lp,ct,dxy,yf,rpad,ha").split(",")
C.EXTRA = []                                   # в оптимизации только частоты полосы
FIX = dict(Lg=70, Wb=70, hw=10, rsh=0.6, ysh=0, ha=8.5, Lp=44.8, ct=12, dxy=3, yf=14, rpad=2.3)
FIX.update({k: float(v) for k, v in opts.items()})
STEP = dict(Lp=1.0, ct=1.5, dxy=1.5, yf=2.0, rpad=0.3, ha=1.5, rsh=0.3, hw=3, Lg=6)
LO = dict(Lp=38, ct=4, dxy=-4, yf=6, rpad=1.2, ha=5, rsh=0.3, hw=0.5, Lg=55)
HI = dict(Lp=52, ct=18, dxy=10, yf=20, rpad=3.5, ha=14, rsh=1.5, hw=20, Lg=100)
logf = open(C.ROOT / "logs" / (tag + ".log"), "a", encoding="utf-8")


def log(s):
    s = time.strftime("%H:%M:%S ") + s
    print(s, flush=True)
    logf.write(s + "\n")
    logf.flush()


S = C.Session(log)
hist = []
best = [None]


def params(v):
    d = dict(FIX)
    d.update(dict(zip(X, np.clip(v, [LO[k] for k in X], [HI[k] for k in X]))))
    d["xsh"] = -d.get("hs", 1.0) * d["yf"]     # штырь повёрнут на 90° от питания (сторона - по знаку руки)
    d["Wb"] = d["Lg"]
    return d


def cost_of(m):
    return (0.75 - m["ellipticity_min"]) / 0.05 + max(0.0, m["vswr_max"] - 1.33) / 0.01


def evaluate(v):
    d = params(v)
    try:
        m, f, s, ffs = C.evaluate(S, d, "coarse", name=("%s_nm" % tag) if not hist else None, log=log)
    except Exception as e:
        log("  сбой: %s" % e)
        return 99.0
    c = cost_of(m)
    hist.append(dict(x={k: float(d[k]) for k in X}, params=d, metrics=m, cost=c))
    if best[0] is None or c < best[0]["cost"]:
        best[0] = hist[-1]
    log("%3d  %s -> %s  цель %.2f%s" % (len(hist), " ".join("%s=%.3f" % (k, d[k]) for k in X), C.short(m), c,
                                         "  *" if best[0] is hist[-1] else ""))
    log("     эллипт.: " + " ".join("%s:%.3f" % kv for kv in m["ellipticity_by_freq"].items()) +
        "  гарм: " + " ".join("%s:%s" % (k, "/".join("%.2f" % x for x in v)) for k, v in m["harm45_n0_n1_n2"].items()))
    (C.ROOT / "out" / (tag + "_hist.json")).write_text(json.dumps(dict(fix=FIX, vars=X, hist=hist, best=best[0]),
                                                                   ensure_ascii=False, indent=1), encoding="utf-8")
    return c


x0 = np.array([FIX[k] for k in X])
simplex = np.vstack([x0] + [x0 + np.eye(len(X))[i] * STEP[k] for i, k in enumerate(X)])
minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=maxfev, xatol=0.05, fatol=0.05, initial_simplex=simplex))
log("ЛУЧШЕЕ: %s" % json.dumps(dict(x=best[0]["x"], cost=best[0]["cost"],
                                   vswr=best[0]["metrics"]["vswr_max"], ell=best[0]["metrics"]["ellipticity_min"])))
log("DONE")
