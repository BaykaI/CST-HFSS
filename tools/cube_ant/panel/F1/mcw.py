# -*- coding: utf-8 -*-
"""Доля годных для варианта с зазорами колец 0,6 и сравнение с зазорами 0,3 при одинаковой (линейной) модели подтрава:
отклонения по ε, толщине и зазорам от расчётов допусков лучшей точки, подтрав линейно по паре расчётов 0 и 0,05 своей
ширины зазора (для 0,3 лучшая точка, для 0,6 первый вариант с зазорами 0,6).
  python -B mcw.py"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
import f1center as C  # noqa: E402
import fdlib as F  # noqa: E402

FGM = C.FGM
T = C.Tol("F1_c2_fd", "F1_tc", comp=False)


def run(nom, et_pair, se, n=20000, seed=1):
    Z0 = F.zg(nom, FGM)
    za, zb = F.zg(et_pair[0], FGM), F.zg(et_pair[1], FGM)
    rng = np.random.default_rng(seed)
    Z = np.tile(Z0, (n, 1)).astype(complex)
    for k, fn in T.dz.items():
        Z += fn(rng.normal(0.0, C.SIG[k], n))
    e = np.abs(rng.normal(0.0, se, n))
    Z += np.outer(e / 0.05, za - zb)
    k = F.kv(Z)
    kw = np.maximum(k[:, C.S8].max(axis=1), k[:, C.S3].max(axis=1))
    return [float(np.mean(kw <= t)) for t in (1.4, 1.5, 1.6, 1.7)]


for se in (0.0125, 0.025):
    a = run("F1_c2_fd", ("F1_tc_et_fd", "F1_c2_fd"), se)
    b = run("F1_w3_fd", ("F1_w1_et_fd", "F1_w1_fd"), se)
    print("σ подтрава %.4f: зазоры 0,3 годных <=1,4/1,5/1,6/1,7: %s; зазоры 0,6: %s" % (
        se, " / ".join("%.0f %%" % (100 * v) for v in a), " / ".join("%.0f %%" % (100 * v) for v in b)))
