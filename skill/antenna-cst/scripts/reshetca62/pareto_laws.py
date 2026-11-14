# -*- coding: utf-8 -*-
"""Граница Парето «КНД по нормали - худший УБЛ (нормаль + 3 направления 20°, 33-35 ГГц)» для амплитудного распределения.
  python pareto_laws.py <pp-имя> <метка> [порогов КНД]
Амплитуды свободны в пределах симметрии четверти (|x|, |y|), 0,05…1; штраф за активный КСВН > 1,5.
Для каждого порога D_min ищется min худшего УБЛ при КНД ≥ D_min (дифференциальная эволюция).
-> итог\\pareto_<метка>.json"""
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

from synth import Array, evaluate, FR

HERE = os.path.dirname(os.path.abspath(__file__))
pp, label = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 6
A = Array(pp)
q = {}
for i, (x, y) in enumerate(A.pos):
    q.setdefault((round(abs(x), 3), round(abs(y), 3)), []).append(i)
groups = list(q.values())


def expand(v):
    a = np.empty(A.N)
    for g, val in zip(groups, v):
        a[g] = val
    return a / a.max()


Du = evaluate(A, np.ones(A.N))["Dbs"]
targets = [Du - k for k in np.linspace(0.05, 1.5, K)]
front = []
t0 = time.time()
for Dmin in targets:
    def J(v):
        r = evaluate(A, expand(v))
        return r["worst"] + 4.0 * max(0.0, Dmin - r["Dbs"]) + 2.0 * max(0.0, r["vswr"] - 1.5)
    res = differential_evolution(J, [(0.05, 1.0)] * len(groups), popsize=10, maxiter=50, tol=1e-3, seed=1, polish=False,
                                 init="latinhypercube", updating="immediate")
    a = expand(res.x)
    r = evaluate(A, a)
    rec = {"Dmin": round(Dmin, 2), "Dbs": round(r["Dbs"], 2), "worst": round(r["worst"], 2), "vswr": round(r["vswr"], 2),
           "amp": [round(float(v), 3) for v in a], "cases": {c: max(r[c][f]["sll"] for f in FR) for c in ("bs", "E20", "H20", "D20")}}
    front.append(rec)
    print("КНД ≥ %.2f: КНД %.2f, худший УБЛ %.2f (норм %.1f E20 %.1f H20 %.1f D20 %.1f), КСВН %.2f  [%.0f с]" % (
        Dmin, r["Dbs"], r["worst"], *[rec["cases"][c] for c in ("bs", "E20", "H20", "D20")], r["vswr"], time.time() - t0), flush=True)
json.dump({"pp": pp, "D_uniform": Du, "pos": A.pos.tolist(), "front": front},
          open(os.path.join(HERE, "итог", "pareto_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
