# -*- coding: utf-8 -*-
"""Совместная подгонка трёхслойной антенны на FR4 с полосковой запиткой: CST считает антенну с линией 50 Ом
(без цепи), лучшая двухсекционная цепь на линии перед патчем подбирается аналитически (линия на FR4 h1).
Цель: max КСВН после цепи в окне fa..fb + штраф за КПД излучения < effmin + штраф за провалы КСВН вне полосы.
  opt_joint_ms.py tag start.json [vars=...] [mesh=tdm3 fa=1.355 fb=1.645 effmin=0.7 wmin=3 maxfev=150 sc=1]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize, brentq

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl
import netopt as no

TAG = sys.argv[1]
P0 = dict(dl.DEFAULT)
P0.update(json.load(open(sys.argv[2], encoding="utf-8"))["P"])
A = {}
for a in sys.argv[3:]:
    k, v = a.split("=", 1)
    A[k] = v
X = A.pop("vars", "Ly1,Wx1,Ly2,Wx2,h1,h2,ins").split(",")
MESHN = A.pop("mesh", "tdm3")
A = {k: float(v) for k, v in A.items()}
FA, FB = A.get("fa", 1.355), A.get("fb", 1.645)
EFFMIN = A.get("effmin", 0.7)
STEPS = dict(Ly1=2, Wx1=4, Ly2=3, Wx2=5, h1=0.5, h2=1.5, ins=2, yp=4)
LIM = dict(Ly1=(5, 120), Wx1=(5, 140), Ly2=(5, 140), Wx2=(5, 160), h1=(0.8, 12), h2=(2, 40), ins=(0, 30),
           yp=(-40, 60))
FF = [1.365, 1.5, 1.635]
LOG = dl.ROOT / ("%s.log" % TAG)
BEST = dl.ROOT / ("%s_best.json" % TAG)
best = [1e9, None]
n = [0]
netx = [None]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


def w50(h, er):
    return brentq(lambda w: no.ms(w, h=h, er=er)[0] - 50.0, 0.05 * h, 10 * h)


def port_cal(tag, P):
    """Поправки модели линии по порту CST: kz = Z0(CST)/Z0(Хаммерстад), ke = eeff(CST)/eeff(Хаммерстад)."""
    import cst.results as cr
    m3 = cr.ProjectFile(str(dl.ROOT / "runs" / tag / (tag + ".cst")), allow_interactive=True).get_3d()
    out = {}
    for key, name in (("z", "Line Impedance"), ("e", "Effective Dielectric Constant")):
        t = "1D Results\\Port Information\\%s\\1(1)" % name
        it = m3.get_result_item(t, run_id=max(m3.get_run_ids(t)))
        x, y = np.array(it.get_xdata()), np.array([complex(q) for q in it.get_ydata()])
        out[key] = float(np.real(y[np.argmin(abs(x - 1.5))]))
    zh, eh = no.ms(P["w"], h=P["h1"], er=P["eps1"])
    return out["z"] / zh, out["e"] / eh


CAL = [1.0, 1.0]


def best_net(f, s, P):
    h, er = P["h1"], P["eps1"]

    def m(w):
        z, e = no.ms(w, h=h, er=er)
        return z * CAL[0], e * CAL[1]
    z0w, eew = m(P["w"])
    Lp = P["By"] / 2 + P["yp"] - P["Ly1"] / 2 - P["lt"]          # порт -> начало патча (плоскость цепи)
    zpl = no.line(50 * (1 + s) / (1 - s), z0w, eew, -Lp, f)
    band = (f >= FA) & (f <= FB)
    wmax = min(4.0 * P["w"], 0.35 * P["Wx1"])

    NS = int(A.get("nsec", 2))

    def g_of(x):
        ws, ls = x[0::2], x[1::2]
        if min(ws) < A.get("wmin_net", 0.4) or max(ws) > wmax or min(ls) < 0 or sum(ls) > Lp - 3:
            return None
        z = zpl
        for wk, lk in zip(ws, ls):          # от патча к порту: секция 1, 2, 3
            zk, ek = m(wk)
            z = no.line(z, zk, ek, lk, f)
        z = no.line(z, z0w, eew, Lp - sum(ls), f)
        return np.abs((z - 50) / (z + 50))

    def cost(x):
        g = g_of(x)
        return 10 if g is None else g[band].max()
    lq = 0.25 * 299.792458 / 1.5 / np.sqrt(eew)
    w = P["w"]
    base = [[w * 2, w * 1.4, w * 1.1], [w * 0.5, w * 0.7, w * 0.9], [w * 2.5, w * 1.5, w * 1.2],
            [w * 0.4, w * 0.7, w * 0.85], [w * 3, w * 0.6, w * 2]]
    starts = []
    for ws in base:
        for lf in (0.5, 0.9):
            x = []
            for k in range(NS):
                x += [ws[k], lq * lf]
            starts.append(np.array(x))
    if netx[0] is not None and len(netx[0]) == 2 * NS:
        starts.insert(0, netx[0])
    rng = np.random.default_rng(1)
    for k in range(int(A.get("nrand", 40))):        # случайные старты: внутренний подбор цепи многоэкстремален
        x = []
        for j in range(NS):
            x += [rng.uniform(A.get("wmin_net", 0.4), min(wmax, 8.0)), rng.uniform(1, lq * 1.2)]
        starts.append(np.array(x))
    cap = []
    for k in range(NS):
        cap += [wmax, Lp / NS - 2]
    starts = [np.minimum(x, cap) for x in starts]
    r = min((minimize(cost, x, method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-4, fatol=1e-7))
             for x in starts), key=lambda r: r.fun)
    return r.x, r.fun, g_of(r.x)


def cost(x):
    x = np.round(x, 3)
    for i, k in enumerate(X):
        x[i] = min(max(x[i], LIM[k][0]), LIM[k][1])
    P = dict(P0)
    P.update({k: float(v) for k, v in zip(X, x)})
    P.update(l1=0.0, l2=0.0, l3=0.0)
    P["w"] = round(w50(P["h1"], P["eps1"]), 3)
    if P["h2"] < P["tb2"] + 0.5 or P["By"] / 2 + P["yp"] - P["Ly1"] / 2 - P["lt"] < 15:
        return 10.0
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        o = dl.run(DE, P, tag, ff_freqs=FF, mesh=MESHN, log=lambda *a: None)
        d = np.load(dl.ROOT / "runs" / tag / "data.npz")
        f, s = d["f"], d["s11"]
        sel = (f > 1.25) & (f < 1.78)
        if A.get("cal", 0) > 0:
            CAL[0], CAL[1] = port_cal(tag, P)
        nx, gm, gg = best_net(f[sel], s[sel], P)
    except Exception as e:
        log("  ошибка", tag, e)
        return 10.0
    vm = (1 + gm) / (1 - gm)
    eff = [o["eff"]["%.3f" % q][0] for q in FF]
    ff = f[sel]
    mins = [ff[i] for i in range(1, len(ff) - 1) if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < 0.2]
    out = sum(max(0, 1.365 - mm) + max(0, mm - 1.635) for mm in mins)
    J = vm + 4.0 * max(0.0, EFFMIN - min(eff)) + A.get("wmin", 3.0) * out
    log("  %s x=%s w=%.2f цепь %s КСВН_max=%.3f КПД %s мин %s J=%.3f" % (
        tag, " ".join("%.2f" % q for q in x), P["w"], " ".join("%.2f" % q for q in nx), vm,
        " ".join("%.2f" % e for e in eff), " ".join("%.3f" % mm for mm in mins), J))
    if J < best[0]:
        best[0] = J
        netx[0] = nx
        Q = dict(P)
        Q.update(w1=float(nx[0]), l1=float(nx[1]), w2=float(nx[2]), l2=float(nx[3]))
        if len(nx) >= 6:
            Q.update(w3=float(nx[4]), l3=float(nx[5]))
        best[1] = dict(tag=tag, P=Q, vswr_max=vm, eff=eff, J=J)
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "J %.3f" % J)
    return J


if __name__ == "__main__":
    DE = dl.start_de()
    x0 = np.array([P0[k] for k in X])
    log("старт", TAG, MESHN, FA, FB, dict(zip(X, x0)))
    step = np.array([STEPS.get(k, 1.0) for k in X]) * A.get("sc", 1.0)
    sim = [x0] + [x0 + np.eye(len(x0))[i] * step[i] for i in range(len(x0))]
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 150)), xatol=0.02, fatol=0.002))
    log("итог", r.fun, r.x, "лучший", best[1]["tag"] if best[1] else None, best[0])
