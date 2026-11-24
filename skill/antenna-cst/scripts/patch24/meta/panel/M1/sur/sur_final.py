# -*- coding: utf-8 -*-
"""Итоговая оценка вариантов A_ двумя формами суррогата:
  осторожная (привязка к голому патчу, sur_ens.json) и свободная (со свободным членом, sur_ens_icpt.json).
Проверки mslib: check_geom, зазор до стоек >= 2,3, Sm >= 53, tm из 0,8/1,0/1,5/2,0.
  sur_final.py A_variants.json  -> A_pred.json и печать"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402
import sur_ens as SE  # noqa: E402
from sur_feat2 import features, full  # noqa: E402

E_A = json.load(open(os.path.join(HERE, "sur_ens.json"), encoding="utf-8"))
E_I = json.load(open(os.path.join(HERE, "sur_ens_icpt.json"), encoding="utf-8"))


def pred(X, ens, anchor):
    SE.ANCHOR = anchor
    return SE.predict_ens(X, ens, M=120)


L = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "A_variants.json"), encoding="utf-8-sig"))
out = []
for tag, P in L:
    F = full(P)
    chk = dict(check_geom=mslib.check_geom(F), hole=round(mslib.hole_clearance(F), 2), Sm=F["Sm"],
               tm_ok=float(F["tm"]) in (0.8, 1.0, 1.5, 2.0))
    X = features(P)
    oa = pred(X, E_A, True)
    oi = pred(X, E_I, False)
    out.append(dict(tag=tag, P=P, chk=chk, nr=X["nr"], cons=oa, free=oi))
    print("=" * 140)
    print("%s %s | геом '%s' стойки %.2f Sm %.0f tm ок %s | колец %d" % (tag, json.dumps(P), chk["check_geom"], chk["hole"],
                                                                         chk["Sm"], chk["tm_ok"], X["nr"]))
    for nm, o in (("осторожн.", oa), ("свободн. ", oi)):
        m = lambda k: o[k][0]
        s = lambda k: o[k][1]
        e07 = ("%.3f-%.3f (%2.0f МГц)" % (m("E07lo"), m("E07hi"), 1000 * m("E07w"))) if o["p_E07"] > 0.5 else "нет (p=%.2f)" % o["p_E07"]
        print("  %s fu %.3f fv %.3f±%.3f Qu %4.1f Qv %4.1f | центр %.3f Qg %4.1f Qd/f %.2f±%.2f | C %.2f/%+3.0f | КЭmin(2,40-2,50) "
              "%.2f±%.2f | КЭmax %.2f@%.3f | КЭ>=0,7 %s | K<=1,4 ~%.3f-%.3f | Dп %.2f | выход %.2f" % (
                  nm, m("fu"), m("fv"), s("fv"), m("Qu"), m("Qv"), m("cent"), m("Qg"), m("qs"), s("qs"), m("Ca"), m("Cph"),
                  m("Emin"), s("Emin"), m("KEmax"), m("fKEmax"), e07, m("Klo"), m("Khi"), m("D"), o["extrap"]))
json.dump(out, open(os.path.join(HERE, "A_pred.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
