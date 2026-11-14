# -*- coding: utf-8 -*-
"""Подгонка антенны с питанием через щель (mslot.py), Nelder-Mead по выбранным параметрам.
python opt_ap.py <maxfev> '{"band": [f1, f2], "names": [...], "x0": [...], "step": [...], "fix": {...}, "pfx": "ap"}'
Цель: max КСВН в полосе + штраф за минимумы КСВН < 2 вне полосы (если их нет в полосе - провалы должны быть внутри).
Журнал logs_<pfx>.txt, лучший <pfx>_best.json."""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

import mslot
import vklib

A = json.loads(sys.argv[2])
BAND = tuple(A["band"])
NAMES = A["names"]
PFX = A.get("pfx", "ap")
LOG = mslot.ROOT / ("logs_%s.txt" % PFX)
LIM = dict(Ls=(10, 60), Ws=(0.5, 4), Lst=(2, 30), p=(13, 24), fs=(0.6, 1.0), hf=(0.8, 3), wl=(1, 5))
CACHE, best, n_eval, t0 = {}, [1e9, None], [0], time.time()


def params(x):
    P = dict(mslot.DEFAULT)
    P.update(A.get("fix", {}))
    for n, v in zip(NAMES, x):
        P[n] = round(float(v), 4)
    return P


def cost(x):
    key = tuple(np.round(x, 4))
    if key in CACHE:
        return CACHE[key]
    P = params(x)
    for n in NAMES:
        lo, hi = LIM[n]
        if not lo <= P[n] <= hi:
            return 1e3
    if 14.5 * P["fs"] * P["p"] / 16 > P["p"] - 0.3:
        return 1e3
    n_eval[0] += 1
    tag = "%s%02d" % (PFX, n_eval[0])
    vklib.DEFAULT = P
    o = vklib.run(DE, {}, tag, mesh=mslot.MESH["fd"], log=lambda *a: None)
    f = np.array(o["f"])
    s = np.array(o["s11_re"]) + 1j * np.array(o["s11_im"])
    v = (1 + abs(s)) / (1 - abs(s))
    sel = (f >= BAND[0]) & (f <= BAND[1])
    vmax = float(v[sel].max())
    c = vmax
    m = v <= 2
    i0 = int(np.argmin(np.where(sel, v, 1e9)))
    a = b = i0
    while a > 0 and m[a - 1]:
        a -= 1
    while b < len(f) - 1 and m[b + 1]:
        b += 1
    bw = (f[b] - f[a]) * 1e3 if m[i0] else 0
    line = "%s %s %s | КСВН макс в полосе %.3f | КСВН<=2 %.3f-%.3f (%.0f МГц) | %.1f мин" % (
        time.strftime("%H:%M"), tag, " ".join("%s=%.3f" % (n, P[n]) for n in NAMES), vmax, f[a], f[b], bw,
        (time.time() - t0) / 60)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    if c < best[0]:
        best[0], best[1] = c, P
        (mslot.ROOT / ("%s_best.json" % PFX)).write_text(json.dumps(dict(tag=tag, cost=c, params=P), ensure_ascii=False, indent=1),
                                                       encoding="utf-8")
    CACHE[key] = c
    return c


if __name__ == "__main__":
    vklib.build = mslot.build
    DE = vklib.pl.start_de()
    X0 = A["x0"]
    nd = len(X0)
    init = np.array([X0] + [np.array(X0) + np.eye(nd)[k] * A["step"][k] for k in range(nd)])
    minimize(cost, X0, method="Nelder-Mead",
             options=dict(initial_simplex=init, maxfev=int(sys.argv[1]), xatol=0.05, fatol=0.01))
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("ГОТОВО: %s цель %.3f\n" % (best[1], best[0]))
