# -*- coding: utf-8 -*-
"""Подгонка антенны на метаповерхности (Nelder-Mead по Lp, yf, p): цель - КСВН <= 2 в 2,35-2,55 ГГц.
Целевая функция: max КСВН в полосе + штраф, если минимумы КСВН вне полосы (провалы должны стоять внутри).
Журнал: logs_opt.txt (по строке на расчёт), лучший - opt_best.json."""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

import mant
import vklib

ARGS = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
BAND = tuple(ARGS.get("band", (2.35, 2.55)))
CELL = ARGS.get("cell", "")
PFX = ARGS.get("pfx", "opt")
LOG = mant.ROOT / ("logs_%s.txt" % (ARGS.get("pfx", "opt")))
NAMES = ["Lp", "yf", "p", "fs"]
X0 = ARGS.get("x0", [24.0, -6.0, 16.0, 1.0])
STEP = ARGS.get("step", [1.5, 1.5, 1.0, 0.05])
CACHE = {}
best = [1e9, None]
n_eval = [0]
t_start = time.time()


def params(x):
    Lp, yf, p = x[:3]
    P = dict(mant.DEFAULT)
    P.update(Lp=round(float(Lp), 3), yf=round(float(yf), 3), p=round(float(p), 3),
             fs=round(float(x[3]), 4) if len(x) > 3 else 1.0,
             cs=round((float(p) - 1.5) / 52.0, 5))
    if CELL:
        P["cell"] = CELL       # валькнут занимает ячейку с зазором 1,5 мм между соседями
    return P


def cost(x):
    key = tuple(np.round(x, 3))
    if key in CACHE:
        return CACHE[key]
    P = params(x)
    if not (18 <= P["Lp"] <= 34 and -P["Lp"] / 2 + 1.5 <= P["yf"] <= -1.0 and 13 <= P["p"] <= 20
            and 0.7 <= P["fs"] and 14.5 * P["fs"] * P["p"] / 16 <= P["p"] - 0.3):
        return 1e3
    n_eval[0] += 1
    tag = "%s%02d" % (PFX, n_eval[0])
    vklib.DEFAULT = P
    o = vklib.run(DE, {}, tag, mesh=mant.MESH["fd"], log=lambda *a: None)
    f = np.array(o["f"])
    s = np.array(o["s11_re"]) + 1j * np.array(o["s11_im"])
    v = (1 + abs(s)) / (1 - abs(s))
    sel = (f >= BAND[0]) & (f <= BAND[1])
    vmax = float(v[sel].max())
    # локальные минимумы КСВН ниже 2 вне полосы - штраф (провалы должны стоять внутри полосы)
    mins = [i for i in range(1, len(f) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1] and v[i] < 2.5]
    pen = sum(0.5 * min(abs(f[i] - BAND[0]), abs(f[i] - BAND[1])) / 0.1 for i in mins if not sel[i])
    c = vmax + pen
    m = v <= 2
    i0 = int(np.argmin(np.where(sel, v, 1e9)))
    a = b = i0
    while a > 0 and m[a - 1]:
        a -= 1
    while b < len(f) - 1 and m[b + 1]:
        b += 1
    bw = (f[b] - f[a]) * 1e3 if m[i0] else 0
    line = "%s %s Lp=%.3f yf=%.3f p=%.3f fs=%.4f | КСВН макс в полосе %.3f, штраф %.2f, цель %.3f | КСВН<=2 %.3f-%.3f (%.0f МГц) | минимумы %s | %.1f мин от старта" % (
        time.strftime("%H:%M"), tag, P["Lp"], P["yf"], P["p"], P["fs"], vmax, pen, c, f[a], f[b], bw,
        ",".join("%.3f" % f[i] for i in mins), (time.time() - t_start) / 60)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(line + "\n")
    if c < best[0]:
        best[0], best[1] = c, P
        (mant.ROOT / ("%s_best.json" % PFX)).write_text(json.dumps(dict(tag=tag, cost=c, params=P), ensure_ascii=False, indent=1),
                                                 encoding="utf-8")
    CACHE[key] = c
    return c


if __name__ == "__main__":
    vklib.build = mant.build
    DE = vklib.pl.start_de()
    nd = len(X0)
    init = np.array([X0] + [np.array(X0) + np.eye(nd)[k] * STEP[k] for k in range(nd)])
    r = minimize(cost, X0, method="Nelder-Mead",
                 options=dict(initial_simplex=init, maxfev=int(sys.argv[1]) if len(sys.argv) > 1 else 20, xatol=0.1, fatol=0.01))
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write("ГОТОВО: %s цель %.3f\n" % (best[1], best[0]))
