# -*- coding: utf-8 -*-
"""Проверка пересечений деталей сборки по STL: для пар с перекрытием габаритов - сетка точек в общей области,
точка «внутри» тела - по чётности пересечений луча (+x) с треугольниками. Печатает пары с общим объёмом."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\diel\cst")
sys.argv, ARGS = sys.argv[:1], sys.argv[1:]
from mech_view import read_stl  # noqa: E402

D = Path(ARGS[0])
TAG = ARGS[1]
names = [l.split("|")[0] for l in (D / (TAG + "_тела.txt")).read_text(encoding="cp1251").splitlines() if l.strip()]
T = [read_stl(D / "stl" / ("%02d.stl" % i)) for i in range(len(names))]
BB = [(t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)) for t in T]


def inside(tri, P):
    """Чётность пересечений луча P + t*(1, 0.0137, 0.0071) (слегка наклонён, чтобы не попадать в рёбра)."""
    d = np.array([1.0, 0.0137, 0.0071])
    v0, v1, v2 = tri[:, 0], tri[:, 1], tri[:, 2]
    e1, e2 = v1 - v0, v2 - v0
    h = np.cross(d, e2)
    a = np.einsum("ij,ij->i", e1, h)
    ok = np.abs(a) > 1e-12
    f = np.zeros_like(a)
    f[ok] = 1 / a[ok]
    cnt = np.zeros(len(P), int)
    for k in range(0, len(P), 2000):
        p = P[k:k + 2000]
        s = p[:, None, :] - v0[None]
        u = f[None] * np.einsum("pij,ij->pi", s, h)
        q = np.cross(s, e1[None])
        v = f[None] * np.einsum("j,pij->pi", d, q)
        t = f[None] * np.einsum("ij,pij->pi", e2, q)
        hit = ok[None] & (u >= 0) & (u <= 1) & (v >= 0) & (u + v <= 1) & (t > 1e-9)
        cnt[k:k + 2000] = hit.sum(1)
    return cnt % 2 == 1


res = []
for i in range(len(T)):
    for j in range(i + 1, len(T)):
        lo = np.maximum(BB[i][0], BB[j][0]) + 0.02
        hi = np.minimum(BB[i][1], BB[j][1]) - 0.02
        if np.any(hi <= lo):
            continue
        vol = np.prod(hi - lo)
        h = max(0.25, (vol / 20000) ** (1 / 3))
        g = [np.arange(lo[k] + h / 2, hi[k], h) for k in range(3)]
        if min(len(x) for x in g) == 0:
            continue
        P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3)
        m = inside(T[i], P)
        if not m.any():
            continue
        m2 = inside(T[j], P[m])
        n = int(m2.sum())
        if n:
            res.append((n * h ** 3, names[i], names[j]))
for v, a, b in sorted(res, reverse=True):
    print("%9.2f мм³  %s  <->  %s" % (v, a, b))
print("пар с пересечением:", len(res))
