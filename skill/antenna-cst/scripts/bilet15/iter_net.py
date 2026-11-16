# -*- coding: utf-8 -*-
"""Итерационная подстройка цепи на полосковой линии в замкнутом контуре с CST.
Модель линии: Хаммерстад с поправками kz, ke, откалиброванными по линии порта CST (Z0, eeff).
Шаг: расчёт CST с текущей цепью -> де-эмбеддинг через модель текущей цепи -> импеданс в плоскости патча ->
новая цепь (минимакс КСВН в окне fa..fb, ширины в пределах) -> расчёт CST ... до сходимости.
  iter_net.py start.json tag [n=4 mesh=fd fa=1.355 fb=1.645 wlo=0.3 whi=8]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl
import netopt as no

P = dict(dl.DEFAULT)
P.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
TAG = sys.argv[2]
A = {}
for a in sys.argv[3:]:
    k, v = a.split("=", 1)
    A[k] = v
MESH = A.pop("mesh", "fd")
A = {k: float(v) for k, v in A.items()}
FA, FB = A.get("fa", 1.355), A.get("fb", 1.645)
WLO, WHI = A.get("wlo", 0.3), A.get("whi", 8.0)
LOG = dl.ROOT / ("%s.log" % TAG)


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def port_line(prj_path):
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    out = {}
    for key, name in (("z", "Line Impedance"), ("e", "Effective Dielectric Constant")):
        t = "1D Results\\Port Information\\%s\\1(1)" % name
        it = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
        x, y = np.array(it.get_xdata()), np.array([complex(q) for q in it.get_ydata()])
        out[key] = float(np.real(y[np.argmin(abs(x - 1.5))]))
    return out


de = dl.start_de()
best = (1e9, None)
for it in range(int(A.get("n", 4))):
    tag = "%s_%d" % (TAG, it)
    o = dl.run(de, P, tag, mesh=MESH, log=lambda *a: None)
    d = np.load(dl.ROOT / "runs" / tag / "data.npz")
    f, s = d["f"], d["s11"]
    g = np.abs(s)
    v = (1 + g) / (1 - g)
    band = (f >= FA) & (f <= FB)
    vm = float(v[band].max())
    log("  %s: цепь w1 %.2f l1 %.2f w2 %.2f l2 %.2f -> КСВН_max %.3f (в 1365-1635: %.3f)" % (
        tag, P["w1"], P["l1"], P["w2"], P["l2"], vm, o["vswr_max_band"]))
    if vm < best[0]:
        best = (vm, dict(P))
        json.dump(dict(P=P, vswr_max=vm, tag=tag), open(dl.ROOT / ("%s_best.json" % TAG), "w", encoding="utf-8"),
                  indent=1, ensure_ascii=False)
    # калибровка модели линии по порту CST (линия w)
    pl = port_line(dl.ROOT / "runs" / tag / (tag + ".cst"))
    zh, eh = no.ms(P["w"], h=P["h1"], er=P["eps1"])
    kz, ke = pl["z"] / zh, pl["e"] / eh

    def m(w):
        z, e = no.ms(w, h=P["h1"], er=P["eps1"])
        return z * kz, e * ke
    sel = (f > 1.25) & (f < 1.78)
    f2, s2 = f[sel], s[sel]
    z0w, eew = m(P["w"])
    # порт нормирован на 50 Ом, линия z0w: напряжение-ток на порту из S11 при опорном 50 Ом
    zport = 50 * (1 + s2) / (1 - s2)
    Lp = P["By"] / 2 + P["yp"] - P["Ly1"] / 2 - P["lt"] - P.get("lsp", 0.0)
    z = no.line(zport, z0w, eew, -(Lp - P["l1"] - P["l2"]), f2)
    if P["l2"] > 0:
        z2, e2 = m(P["w2"])
        z = no.line(z, z2, e2, -P["l2"], f2)
    if P["l1"] > 0:
        z1, e1 = m(P["w1"])
        z = no.line(z, z1, e1, -P["l1"], f2)
    zpl = z
    b2 = (f2 >= FA) & (f2 <= FB)

    def g_of(x):
        w1, l1, w2, l2 = x
        if min(w1, w2) < WLO or max(w1, w2) > WHI or min(l1, l2) < 0.3 or l1 + l2 > Lp - 3:
            return None
        z1, e1 = m(w1)
        z2, e2 = m(w2)
        zz = no.line(zpl, z1, e1, l1, f2)
        zz = no.line(zz, z2, e2, l2, f2)
        zz = no.line(zz, z0w, eew, Lp - l1 - l2, f2)
        return np.abs((zz - 50) / (zz + 50))
    cost = lambda x: 10 if g_of(x) is None else g_of(x)[b2].max()
    lq = 0.25 * 299.792458 / 1.5 / np.sqrt(eew)
    starts = [[P["w1"], P["l1"], P["w2"], P["l2"]], [0.5, lq, 3.0, lq], [3.0, lq, 0.5, lq], [0.4, lq / 2, 2, lq / 2],
              [P["w"], 1, P["w"], 1]]
    r = min((minimize(cost, np.array(x0, float), method="Nelder-Mead",
                      options=dict(maxiter=3000, xatol=1e-4, fatol=1e-7)) for x0 in starts), key=lambda r: r.fun)
    log("  калибровка kz %.3f ke %.3f; прогноз новой цепи КСВН %.3f: w1 %.2f l1 %.2f w2 %.2f l2 %.2f" % (
        kz, ke, (1 + r.fun) / (1 - r.fun), *r.x))
    P.update(w1=float(r.x[0]), l1=float(r.x[1]), w2=float(r.x[2]), l2=float(r.x[3]))
log("итог", best[0])
