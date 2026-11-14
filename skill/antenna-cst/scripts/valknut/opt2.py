# -*- coding: utf-8 -*-
"""Подгонка антенны на метаповерхности (mant.py) Nelder-Mead по выбранным параметрам, цель - batch.metrics:
max(КСВН 2,30-2,65 / 2, КСВН 2,38-2,52 / 1,5) + 0,2*(сумма). Сетка fd.
python opt2.py <maxfev> '{"names": [...], "x0": [...], "step": [...], "fix": {...}, "pfx": "q", "base": "runs/sl_fin/res.json"}'
Журнал logs_<pfx>.txt, лучший <pfx>_best.json."""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

import batch
import mant
import vklib

A = json.loads(sys.argv[2])
batch.B1 = tuple(A.get("B1", batch.B1))   # полоса КСВН<=2
batch.B2 = tuple(A.get("B2", batch.B2))   # полоса КСВН<=1,5
NAMES = A["names"]
PFX = A.get("pfx", "q")
LOG = mant.ROOT / ("logs_%s.txt" % PFX)
LIM = dict(Lp=(14, 34), Wp=(8, 40), yf=(-16, -0.5), p=(13, 22), fs=(0.6, 1.0), rd=(0.8, 8), h1=(0.8, 6), hd=(0.5, 3),
           h2=(1, 8), GND=(70, 140), fsy=(0.6, 1.08), pa=(-90, 90), cc=(0, 8), py=(13, 22), msy=(-5, 5))
base = json.load(open(mant.ROOT / A.get("base", "runs/sl_fin/res.json"), encoding="utf-8"))
base = base.get("params", base)
CACHE, best, n_eval, t0 = {}, [1e9, None], [0], time.time()


def params(x):
    P = dict(mant.DEFAULT)
    P.update(base)
    P.update(A.get("fix", {}))
    for n, v in zip(NAMES, x):
        P[n] = round(float(v), 3)
    return P


def cost(x):
    key = tuple(np.round(x, 3))
    if key in CACHE:
        return CACHE[key]
    P = params(x)
    for n in NAMES:
        lo, hi = LIM[n]
        if not lo <= P[n] <= hi:
            return 1e3
    if 14.5 * P["fs"] * P["p"] / 16 > P["p"] - 0.3:
        return 1e3
    pyy = float(P.get("py") or P["p"])
    if 14.5 * float(P.get("fsy") or P["fs"]) * P["p"] / 16 > pyy - 0.3:     # рисунок по y масштабируется от p
        return 1e3
    if abs(P["yf"]) > P["Lp"] / 2 - max(1.0, P.get("rd", 0) if P.get("hd", 0) > 0 else 1.0):
        return 1e3
    n_eval[0] += 1
    tag = "%s%02d" % (PFX, n_eval[0])
    vklib.DEFAULT = P
    FF = A.get("ff", [])
    try:
        o = vklib.run(DE, {}, tag, ff_freqs=FF, mesh=mant.MESH["fd"], log=lambda *a: None)
        r = batch.metrics(o)
    except Exception as e:  # noqa: BLE001
        with open(LOG, "a", encoding="utf-8") as fh:
            fh.write("%s %s ОШИБКА %r\n" % (time.strftime("%H:%M"), tag, e))
        return 1e3
    c = r["cost"]
    txt = batch.line(tag, P, NAMES, r, (time.time() - t0) / 60)
    if FF:   # круговая поляризация: штраф, если коэффициент эллиптичности на оси ниже цели (нужное направление)
        el = batch.ellip(o)
        sense = A.get("sense", "R")
        kmin = min(k if s == sense else -k for _, s, k in el)
        if A.get("mode") == "wifi":
            # Wi-Fi: КСВН в узкой полосе B2, КЭ на оси и наихудший КЭ в конусе θ <= cone по всем φ и частотам
            kc = batch.ellip_cone(o, A.get("cone", 30), sense)
            kcmin = min(kc)
            c = (r["v2"] / 1.5 + A.get("ell_w", 3.0) * max(0.0, A.get("ell_goal", 0.9) - kmin)
                 + A.get("cone_w", 2.0) * max(0.0, A.get("cone_goal", 0.75) - kcmin)
                 + 0.3 * (1 - kmin) + 0.2 * (1 - kcmin) + 0.5 * max(0.0, r["v2"] - 1.5))
            txt += " | КЭ конус %d° %s" % (A.get("cone", 30), " ".join("%.2f" % q for q in kc))
        else:
            c += A.get("ell_w", 3.0) * max(0.0, A.get("ell_goal", 0.75) - kmin)
        txt += " | ЭЛЛ " + " ".join("%.2f:%s%.2f" % q for q in el) + " | цель+ %.3f" % c
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(txt + "\n")
    if c < best[0]:
        best[0], best[1] = c, P
        (mant.ROOT / ("%s_best.json" % PFX)).write_text(
            json.dumps(dict(tag=tag, cost=c, params=P), ensure_ascii=False, indent=1), encoding="utf-8")
    CACHE[key] = c
    return c


if __name__ == "__main__":
    vklib.build = mant.build
    DE = vklib.pl.start_de()
    X0 = A["x0"]
    nd = len(X0)
    init = np.array([X0] + [np.array(X0) + np.eye(nd)[k] * A["step"][k] for k in range(nd)])
    minimize(cost, X0, method="Nelder-Mead",
             options=dict(initial_simplex=init, maxfev=int(sys.argv[1]), xatol=0.05, fatol=0.005))
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("ГОТОВО: %s цель %.3f\n" % (best[1], best[0]))
