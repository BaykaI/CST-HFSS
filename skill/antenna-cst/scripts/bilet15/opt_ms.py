# -*- coding: utf-8 -*-
"""Трёхслойная антенна на FR4: экран / пакет FR4 h1 / патч с полосковой линией / воздух / плата FR4 tb2 / пассивный патч.
Nelder-Mead в CST: цель - max КСВН в окне fa..fb + штраф за КПД излучения ниже effmin (1365/1500/1635)
+ штраф за провалы КСВН вне полосы. Ширина линии 50 Ом пересчитывается по h1 (Хаммерстад).
  opt_ms.py tag start.json [vars=...] [mesh=tdm3 fa fb effmin=0.75 wmin=3 maxfev=150 sc=1]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize, brentq

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl
import netopt as no

TAG = sys.argv[1]
P0 = dict(dl.DEFAULT)
P0.update(json.load(open(sys.argv[2], encoding="utf-8"))["P"])
A = {}
for a in sys.argv[3:]:
    k, v = a.split("=", 1)
    A[k] = v
X = A.pop("vars", "Ly1,Wx1,Ly2,Wx2,h1,h2,ins,wt,lt").split(",")
MESHN = A.pop("mesh", "tdm3")
A = {k: float(v) for k, v in A.items()}
FA, FB = A.get("fa", 1.355), A.get("fb", 1.645)
EFFMIN = A.get("effmin", 0.75)
STEPS = dict(Ly1=2, Wx1=4, Ly2=3, Wx2=5, h1=0.5, h2=1.5, ins=2, wt=1, lt=4, gi=0.3, Bx=10)
LIM = dict(Ly1=(20, 120), Wx1=(20, 140), Ly2=(20, 140), Wx2=(20, 160), h1=(0.8, 12), h2=(2, 40), ins=(0, 30),
           wt=(0.3, 15), lt=(0, 60), gi=(0.2, 5), Bx=(80, 250))
x0 = np.array([P0[k] for k in X])
LOG = dl.ROOT / ("%s.log" % TAG)
BEST = dl.ROOT / ("%s_best.json" % TAG)
best = [1e9, None]
n = [0]
FF = [1.365, 1.5, 1.635]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def w50(h, er):
    return brentq(lambda w: no.ms(w, h=h, er=er)[0] - 50.0, 0.05 * h, 10 * h)


def cost(x):
    x = np.round(x, 3)
    for i, k in enumerate(X):
        x[i] = min(max(x[i], LIM[k][0]), LIM[k][1])
    P = dict(P0)
    P.update({k: float(v) for k, v in zip(X, x)})
    P["w"] = round(w50(P["h1"], P["eps1"]), 3)
    if "Bx" in X:
        P["By"] = P["Bx"]
    if P["h2"] < P["tb2"] + 0.5:
        return 10.0
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        o = dl.run(DE, P, tag, ff_freqs=FF, mesh=MESHN, log=lambda *a: None)
        d = np.load(dl.ROOT / "runs" / tag / "data.npz")
        fb = np.linspace(FA, FB, 59)
        g = np.interp(fb, d["f"], np.abs(d["s11"]))
    except Exception as e:
        log("  ошибка", tag, e)
        return 10.0
    vm = float(((1 + g) / (1 - g)).max())
    eff = [o["eff"]["%.3f" % f][0] for f in FF]
    ff, gg = d["f"], np.abs(d["s11"])
    sel = (ff > 1.25) & (ff < 1.78)
    ff, gg = ff[sel], gg[sel]
    mins = [ff[i] for i in range(1, len(ff) - 1) if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < 0.2]
    out = sum(max(0, 1.365 - m) + max(0, m - 1.635) for m in mins)
    J = vm + 4.0 * max(0.0, EFFMIN - min(eff)) + A.get("wmin", 3.0) * out
    log("  %s x=%s w=%.2f КСВН_max=%.3f КПД %s мин %s J=%.3f" % (
        tag, " ".join("%.2f" % q for q in x), P["w"], vm, " ".join("%.2f" % e for e in eff),
        " ".join("%.3f" % m for m in mins), J))
    if J < best[0]:
        best[0] = J
        best[1] = dict(tag=tag, P=P, vswr_max=vm, eff=eff, J=J)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "J %.3f" % J)
    return J


if __name__ == "__main__":
    DE = dl.start_de()
    log("старт", TAG, MESHN, FA, FB, dict(zip(X, x0)))
    step = np.array([STEPS.get(k, 1.0) for k in X]) * A.get("sc", 1.0)
    sim = [x0] + [x0 + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 150)), xatol=0.02, fatol=0.002))
    log("итог", r.fun, r.x, "лучший", best[1]["tag"] if best[1] else None, best[0])
