# -*- coding: utf-8 -*-
"""Полюса входного импеданса (векторная подгонка): собственные частоты мод по S11.  vf.py тег..."""
import sys
import numpy as np
def vfit(f, H, poles, nit=30):
    s = 1j * f
    for _ in range(nit):
        N = len(poles)
        A = np.zeros((len(s), 2 * N + 2), complex)
        for k, p in enumerate(poles):
            A[:, k] = 1 / (s - p); A[:, N + 2 + k] = -H / (s - p)
        A[:, N] = 1; A[:, N + 1] = s
        Ar = np.vstack([A.real, A.imag]); b = np.concatenate([H.real, H.imag])
        x = np.linalg.lstsq(Ar, b, rcond=None)[0]
        ct = x[N + 2:]
        M = np.diag(poles) - np.outer(np.ones(N), ct)
        poles = np.linalg.eigvals(M.astype(complex))
        poles = np.array([p if p.real < 0 else -p.real + 1j * p.imag for p in poles])   # устойчивость
    N = len(poles)
    A = np.zeros((len(s), N + 2), complex)
    for k, p in enumerate(poles): A[:, k] = 1 / (s - p)
    A[:, N] = 1; A[:, N + 1] = s
    x = np.linalg.lstsq(np.vstack([A.real, A.imag]).astype(float) if False else A, H, rcond=None)[0]
    err = np.sqrt(np.mean(abs(A @ x - H) ** 2) / np.mean(abs(H) ** 2))
    return poles, x[:N], err
def poles_of(tag, npole=5, lo=2.05, hi=2.9):
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    f, s11 = d["f"], d["s11"]; m = (f >= lo) & (f <= hi); f, s11 = f[m], s11[m]
    Z = 50 * (1 + s11) / (1 - s11)
    p0 = -0.03 + 1j * np.linspace(lo + 0.05, hi - 0.05, npole)
    p, r, err = vfit(f, Z, p0)
    o = np.argsort(p.imag)
    return p[o], r[o], err
if __name__ == "__main__":
    for tag in sys.argv[1:]:
        for n in (4, 5, 6):
            p, r, err = poles_of(tag, n)
            print("%-22s N%d ош %.4f | " % (tag, n, err) + "  ".join("%.3f(g%.0f,|r|%.1f)" % (q.imag, -q.real * 1e3, abs(rr)) for q, rr in zip(p, r)))
