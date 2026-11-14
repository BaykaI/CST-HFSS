# -*- coding: utf-8 -*-
"""Строгая проверка ранее найденных широких лучей с отклонением (найдены по мягкому критерию): худший УБЛ по
strict_lib.sll_strict на 33/34/35 ГГц при отклонении 0…Θ через 2° в E-, H- и диагональной плоскостях.
Решения: одни фазы на сектор Θ (wscan, лучшее допустимое), амплитуды и фазы (wboth, xopt refine), кресты одними фазами
(xphase). -> paper/strict_check.json"""
import json
import os
import sys

import numpy as np

BASE = r"C:\WORK\reshetca7"
sys.path.insert(0, BASE)
os.chdir(BASE)
from synth import Array, steer  # noqa: E402
from wide_lib import pattern  # noqa: E402
from strict_lib import sll_strict  # noqa: E402

IT = os.path.join(BASE, "итог")
J = lambda n: json.load(open(os.path.join(IT, n), encoding="utf-8"))
PL = {"E": 90.0, "H": 0.0, "D": 45.0}
fn = os.path.join(BASE, "paper", "strict_check.json")
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {}


def worst(A, a, T):
    w = -99.0
    for t in np.arange(0, T + 0.1, 2.0):
        for pl, ph0 in (PL.items() if t > 0 else [("E", 90.0)]):
            ae = steer(A.pos, a, float(t), ph0)
            for f in ("33", "34", "35"):
                w = max(w, sll_strict(pattern(A, ae, f), float(t), ph0))
    return w


jobs = []
SUMR = J("сводка.json")
for pp in ["pp_p20_d7p2_U", "pp_g36_d7p2_K", "pp_p20_d7p2_D", "pp_p20_d7p2_G", "pp_p20_d8_U", "pp_g21_d7p2_K", "pp_g21_d7p2_P",
           "pp_p20_d7p2_K", "pp_p20_d8_G"]:
    w = J("wscan_%s.json" % pp)
    for T in ("10", "20", "30"):
        ok = [v for v in w.get(T, {}).values() if v and v["ok"]]
        if ok:
            v = max(ok, key=lambda v: v["W"])
            jobs.append(("wscan|%s|%s" % (pp, T), pp, np.exp(1j * np.radians(v["ph"])), int(T), v["W"]))
for f in sorted(os.listdir(IT)):
    if f.startswith("wboth_pp_"):
        d = json.load(open(os.path.join(IT, f), encoding="utf-8"))
        for T in ("10", "20", "30"):
            v = d.get(T)
            if v and v.get("ok") and v.get("margin") != "фазовое":
                jobs.append(("wboth|%s|%s" % (d["pp"], T), d["pp"], np.array(v["amp"]) * np.exp(1j * np.radians(v["ph"])), int(T), v["W"]))
for r in ("U", "K"):
    v = J("xopt_pp_p20_d7p2_%s.json" % r)["20"]["refine"]
    jobs.append(("xopt|pp_p20_d7p2_%s|20" % r, "pp_p20_d7p2_%s" % r, np.array(v["amp"]) * np.exp(1j * np.radians(v["ph"])), 20, v["W"]))
v = J("xphase_pp_p20_d7p2_U.json")["20"]["phase"]
jobs.append(("xphase|pp_p20_d7p2_U|20", "pp_p20_d7p2_U", np.exp(1j * np.radians(v["ph"])), 20, v["W"]))
cache = {}
for key, pp, a, T, W in jobs:
    if key in out:
        continue
    A = cache.setdefault(pp, Array(pp))
    out[key] = {"W": W, "T": T, "sll_strict": worst(A, a, T)}
    json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(key, out[key], flush=True)
print("ГОТОВО", len(out))
