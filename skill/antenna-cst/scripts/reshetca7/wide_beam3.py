# -*- coding: utf-8 -*-
"""Расширение луча с допуском «развала»: УБЛ по области (wide_lib.sll_region), пульсация внутри главного лепестка до 3 дБ
(центр не ниже −3 дБ от максимума - иначе штраф), ширина W - связная область −3 дБ во всех трёх сечениях и трёх частотах.
  python wide_beam3.py <pp-имя> <метка> <режим: amp|phase|both> <КНД_min, дБи или 0> [итераций] [seed] [popsize] [h]
  h - жёсткие штрафы и старт с лучшего из известных решений (wide2_*, wide3_* той же метки, квадратичная фаза)
-> итог\\wide3_<метка>_<режим>_<КНД_min>[_s<seed>][_h].json"""
import glob
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

from synth import Array
from wide_lib import evaluate

HERE = os.path.dirname(os.path.abspath(__file__))
pp, label, mode, Dmin = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
NIT = int(sys.argv[5]) if len(sys.argv) > 5 else 120
SEED = int(sys.argv[6]) if len(sys.argv) > 6 else 5
POP = int(sys.argv[7]) if len(sys.argv) > 7 else 14
HARD = len(sys.argv) > 8 and sys.argv[8] == "h"
A = Array(pp)
q = {}
for i, (x, y) in enumerate(A.pos):
    q.setdefault((round(abs(x), 3), round(abs(y), 3)), []).append(i)
groups = list(q.values())
ctr = int(np.argmin([np.hypot(*A.pos[g[0]]) for g in groups]))
G = len(groups)
fa, fp = mode in ("amp", "both"), mode in ("phase", "both")
others = [i for i in range(G) if i != ctr]
bounds = ([(0.1, 1.0)] * G if fa else []) + ([(-np.pi, np.pi)] * (G - 1) if fp else [])
KS, KV = (12.0, 80.0) if HARD else (2.0, 20.0)


def expand(amp, ph):
    a = np.empty(A.N, complex)
    for g, m, p in zip(groups, amp, ph):
        a[g] = m * np.exp(1j * p)
    return a / abs(a).max()


def unpack(v):
    amp = np.array(v[:G]) if fa else np.ones(G)
    ph = np.zeros(G)
    if fp:
        ph[others] = v[G if fa else 0:]
    return expand(amp, ph)


def J(v):
    r = evaluate(A, unpack(v))
    return (-r["W"] + 3.0 * r["dip"] + KS * max(0.0, r["sll"] + 10.0) + KV * max(0.0, r["vswr"] - 1.5)
            + (6.0 * max(0.0, Dmin - r["D0"]) if Dmin > 0 else 0.0))


def pack(a):
    a = np.asarray(a, complex) / abs(np.asarray(a)).max()
    a0 = a[groups[ctr][0]]
    amp = np.clip([abs(a[g[0]]) for g in groups], 0.1, 1.0)
    ph = np.angle([a[g[0]] / a0 for g in groups])
    return np.r_[amp if fa else [], ph[others] if fp else []]


def starts():
    c = []
    for f in glob.glob(os.path.join(HERE, "итог", "wide2_%s_*.json" % label)) + glob.glob(os.path.join(HERE, "итог", "wide3_%s_*.json" % label)):
        d = json.load(open(f, encoding="utf-8"))
        c.append(np.array(d["amp"]) * np.exp(1j * np.radians(d["ph"])))
    r = np.hypot(A.pos[:, 0], A.pos[:, 1])
    R = r.max()
    ped = 0.4 + 0.6 * np.cos(np.pi / 2 * r / (R * 1.0001)) ** 2
    for b in range(0, 361, 15):
        for m in (np.ones(A.N), ped):
            c.append(m * np.exp(1j * np.radians(b) * (r / R) ** 2))
    return [pack(a) for a in c]


t0 = time.time()
x0 = None
if HARD:
    cand = starts()
    x0 = min(cand, key=J)
    print("старт: J %.2f из %d кандидатов" % (J(x0), len(cand)))
    sys.stdout.flush()
dd = differential_evolution(J, bounds, popsize=POP, maxiter=NIT, tol=0, seed=SEED, polish=False, init="latinhypercube", updating="immediate", x0=x0)
a = unpack(dd.x)
r = evaluate(A, a)
out = {"pp": pp, "mode": mode, "Dmin": Dmin, "res": r, "amp": np.abs(a).round(3).tolist(), "ph": np.degrees(np.angle(a)).round(1).tolist(),
       "pos": A.pos.tolist(), "t_s": time.time() - t0}
json.dump(out, open(os.path.join(HERE, "итог", "wide3_%s_%s_%g%s%s.json" % (label, mode, Dmin, ("_s%d" % SEED) if SEED != 5 else "", "_h" if HARD else "")),
                    "w", encoding="utf-8"), ensure_ascii=False)
print("%s %s КНД≥%g: W %.1f° | 34 ГГц E/H/D %s | КНД по оси %.2f | УБЛ(обл.) %.1f | пульсация %.1f | КСВН %.2f | провал %.2f [%.0f с]" % (
    label, mode, Dmin, r["W"], {k: round(v, 1) for k, v in r["f"]["34"]["w"].items()}, r["D0"], r["sll"], r["ripple"], r["vswr"], r["dip"], time.time() - t0))
