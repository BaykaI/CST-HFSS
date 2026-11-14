# -*- coding: utf-8 -*-
"""Одна точка: построить, решить, выгрузить S11 и дальнее поле, посчитать метрики.
  run_one.py <метка> [direct=1] [nsw=20] [k=v ...]"""
import json
import sys
import time

import numpy as np

import ant

tag = sys.argv[1]
P = dict(ant.P0)
opt = {}
for a in sys.argv[2:]:
    k, v = a.split("=", 1)
    if k in ("direct", "nsw", "near", "box", "cuts"):
        opt[k] = float(v)
    else:
        P[k] = float(v)
t0 = time.time()
c = ant.Cst(ant.W / "work" / (tag + ".cst"))
ant.build(c, P, direct=bool(opt.get("direct", 0)))
ant.log("построено за %.0f с" % (time.time() - t0))
st = ant.solve(c, P, nsw=int(opt.get("nsw", 20)), near=int(opt.get("near", 0)) or None, box=int(opt.get("box", 10)))
ant.log("решено за %.0f с: %s" % (time.time() - t0, st))
f, s = ant.read_s11(c)
pts = ant.ff_points(5, cuts=bool(opt.get("cuts", 1)))
ff = ant.export_ff(c, pts, tag)
ant.log("дальнее поле выгружено за %.0f с" % (time.time() - t0))
m = ant.metrics(f, s, ff, pts)
ant.log(ant.summary(m))
ant.log("CST эллиптичность в зените:", {k: round(v, 3) for k, v in m["ell_bs_cst"].items()})
ant.log("ширина луча:", m["bw"])
for fq in np.arange(2.0, 2.95, 0.05):
    i = np.argmin(abs(f - fq))
    z = 50 * (1 + s[i]) / (1 - s[i])
    ant.log("  %.3f  S11 %6.1f дБ  Z %6.1f %+6.1fj" % (f[i], 20 * np.log10(abs(s[i])), z.real, z.imag))
np.savez(ant.W / "out" / (tag + "_ff.npz"), f=f, s11=s, theta=np.array([a for a, _ in pts]),
         phi=np.array([b for _, b in pts]), freqs=np.array(ant.FREQS),
         Et=np.array([ff[q]["Et"] for q in ant.FREQS]), Ep=np.array([ff[q]["Ep"] for q in ant.FREQS]),
         g0=np.array([ff[q]["g0"] for q in ant.FREQS]))
(ant.W / "out" / (tag + ".json")).write_text(json.dumps(dict(P=P, opt=opt, m=m, solve=st), ensure_ascii=False,
                                                         indent=1, default=str), encoding="utf-8")
c.close()
ant.log("DONE %.0f с" % (time.time() - t0))
