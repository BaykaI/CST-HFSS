# -*- coding: utf-8 -*-
import json, sys, time
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
A = {k: v for k, v in (a.split("=", 1) for a in sys.argv[1:])}
f = lambda k, d: float(A.get(k, d))
FIX = dict(Lb=f("Lb", 100.0), Wb=f("Wb", 40.0))
X = ["Lg", "L18g", "x_t", "L9f", "Lt", "Ct"]
x0 = np.array([f("Lg", 25), f("L18g", 22), f("x_t", 55), f("L9f", 20), f("Lt", 4.0), f("Ct", 1.8)])
LO = np.array([10, 5, 20, 5, 0.5, 0.2]); HI = np.array([60, 50, 85, 60, 30, 10])
TAG = A.get("tag", "optdip"); LOG = gl.ROOT / (TAG + ".log"); hist = []
def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a); print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")
de = gl.start_de(); log("CST pid", de.pid(), FIX)
def ev(v):
    global de
    v = np.clip(v, LO, HI); P = dict(FIX, **dict(zip(X, map(float, v))))
    Lb, Wb = P["Lb"], P["Wb"]
    if P["Lg"] + P["L18g"] + 2 > Lb - P["L9f"] - 2 or P["x_t"] < P["Lg"] + 3 or P["x_t"] + 5 > Lb - 4:
        return 50.0
    tag = "%s_%03d" % (TAG, len(hist) + 1)
    try:
        m = gl.run_design(de, P, tag, keep=False)
    except Exception as e:
        log("ОТКАЗ", tag, repr(e)[:200])
        if not de.is_connected(): de = gl.start_de()
        return 50.0
    cost = max(m["vswr1"], m["vswr2"])
    hist.append(dict(P=P, vswr1=m["vswr1"], vswr2=m["vswr2"], f1=m["fmin1"], f2=m["fmin2"], cost=cost))
    log("%3d %s -> B8 %.2f (мин %.3f)  B3 %.2f (мин %.3f)  цель %.2f" % (len(hist), " ".join("%s=%.2f" % (k, P[k]) for k in X),
        m["vswr1"], m["fmin1"], m["vswr2"], m["fmin2"], cost))
    return cost
steps = [5, 5, 6, 6, 2.0, 0.8]
minimize(ev, x0, method="Nelder-Mead", options=dict(maxfev=int(f("maxfev", 70)), xatol=0.05, fatol=0.01,
         initial_simplex=np.vstack([x0] + [x0 + np.eye(6)[i] * d for i, d in enumerate(steps)])))
best = min(hist, key=lambda h: h["cost"])
(gl.ROOT / (TAG + "_best.json")).write_text(json.dumps(dict(best=best, hist=hist), ensure_ascii=False, indent=1), encoding="utf-8")
log("ЛУЧШЕЕ", json.dumps(best, ensure_ascii=False)); log("DONE")
