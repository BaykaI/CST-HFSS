# -*- coding: utf-8 -*-
"""Расширение луча по нормали амплитудно-фазовым распределением (синтез по ДН излучателей в решётке, synth.py).
  python wide_beam2.py <pp-имя> <метка> <режим: amp|phase|both> <КНД_min, дБи или 0> [итераций] [seed] [popsize] [h]
  h - жёсткие штрафы (УБЛ 12/дБ, КСВН 80/ед.) и старт DE с лучшего из известных решений (прежние wide2, квадратичная фаза)
Ширина W - наименьшая по плоскостям E (φ 90°), H (φ 0°), D (φ 45°) и частотам 33/34/35 ГГц ширина связной области вокруг
θ = 0 по уровню −3 дБ от максимума ДН (основная поляризация), с линейной интерполяцией точки −3 дБ.
Ограничения (штрафы): все излучатели возбуждены (|a| ≥ 0,1); УБЛ вне главного лепестка ≤ −10 дБ; активный КСВН ≤ 1,5;
КНД по оси (среднее по полосе) ≥ КНД_min. Амплитуды и фазы одинаковы у излучателей, симметричных относительно осей.
-> итог\\wide2_<метка>_<режим>_<КНД_min>.json"""
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

from synth import Array, FR, TH, PHr, SIN, DA, beam

HERE = os.path.dirname(os.path.abspath(__file__))
pp, label, mode, Dmin = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
NIT = int(sys.argv[5]) if len(sys.argv) > 5 else 120
SEED = int(sys.argv[6]) if len(sys.argv) > 6 else 5
POP = int(sys.argv[7]) if len(sys.argv) > 7 else 14
A = Array(pp)
q = {}
for i, (x, y) in enumerate(A.pos):
    q.setdefault((round(abs(x), 3), round(abs(y), 3)), []).append(i)
groups = list(q.values())
ctr = int(np.argmin([min(np.hypot(*A.pos[g[0]]) for _ in [0]) for g in groups]))     # группа у центра - опорная фаза
G = len(groups)
CUTS = {"E": 30, "H": 0, "D": 15}
X = np.r_[-TH[::-1][:-1], TH]


def pattern(a, f):
    Et, Ep = A.field(a, f)
    Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * SIN).sum() * DA) + 1e-30)


def width_cut(y, lev):
    c = 180
    if y[c] < lev:
        return 0.0, lev - y[c]
    j = c
    while j > 0 and y[j - 1] >= lev:
        j -= 1
    k = c
    while k < len(y) - 1 and y[k + 1] >= lev:
        k += 1
    xl = X[j] - (y[j] - lev) / max(y[j] - y[j - 1], 1e-9) * (X[j] - X[j - 1]) if j > 0 else X[j]
    xr = X[k] + (y[k] - lev) / max(y[k] - y[k + 1], 1e-9) * (X[k + 1] - X[k]) if k < len(y) - 1 else X[k]
    return float(xr - xl), 0.0


def evaluate(a):
    res = {"f": {}}
    W, sll, dip, D0 = 1e9, -99.0, 0.0, []
    for f in FR:
        D = pattern(a, f)
        pk = D[TH <= 90].max()
        w = {}
        for nm, ip in CUTS.items():
            io = (ip + 60) % 120
            y = np.r_[D[::-1, io][:-1], D[:, ip]]
            w[nm], dd = width_cut(y, pk - 3)
            dip = max(dip, dd)
        b = beam(D)
        res["f"][f] = {"w": w, "Dpk": float(pk), "D0": float(D[0, 0]), "sll": b["sll"]}
        W = min(W, min(w.values()))
        sll = max(sll, b["sll"])
        D0.append(float(D[0, 0]))
    res["W"], res["sll"], res["vswr"], res["D0"], res["dip"] = W, sll, A.vswr(a), float(np.mean(D0)), dip
    return res


