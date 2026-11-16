# -*- coding: utf-8 -*-
"""Цепь на вертикальном участке полосковой линии Вивальди по расчёту CST без цепи (тег), калибровка по порту.
От порта: линия w (lp), секция 2 (w2, l2), секция 1 (w1, l1), далее линия w к повороту.
  netfor_viv.py tag out.json [fa=1.3025 fb=1.6975 lmax=42 wlo=0.8 whi=9]"""
import json
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import netopt as no
import cst.results as cr

tag, outp = sys.argv[1], sys.argv[2]
A = {k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[3:])}
FA, FB, LMAX = A.get("fa", 1.3025), A.get("fb", 1.6975), A.get("lmax", 42.0)
WLO, WHI = A.get("wlo", 0.8), A.get("whi", 9.0)
R = r"C:\WORK\viv20\runs\%s" % tag
P = json.load(open(R + r"\metrics.json", encoding="utf-8"))["params"]
d = np.load(R + r"\data.npz")
f, s = d["f"], d["s11"]
sel = (f > 1.2) & (f < 1.8)
f, s = f[sel], s[sel]
m3 = cr.ProjectFile(R + "\\" + tag + ".cst", allow_interactive=True).get_3d()
pv = {}
for key, name in (("z", "Line Impedance"), ("e", "Effective Dielectric Constant")):
    t = "1D Results\\Port Information\\" + name + "\\1(1)"
    it = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
    x, y = np.array(it.get_xdata()), np.array([complex(q) for q in it.get_ydata()])
    pv[key] = float(np.real(y[np.argmin(abs(x - 1.5))]))
zh, eh = no.ms(P["w"], h=P["h"], er=P["eps"])
kz, ke = pv["z"] / zh, pv["e"] / eh


def m(w):
    z, e = no.ms(w, h=P["h"], er=P["eps"])
    return z * kz, e * ke


z0w, eew = m(P["w"])
zport = 50 * (1 + s) / (1 - s)
band = (f >= FA) & (f <= FB)
lp = P.get("lp", 3.0)


def g_of(x):
    w1, l1, w2, l2 = x
    if min(w1, w2) < WLO or max(w1, w2) > WHI or min(l1, l2) < 0.5 or l1 + l2 > LMAX:
        return None
    zpl = no.line(zport, z0w, eew, -(lp + l1 + l2), f)       # антенна, видимая с плоскости над цепью
    z1, e1 = m(w1)
    z2, e2 = m(w2)
    z = no.line(zpl, z1, e1, l1, f)
    z = no.line(z, z2, e2, l2, f)
    z = no.line(z, z0w, eew, lp, f)
    return np.abs((z - 50) / (z + 50))


cost = lambda x: 10 if g_of(x) is None else g_of(x)[band].max()
lq = 0.25 * 299.792458 / 1.5 / np.sqrt(eew)
best = None
rng = np.random.default_rng(1)
for k in range(80):
    x0 = [rng.uniform(WLO, WHI), rng.uniform(2, lq), rng.uniform(WLO, WHI), rng.uniform(2, lq)]
    r = minimize(cost, np.array(x0), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-4, fatol=1e-7))
    if best is None or r.fun < best.fun:
        best = r
x = best.x
Q = dict(P)
Q.update(lp=lp, w1=float(x[0]), l1=float(x[1]), w2=float(x[2]), l2=float(x[3]))
json.dump(dict(P=Q), open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("kz %.3f ke %.3f; без цепи КСВН %.3f; прогноз с цепью КСВН %.3f в %.4f-%.4f; цепь %s" % (
    kz, ke, ((1 + abs(s[band])) / (1 - abs(s[band]))).max(), (1 + best.fun) / (1 - best.fun), FA, FB, np.round(x, 2)))
