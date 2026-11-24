# -*- coding: utf-8 -*-
"""Разбор перебора (scan_A.json, scan_B.json): лучшие по худшему КЭ в 2,40-2,50, по ширине КЭ>=0,7, по близости к цели
(центр 2,44-2,47, Q*d/f 0,9-1,0, Qg мин.), граница «наибольшая fv при данной Qg»; доля вариантов с высокой неопределённостью.
  sur_pick.py scan_A.json [scan_B.json ...]"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = []
for fn in sys.argv[1:]:
    R += json.load(open(os.path.join(HERE, fn) if not os.path.isabs(fn) else fn, encoding="utf-8"))
print("вариантов:", len(R))
m = lambda r, k: r["o"][k][0]
s = lambda r, k: r["o"][k][1]


def desc(r):
    P = r["P"]
    t = "N%d p%.1f a%.1f" % (P["Nm"], P["pm"], P["am"])
    if P.get("rot") == 45:
        t += " py%.1f ay%.1f r45" % (P["pmy"], P["amy"])
    else:
        t += " cc%d cm%.0f" % (P.get("ccut", 0), P.get("cm", 0))
    return t + " g%.0f t%.1f S%.0f" % (P["gm"], P["tm"], P["Sm"])


def line(r):
    o = r["o"]
    e07 = ("%.3f-%.3f(%2.0f)" % (m(r, "E07lo"), m(r, "E07hi"), 1000 * m(r, "E07w"))) if o["p_E07"] > 0.5 else "-"
    return ("%-40s fu %.3f fv %.3f±%.3f Qu %4.1f Qv %4.1f ц %.3f Qg %4.1f Qd/f %.2f | КЭmin %.2f±%.2f | КЭ>=0,7 %-17s | "
            "K~%.3f-%.3f | Dп %.2f | выход %.2f" % (
                desc(r), m(r, "fu"), m(r, "fv"), s(r, "fv"), m(r, "Qu"), m(r, "Qv"), m(r, "cent"), m(r, "Qg"), m(r, "qs"),
                m(r, "Emin"), s(r, "Emin"), e07, m(r, "Klo"), m(r, "Khi"), m(r, "D"), o["extrap"]))


print("\n== лучшие по худшему КЭ на оси в 2,40-2,50 (выход за обучение <= 0,5)")
ok = [r for r in R if r["o"]["extrap"] <= 0.5]
for r in sorted(ok, key=lambda r: -m(r, "Emin"))[:12]:
    print(line(r))
print("\n== лучшие по ширине КЭ>=0,7 (полоса включает 2,45)")
for r in sorted(ok, key=lambda r: -m(r, "E45w"))[:8]:
    print(line(r))
print("\n== ближе всего к цели: центр 2,44-2,47 и Qd/f 0,85-1,05, по возрастанию Qg")
tg = [r for r in ok if 2.43 <= m(r, "cent") <= 2.48 and 0.85 <= m(r, "qs") <= 1.05]
print("   таких вариантов:", len(tg))
for r in sorted(tg, key=lambda r: m(r, "Qg"))[:8]:
    print(line(r))
print("\n== граница: наибольший центр при Qd/f >= 0,85 в зависимости от Qg")
for q0, q1 in ((7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 14)):
    c = [r for r in ok if q0 <= m(r, "Qg") < q1 and m(r, "qs") >= 0.85]
    if c:
        b = max(c, key=lambda r: m(r, "cent"))
        print("   Qg %2d-%2d: n %4d, наибольший центр %.3f | %s" % (q0, q1, len(c), m(b, "cent"), desc(b)))
    else:
        print("   Qg %2d-%2d: нет вариантов с Qd/f >= 0,85" % (q0, q1))
print("\n== граница: наибольшая fv при Qg в интервале (все варианты)")
for q0, q1 in ((7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 14)):
    c = [r for r in ok if q0 <= m(r, "Qg") < q1]
    if c:
        b = max(c, key=lambda r: m(r, "fv"))
        print("   Qg %2d-%2d: n %4d, наибольшая fv %.3f±%.3f, fu %.3f | %s" % (q0, q1, len(c), m(b, "fv"), s(b, "fv"),
                                                                           m(b, "fu"), desc(b)))
print("\n== наибольшая неопределённость (СКО fv ансамбля) среди вариантов с КЭmin >= 0,45")
c = [r for r in R if m(r, "Emin") >= 0.45]
for r in sorted(c, key=lambda r: -(s(r, "fv") + 0.01 * r["o"]["extrap"]))[:8]:
    print(line(r))
