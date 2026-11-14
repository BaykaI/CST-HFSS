# -*- coding: utf-8 -*-
"""Локальная оптимизация (Нелдер-Мид) в своём экземпляре CST.

  opt.py <метка> <старт.json> [maxfev=60] [mesh=coarse]
старт.json: {"base": {...полный/частичный набор...}, "vars": {"a1": шаг, ...},
             "lo": {...}, "hi": {...}}
Цель - core.cost (минимакс нормированных запасов КСВН и эллиптичности).
Журнал - <метка>.jsonl, лучшее - <метка>_best.json."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core

tag, cfg = sys.argv[1], json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
kw = dict(a.split("=", 1) for a in sys.argv[3:])
maxfev = int(kw.get("maxfev", 60))
mesh = kw.get("mesh", "coarse")
base = dict(core.P0)
base.update(cfg["base"])
X = list(cfg["vars"].keys())
step = np.array([cfg["vars"][k] for k in X], float)
LO = np.array([cfg.get("lo", {}).get(k, -1e9) for k in X], float)
HI = np.array([cfg.get("hi", {}).get(k, 1e9) for k in X], float)
out = core.W / (tag + ".jsonl")
M = core.Model(tag, mesh, base)
hist = []
cache = {}


def evaluate(v):
    vc = np.clip(v, LO, HI)
    pen = 5.0 * float(np.sum(np.abs(v - vc) / step))       # штраф за выход из границ
    key = tuple(np.round(vc, 3))
    if key in cache:
        return cache[key] + pen
    P = dict(base)
    P.update({k: float(round(x, 3)) for k, x in zip(X, vc)})
    # геометрические ограничения: срез меньше трети стороны, зонд внутри ведущего патча
    if P["c1"] > P["a1"] / 3 or P["c2"] > P["a2"] / 3 or P["xp"] > P["a1"] / 2 - 3:
        cache[key] = 40.0
        return 40.0 + pen
    m = M.evaluate(P)
    c = core.cost(m)
    cache[key] = c
    hist.append(dict(x={k: P[k] for k in X}, cost=c, m=m))
    core.log("%3d %s -> %s  цель %.3f" % (len(hist), " ".join("%s=%.2f" % (k, P[k]) for k in X), core.brief(m), c),
             M.logf)
    with open(out, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(i=len(hist), job={k: P[k] for k in X}, P=P, m=m, cost=c, wide=None),
                            default=str) + "\n")
    best = min(hist, key=lambda h: h["cost"])
    (core.W / (tag + "_best.json")).write_text(json.dumps(dict(P={**base, **best["x"]}, best=best), default=str,
                                                          indent=1), encoding="utf-8")
    return c + pen


x0 = np.array([base[k] for k in X], float)
sim = np.vstack([x0] + [x0 + np.eye(len(X))[i] * step[i] for i in range(len(X))])
minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=maxfev, xatol=0.05, fatol=0.01, initial_simplex=sim))
best = min(hist, key=lambda h: h["cost"])
core.log("ЛУЧШЕЕ: %s цель %.3f" % (best["x"], best["cost"]), M.logf)
M.close()
core.log("DONE", M.logf)
