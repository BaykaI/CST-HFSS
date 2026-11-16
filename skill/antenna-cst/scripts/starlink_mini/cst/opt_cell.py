# -*- coding: utf-8 -*-
"""Nelder-Mead ячейки Starlink по CST (FD, нормаль).
Цель J = max(K_стU порта R в 10,7-12,7, K_стU порта L в 14,0-14,5) + wa*max(0, AR-3 дБ в своих полосах)
      + wmin*(суммарный выход минимумов |Г_R|,|Г_L| < 0,3 за пределы 10,7-14,5).
  opt_cell.py TAG start.json|- vars=a,b,c [sc=1 maxfev=80 wa=0.1 wmin=2 fix=json]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402
import post  # noqa: E402

TAG = sys.argv[1]
P0 = dict(cell.DEFAULT)
if sys.argv[2] != "-":
    js = json.load(open(sys.argv[2], encoding="utf-8"))
    P0.update(js.get("P", js.get("params", js)))
A = dict(a.split("=", 1) for a in sys.argv[3:])
X = A.pop("vars").split(",")
if "fix" in A:
    P0.update(json.loads(A.pop("fix")))
A = {k: float(v) for k, v in A.items()}
STEPS = dict(t_d=0.15, Ls=0.4, LsB=0.4, yA=0.3, yB=0.3, xA=0.3, lstA=0.3, lstB=0.3, Ws=0.1, b=0.3, wf=0.03,
             D1=0.3, D2=0.3, t_a=0.2, t_rs=0.3, nd2=0.3, rport=0.2, hA=0.4, hB=0.5, s=0.3, rv=0.1, gapc=0.3)
LIM = dict(t_d=(0.2, 1.5), Ls=(3.0, 6.5), LsB=(3.0, 6.5), yA=(-3.5, 0.5), yB=(-0.5, 3.5), xA=(-2.5, 2.5),
           lstA=(0.5, 4.0), lstB=(0.5, 4.0), Ws=(0.25, 0.9), b=(1.0, 3.5), s=(-1.0, 3.0), gapc=(0.3, 2.5), rv=(4.1, 4.6), wf=(0.12, 0.3), D1=(6.0, 8.0),
           D2=(6.0, 8.0), t_a=(1.0, 2.0), t_rs=(2.0, 3.0), nd2=(0.0, 1.5), rport=(3.5, 4.7), hA=(0.0, 3.0),
           hB=(0.0, 3.5))
x0 = np.array([P0[k] for k in X])
LOG = cell.ROOT / ("%s.log" % TAG)
BEST = cell.ROOT / "results" / ("%s_best.json" % TAG)
BEST.parent.mkdir(exist_ok=True)
best = [1e9, None]
n = [0]
cache = {}


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def evaluate(tag):
    o, m = post.analyze(tag)
    f = o["f"]
    rx = (f >= 10.7) & (f <= 12.7)
    tx = (f >= 14.0) & (f <= 14.5)
    # полное отражение на мост: свой порт + утечка в соседний порт моста (развязка)
    eR = np.sqrt(np.abs(o["gR"]) ** 2 + np.abs(o["iso"]) ** 2)
    eL = np.sqrt(np.abs(o["gL"]) ** 2 + np.abs(o["iso"]) ** 2)
    vR, vL = post.vs(eR)[rx].max(), post.vs(eL)[tx].max()
    arR = o["AR_R"][rx].max() if "AR_R" in o else 30
    arL = o["AR_L"][tx].max() if "AR_L" in o else 30
    out = 0.0
    sel = (f > 10.0) & (f < 15.5)
    for g in (eR, eL):
        ff, gg = f[sel], g[sel]
        for i in range(1, len(ff) - 1):
            if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < 0.3:
                out += max(0, 10.7 - ff[i]) + max(0, ff[i] - 14.5)
    J = max(vR, vL) + A.get("wa", 0.1) * (max(0, arR - 3) + max(0, arL - 3)) + A.get("wmin", 2.0) * out
    return J, vR, vL, arR, arL, out


def cost(x):
    x = np.round(x, 3)
    for i, k in enumerate(X):
        x[i] = min(max(x[i], LIM[k][0]), LIM[k][1])
    key = tuple(x)
    if key in cache:
        return cache[key]
    P = dict(P0)
    P.update({k: float(v) for k, v in zip(X, x)})
    if cell.geometry(P)["clash"]:
        cache[key] = 50.0
        return 50.0
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        if key in DONE:
            # повтор после перезапуска: точка уже посчитана в прошлом запуске с тем же TAG
            tag = DONE[key]
            J, vR, vL, arR, arL, out = evaluate(tag)
            log("  повтор %s J=%.3f" % (tag, J))
            if J < best[0]:
                best[0] = J
                best[1] = dict(tag=tag, P=P, J=J, vR=vR, vL=vL, arR=arR, arL=arL)
            cache[key] = J
            return J
        cell.run(DE, P, tag, mesh=A.get("mesh", "fd") if False else "fd", log=lambda *a: None)
        J, vR, vL, arR, arL, out = evaluate(tag)
    except Exception as e:
        log("  ошибка", tag, repr(e)[:200])
        cache[key] = 50.0
        return 50.0
    log("  %s x=%s K_R(Rx)=%.2f K_L(Tx)=%.2f AR %.1f/%.1f мин-вне %.2f J=%.3f" % (
        tag, " ".join("%.3f" % q for q in x), vR, vL, arR, arL, out, J))
    if J < best[0]:
        best[0] = J
        best[1] = dict(tag=tag, P=P, J=J, vR=vR, vL=vL, arR=arR, arL=arL)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "J %.3f" % J)
    cache[key] = J
    return J


DONE = {}
for _m in sorted((cell.ROOT / "runs").glob("%s_[0-9][0-9][0-9]/metrics.json" % TAG)):
    try:
        _p = json.load(open(_m, encoding="utf-8"))["params"]
        _x = np.round(np.array([float(_p[k]) for k in X]), 3)
        DONE[tuple(_x)] = _m.parent.name
        n[0] = max(n[0], int(_m.parent.name.rsplit("_", 1)[1]))
    except Exception:
        pass

if __name__ == "__main__":
    DE = cell.start_de()
    if DONE:
        log("перезапуск: %d посчитанных точек берутся из кэша" % len(DONE))
    log("старт", TAG, dict(zip(X, x0)))
    step = np.array([STEPS.get(k, 0.2) for k in X]) * A.get("sc", 1.0)
    sim = [x0]
    for i in range(len(x0)):
        # шаг с другим знаком, если вершина симплекса упирается в ограничения геометрии
        ok = False
        for sgn_ in (1, -1, 0.5, -0.5, 0.25, -0.25):
            v = x0 + np.eye(len(x0))[i] * step[i] * sgn_
            Q = dict(P0)
            Q.update({k: float(q) for k, q in zip(X, v)})
            if not cell.geometry(Q)["clash"] and all(LIM[k][0] <= q <= LIM[k][1] for k, q in zip(X, v)):
                ok = True
                break
        if not ok:
            log("  ВНИМАНИЕ: вершина %d (%s) упирается в ограничения при любом шаге - старт на границе" % (i + 1, X[i]))
            raise SystemExit(2)
        sim.append(v)
        log("  вершина %d: %s = %.3f" % (i + 1, X[i], v[i]))
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 80)), xatol=0.01, fatol=0.01))
    log("итог", r.fun, "лучший", best[1]["tag"] if best[1] else None, best[0])
