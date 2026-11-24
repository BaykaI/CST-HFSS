# -*- coding: utf-8 -*-
"""Окрестность подозрительной частоты: chk_spike.py tag f0 [halfwidth_GHz] [net_json]"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post

tag, f0 = sys.argv[1], float(sys.argv[2])
hw = float(sys.argv[3]) if len(sys.argv) > 3 else 0.03
net = None
if len(sys.argv) > 4:
    js = json.load(open(sys.argv[4], encoding="utf-8"))
    net = [tuple(x) for x in js["net"]]
z, m = post.load(tag)
f = z["f"]; n = post.nports(z)
S = np.array([[post.g(z, i + 1, j + 1) for j in range(n)] for i in range(n)]).transpose(2, 0, 1)
T = np.array([[post.fl(z, mm, j + 1) for j in range(n)] for mm in (1, 2)]).transpose(2, 0, 1)
M = np.concatenate([S, T], axis=1)
L = np.eye(n)[None] - np.matmul(M.conj().transpose(0, 2, 1), M)
ev = np.linalg.eigvalsh(L)
Pm = np.zeros((4, 4)); Pm[0, 1] = Pm[1, 0] = Pm[2, 3] = Pm[3, 2] = 1
rc2 = np.abs(S.transpose(0, 2, 1) - Pm @ S @ Pm).max(axis=(1, 2))
o, _ = post.analyze(tag)
on, _ = post.analyze(tag, net=net) if net else (o, None)
sel = (f >= f0 - hw - 1e-9) & (f <= f0 + hw + 1e-9)
print("f      |S11|   |S21|   |S31|   |T1,1|  |T2,1|  eR(без) eR(цепь) K_R(цепь) eL(без) eL(цепь) lossR   minEig  |S^T-PSP| KE_R  KE_L")
for i in np.where(sel)[0]:
    print("%.3f  %.4f  %.4f  %.4f  %.4f  %.4f  %.4f  %.4f  %6.3f   %.4f  %.4f  %7.4f %7.4f  %.4f   %.3f %.3f" % (
        f[i], abs(S[i, 0, 0]), abs(S[i, 1, 0]), abs(S[i, 2, 0]), abs(T[i, 0, 0]), abs(T[i, 1, 0]),
        o["eR"][i], on["eR"][i], post.vs(on["eR"])[i], o["eL"][i], on["eL"][i], o["loss_R"][i], ev[i, 0], rc2[i],
        on["KE_R"][i], on["KE_L"][i]))