def expand(amp, ph):
    a = np.empty(A.N, complex)
    for g, m, p in zip(groups, amp, ph):
        a[g] = m * np.exp(1j * p)
    return a / abs(a).max()


fa, fp = mode in ("amp", "both"), mode in ("phase", "both")
others = [i for i in range(G) if i != ctr]
bounds = ([(0.1, 1.0)] * G if fa else []) + ([(-np.pi, np.pi)] * (G - 1) if fp else [])


def unpack(v):
    amp = np.array(v[:G]) if fa else np.ones(G)
    ph = np.zeros(G)
    if fp:
        ph[others] = v[G if fa else 0:]
    return expand(amp, ph)


HARD = len(sys.argv) > 8 and sys.argv[8] == "h"           # жёсткие штрафы УБЛ/КСВН и старт с лучшего известного решения
KS, KV = (12.0, 80.0) if HARD else (2.0, 20.0)


def J(v):
    r = evaluate(unpack(v))
    return (-r["W"] + 3.0 * r["dip"] + KS * max(0.0, r["sll"] + 10.0) + KV * max(0.0, r["vswr"] - 1.5)
            + (6.0 * max(0.0, Dmin - r["D0"]) if Dmin > 0 else 0.0))


def pack(a):
    """Распределение по излучателям -> вектор параметров DE (амплитуды групп, фазы относительно центральной)."""
    a = np.asarray(a, complex) / abs(np.asarray(a)).max()
    a0 = a[groups[ctr][0]]
    amp = np.clip([abs(a[g[0]]) for g in groups], 0.1, 1.0)
    ph = np.angle([a[g[0]] / a0 for g in groups])
    return np.r_[amp if fa else [], ph[others] if fp else []]


def starts():
    """Известные решения той же решётки: прежние wide2_*.json этого режима и законы wide_quad (пьедестал/равномерная + квадр. фаза)."""
    import glob
    c = []
    for f in glob.glob(os.path.join(HERE, "итог", "wide2_%s_*.json" % label)):
        d = json.load(open(f, encoding="utf-8"))
        c.append(np.array(d["amp"]) * np.exp(1j * np.radians(d["ph"])))
    r = np.hypot(A.pos[:, 0], A.pos[:, 1])
    R = r.max()
    ped = 0.4 + 0.6 * np.cos(np.pi / 2 * r / (R * 1.0001)) ** 2
    for b in range(0, 241, 15):
        for m in (np.ones(A.N), ped):
            c.append(m * np.exp(1j * np.radians(b) * (r / R) ** 2))
    return [pack(a) for a in c]


t0 = time.time()
x0 = None
if HARD:
    cand = starts()
    x0 = min(cand, key=J)
    print("старт: J %.2f из %d кандидатов" % (J(x0), len(cand)))
dd = differential_evolution(J, bounds, popsize=POP, maxiter=NIT, tol=0, seed=SEED, polish=False, init="latinhypercube", updating="immediate",
                            x0=x0)
a = unpack(dd.x)
r = evaluate(a)
out = {"pp": pp, "mode": mode, "Dmin": Dmin, "res": r, "amp": np.abs(a).round(3).tolist(), "ph": np.degrees(np.angle(a)).round(1).tolist(),
       "pos": A.pos.tolist(), "t_s": time.time() - t0}
json.dump(out, open(os.path.join(HERE, "итог", "wide2_%s_%s_%g%s%s.json" % (label, mode, Dmin, ("_s%d" % SEED) if SEED != 5 else "", "_h" if HARD else "")), "w", encoding="utf-8"), ensure_ascii=False)
print("%s %s КНД≥%g: W %.1f° | 34 ГГц E/H/D %s | КНД по оси %.2f | УБЛ %.1f | КСВН %.2f | провал %.2f [%.0f с]" % (
    label, mode, Dmin, r["W"], {k: round(v, 1) for k, v in r["f"]["34"]["w"].items()}, r["D0"], r["sll"], r["vswr"], r["dip"], time.time() - t0))
