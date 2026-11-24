# -*- coding: utf-8 -*-
"""Взаимность при сканировании: S(θ, φ+180) = S(θ, φ)^T (два отдельных прогона). Для XD дополнительно симметрия C2."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
def S_of(tag):
    z, m = post.load(tag); n = post.nports(z)
    return z["f"], np.array([[post.g(z, i + 1, j + 1) for j in range(n)] for i in range(n)]).transpose(2, 0, 1), m
for t1, t2 in (("s2_t55_p000", "s2_t55_p180"), ("s2_t55_p090", "s2_t55_p270")):
    f, S1, m1 = S_of(t1); _, S2, m2 = S_of(t2)
    same = all(m1["params"][k] == m2["params"][k] for k in m1["params"] if k not in ("phi",))
    band = ((f >= 10.7) & (f <= 12.7)) | ((f >= 14.0) & (f <= 14.5))
    d_T = np.abs(S2 - S1.transpose(0, 2, 1)).max(axis=(1, 2))
    d_0 = np.abs(S2 - S1).max(axis=(1, 2))
    print("%s / %s (геометрия одинакова: %s): max|S(φ+180) - S(φ)^T| = %.4f (в полосах %.4f); для сравнения max|S(φ+180) - S(φ)| = %.4f" % (
        t1, t2, same, d_T.max(), d_T[band].max(), d_0.max()))
    o1, _ = post.analyze(t1); o2, _ = post.analyze(t2)
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    print("    K полное приём R: %.3f и %.3f; передача L: %.3f и %.3f; |свой| R макс в приёме: %.4f и %.4f" % (
        post.vs(o1["eR"])[rx].max(), post.vs(o2["eR"])[rx].max(), post.vs(o1["eL"])[tx].max(), post.vs(o2["eL"])[tx].max(),
        abs(o1["gR"])[rx].max(), abs(o2["gR"])[rx].max()))
# XD: предсказание φ+180 из данных φ через S^T и сравнение e
for t in ("s4_t55_p090", "s4_t55_p000", "s3_t55_p030"):
    f, S, m = S_of(t)
    r2 = np.sqrt(2)
    vA = np.array([1, -1, 0, 0]) / r2; vB = np.array([0, 0, 1, -1]) / r2
    for s in (-1, 1):
        a = (vA + s * 1j * vB) / r2
        e1 = np.linalg.norm(S @ a, axis=1); e2 = np.linalg.norm(S.transpose(0, 2, 1) @ a, axis=1)
        print("%s s=%+d: max|e(φ) - e(φ+180 по взаимности)| = %.4f" % (t, s, np.abs(e1 - e2).max()))
