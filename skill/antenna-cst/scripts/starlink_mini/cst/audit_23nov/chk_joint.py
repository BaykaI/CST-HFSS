# -*- coding: utf-8 -*-
"""Оценка: насколько цепь, подобранная только по нормали (как в opt_cell.evaluate), проигрывает цепи, подобранной
сразу по целевой функции scan_eval: max(K_норм, 1,5·K_скан/2,0). Быстрый расчёт на прореженной сетке частот."""
import os, sys, json, time
import numpy as np
from scipy.optimize import minimize
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post

r2 = np.sqrt(2)
vA = np.array([1, -1, 0, 0]) / r2; vB = np.array([0, 0, 1, -1]) / r2
aR = (vA - 1j * vB) / r2          # sR = -1 для XD
aL = (vA + 1j * vB) / r2


def prep(tag, step):
    z, m = post.load(tag)
    f = z["f"]
    S = np.array([[post.g(z, i + 1, j + 1) for j in range(4)] for i in range(4)]).transpose(2, 0, 1)
    rx = np.where((f >= 10.7 - 1e-6) & (f <= 12.7 + 1e-6))[0][::step]
    tx = np.where((f >= 14.0 - 1e-6) & (f <= 14.5 + 1e-6))[0][::step]
    return dict(fr=f[rx], Sr=S[rx], ft=f[tx], St=S[tx])


def kk(d, net):
    out = []
    for f, S, a in ((d["fr"], d["Sr"], aR), (d["ft"], d["St"], aL)):
        n11, n21, n22 = post.net_s(net, f)
        I = np.eye(4)[None]
        M = np.linalg.inv(I - n22[:, None, None] * S)
        S2 = n11[:, None, None] * I + (n21 ** 2)[:, None, None] * np.matmul(S, M)
        e = np.linalg.norm(S2 @ a, axis=1)
        out.append(float(((1 + e) / (1 - np.minimum(e, 0.999))).max()))
    return out


norm_tag, scans = sys.argv[1], sys.argv[2].split(",")
net0 = [tuple(x) for x in json.load(open(sys.argv[3], encoding="utf-8"))["net"]]
nstart = int(sys.argv[4]) if len(sys.argv) > 4 else 12
fit_scans = sys.argv[5].split(",") if len(sys.argv) > 5 else scans
t0 = time.time()
D4 = {t: prep(t, 4) for t in [norm_tag] + scans}
D1 = {t: prep(t, 1) for t in [norm_tag] + scans}


def report(name, net):
    kn = kk(D1[norm_tag], net)
    s = "%-34s цепь %s | нормаль %.3f/%.3f" % (name, " ".join("%.1f/%.1f" % q for q in net), kn[0], kn[1])
    worst = 0
    for t in scans:
        ks = kk(D1[t], net)
        worst = max(worst, max(ks))
        s += " | %s %.3f/%.3f" % (t, ks[0], ks[1])
    print(s + " | J_общ=%.3f" % max(max(kn), 1.5 * worst / 2.0))


report("как в коде (подбор по нормали)", net0)
report("без цепи", [])


def cost(x, k0lim=None):
    pen = 0.0
    for k in range(2):
        z0, th = x[2 * k], x[2 * k + 1]
        pen += max(0, 30 - z0) + max(0, z0 - 80) + max(0, -th) * 0.1 + max(0, th - 200) * 0.1
    if pen > 0:
        return 10.0 + pen
    net = [(x[0], x[1]), (x[2], x[3])]
    kn = max(kk(D4[norm_tag], net))
    ks = max(max(kk(D4[t], net)) for t in fit_scans)
    J = max(kn, 1.5 * ks / 2.0)
    if k0lim is not None:
        J += 5.0 * max(0.0, kn - k0lim)
    return J


for k0lim in (None, 1.5, 1.3, 1.2):
    rng = np.random.default_rng(3)
    bx, bv = None, 1e9
    starts = [np.array([net0[0][0], net0[0][1], net0[1][0], net0[1][1]])]
    for i in range(nstart):
        starts.append(np.array([rng.uniform(30, 80), rng.uniform(10, 190), rng.uniform(30, 80), rng.uniform(10, 190)]))
    for x0 in starts:
        r = minimize(cost, x0, args=(k0lim,), method="Nelder-Mead", options=dict(maxiter=400, xatol=1e-2, fatol=1e-4))
        if r.fun < bv:
            bv, bx = r.fun, r.x
    report("совместный подбор, K_норм <= %s" % (k0lim if k0lim else "не огр."), [(bx[0], bx[1]), (bx[2], bx[3])])
print("время %.1f с" % (time.time() - t0))
