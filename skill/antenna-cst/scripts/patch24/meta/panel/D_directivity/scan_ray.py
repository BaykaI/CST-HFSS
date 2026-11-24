# -*- coding: utf-8 -*-
"""Скан модели prs_ray: земля 55 (как у патча), лист половины ширины hw, высота hm, проводимость B.
Результат: scan_ray.json и таблицы в stdout."""
import json
import time
import numpy as np
import prs_ray as P

P.TAPER0 = 75.0
t0 = time.time()
M = {f: P.Model(f) for f in (2.40, 2.45, 2.50)}
Bs = [-2.0, -1.0, -0.5, 0.5, 1.0, 2.0]
hms = [12, 15, 20, 25, 30, 35, 40, 45, 50]
hws = [20, 30, 45, 60, 75]
res = []
for hw in hws:
    for hm in hms:
        for B in Bs:
            r = {f: M[f].run(hm, [(hw, B)], gnd=27.5, nb=12) for f in (2.40, 2.45, 2.50)}
            row = dict(hw=hw, hm=hm, B=B, **{"%s_%.2f" % (k, f): float(r[f][k]) for f in r for k in ("dD", "eta", "k45", "Prad", "back_extra")})
            res.append(row)
    print("hw %d готово, %.0f с" % (hw, time.time() - t0), flush=True)
json.dump(res, open("scan_ray.json", "w"), indent=0)
for hw in hws:
    print("\nлист %dx%d мм: прирост D (2,45), дБ | строки hm, столбцы B %s" % (2 * hw, 2 * hw, Bs))
    for hm in hms:
        rr = [r for r in res if r["hw"] == hw and r["hm"] == hm]
        print("  hm %2d: " % hm + " ".join("%+5.2f" % r["dD_2.45"] for r in rr) + "   | КЭ45 " +
              " ".join("%.2f" % r["k45_2.45"] for r in rr) + " | eta " + " ".join("%.2f" % r["eta_2.45"] for r in rr))
