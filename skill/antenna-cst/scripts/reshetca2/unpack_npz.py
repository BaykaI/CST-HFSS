# -*- coding: utf-8 -*-
"""data\\<name>.npz -> work\\<name>_out\\summary.json + ff_<f>.txt (формат gen.py), чтобы metrics.py работал по старым расчётам.
  python unpack_npz.py [имя ...]   (без аргументов - все, кроме уже распакованных)"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
names = sys.argv[1:] or [os.path.basename(p)[:-4] for p in sorted(glob.glob(os.path.join(HERE, "data", "*.npz")))]
for n in names:
    out = os.path.join(W, n + "_out")
    if os.path.exists(os.path.join(out, "summary.json")) and not sys.argv[1:]:
        continue
    os.makedirs(out, exist_ok=True)
    z = np.load(os.path.join(HERE, "data", n + ".npz"), allow_pickle=True)
    m = json.loads(str(z["meta"]))
    summ = {"ports": m.get("ports"), "spec": m["spec"], "solver_s": m.get("solver_s"), "mesh_cells": m.get("mesh_cells", "?"),
            "ff": {}, "s": json.loads(str(z["s"])), "from_npz": True}
    for k in z.files:
        if k.startswith("ff_") and k.endswith("_absdB"):
            f = k[3:-6]
            a = 10 ** (z[k].astype(float) / 20)
            p = z["ff_%s_phase" % f].astype(float)
            fn = os.path.join(out, "ff_%s.txt" % f)
            np.savetxt(fn, np.c_[a[:, 0], p[:, 0], a[:, 1], p[:, 1]], fmt="%.6g")
            summ["ff"][f] = {"file": fn}
    json.dump(summ, open(os.path.join(out, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("распакован", n, sorted(summ["ff"], key=float))
