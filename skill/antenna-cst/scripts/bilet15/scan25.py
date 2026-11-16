# -*- coding: utf-8 -*-
"""Скан двухплатной схемы на eps 25: размер верхнего патча Ly2 (Wx2 = k*Ly2) и высота h2 при нижнем патче,
настроенном на 1,5 ГГц. Для каждого варианта - лучшая аналитическая цепь (КСВН max в 1355-1645) и полоса
КСВН <= 1,4 после цепи для окна вокруг 1,5 ГГц.
  scan25.py start.json tag"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl
import netopt as no

P0 = dict(dl.DEFAULT)
P0.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
TAG = sys.argv[2]
GRID = json.loads(sys.argv[3]) if len(sys.argv) > 3 else [(ly2, h2) for h2 in (5.0, 9.0, 14.0) for ly2 in (30.0, 45.0, 60.0, 75.0)]


def net_band(f, s, P, half):
    h, er = P["h1"], P["eps1"]
    m = lambda w: no.ms(w, h=h, er=er)
    z0w, eew = m(P["w"])
    Lp = P["By"] / 2 + P["yp"] - P["Ly1"] / 2 - P["lt"]
    zpl = no.line(50 * (1 + s) / (1 - s), z0w, eew, -Lp, f)
    band = (f >= 1.5 - half) & (f <= 1.5 + half)
    lq = 0.25 * 299.792458 / 1.5 / np.sqrt(eew)

    def g_of(x):
        w1, l1, w2, l2 = x
        if min(w1, w2) < 0.12 or max(w1, w2) > 10 or min(l1, l2) < 0 or l1 + l2 > Lp - 3:
            return None
        z1, e1 = m(w1)
        z2, e2 = m(w2)
        z = no.line(zpl, z1, e1, l1, f)
        z = no.line(z, z2, e2, l2, f)
        z = no.line(z, z0w, eew, Lp - l1 - l2, f)
        return np.abs((z - 50) / (z + 50))
    cost = lambda x: 10 if g_of(x) is None else g_of(x)[band].max()
    r = min((minimize(cost, x0, method="Nelder-Mead", options=dict(maxiter=2500, xatol=1e-4, fatol=1e-7))
             for x0 in ([0.3, lq, 1.0, lq], [0.2, lq * 0.5, 2.0, lq * 0.5], [3.0, lq, 0.5, lq], [0.5, 5, 0.5, 5],
                        [P["w"], 1, P["w"], 1])), key=lambda r: r.fun)
    return (1 + r.fun) / (1 - r.fun), r.x


de = dl.start_de()
out = []
for i, gp in enumerate(GRID):
    P = dict(P0)
    if isinstance(gp, dict):
        P.update(gp)
        P.update(l1=0.0, l2=0.0)
        if "h1" in gp:
            from scipy.optimize import brentq
            P["w"] = round(brentq(lambda w: no.ms(w, h=P["h1"], er=P["eps1"])[0] - 50, 0.02, 30), 3)
        ly2, h2 = P["Ly2"], P["h2"]
    else:
        ly2, h2 = gp
        P.update(Ly2=ly2, Wx2=1.4 * ly2, h2=h2, l1=0.0, l2=0.0)
    tag = "%s_%02d" % (TAG, i)
    o = dl.run(de, P, tag, ff_freqs=[1.5], mesh="tdm3", log=lambda *a: None)
    d = np.load(dl.ROOT / "runs" / tag / "data.npz")
    f, s = d["f"], d["s11"]
    sel = (f > 1.3) & (f < 1.7)
    f, s = f[sel], s[sel]
    v18, _ = net_band(f, s, P, 0.145)
    # наибольшая полуширина окна, в котором цепь даёт КСВН <= 1,4
    best = 0.0
    for half in (0.002, 0.005, 0.01, 0.02, 0.03, 0.045, 0.06, 0.08, 0.1, 0.12, 0.145):
        vv, _ = net_band(f, s, P, half)
        if vv <= 1.4:
            best = half
        else:
            break
    eff = o["eff"]["1.500"][0]
    row = dict(Ly2=ly2, h2=h2, Wx1=P['Wx1'], h1=P['h1'], Ly1=P['Ly1'], vswr18=v18, band14_pct=200 * best / 1.5, eff=eff, t=o["t_min"])
    out.append(row)
    print(time.strftime("%H:%M:%S"), row, flush=True)
    json.dump(out, open(dl.ROOT / ("%s.json" % TAG), "w", encoding="utf-8"), indent=1)
