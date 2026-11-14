# -*- coding: utf-8 -*-
"""Дошлифовка с запасом по пульсации: python wide_polish2.py <json> [пульсация_макс, дБ=2]
-> <json>_m.json; штраф за провалы внутри луча глубже порога, чтобы решение пережило полноволновой расчёт."""
import json
import os
import sys

import numpy as np
from scipy.optimize import minimize

from synth import Array
from wide_lib import evaluate

src = sys.argv[1]
RIP = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
SLT = float(sys.argv[3]) if len(sys.argv) > 3 else -10.3
d = json.load(open(src, encoding="utf-8"))
A = Array(d["pp"])
mode = d["mode"]
q = {}
for i, (x, y) in enumerate(A.pos):
    q.setdefault((round(abs(x), 3), round(abs(y), 3)), []).append(i)
groups = list(q.values())
ctr = int(np.argmin([np.hypot(*A.pos[g[0]]) for g in groups]))
G = len(groups)
fa, fp = mode in ("amp", "both"), mode in ("phase", "both")
others = [i for i in range(G) if i != ctr]
a0 = np.array(d["amp"]) * np.exp(1j * np.radians(d["ph"]))


def expand(amp, ph):
    a = np.empty(A.N, complex)
    for g, m, p in zip(groups, amp, ph):
        a[g] = m * np.exp(1j * p)
    return a / abs(a).max()


def unpack(v):
    amp = np.clip(np.array(v[:G]), 0.1, 1.0) if fa else np.ones(G)
    ph = np.zeros(G)
    if fp:
        ph[others] = v[G if fa else 0:]
    return expand(amp, ph)


def pack(a):
    a = a / abs(a).max()
    c0 = a[groups[ctr][0]]
    amp = np.clip([abs(a[g[0]]) for g in groups], 0.1, 1.0)
    ph = np.angle([a[g[0]] / c0 for g in groups])
    return np.r_[amp if fa else [], ph[others] if fp else []]


def J(v):
    r = evaluate(A, unpack(v))
    return -r["W"] + 3.0 * r["dip"] + 60.0 * max(0.0, r["sll"] - SLT) + 120.0 * max(0.0, r["vswr"] - 1.5) + 15.0 * max(0.0, r["ripple"] - RIP)


x0 = pack(a0)
r0 = evaluate(A, unpack(x0))
res = minimize(J, x0, method="Nelder-Mead", options={"maxfev": 3000, "xatol": 1e-3, "fatol": 1e-3})
a = unpack(res.x)
r = evaluate(A, a)
out = dict(d, res=r, amp=np.abs(a).round(3).tolist(), ph=np.degrees(np.angle(a)).round(1).tolist())
dst = src[:-5] + "_m.json"
json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False)
print("%s: W %.1f УБЛ %.2f КСВН %.2f -> W %.1f УБЛ %.2f КСВН %.2f пульс. %.1f КНД %.2f [%d оценок] -> %s" % (
    os.path.basename(src), r0["W"], r0["sll"], r0["vswr"], r["W"], r["sll"], r["vswr"], r["ripple"], r["D0"], res.nfev, os.path.basename(dst)))
