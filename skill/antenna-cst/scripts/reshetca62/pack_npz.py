# -*- coding: utf-8 -*-
"""work\\<name>_out -> data\\<name>.npz в формате второго ПК (meta, s, ff_<f>_absdB/phase float16: Eθ, Eφ).
  python pack_npz.py [имя ...]   (без аргументов - все посчитанные здесь варианты, которых нет в data)"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
GRID = "theta 0..180 step 1, phi 0..357 step 3 (theta-major); columns [Etheta, Ephi]; |E| dB re 1 V/m, r = 1 m"
names = sys.argv[1:] or [os.path.basename(p)[:-4] for p in glob.glob(os.path.join(W, "*_out"))]
for n in sorted(names):
    n = n[:-4] if n.endswith("_out") else n
    sj = os.path.join(W, n + "_out", "summary.json")
    dst = os.path.join(HERE, "data", n + ".npz")
    if not os.path.exists(sj) or (os.path.exists(dst) and not sys.argv[1:]):
        continue
    S = json.load(open(sj, encoding="utf-8"))
    if S.get("from_npz") or n.startswith("chk_"):
        continue
    arr = {"meta": json.dumps({"ports": S.get("ports"), "spec": S["spec"], "solver_s": S.get("solver_s"), "mesh_cells": S.get("mesh_cells", "?"),
                               "ff_grid": GRID, "cst": "2026, основной ПК"}, ensure_ascii=False),
           "s": json.dumps(S["s"], ensure_ascii=False)}
    for f, v in S["ff"].items():
        a = np.loadtxt(v["file"])
        arr["ff_%s_absdB" % f] = (20 * np.log10(np.maximum(a[:, [0, 2]], 1e-12))).astype(np.float16)
        arr["ff_%s_phase" % f] = a[:, [1, 3]].astype(np.float16)
    np.savez_compressed(dst, **arr)
    print("упакован", n)
