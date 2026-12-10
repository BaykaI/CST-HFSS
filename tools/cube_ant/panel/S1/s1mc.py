# -*- coding: utf-8 -*-
"""Монте-Карло доли годных по чувствительностям (расчёты допусков финалиста), суперпозиция Z(f):
  Z = Z0 [+ (Z_fc - Z0)] + сумма по факторам dZ_k(d_k), dZ_k - квадратичная интерполяция по расчётам -D, 0, +D
  (или линейная по одному расчёту), d_k ~ N(m_k, s_k). Годно: K_стU <= порога в обеих полосах (с краями).
  python s1mc.py финалист префикс_допусков [--n=20000] [--fc] [--eps45] [--cj=тег-,тег+]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402

B8, B3 = (0.880, 0.960), (1.710, 1.880)
FG = np.round(np.concatenate([np.arange(0.86, 0.981, 0.002), np.arange(1.69, 1.901, 0.002)]), 4)
S8 = (FG >= B8[0] - 1e-9) & (FG <= B8[1] + 1e-9)
S3 = (FG >= B3[0] - 1e-9) & (FG <= B3[1] + 1e-9)


def zg(tag):
    f, Z, Q, K = L.zq(tag)
    return np.interp(FG, f, Z.real) + 1j * np.interp(FG, f, Z.imag)


def kv(Z):
    g = np.abs((Z - 50) / (Z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def have(t):
    m = L.load(t)
    return m is not None and "error" not in m


def factors(pre, cj=None):
    """[(имя, среднее, сигма, [(смещение, тег), ...]), ...] по готовым расчётам."""
    F = []
    spec = [("eps", 0.0, 0.10, [(-0.1, pre + "_e43"), (0.3, pre + "_e47")]),
            ("t", 0.0, 0.025, [(-0.074, pre + "_t69"), (0.076, pre + "_t84")]),
            ("etch", 0.0, 0.0125, [(0.05, pre + "_et")]),
            ("g1", 0.0, 0.06, [(-0.2, pre + "_g1m"), (0.2, pre + "_g1p")]),
            ("g2", 0.0, 0.06, [(-0.2, pre + "_g2m"), (0.2, pre + "_g2p")])]
    for nm, mu, sg, pts in spec:
        pts = [(d, t) for d, t in pts if have(t)]
        if pts:
            F.append([nm, mu, sg, pts])
    if cj:
        F.append(["cj_fillet", 0.0, 0.006, cj])     # относительная ёмкость перемычки, расчёты (d, тег)
    return F


def make_dz(Z0, pts):
    """Функция d -> dZ по одному или двум расчётам (квадратичная через 0)."""
    if len(pts) == 1:
        d1, t1 = pts[0]
        z1 = zg(t1) - Z0
        return lambda d: np.outer(d / d1, z1)
    (d1, t1), (d2, t2) = sorted(pts)[:2]
    z1, z2 = zg(t1) - Z0, zg(t2) - Z0
    # dZ = a d + b d^2 через (d1, z1), (d2, z2)
    det = d1 * d2 * (d2 - d1)
    a = (z1 * d2 * d2 - z2 * d1 * d1) / det
    b = (z2 * d1 - z1 * d2) / det
    return lambda d: np.outer(d, a) + np.outer(d * d, b)


def run(fin, pre, n=20000, use_fc=False, eps_mean=0.0, cj=None, seed=1, thr=(1.5, 1.6, 1.7)):
    Z0 = zg(fin)
    base = Z0.copy()
    if use_fc and have(pre + "_fc"):
        base = zg(pre + "_fc")
    F = factors(pre, cj)
    rng = np.random.default_rng(seed)
    Z = np.tile(base, (n, 1)).astype(complex)
    for nm, mu, sg, pts in F:
        if nm == "eps":
            mu = eps_mean
        d = rng.normal(mu, sg, n)
        if nm == "etch":
            d = np.abs(d)  # подтрав в одну сторону (медь меньше)
        Z += make_dz(Z0, pts)(d)
    k = kv(Z)
    k8, k3 = k[:, S8].max(axis=1), k[:, S3].max(axis=1)
    kw = np.maximum(k8, k3)
    out = dict(F=[f[0] for f in F], n=n)
    for t in thr:
        out["<=%.1f" % t] = float(np.mean(kw <= t))
    out["med8"], out["med3"] = float(np.median(k8)), float(np.median(k3))
    out["p95"] = float(np.percentile(kw, 95))
    out["p95_8"], out["p95_3"] = float(np.percentile(k8, 95)), float(np.percentile(k3, 95))
    # вклад факторов: доля годных при одном факторе
    one = {}
    for nm, mu, sg, pts in F:
        Zs = np.tile(base, (n, 1)).astype(complex)
        d = rng.normal(eps_mean if nm == "eps" else mu, sg, n)
        if nm == "etch":
            d = np.abs(d)
        Zs += make_dz(Z0, pts)(d)
        kk = kv(Zs)
        one[nm] = float(np.mean(np.maximum(kk[:, S8].max(axis=1), kk[:, S3].max(axis=1)) <= thr[0]))
    out["one"] = one
    return out


if __name__ == "__main__":
    fin, pre = sys.argv[1], sys.argv[2]
    n = 20000
    cj = None
    for a in sys.argv[3:]:
        if a.startswith("--n="):
            n = int(a[4:])
        if a.startswith("--cj="):
            tm, tp_, dm, dp = a[5:].split(",")
            cj = [(float(dm), tm), (float(dp), tp_)]
    for fc in ((False, True) if "--fc" in sys.argv else (False,)):
        for em in ((0.0, 0.1) if "--eps45" in sys.argv else (0.0,)):
            r = run(fin, pre, n, fc, em, cj)
            print("кабель и fine %s, eps среднее %.1f: %s" % ("да" if fc else "нет", 4.4 + em,
                  {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}))
