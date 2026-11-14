# -*- coding: utf-8 -*-
"""Исследование законов амплитудного распределения по покомпонентному расчёту.
  python explore.py <pp-имя> <прямой вариант для сверки> <шаг, мм> <метка>
-> итог\\laws_<метка>.json, печать таблицы. Сверка: синтез с амплитудами прямого варианта против его полноволнового расчёта."""
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import minimize

from synth import Array, evaluate, FR
from metrics import beam2d, metrics, vs_stats
import laws

HERE = os.path.dirname(os.path.abspath(__file__))
pp, direct, d, label = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
t0 = time.time()
A = Array(pp)
print("загружено %d портов за %.0f с" % (A.N, time.time() - t0), flush=True)

# ---------------- сверка с прямым расчётом
sp = json.load(open(os.path.join(HERE, "specs", direct + ".json"), encoding="utf-8"))
key = {(round(p[0], 3), round(p[1], 3)): p[2] for p in sp["layout"]}
amp_dir = np.array([key[(round(x, 3), round(y, 3))] for x, y in A.pos])
syn = evaluate(A, amp_dir)
ver = {}
print("СВЕРКА с прямым расчётом %s (КНД, УБЛ на 33/34/35 ГГц; акт. КСВН):" % direct)
for c, suf in (("bs", ""), ("E20", "_E20"), ("H20", "_H20"), ("D20", "_D20")):
    n = direct + suf
    if not os.path.exists(os.path.join(HERE, "work", n + "_out", "summary.json")):
        continue
    dd = [beam2d(n, f) for f in FR]
    vw = vs_stats(metrics(n), 33, 35)[0]
    ver[c] = {"direct": [[b["Dmax"], b["sll"]] for b in dd], "synth": [[syn[c][f]["D"], syn[c][f]["sll"]] for f in FR], "vswr_direct": vw}
    print("  %-4s прямой: %s | синтез: %s | КСВН прямой %.2f" % (c, " ".join("%.2f/%.1f" % (b["Dmax"], b["sll"]) for b in dd),
                                                                 " ".join("%.2f/%.1f" % (syn[c][f]["D"], syn[c][f]["sll"]) for f in FR), vw), flush=True)
print("  синтез: акт. КСВН по всем лучам %.2f" % syn["vswr"])


def row(name, a, r):
    return {"name": name, "amp": [round(float(v), 4) for v in a], "Dbs": round(r["Dbs"], 2), "worst": round(r["worst"], 2),
            "vswr": round(r["vswr"], 2), "cases": {c: {"sll": max(r[c][f]["sll"] for f in FR), "D": [round(r[c][f]["D"], 2) for f in FR],
                                                        "sll_at": [r[c][f]["sll_at"] for f in FR]} for c in ("bs", "E20", "H20", "D20")}}


# ---------------- каталог законов
res = []
for name, a in laws.catalog(A.pos, d).items():
    r = evaluate(A, a)
    res.append(row(name, a, r))
    c = res[-1]["cases"]
    print("%-32s КНД %.2f | УБЛ норм %.1f E20 %.1f H20 %.1f D20 %.1f | худший %.1f | КСВН %.2f" % (
        name, r["Dbs"], c["bs"]["sll"], c["E20"]["sll"], c["H20"]["sll"], c["D20"]["sll"], r["worst"], r["vswr"]), flush=True)

# ---------------- оптимизация: свободные амплитуды по (|x|, |y|) - симметрия четверти
q = {}
for i, (x, y) in enumerate(A.pos):
    q.setdefault((round(abs(x), 3), round(abs(y), 3)), []).append(i)
groups = list(q.values())


def expand(v):
    a = np.empty(A.N)
    for g, val in zip(groups, v):
        a[g] = val
    return a / a.max()


def opt(Dmin, x0, tag):
    best = [None, 1e9]

    def J(z):
        a = expand(np.clip(np.exp(z), 0.03, 1.0))
        r = evaluate(A, a)
        j = r["worst"] + 3.0 * max(0.0, Dmin - r["Dbs"]) + 2.0 * max(0.0, r["vswr"] - 1.5)
        if j < best[1]:
            best[:] = [a, j]
        return j
    z0 = np.log(np.array([x0[g[0]] for g in groups]))
    minimize(J, z0, method="Nelder-Mead", options={"maxfev": 450, "xatol": 0.01, "fatol": 0.02, "initial_simplex": None})
    r = evaluate(A, best[0])
    res.append(row(tag, best[0], r))
    c = res[-1]["cases"]
    print("%-32s КНД %.2f | УБЛ норм %.1f E20 %.1f H20 %.1f D20 %.1f | худший %.1f | КСВН %.2f" % (
        tag, r["Dbs"], c["bs"]["sll"], c["E20"]["sll"], c["H20"]["sll"], c["D20"]["sll"], r["worst"], r["vswr"]), flush=True)


D_ref = syn["Dbs"]
opt(D_ref, amp_dir, "оптим.: КНД не ниже исходного")
opt(D_ref - 0.5, amp_dir, "оптим.: КНД −0,5 дБ")
opt(0.0, amp_dir, "оптим.: без ограничения КНД")
json.dump({"pp": pp, "direct": direct, "pitch": d, "pos": A.pos.tolist(), "verify": ver, "D_ref": D_ref, "laws": res},
          open(os.path.join(HERE, "итог", "laws_%s.json" % label), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("готово за %.0f с" % (time.time() - t0))
