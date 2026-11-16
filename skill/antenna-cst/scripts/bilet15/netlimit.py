# -*- coding: utf-8 -*-
"""Предел согласования антенны (расчёт CST без цепи) цепью из 2-3 ступеней с откалиброванной моделью линии.
  netlimit.py tag"""
import json
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import netopt as no
import cst.results as cr

tag = sys.argv[1]
P = json.load(open(r"C:\WORK\bilet15\runs\%s\metrics.json" % tag, encoding="utf-8"))["params"]
d = np.load(r"C:\WORK\bilet15\runs\%s\data.npz" % tag)
f, s = d["f"], d["s11"]
sel = (f > 1.25) & (f < 1.78)
f, s = f[sel], s[sel]
m3 = cr.ProjectFile(r"C:\WORK\bilet15\runs\%s\%s.cst" % (tag, tag), allow_interactive=True).get_3d()
pv = {}
for key, name in (("z", "Line Impedance"), ("e", "Effective Dielectric Constant")):
    t = "1D Results\\Port Information\\" + name + "\\1(1)"
    it = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
    x, y = np.array(it.get_xdata()), np.array([complex(q) for q in it.get_ydata()])
    pv[key] = float(np.real(y[np.argmin(abs(x - 1.5))]))
zh, eh = no.ms(P["w"], h=P["h1"], er=P["eps1"])
kz, ke = pv["z"] / zh, pv["e"] / eh


def m(w):
    z, e = no.ms(w, h=P["h1"], er=P["eps1"])
    return z * kz, e * ke


z0w, eew = m(P["w"])
Lp = P["By"] / 2 + P["yp"] - P["Ly1"] / 2 - P["lt"]
zpl = no.line(50 * (1 + s) / (1 - s), z0w, eew, -Lp, f)
lq = 0.25 * 299.792458 / 1.5 / np.sqrt(eew)
print("калибровка kz %.3f ke %.3f, Lp %.1f, lambda/4 %.1f" % (kz, ke, Lp, lq))
for NS in (2, 3):
    for fa, fb in ((1.355, 1.645), (1.365, 1.635)):
        band = (f >= fa) & (f <= fb)

        def g_of(x):
            ws, ls = x[0::2], x[1::2]
            if min(ws) < 0.6 or max(ws) > 10 or min(ls) < 0 or sum(ls) > Lp - 3:
                return None
            z = zpl
            for wk, lk in zip(ws, ls):
                zk, ek = m(wk)
                z = no.line(z, zk, ek, lk, f)
            z = no.line(z, z0w, eew, Lp - sum(ls), f)
            return np.abs((z - 50) / (z + 50))
        cost = lambda x: 10 if g_of(x) is None else g_of(x)[band].max()
        best = None
        rng = np.random.default_rng(1)
        for k in range(60):
            x0 = []
            for j in range(NS):
                x0 += [rng.uniform(0.6, 8), rng.uniform(1, lq * 1.2)]
            r = minimize(cost, np.array(x0), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-4, fatol=1e-7))
            if best is None or r.fun < best.fun:
                best = r
        print("ступеней %d, окно %.3f-%.3f: КСВН %.3f  %s" % (NS, fa, fb, (1 + best.fun) / (1 - best.fun),
                                                            np.round(best.x, 2)), flush=True)
