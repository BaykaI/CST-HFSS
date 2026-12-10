# -*- coding: utf-8 -*-
"""Монте-Карло доли годных лучшей точки ветки F1 по расчётам допусков FD (суперпозиция Z(f)):
  Z = Z0 + сумма по факторам dZ_k(d_k), dZ_k - квадратичная через 0 по двум расчётам (-D, +D) или линейная по одному,
  d_k ~ N(0, s_k) (подтрав |N(0, s)|, медь только меньше). Годно: K_стU <= порога в обеих полосах (с краями).
  python -B f1mc.py тег префикс [--n=40000] [--se=0.0125,0.025]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import fdlib as F  # noqa: E402

FG = np.round(np.concatenate([np.arange(0.86, 0.981, 0.002), np.arange(1.69, 1.901, 0.002)]), 4)
S8 = (FG >= F.B8[0] - 1e-9) & (FG <= F.B8[1] + 1e-9)
S3 = (FG >= F.B3[0] - 1e-9) & (FG <= F.B3[1] + 1e-9)


def have(nm):
    return (F.FD / nm / "res.npz").exists()


def factors(pre, se=0.0125):
    spec = [("подтрав", se, [(0.05, pre + "_et_fd")], True),
            ("eps", 0.10, [(-0.1, pre + "_e43_fd"), (0.3, pre + "_e47_fd")], False),
            ("толщина плат", 0.025, [(-0.074, pre + "_t69_fd"), (0.076, pre + "_t84_fd")], False),
            ("зазор шляпы", 0.06, [(-0.2, pre + "_g1m_fd"), (0.2, pre + "_g1p_fd")], False),
            ("зазор диска", 0.06, [(-0.2, pre + "_g2m_fd"), (0.2, pre + "_g2p_fd")], False)]
    out = []
    for nm, sg, pts, one_side in spec:
        pts = [(d, t) for d, t in pts if have(t)]
        if pts:
            out.append((nm, sg, pts, one_side))
    return out


def make_dz(Z0, pts):
    if len(pts) == 1:
        d1, t1 = pts[0]
        z1 = F.zg(t1, FG) - Z0
        return lambda d: np.outer(d / d1, z1)
    (d1, t1), (d2, t2) = sorted(pts)[:2]
    z1, z2 = F.zg(t1, FG) - Z0, F.zg(t2, FG) - Z0
    det = d1 * d2 * (d2 - d1)
    a = (z1 * d2 * d2 - z2 * d1 * d1) / det
    b = (z2 * d1 - z1 * d2) / det
    return lambda d: np.outer(d, a) + np.outer(d * d, b)


def run(fin, pre, n=40000, se=0.0125, seed=1, thr=(1.4, 1.5, 1.6, 1.7)):
    Z0 = F.zg(fin, FG)
    Fs = factors(pre, se)
    rng = np.random.default_rng(seed)
    Z = np.tile(Z0, (n, 1)).astype(complex)
    for nm, sg, pts, one in Fs:
        d = rng.normal(0.0, sg, n)
        if one:
            d = np.abs(d)
        Z += make_dz(Z0, pts)(d)
    k = F.kv(Z)
    k8, k3 = k[:, S8].max(axis=1), k[:, S3].max(axis=1)
    kw = np.maximum(k8, k3)
    out = dict(факторы=[f[0] for f in Fs], n=n, se=se)
    for t in thr:
        out["<=%.1f" % t] = round(float(np.mean(kw <= t)), 4)
    out["B8<=1,5"] = round(float(np.mean(k8 <= 1.5)), 4)
    out["B3<=1,5"] = round(float(np.mean(k3 <= 1.5)), 4)
    out["медиана B8/B3"] = (round(float(np.median(k8)), 3), round(float(np.median(k3)), 3))
    out["95 % B8/B3"] = (round(float(np.percentile(k8, 95)), 3), round(float(np.percentile(k3, 95)), 3))
    one = {}
    for nm, sg, pts, o in Fs:
        Zs = np.tile(Z0, (n, 1)).astype(complex)
        d = rng.normal(0.0, sg, n)
        if o:
            d = np.abs(d)
        Zs += make_dz(Z0, pts)(d)
        kk = F.kv(Zs)
        one[nm] = round(float(np.mean(np.maximum(kk[:, S8].max(axis=1), kk[:, S3].max(axis=1)) <= 1.5)), 4)
    out["годных при одном факторе (<=1,5)"] = one
    return out


if __name__ == "__main__":
    fin, pre = sys.argv[1], sys.argv[2]
    n = 40000
    ses = [0.0125, 0.025]
    for a in sys.argv[3:]:
        if a.startswith("--n="):
            n = int(a[4:])
        if a.startswith("--se="):
            ses = [float(x) for x in a[5:].split(",")]
    for se in ses:
        print(run(fin, pre, n, se))
