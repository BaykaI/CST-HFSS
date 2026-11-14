# -*- coding: utf-8 -*-
"""Локальная оптимизация (Нелдер-Мид) варианта AC + прорези: один экземпляр CST, одна модель.
  opt.py <метка> x=Lp,s1,s2,a1,a2,ls [maxfev=30] [k=v ...]   (k=v - начальная точка / фиксированные параметры)
Цель: КСВН <= 1,32 в 2,40-2,50 и эллиптичность >= 0,75 в конусе theta <= 45° (сетка 15°) на 5 частотах полосы."""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

import ant
import ant_ac
import ant_st

tag = sys.argv[1]
X = ["Lp", "s1", "s2", "a1", "a2", "ls"]
maxfev = 30
mod = "st"
for a in sys.argv[2:]:
    if a.startswith("mod="):
        mod = a.split("=")[1]
if mod == "ac":
    P = dict(ant_ac.P0)
    P.update(dict(ptop=0.0, wa=3.0, ws=2.0))
elif mod == "st":
    P = dict(ant_st.P0)
else:
    P = dict(ant.P0)
for a in sys.argv[2:]:
    k, v = a.split("=", 1)
    if k == "x":
        X = v.split(",")
    elif k == "maxfev":
        maxfev = int(v)
    elif k == "mod":
        pass
    else:
        P[k] = float(v)
STEP = dict(Lp=0.8, s1=1.5, s2=1.0, a1=2.0, a2=2.0, ls=1.5, ha=0.5, wa=0.5, ws=0.5,
            L=0.8, Wp=0.8, sx=2.0, sy=1.5, xf=1.0, yf=1.0, L2=1.0, h2=0.8, sx2=2.0, sy2=1.5, rd=0.5)
LO = dict(Lp=30, s1=1, s2=1, a1=10, a2=10, ls=4, ha=0.5, wa=1, ws=1,
          L=25, Wp=25, sx=2.5, sy=2.5, xf=1, yf=1, L2=30, h2=5, sx2=2.5, sy2=2.5, rd=1)
HI = dict(Lp=48, s1=19, s2=19, a1=60, a2=60, ls=30, ha=12, wa=5, ws=4,
          L=50, Wp=50, sx=45, sy=45, xf=15, yf=15, L2=60, h2=16, sx2=50, sy2=50, rd=8)
pts = [(0, 0)] + [(t, p) for t in (15, 30, 45) for p in range(0, 360, 15)]
th = np.array([a for a, _ in pts], float)
c = ant.Cst(ant.W / "work" / (tag + ".cst"))
if mod == "ac":
    ant_ac.build(c, P, patch_slot="slits")
elif mod == "st":
    ant_st.build(c, P, upper_slot=bool(P.get("sx2", 0) > 0))
else:
    ant.build(c, P, direct=bool(P.get("direct", 0)))
hist = []


def evaluate(v):
    v = np.clip(v, [LO[k] for k in X], [HI[k] for k in X])
    Q = dict(P)
    Q.update(dict(zip(X, (float(round(x, 3)) for x in v))))
    if mod != "ac":                     # квадратный патч и питание на диагонали - связанные параметры
        if "Wp" not in X and "L" in X:
            Q["Wp"] = Q["L"]
        if "yf" not in X and "xf" in X:
            Q["yf"] = Q["xf"]
    if mod == "ac" and (Q["s1"] > Q["Lp"] / 2 - 2 or Q["s2"] > Q["Lp"] / 2 - 2):
        return 20.0
    if mod != "ac" and (max(Q["sx"], Q["sy"]) > min(Q["L"], Q["Wp"]) - 3 or
                        np.hypot(Q["xf"], Q["yf"]) < 2.5 + Q["ws"]):
        return 20.0
    t0 = time.time()
    try:
        ant.solve(c, Q)
        f, s11 = ant.read_s11(c)
        ff = ant.export_ff(c, pts, tag)
    except Exception as e:
        ant.log("сбой:", e)
        return 20.0
    a = np.abs(s11)
    band = (f >= 2.4) & (f <= 2.5)
    vs = float(((1 + a) / (1 - a))[band].max())
    ell = {}
    for q, d in ff.items():
        Er = (d["Et"] + 1j * d["Ep"]) / np.sqrt(2)
        El = (d["Et"] - 1j * d["Ep"]) / np.sqrt(2)
        r = (abs(Er) - abs(El)) / (abs(Er) + abs(El))
        ell[q] = (float(r.min()), float(r[0]))
    em = min(e[0] for e in ell.values())
    cost = 4 * max(vs - 1.32, 0) + 4 * max(0.75 - em, 0) + 0.3 * (vs - em)
    hist.append(dict(x={k: Q[k] for k in X}, vswr=vs, ell_min=em, ell={str(k): v for k, v in ell.items()}, cost=cost))
    ant.log("%3d %s -> КСВН %.3f эллипт. %.3f [%s] цель %.3f (%.0f с)" % (
        len(hist), " ".join("%s=%.2f" % (k, Q[k]) for k in X), vs, em,
        " ".join("%.2f/%.2f" % ell[q] for q in sorted(ell)), cost, time.time() - t0))
    (ant.W / "out" / (tag + "_opt.json")).write_text(json.dumps(dict(P=P, X=X, hist=hist), ensure_ascii=False, indent=1),
                                                     encoding="utf-8")
    return cost


x0 = np.array([P[k] for k in X])
minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=maxfev, xatol=0.05, fatol=0.005,
                      initial_simplex=np.vstack([x0] + [x0 + np.eye(len(X))[i] * STEP[k] for i, k in enumerate(X)])))
best = min(hist, key=lambda h: h["cost"])
ant.log("лучшее:", json.dumps(best, ensure_ascii=False))
c.close()
ant.log("DONE")
