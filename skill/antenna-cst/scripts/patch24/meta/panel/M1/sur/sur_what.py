# -*- coding: utf-8 -*-
"""Оценка заданных вариантов суррогатом (ансамбль) с проверкой геометрии mslib.
  sur_what.py variants.json      (список [тег, {параметры}])  или  sur_what.py '{"Nm":4,...}'
Печать: проверки (check_geom, зазор до стоек, Sm), fu, fv, Qu, Qv, центр, Q*d/f, худший КЭ 2,40-2,50, полоса КЭ>=0,7,
полоса K<=1,4 (оценка), D_полн; СКО ансамбля и выход за обучение."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402
from sur_feat2 import features, full  # noqa: E402
from sur_ens import predict_ens  # noqa: E402

ens = json.load(open(os.path.join(HERE, "sur_ens.json"), encoding="utf-8"))


def evaluate(tag, P, verbose=True):
    F = full(P)
    g = mslib.check_geom(F)
    hc = mslib.hole_clearance(F)
    X = features(P)
    o = predict_ens(X, ens, M=80)
    o["check_geom"] = g
    o["hole"] = hc
    o["Sm"] = F["Sm"]
    o["nr"] = X["nr"]
    if verbose:
        m = lambda k: o[k][0]
        s = lambda k: o[k][1]
        e07 = ("%.3f-%.3f (%2.0f)" % (m("E07lo"), m("E07hi"), 1000 * m("E07w"))) if o["p_E07"] > 0.5 else "-"
        print("%-16s геом '%s' стойки %.2f Sm %.0f колец %d | fu %.3f±%.3f fv %.3f±%.3f Qu %.1f Qv %.1f | центр %.3f "
              "Qg %.1f Qd/f %.2f±%.2f | КЭmin %.2f±%.2f КЭmax %.2f@%.3f КЭ>=0,7 %s p=%.2f | K<=1,4 ~%.3f-%.3f Kmax %.2f | "
              "Dп %.2f | C %.2f/%+.0f | выход %.2f" % (
                  tag, g, hc, F["Sm"], X["nr"], m("fu"), s("fu"), m("fv"), s("fv"), m("Qu"), m("Qv"), m("cent"), m("Qg"),
                  m("qs"), s("qs"), m("Emin"), s("Emin"), m("KEmax"), m("fKEmax"), e07, o["p_E07"], m("Klo"), m("Khi"),
                  m("Kmax"), m("D"), m("Ca"), m("Cph"), o["extrap"]))
    return o


if __name__ == "__main__":
    a = sys.argv[1]
    if a.endswith(".json"):
        L = json.load(open(a, encoding="utf-8-sig"))
    else:
        L = [["вариант", json.loads(a)]]
    for t, P in L:
        evaluate(t, P)
