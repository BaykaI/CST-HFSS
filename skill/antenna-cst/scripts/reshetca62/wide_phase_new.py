# -*- coding: utf-8 -*-
"""Расширение луча одними фазами: способы из литературы и без ограничения симметрии.
  python wide_phase_new.py <метка C3|B4|C1> <режим> [итераций] [seed]
  режимы: anal - аналитические законы (полином r²+r⁴, раздельный x²/y², конус r, пирамида |x|+|y|, спираль + r²);
          free - дифференциальная эволюция по фазам всех излучателей (N−1 переменных, без симметрии), старт с лучших;
-> итог\wphase_<метка>_<режим>[_s<seed>].json"""
import glob
import itertools
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

from synth import Array
from wide_lib import evaluate

HERE = os.path.dirname(os.path.abspath(__file__))
ARR = {"C3": "pp_g25_d8_S", "B4": "pp_g32_d6p8_S", "C1": "pp_p20_d8_S"}
lab, mode = sys.argv[1], sys.argv[2]
NIT = int(sys.argv[3]) if len(sys.argv) > 3 else 300
SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 1
A = Array(ARR[lab])
x, y = A.pos[:, 0], A.pos[:, 1]
r = np.hypot(x, y)
R = r.max()
ctr = int(np.argmin(r))


def ok(res):
    return res["dip"] < 0.01 and res["ripple"] <= 3.05 and res["sll"] <= -9.45 and res["vswr"] <= 1.5


MARG = mode == "freem"                 # с запасом: пульсация ≤ 2 дБ, УБЛ ≤ −10,5 дБ, чтобы решение пережило ошибки каналов
RIPT, SLT = (2.0, -10.5) if MARG else (3.0, -10.0)


ROB = mode == "freer"                  # робастно: среднее по 8 фиксированным реализациям ошибок 2,5° / 0,25 дБ и номиналу
_rg = np.random.default_rng(777)
ERR = [np.ones(A.N)] + [np.exp(1j * np.radians(_rg.normal(0, 2.5, A.N))) * 10 ** (_rg.normal(0, 0.25, A.N) / 20) for _ in range(8)]


def J(a):
    if ROB:
        return float(np.mean([J1(a * e) for e in ERR]))
    return J1(a)


def J1(a):
    res = evaluate(A, a)
    return (-res["W"] + 3.0 * res["dip"] + 12.0 * max(0.0, res["sll"] - SLT) + 80.0 * max(0.0, res["vswr"] - 1.5)
            + 15.0 * max(0.0, res["ripple"] - RIPT))


def rec(a, tag):
    res = evaluate(A, a)
    return {"tag": tag, "ok": ok(res), "W": res["W"], "D0": res["D0"], "sll": res["sll"], "ripple": res["ripple"], "vswr": res["vswr"],
            "dip": res["dip"], "w34": res["f"]["34"]["w"], "ph": np.degrees(np.angle(a)).round(1).tolist()}


def best_known():
    c = []
    for f in glob.glob(os.path.join(HERE, "итог", "wide*_%s_phase*.json" % lab)) + glob.glob(os.path.join(HERE, "итог", "wphase_%s_free*.json" % lab)):
        d = json.load(open(f, encoding="utf-8"))
        if "ph" in d:
            c.append(np.exp(1j * np.radians(d["ph"])))
        elif "best" in d:
            c.append(np.exp(1j * np.radians(d["best"]["ph"])))
    return c


