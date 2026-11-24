# -*- coding: utf-8 -*-
"""Подбор метаповерхности над неизменным патчем (Нелдер-Мид прямо по CST, по одному расчёту на видеокарте).
  msopt.py <префикс> <start.json> vars=gm,am,cm,... [maxfev=40] [wE=2] [wC=1] [wD=0.2] [wB=1] [wK=3]
start.json - словарь параметров метаповерхности (как в списках серий). Журнал opt_<префикс>.log,
лучшее - best_<префикс>.json. Посчитанные теги (есть metrics.json) берутся из папки runs без пересчёта.

Целевая функция (меньше - лучше), полоса 2,40-2,50 ГГц:
  J = wK*max(0, Kmax - 1,4) + wE*max(0, 0,72 - КЭось_min) + wC*max(0, 0,65 - КЭконус_min)
      - wD*(D_R(2,45) - 7,5) - wB*min(ширина КЭось>=0,7, 0,30 ГГц) - 0,5*wB*min(ширина K<=1,4, 0,40 ГГц)"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

os.environ["PATCH_KEEP_LOK"] = "1"
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

STEPS = dict(gm=1.5, pm=1.0, pmy=1.0, am=1.0, amy=1.0, wm=0.4, cm=0.8, tm=0.3, Sm=8.0, rot=5.0, eps_m=0.4)
LIM = dict(gm=(0.5, 40.0), pm=(5.0, 30.0), pmy=(5.0, 30.0), am=(3.0, 28.0), amy=(3.0, 28.0), wm=(0.3, 5.0),
           cm=(0.0, 9.0), tm=(0.5, 3.2), Sm=(40.0, 160.0), rot=(-90.0, 90.0), eps_m=(2.0, 10.0))

prefix = sys.argv[1]
start = json.load(open(sys.argv[2], encoding="utf-8"))
kw = dict(a.split("=", 1) for a in sys.argv[3:])
VARS = kw["vars"].split(",")
MAXFEV = int(kw.get("maxfev", 40))
W = dict(wK=float(kw.get("wK", 3)), wE=float(kw.get("wE", 2)), wC=float(kw.get("wC", 1)),
         wD=float(kw.get("wD", 0.2)), wB=float(kw.get("wB", 1)))
LOG = mslib.ROOT / ("opt_%s.log" % prefix)
BEST = mslib.ROOT / ("best_%s.json" % prefix)


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def width(b):
    return 0.0 if not b else b[1] - b[0]


def objective(m):
    w = m["wide"]
    b = w["band"]
    J = (W["wK"] * max(0.0, b["Kmax"] - 1.4) + W["wE"] * max(0.0, 0.72 - b["Eax_min"])
         + W["wC"] * max(0.0, 0.65 - b["Econe_min"]) - W["wD"] * (m["D_R_dbi"].get("2.450", 0.0) - 7.5)
         - W["wB"] * min(width(w.get("E07_axis")), 0.30) - 0.5 * W["wB"] * min(width(w.get("K14")), 0.40))
    return float(J)


def full_params(P):
    f = dict(mslib.PL.DEFAULT)
    f.update(mslib.BASE)
    f.update(mslib.MS_DEFAULT)
    f.update(P)
    return f


cache = {}
state = dict(n=0, best=None, de=None)


def evaluate(x):
    P = dict(start)
    for v, val in zip(VARS, x):
        lo, hi = LIM[v]
        P[v] = round(float(np.clip(val, lo, hi)), 3)
    out_pen = sum(max(0.0, LIM[v][0] - val) + max(0.0, val - LIM[v][1]) for v, val in zip(VARS, x))
    key = tuple(P[v] for v in VARS)
    if key in cache:
        return cache[key] + out_pen
    err = mslib.check_geom(full_params(P))
    if err:
        J = 10.0 + 5 * out_pen
        log("  нельзя:", err, {v: P[v] for v in VARS}, "J=%.2f" % J)
        cache[key] = J
        return J
    state["n"] += 1
    tag = "%s_%03d" % (prefix, state["n"])
    mf = mslib.ROOT / "runs" / tag / "metrics.json"
    try:
        if mf.exists() and json.load(open(mf, encoding="utf-8"))["params"].get("gm") == full_params(P)["gm"]:
            m = json.load(open(mf, encoding="utf-8"))
        else:
            importlib.reload(mslib)
            m = mslib.run_ms(state["de"], P, tag, log=log)
    except Exception as e:
        log("  ОШИБКА", tag, repr(e)[:300])
        try:
            if not state["de"].is_connected():
                state["de"] = mslib.PL.start_de()
        except Exception:
            state["de"] = mslib.PL.start_de()
        cache[key] = 20.0
        return 20.0
    J = objective(m)
    cache[key] = J
    b = m["wide"]["band"]
    log("  %s %s | Kmax %.2f КЭось %.2f конус %.2f D_R %.1f | J=%.3f" % (
        mslib.line(m), " ".join("%s=%g" % (v, P[v]) for v in VARS), b["Kmax"], b["Eax_min"], b["Econe_min"],
        m["D_R_dbi"].get("2.450", float("nan")), J))
    if state["best"] is None or J < state["best"][0]:
        state["best"] = (J, tag, P)
        BEST.write_text(json.dumps(dict(J=J, tag=tag, params=P), indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "J %.3f" % J)
    return J + out_pen


import importlib  # noqa: E402

state["de"] = mslib.PL.start_de()
x0 = np.array([float(start.get(v, mslib.MS_DEFAULT.get(v, 0.0))) for v in VARS])
sim = [x0]
for i, v in enumerate(VARS):
    x = x0.copy()
    x[i] += STEPS[v]
    sim.append(x)
log("старт", prefix, {v: float(x0[i]) for i, v in enumerate(VARS)}, "maxfev", MAXFEV, W)
r = minimize(evaluate, x0, method="Nelder-Mead",
             options=dict(maxfev=MAXFEV, initial_simplex=np.array(sim), xatol=0.05, fatol=0.01))
log("итог", prefix, "J %.3f" % r.fun, state["best"][1] if state["best"] else "-", "вызовов", r.nfev)
