# -*- coding: utf-8 -*-
"""Цепь для антенны, посчитанной без цепи (тег), с откалиброванной моделью линии и отступом lsp от края патча.
  netfor.py tag out.json [lsp=2 fa=1.365 fb=1.635 nsec=2 wlo=0.6 whi=10]"""
import json
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import netopt as no
import cst.results as cr

tag, outp = sys.argv[1], sys.argv[2]
A = {k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[3:])}
LSP, FA, FB, NS = A.get("lsp", 2.0), A.get("fa", 1.365), A.get("fb", 1.635), int(A.get("nsec", 2))
WLO, WHI = A.get("wlo", 0.6), A.get("whi", 10.0)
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
Lp = P["By"] / 2 + P["yp"] - P["Ly1"] / 2 - P["lt"] - LSP
zpl = no.line(50 * (1 + s) / (1 - s), z0w, eew, -Lp, f)
lq = 0.25 * 299.792458 / 1.5 / np.sqrt(eew)
band = (f >= FA) & (f <= FB)


def g_of(x):
    ws, ls = x[0::2], x[1::2]
    if min(ws) < WLO or max(ws) > WHI or min(ls) < 0.3 or sum(ls) > Lp - 3:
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
for k in range(80):
    x0 = []
    for j in range(NS):
        x0 += [rng.uniform(WLO, min(WHI, 8)), rng.uniform(1, lq * 1.2)]
    r = minimize(cost, np.array(x0), method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-4, fatol=1e-7))
    if best is None or r.fun < best.fun:
        best = r
x = best.x
Q = dict(P)
Q.update(lsp=LSP, w1=float(x[0]), l1=float(x[1]), w2=float(x[2]), l2=float(x[3]))
if NS >= 3:
    Q.update(w3=float(x[4]), l3=float(x[5]))
json.dump(dict(P=Q), open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("kz %.3f ke %.3f; прогноз КСВН %.3f в %.3f-%.3f; цепь %s" % (kz, ke, (1 + best.fun) / (1 - best.fun), FA, FB,
                                                               np.round(x, 2)))
