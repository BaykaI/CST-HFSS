# -*- coding: utf-8 -*-
"""Подгонка голого патча (b0 сетка 20, FIN0_xf сетка 50)."""
import sys
import json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm

x0 = dict(tau=1.6, a=0.02, X0=20, X1=50, f1=2.40, f2=2.50, Q1=25, Q2=25, R1=50, R2=50)
out = {}
for tag in sys.argv[1:] or ["b0", "FIN0_xf"]:
    d = crm.load(tag)
    best = None
    for sgn in (1, -1):
        for tau in (0.8, 1.2, 1.6, 2.0, 2.4):
            xx = dict(x0, tau=tau)
            try:
                p, info = crm.fit(d, xx, dict(crm.NORING), sgn)
            except Exception as e:
                print("ошибка", e)
                continue
            if best is None or info["cost"] < best[1]["cost"]:
                best = (p, info, sgn)
    p, info, sgn = best
    print("знак", sgn)
    crm.report(d, p, info, sgn)
    out[tag] = dict(p=p, sgn=sgn)
json.dump(out, open(r"C:\WORK\patch24\meta\panel_k\KA_\fit0.json", "w"), indent=1)
