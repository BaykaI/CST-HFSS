# -*- coding: utf-8 -*-
"""Доп. критерий: максимум ДН вне конуса радиуса R вокруг направления луча (дБ от пика), худшее по 33/34/35."""
import json, sys, glob, numpy as np
from metrics import TH, PH
exec(open("_dbg_fw12H.py", encoding="utf-8").read().split("import sys")[0])
PL = {"E": 90, "H": 0, "D": 45}
def cone_sll(D, t0, p0, R):
    up = TH <= 90
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    t0, p0 = np.radians(t0), np.radians(p0)
    c = np.sin(th)*np.sin(t0)*np.cos(ph-p0) + np.cos(th)*np.cos(t0)
    ang = np.degrees(np.arccos(np.clip(c, -1, 1)))
    pk = D[up[:, None] & np.ones_like(D, bool)].max()
    m = up[:, None] & (ang > R)
    return float(D[m].max() - pk)
if __name__ == "__main__":
    Rs = [float(r) for r in sys.argv[1].split(",")]
    for tag in sys.argv[2:]:
        plan = json.load(open(r"итог\%s_plan.json" % tag, encoding="utf-8"))
        for nm, p in plan.items():
            try:
                Ds = [pattern(nm, f) for f in ("33", "34", "35")]
            except Exception as e:
                print(nm, "нет", e); continue
            print(nm, p.get("method", ""), " ".join("R%g: %.1f" % (R, max(cone_sll(D, p["th0"], PL[p["plane"]], R) for D in Ds)) for R in Rs))
