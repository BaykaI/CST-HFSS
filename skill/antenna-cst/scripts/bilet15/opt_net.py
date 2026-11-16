# -*- coding: utf-8 -*-
"""Подгонка в CST выбранных параметров (по умолчанию согласующая цепь и шлейф) при остальной геометрии
из start.json. Минимакс КСВН в окне fa..fb, Nelder-Mead.
  opt_net.py tag start.json [vars=w1,l1,w2,l2,Lst] [mesh=tdm3 fa=1.355 fb=1.645 maxfev=80]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

TAG = sys.argv[1]
P0 = dict(dl.DEFAULT)
P0.update(json.load(open(sys.argv[2], encoding="utf-8"))["P"])
A = {}
for a in sys.argv[3:]:
    k, v = a.split("=", 1)
    A[k] = v
X = A.pop("vars", "w1,l1,w2,l2,Lst").split(",")
MESHN = A.pop("mesh", "tdm3")
A = {k: float(v) for k, v in A.items()}
FA, FB = A.get("fa", 1.355), A.get("fb", 1.645)
STEPS = dict(w1=0.6, l1=3, w2=0.5, l2=3, Lst=2, Ls=3, Ws=0.4, Ly1=1.5, Ly2=1.5, Wx1=3, Wx2=3, h1=0.6, h2=0.8)
LIM = dict(w1=(0.15, 25), w2=(0.15, 25), l1=(0.5, 80), l2=(0.5, 80), Lst=(5, 60), ins=(0, 30), Ly1=(5, 120), Ly2=(5, 140), Wx1=(5, 140))
x0 = np.array([P0[k] for k in X])
LOG = dl.ROOT / ("%s.log" % TAG)
BEST = dl.ROOT / ("%s_best.json" % TAG)
best = [1e9, None]
n = [0]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def cost(x):
    x = np.round(x, 3)
    for i, k in enumerate(X):
        if k in LIM:
            x[i] = min(max(x[i], LIM[k][0]), LIM[k][1])
    P = dict(P0)
    P.update({k: float(v) for k, v in zip(X, x)})
    Lp = P["By"] / 2 + P["yp"] - P["Ly1"] / 2 - P["lt"] - P.get("lsp", 0.0) if P["feed"] == "ms" else P["By"] / 2 + P["yp"] + P["ys"] - P["lt"]
    if P["l1"] + P["l2"] > Lp - 3:
        return 5.0
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        dl.run(DE, P, tag, mesh=MESHN, log=lambda *a: None)
        d = np.load(dl.ROOT / "runs" / tag / "data.npz")
        fb = np.linspace(FA, FB, 59)
        g = np.interp(fb, d["f"], np.abs(d["s11"]))
    except Exception as e:
        log("  ошибка", tag, e)
        return 5.0
    vm = float(((1 + g) / (1 - g)).max())
    # штраф за провалы КСВН вне полосы 1365-1635 (правило пользователя: минимумы внутри полосы)
    ff, gg = d["f"], np.abs(d["s11"])
    sel = (ff > 1.25) & (ff < 1.78)
    ff, gg = ff[sel], gg[sel]
    mins = [ff[i] for i in range(1, len(ff) - 1) if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < 0.2]
    out = sum(max(0, 1.365 - m) + max(0, m - 1.635) for m in mins)
    pen = A.get("wmin", 0.0) * out
    log("  %s x=%s  КСВН_max=%.3f  минимумы %s" % (tag, " ".join("%.2f" % q for q in x), vm, " ".join("%.3f" % m for m in mins)))
    vm = vm + pen
    if vm < best[0]:
        best[0] = vm
        best[1] = dict(tag=tag, P=P, vswr_max=vm)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "КСВН_max %.3f" % vm)
    return vm


if __name__ == "__main__":
    DE = dl.start_de()
    log("старт", TAG, MESHN, FA, FB, dict(zip(X, x0)))
    step = np.array([STEPS.get(k, 1.0) for k in X]) * A.get("sc", 1.0)
    sim = [x0] + [x0 + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 80)), xatol=0.02, fatol=0.002))
    log("итог", r.fun, r.x, "лучший", best[1]["tag"] if best[1] else None, best[0])
