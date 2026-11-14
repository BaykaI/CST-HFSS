# -*- coding: utf-8 -*-
"""Распределение для максимально широкого луча по нормали (синтез по ДН излучателей в решётке, synth.py).
  python wide_beam.py <pp-имя> <метка>  -> итог\\wide_<метка>.json
Ширина луча W = min по плоскостям E (φ 90), H (φ 0), D (φ 45) и частотам 33/34/35 ГГц ширины связной области вокруг
θ = 0, где ДН (по основной поляризации) не ниже максимума − 3 дБ. Ограничения: все излучатели возбуждены (|a| ≥ 0,1),
УБЛ вне главного лепестка ≤ −10 дБ, активный КСВН ≤ 1,5. Варианты: только амплитуды (фазы 0), только фазы (амплитуды 1),
амплитуды и фазы. Амплитуды и фазы одинаковы у излучателей, симметричных относительно осей x и y (луч по нормали)."""
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

from synth import Array, FR, TH, PH, PHr, SIN, DA, beam

HERE = os.path.dirname(os.path.abspath(__file__))
pp, label = sys.argv[1], sys.argv[2]
A = Array(pp)
q = {}
for i, (x, y) in enumerate(A.pos):
    q.setdefault((round(abs(x), 3), round(abs(y), 3)), []).append(i)
groups = list(q.values())
G = len(groups)
CUTS = {"E": 30, "H": 0, "D": 15}                     # индексы φ: 90°, 0°, 45° (шаг 3°)


def pattern(a, f):
    Et, Ep = A.field(a, f)
    Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * SIN).sum() * DA) + 1e-30)


def widths(D):
    """Ширина по −3 дБ (от максимума ДН) в трёх плоскостях; область должна содержать θ = 0."""
    pk = D[TH <= 90].max()
    out = {}
    for nm, ip in CUTS.items():
        io = (ip + 60) % 120
        y = np.r_[D[::-1, io][:-1], D[:, ip]]
        x = np.r_[-TH[::-1][:-1], TH]
        c = 180
        if y[c] < pk - 3:
            out[nm] = 0.0
            continue
        j = c
        while j > 0 and y[j - 1] >= pk - 3:
            j -= 1
        k = c
        while k < len(y) - 1 and y[k + 1] >= pk - 3:
            k += 1
        out[nm] = float(x[k] - x[j])
    return out, pk


def evaluate(a):
    res = {"f": {}}
    W, sll = 1e9, -99
    for f in FR:
        D = pattern(a, f)
        w, pk = widths(D)
        b = beam(D)
        res["f"][f] = {"w": w, "Dpk": float(pk), "D0": float(D[0, 0]), "sll": b["sll"]}
        W = min(W, min(w.values()))
        sll = max(sll, b["sll"])
    res["W"], res["sll"], res["vswr"] = W, sll, A.vswr(a)
    return res


def expand(amp, ph):
    a = np.empty(A.N, complex)
    for g, m, p in zip(groups, amp, ph):
        a[g] = m * np.exp(1j * p)
    return a / abs(a).max()


def J(res):
    return -res["W"] + 2.0 * max(0.0, res["sll"] + 10.0) + 20.0 * max(0.0, res["vswr"] - 1.5)


t0 = time.time()
out = {"pp": pp, "groups": [[int(i) for i in g] for g in groups], "pos": A.pos.tolist(), "cases": {}}
ref = {"равномерное": expand(np.ones(G), np.zeros(G))}
for nm, a in ref.items():
    r = evaluate(a)
    out["cases"][nm] = {"res": r, "amp": np.abs(a).round(3).tolist(), "ph": np.degrees(np.angle(a)).round(1).tolist()}
    print("%-26s W %.0f° | E/H/D 34 ГГц %s | КНД %.2f | УБЛ %.1f | КСВН %.2f" % (nm, r["W"], r["f"]["34"]["w"], r["f"]["34"]["D0"], r["sll"], r["vswr"]), flush=True)
modes = {"только амплитуды": (True, False), "только фазы": (False, True), "амплитуды и фазы": (True, True)}
for nm, (fa, fp) in modes.items():
    bounds = ([(0.1, 1.0)] * G if fa else []) + ([(-np.pi, np.pi)] * (G - 1) if fp else [])

    def unpack(v):
        amp = v[:G] if fa else np.ones(G)
        ph = np.r_[0.0, v[G if fa else 0:]] if fp else np.zeros(G)       # фаза центральной группы - 0
        return expand(amp, ph)

    def f_obj(v):
        return J(evaluate(unpack(v)))
    dd = differential_evolution(f_obj, bounds, popsize=12, maxiter=90, tol=1e-4, seed=3, polish=False, init="latinhypercube",
                                updating="immediate")
    a = unpack(dd.x)
    r = evaluate(a)
    out["cases"][nm] = {"res": r, "amp": np.abs(a).round(3).tolist(), "ph": np.degrees(np.angle(a)).round(1).tolist()}
    print("%-26s W %.0f° | E/H/D 34 ГГц %s | КНД по оси %.2f | УБЛ %.1f | КСВН %.2f  [%.0f с]" % (
        nm, r["W"], r["f"]["34"]["w"], r["f"]["34"]["D0"], r["sll"], r["vswr"], time.time() - t0), flush=True)
json.dump(out, open(os.path.join(HERE, "итог", "wide_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
