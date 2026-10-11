# -*- coding: utf-8 -*-
"""Перечитать зонды из готового проекта: reprobe.py <tag>"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

tag = sys.argv[1]
d = pl.ROOT / "runs" / tag
res = pl.read_1d(d / (tag + ".cst"))
pc = pl.probe_curves(res)
z = dict(np.load(d / "data.npz"))
for k in list(z):
    if k.startswith("probe_"):
        del z[k]
z.update({"probe_%g_%g_f" % k: v[0] for k, v in pc.items()})
z.update({"probe_%g_%g_r" % k: v[1] for k, v in pc.items()})
np.savez(d / "data.npz", **z)
print("зондов:", len(pc))
