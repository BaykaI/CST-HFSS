# -*- coding: utf-8 -*-
"""Nelder-Mead для Вивальди варианта 20: цель - max КСВН в окне fa..fb + штраф за провалы вне 1312,5-1687,5 МГц.
  opt_viv.py tag start.json|- [vars=...] [mesh=tdm3 fa=1.3025 fb=1.6975 maxfev=150 sc=1 wmin=3]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\viv20")
import viv20 as vv

TAG = sys.argv[1]
P0 = dict(vv.DEFAULT)
if sys.argv[2] != "-":
    P0.update(json.load(open(sys.argv[2], encoding="utf-8"))["P"])
A = {}
for a in sys.argv[3:]:
    k, v = a.split("=", 1)
    A[k] = v
X = A.pop("vars", "s,Rc,yc,yx,xs,rs,ast,R,Wa").split(",")
MESH = A.pop("mesh", "tdm3")
A = {k: float(v) for k, v in A.items()}
FA, FB = A.get("fa", 1.3025), A.get("fb", 1.6975)
STEPS = dict(s=0.3, Rc=2.0, yc=4.0, yx=3.0, xs=3.0, rs=2.5, ast=15.0, R=0.008, Wa=10.0, B=10.0, Lb=15.0, y0=5.0,
             xl=4.0, w=0.3)
LIM = dict(s=(0.2, 3.0), Rc=(2, 25), yc=(10, 80), yx=(15, 100), xs=(3, 40), rs=(3, 35), ast=(30, 120),
           R=(0.003, 0.08), Wa=(40, 200), B=(60, 220), Lb=(80, 300), y0=(20, 150), xl=(-80, -5), w=(1.5, 4))
x0 = np.array([P0[k] for k in X])
LOG = vv.ROOT / ("%s.log" % TAG)
BEST = vv.ROOT / ("%s_best.json" % TAG)
best = [1e9, None]
n = [0]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def cost(x):
    x = np.round(x, 4)
    for i, k in enumerate(X):
        x[i] = min(max(x[i], LIM[k][0]), LIM[k][1])
    P = dict(P0)
    P.update({k: float(v) for k, v in zip(X, x)})
    # геометрические ограничения: резонатор ниже пересечения, пересечение ниже начала раскрыва, раскрыв < платы
    if (P["yc"] + P["Rc"] + P["w"] > P["yx"] or P["yx"] + P["w"] + 2 > P["y0"] or P["Wa"] > P["B"] - 4
            or P["yc"] - P["Rc"] < 3 or P["xl"] + P["w"] > -P["s"] - 1 or P["y0"] > P["Lb"] - 30):
        return 10.0
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        vv.run(DE, P, tag, mesh=MESH, log=lambda *a: None)
        d = np.load(vv.ROOT / "runs" / tag / "data.npz")
        f, g = d["f"], np.abs(d["s11"])
    except Exception as e:
        log("  ошибка", tag, e)
        return 10.0
    v = (1 + g) / (1 - np.minimum(g, 0.999))
    sel = (f >= FA) & (f <= FB)
    vm = float(v[sel].max())
    s2 = (f > 1.15) & (f < 1.85)
    ff, gg = f[s2], g[s2]
    mins = [ff[i] for i in range(1, len(ff) - 1) if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < 0.26]
    out = sum(max(0, 1.3125 - m) + max(0, m - 1.6875) for m in mins)
    J = vm + A.get("wmin", 3.0) * out
    log("  %s x=%s КСВН_max=%.3f мин %s J=%.3f" % (tag, " ".join("%.3f" % q for q in x), vm,
                                                     " ".join("%.3f" % m for m in mins), J))
    if J < best[0]:
        best[0] = J
        best[1] = dict(tag=tag, P=P, vswr_max=vm, J=J)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "J %.3f" % J)
    return J


if __name__ == "__main__":
    DE = vv.start_de()
    log("старт", TAG, MESH, FA, FB, dict(zip(X, x0)))
    step = np.array([STEPS.get(k, 1.0) for k in X]) * A.get("sc", 1.0)
    sim = [x0] + [x0 + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 150)), xatol=0.01, fatol=0.002))
    log("итог", r.fun, r.x, "лучший", best[1]["tag"] if best[1] else None, best[0])