t0 = time.time()
out = {"lab": lab, "mode": mode, "N": A.N}
if mode == "anal":
    u, v = x / R, y / R
    rn = r / R
    th = np.arctan2(y, x)
    fam = {
        "квадр. r²": lambda p: p[0] * rn ** 2,
        "полином r²+r⁴": lambda p: p[0] * rn ** 2 + p[1] * rn ** 4,
        "раздельный x²/y²": lambda p: p[0] * u ** 2 + p[1] * v ** 2,
        "конус r": lambda p: p[0] * rn,
        "пирамида |x|+|y|": lambda p: p[0] * (abs(u) + abs(v)),
        "r² + x²y²": lambda p: p[0] * rn ** 2 + p[1] * (u * v) ** 2,
        "спираль m=1 + r²": lambda p: th + p[0] * rn ** 2,
        "спираль m=2 + r²": lambda p: 2 * th + p[0] * rn ** 2,
        "седло x²−y² + r²": lambda p: p[0] * rn ** 2 + p[1] * (u ** 2 - v ** 2),
        "Барkер/бинарный": None,
    }
    G1 = np.radians(np.arange(-720, 721, 15))
    G2 = np.radians(np.arange(-720, 721, 30))
    out["fam"] = {}
    for nm, f in fam.items():
        best = None
        if f is None:              # бинарные фазы 0/180°: перебор по группам симметрии (2^(G−1))
            q = {}
            for i, (a_, b_) in enumerate(A.pos):
                q.setdefault((round(abs(a_), 3), round(abs(b_), 3)), []).append(i)
            groups = list(q.values())
            for bits in itertools.product((0, 1), repeat=len(groups) - 1):
                ph = np.zeros(A.N)
                for g, b in zip(groups[1:], bits):
                    ph[g] = np.pi * b
                a = np.exp(1j * ph)
                j = J(a)
                if best is None or j < best[0]:
                    best = (j, a)
        else:
            npar = f.__code__.co_consts and (2 if "p[1]" in str(fam) else 1)
            import inspect
            npar = 2 if "p[1]" in inspect.getsource(f) else 1
            grid = itertools.product(G2, G2) if npar == 2 else ((g,) for g in G1)
            for p in grid:
                a = np.exp(1j * f(p))
                j = J(a)
                if best is None or j < best[0]:
                    best = (j, a)
        out["fam"][nm] = rec(best[1], nm)
        o = out["fam"][nm]
        print("%-20s W %5.1f КНД %5.2f УБЛ %6.2f пульс %.2f КСВН %.2f %s" % (nm, o["W"], o["D0"], o["sll"], o["ripple"], o["vswr"],
                                                                          "ДОПУСТИМО" if o["ok"] else ""), flush=True)
else:
    others = [i for i in range(A.N) if i != ctr]

    def unpack(vv):
        ph = np.zeros(A.N)
        ph[others] = vv
        return np.exp(1j * ph)

    def pack(a):
        return np.angle(a[others] / a[ctr])

    init = None
    kn = best_known()
    if kn:
        rng = np.random.default_rng(SEED)
        P = 12 * len(others)
        pop = [pack(a) for a in kn]
        while len(pop) < P:
            b = pack(kn[rng.integers(len(kn))]) if rng.random() < 0.3 else rng.uniform(-np.pi, np.pi, len(others))
            if rng.random() < 0.3:
                b = b + rng.normal(0, 0.5, len(others))
            pop.append(np.angle(np.exp(1j * b)))
        init = np.array(pop[:P])
    dd = differential_evolution(lambda vv: J(unpack(vv)), [(-np.pi, np.pi)] * len(others), popsize=12, maxiter=NIT, tol=0,
                                seed=SEED, polish=False, init=init if init is not None else "latinhypercube", updating="immediate",
                                mutation=(0.5, 1.0), recombination=0.7)
    out["best"] = rec(unpack(dd.x), "free")
    o = out["best"]
    print("free %s: W %.1f КНД %.2f УБЛ %.2f пульс %.2f КСВН %.2f ok=%s" % (lab, o["W"], o["D0"], o["sll"], o["ripple"], o["vswr"], o["ok"]))
out["t_s"] = time.time() - t0
json.dump(out, open(os.path.join(HERE, "итог", "wphase_%s_%s%s.json" % (lab, mode, "_s%d" % SEED if mode.startswith("free") else "")),
                    "w", encoding="utf-8"), ensure_ascii=False)
print("готово %.0f с" % out["t_s"])
