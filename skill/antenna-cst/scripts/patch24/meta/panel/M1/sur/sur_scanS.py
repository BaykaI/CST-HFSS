# -*- coding: utf-8 -*-
"""Малый перебор с размером платы Sm (в модели argC растёт с Sm, это гипотеза для проверки) по лучшим раскладкам."""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sur_what import evaluate  # noqa: E402

BASES = {
    "L4c2": dict(Nm=4, pm=14.3, am=11.8, wm=1.5, ccut=2, cm=2.0),
    "L4c3": dict(Nm=4, pm=14.3, am=12.0, wm=1.5, ccut=3),
    "N5c4": dict(Nm=5, pm=12.5, am=11.0, wm=1.5, ccut=4),
    "N5c3": dict(Nm=5, pm=12.5, am=11.0, wm=1.5, ccut=3),
    "N3c2": dict(Nm=3, pm=15.0, am=13.0, wm=1.5, ccut=2),
    "r45": dict(Nm=3, pm=13.0, am=10.0, pmy=13.0, amy=8.0, wm=1.5, rot=45.0),
}
res = []
for (nm, b), Sm, gm, tm in itertools.product(BASES.items(), (60.0, 66.0, 70.0, 76.0), (11.0, 13.0, 15.0), (0.8, 1.0)):
    if nm == "N5c4" or nm == "N5c3":
        Sm = max(Sm, 66.0)
    P = dict(b, Sm=Sm, gm=gm, tm=tm)
    o = evaluate("%s_S%.0f_g%.0f_t%.1f" % (nm, Sm, gm, tm), P, verbose=False)
    if o["check_geom"] or o["hole"] < 2.3:
        continue
    res.append(dict(nm=nm, P=P, o={k: v for k, v in o.items() if k not in ("ke_all",)}))
json.dump(res, open(os.path.join(HERE, "scan_S.json"), "w", encoding="utf-8"), ensure_ascii=False)
m = lambda r, k: r["o"][k][0]
for r in sorted(res, key=lambda r: -m(r, "Emin"))[:15]:
    o = r["o"]
    e07 = ("%.3f-%.3f(%2.0f)" % (m(r, "E07lo"), m(r, "E07hi"), 1000 * m(r, "E07w"))) if o["p_E07"] > 0.5 else "-"
    print("%-6s S%3.0f g%4.1f t%.1f | fu %.3f fv %.3f Qg %.1f ц %.3f Qd/f %.2f C %.2f/%+.0f | КЭmin %.2f±%.2f КЭ>=0,7 %s | Dп %.2f" % (
        r["nm"], r["P"]["Sm"], r["P"]["gm"], r["P"]["tm"], m(r, "fu"), m(r, "fv"), m(r, "Qg"), m(r, "cent"), m(r, "qs"),
        m(r, "Ca"), m(r, "Cph"), m(r, "Emin"), o["Emin"][1], e07, m(r, "D")))
