# -*- coding: utf-8 -*-
"""Nelder-Mead: min max(VSWR B8, VSWR B3) при фиксированной высоте z_top.
  opt_gsm.py z_top=76 [Wt=70 L_d=62 L_h=26 x_h=12 Wb=20 H_s=24] [maxfev=40] [tag=...]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\gsm80")
import gsm80lib as gl

A = {k: v for k, v in (a.split("=", 1) for a in sys.argv[1:])}
f = lambda k, d: float(A.get(k, d))
ZT = f("z_top", 76.0)
FIX = dict(direct=1.0, z_top=ZT, G=f("G", 100.0), sma=f("sma", 0.0))
X = ["Wt", "L_d", "L_h", "x_h", "Wb", "H_s"]
x0 = np.array([f("Wt", 70), f("L_d", 62), f("L_h", 26), f("x_h", 12), f("Wb", 20), f("H_s", 24)])
LO = np.array([40, 20, 12, 3, 6, 8])
HI = np.array([90, ZT - 8, 45, 30, 50, 40])
TAG = A.get("tag", "opt_z%.0f" % ZT + ("_sma" if FIX["sma"] else ""))
LOG = gl.ROOT / (TAG + ".log")
hist = []


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


de = gl.start_de()
log("CST pid", de.pid(), FIX)


def ev(v):
    global de
    v = np.clip(v, LO, HI)
    P = dict(FIX, **dict(zip(X, map(float, v))))
    if P["Wt"] < P["Wb"] or P["x_h"] + 3 > P["Wt"] / 2 - P.get("w_l", 5) - 2 or P["H_s"] + P["L_h"] + 3 > ZT - 5:
        return 50.0
    if ZT - P["L_d"] < 3:                     # правая стойка не должна доходить до земли
        return 50.0
    tag = "%s_%03d" % (TAG, len(hist) + 1)
    try:
        m = gl.run_design(de, P, tag, keep=False)
    except Exception as e:
        log("ОТКАЗ", tag, repr(e)[:200])
        if not de.is_connected():
            de = gl.start_de()
        return 50.0
    if abs(m["vswr1"] - 1) < 1e-3 or abs(m["vswr2"] - 1) < 1e-3:
        log("ФИКТИВНЫЙ результат", tag); return 50.0
    cost = max(m["vswr1"], m["vswr2"])
    hist.append(dict(P=P, vswr1=m["vswr1"], vswr2=m["vswr2"], cost=cost))
    log("%3d %s -> B8 %.3f  B3 %.3f  цель %.3f" % (len(hist), " ".join("%s=%.2f" % (k, P[k]) for k in X),
                                                     m["vswr1"], m["vswr2"], cost))
    return cost


steps = [4, 4, 2, 2, 3, 3]
minimize(ev, x0, method="Nelder-Mead", options=dict(maxfev=int(f("maxfev", 40)), xatol=0.1, fatol=0.005,
         initial_simplex=np.vstack([x0] + [x0 + np.eye(6)[i] * d for i, d in enumerate(steps)])))
best = min(hist, key=lambda h: h["cost"])
(gl.ROOT / (TAG + "_best.json")).write_text(json.dumps(dict(best=best, hist=hist), ensure_ascii=False, indent=1), encoding="utf-8")
log("ЛУЧШЕЕ", json.dumps(best, ensure_ascii=False))
log("DONE")
