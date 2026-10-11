# -*- coding: utf-8 -*-
"""Nelder-Mead для двухэтажного патча на подставках: X = [L (верхний), c, Ld (нижний), cd, xf].
Цель: КСВН <= 1,35 и эллиптичность в конусе 45° >= 0,70 на 2400-2500 МГц.
  opt_stk.py ga=8 G=60 L=39 c=9.5 Ld=28.5 cd=4 xf=7 [maxfev=45] [tag=...]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

A = {k: v for k, v in (a.split("=", 1) for a in sys.argv[1:])}
f = lambda k, d: float(A.get(k, d))
GA, G = f("ga", 8.0), f("G", 60.0)
FIX = dict(hb=1.5, ga=GA, td=1.5, h=1.5 + GA + 1.5, G=G, S=G, rsh=0.5, eps=4.5, tand=0.022, stk=1.0, rd=0.0)
x0 = np.array([f("L", 39.0), f("c", 9.5), f("Ld", 28.5), f("cd", 4.0), f("xf", 7.0)])
LO = np.array([25.0, 2.0, 18.0, 0.5, 1.5])
HI = np.array([55.0, 20.0, 40.0, 12.0, 16.0])
TAG = A.get("tag", "stk_ga%.0f_G%.0f" % (GA, G))
LOG = pl.ROOT / ("%s.log" % TAG)
hist = []


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


de = pl.start_de()
log("CST pid", de.pid(), "фикс.", FIX)


def evaluate(v):
    global de
    v = np.clip(v, LO, HI)
    L, c, Ld, cd, xf = v
    if xf > Ld / 2 - 0.8:
        return 20.0
    P = dict(FIX, Lx=L, Ly=L, c=c, Ld=Ld, cd=cd, xf=xf)
    tag = "%s_%03d" % (TAG, len(hist) + 1)
    try:
        m = pl.run_design(de, P, tag, keep=False, log=lambda *a: None)
    except Exception as e:
        log("ОТКАЗ", tag, repr(e)[:200])
        if not de.is_connected():
            de = pl.start_de()
        return 20.0
    cost = 10 * max(0.0, m["vswr_max"] - 1.35) + 5 * max(0.0, 0.70 - m["ell_min"])
    hist.append(dict(P=P, vswr=m["vswr_max"], ell=m["ell_min"], cone=m["ell_min_cone"], bs=m["ell_broadside"],
                     hpbw=m["hpbw"].get("2.450"), cost=cost))
    log("%3d L=%.2f c=%.2f Ld=%.2f cd=%.2f xf=%.2f -> КСВН %.3f (мин. на %.3f) эллипт. %.3f [%s] bs [%s] ДН %s цель %.3f" % (
        len(hist), L, c, Ld, cd, xf, m["vswr_max"], m["f_vswr_min"], m["ell_min"],
        " ".join("%.2f" % m["ell_min_cone"][k] for k in sorted(m["ell_min_cone"])),
        " ".join("%.2f" % m["ell_broadside"][k] for k in sorted(m["ell_broadside"])),
        "/".join("%.0f" % v for v in m["hpbw"].get("2.450", {}).values()), cost))
    return cost


steps = [1.5, 1.2, 1.2, 1.0, 1.0]
minimize(evaluate, x0, method="Nelder-Mead",
         options=dict(maxfev=int(f("maxfev", 45)), xatol=0.05, fatol=0.01,
                      initial_simplex=np.vstack([x0] + [x0 + np.eye(5)[i] * d for i, d in enumerate(steps)])))
best = min(hist, key=lambda h: h["cost"])
(pl.ROOT / ("%s_best.json" % TAG)).write_text(json.dumps(dict(best=best, hist=hist), ensure_ascii=False, indent=1), encoding="utf-8")
log("ЛУЧШЕЕ", json.dumps(best, ensure_ascii=False))
log("DONE")
