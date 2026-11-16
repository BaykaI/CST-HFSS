# -*- coding: utf-8 -*-
"""Совместная подгонка: геометрия антенны в CST (без цепи, линия 50 Ом) + аналитически подобранная
двухсекционная цепь перед щелью (netopt). Цель: минимум max КСВН после цепи в окне fa..fb.
  opt_joint.py tag start.json [mesh=tdm3 fa=1.355 fb=1.645 maxfev=150 sc=0.6]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl
import netopt as no

TAG = sys.argv[1]
P0 = json.load(open(sys.argv[2], encoding="utf-8"))["P"]
A = {}
for a in sys.argv[3:]:
    k, v = a.split("=", 1)
    A[k] = v
MESHN = A.pop("mesh", "tdm3")
VARS = A.pop("vars", None)
A = {k: float(v) for k, v in A.items()}
FA, FB = A.get("fa", 1.355), A.get("fb", 1.645)
_ALL = dict(Ly1=(2, 40, 110), Ly2=(2, 40, 120), Wx1=(4, 40, 140), Wx2=(4, 40, 140), Ls=(3, 20, 120),
            Lst=(2, 5, 60), h1=(0.7, 2.5, 40), h2=(1.0, 3, 35), Ws=(0.5, 0.8, 15))
X = VARS.split(",") if VARS else ["Ly1", "Ly2", "Wx1", "Wx2", "Ls", "Lst", "h1", "h2", "Ws"]
STEP = np.array([_ALL[k][0] for k in X]) * A.get("sc", 0.6)
LO = np.array([_ALL[k][1] for k in X], float)
HI = np.array([_ALL[k][2] for k in X], float)
BASE = dict(dl.DEFAULT)
BASE.update(P0)
BASE.update(l1=0.0, l2=0.0)
LOG = dl.ROOT / ("%s.log" % TAG)
BEST = dl.ROOT / ("%s_best.json" % TAG)
best = [1e9, None]
n = [0]
netx = [np.array([P0.get("w1", 3.36), P0.get("l1", 4.3), P0.get("w2", 2.2), P0.get("l2", 39.6)])]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def best_net(f, s, P):
    z0w, eew = no.ms(P["w"])
    Lp = P["By"] / 2 + P["yp"] + P["ys"] - P["lt"]
    zpl = no.line(50 * (1 + s) / (1 - s), z0w, eew, -Lp, f)
    band = (f >= FA) & (f <= FB)

    def g_of(x):
        w1, l1, w2, l2 = x
        if min(w1, w2) < 0.5 or max(w1, w2) > 6 or min(l1, l2) < 0 or l1 + l2 > Lp - 3:
            return None
        z1, e1 = no.ms(w1)
        z2, e2 = no.ms(w2)
        z = no.line(zpl, z1, e1, l1, f)
        z = no.line(z, z2, e2, l2, f)
        z = no.line(z, z0w, eew, Lp - l1 - l2, f)
        return np.abs((z - 50) / (z + 50))

    def cost(x):
        g = g_of(x)
        return 10 if g is None else g[band].max()
    starts = [netx[0], np.array([3.4, 5, 2.2, 40]), np.array([2.5, 10, 1.5, 30]), np.array([1.2, 20, 3.0, 20]),
              np.array([4.0, 3, 2.6, 35]), np.array([1.85, 1, 1.85, 1])]
    r = min((minimize(cost, x, method="Nelder-Mead", options=dict(maxiter=2500, xatol=1e-3, fatol=1e-6))
             for x in starts), key=lambda r: r.fun)
    return r.x, r.fun


def cost(x):
    x = np.clip(np.round(x, 3), LO, HI)
    P = dict(BASE)
    P.update({k: float(v) for k, v in zip(X, x)})
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        dl.run(DE, P, tag, mesh=MESHN, log=lambda *a: None)
        d = np.load(dl.ROOT / "runs" / tag / "data.npz")
        f, s = d["f"], d["s11"]
        sel = (f > 1.25) & (f < 1.75)
        nx, gm = best_net(f[sel], s[sel], P)
    except Exception as e:
        log("  ошибка", tag, e)
        return 5.0
    vm = (1 + gm) / (1 - gm)
    log("  %s x=%s  цепь %s  КСВН_max=%.3f" % (tag, " ".join("%.2f" % q for q in x), " ".join("%.2f" % q for q in nx), vm))
    if vm < best[0]:
        best[0] = vm
        netx[0] = nx
        Q = dict(P)
        Q.update(w1=float(nx[0]), l1=float(nx[1]), w2=float(nx[2]), l2=float(nx[3]))
        best[1] = dict(tag=tag, P=Q, vswr_max=vm)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "КСВН_max %.3f" % vm)
    return vm


if __name__ == "__main__":
    DE = dl.start_de()
    x0 = np.array([P0[k] for k in X])
    log("старт", TAG, MESHN, FA, FB, dict(zip(X, x0)))
    sim = [x0] + [x0 + np.eye(len(x0))[i] * STEP[i] for i in range(len(x0))]
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 150)), xatol=0.05, fatol=0.002))
    log("итог", r.fun, r.x, "лучший", best[1]["tag"] if best[1] else None, best[0])
