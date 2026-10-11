# -*- coding: utf-8 -*-
"""Подробности варианта: S11/КСВН по частоте, эллиптичность по зондам (широкополосно),
сверка с круговыми компонентами CST.   show.py <tag> [ещё tag ...]"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\patch24\thick_fr4\runs")
for tag in sys.argv[1:]:
    d = ROOT / tag
    m = json.loads((d / "metrics.json").read_text(encoding="utf-8"))
    z = np.load(d / "data.npz")
    f, s = z["f"], z["s11"]
    g = np.abs(s)
    v = (1 + g) / (1 - g)
    zin = 50 * (1 + s) / (1 - s)
    print("==", tag, "solver", m["solver"], "zline", m.get("zline"))
    fs = np.arange(2.30, 2.601, 0.025)
    print(" f    VSWR   Zin")
    for fc in fs:
        i = np.argmin(abs(f - fc))
        print(" %.3f %.3f  %6.1f%+6.1fj" % (f[i], v[i], zin[i].real, zin[i].imag))
    # зонды
    keys = [k for k in z.files if k.startswith("probe_") and k.endswith("_r")]
    if keys:
        print(" эллиптичность по зондам (theta_phi):", " ".join(k[6:-2] for k in keys))
        for fc in np.arange(2.30, 2.601, 0.025):
            row = []
            for k in keys:
                ff = z[k[:-2] + "_f"]
                r = z[k]
                row.append("%5.2f" % np.interp(fc, ff, r))
            print("  %.3f " % fc + " ".join(row))
    print(" CST check at broadside:", json.dumps(m["cst_check_bs"].get("2.450")))
    print(" worst dir:", m["worst_dir"])
    print(" tree:", [t for t in m["tree"] if "Probe" in t][:4], len(m["tree"]))
