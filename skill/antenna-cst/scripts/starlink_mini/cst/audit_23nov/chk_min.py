# -*- coding: utf-8 -*-
"""Положение минимумов полного отражения (как в штрафе opt_cell.evaluate) с цепью и без."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
def minima(f, g, lim=0.3):
    sel = (f > 10.0) & (f < 15.5)
    ff, gg = f[sel], g[sel]
    out = []
    for i in range(1, len(ff) - 1):
        if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < lim:
            out.append((round(float(ff[i]), 3), round(float(gg[i]), 4)))
    return out
for tag, best in (("o8_056", "best4.json"), ("o7_040", "best3.json")):
    net = [tuple(x) for x in json.load(open(os.path.join(r"C:\WORK\starlink_mini\cst\results", best), encoding="utf-8"))["net"]]
    for nm, nn in (("без цепи", None), ("с цепью", net)):
        o, _ = post.analyze(tag, net=nn)
        f = o["f"]
        print(tag, nm, "минимумы eR (f, |e|):", minima(f, o["eR"]), "| eL:", minima(f, o["eL"]))
        print("    e на 10,0: %.3f; 10,7: %.3f; 12,7: %.3f; 13,35: %.3f; 14,0: %.3f; 14,5: %.3f; 15,0: %.3f; 15,5: %.3f" % tuple(
            o["eR"][np.argmin(abs(f - x))] for x in (10.0, 10.7, 12.7, 13.35, 14.0, 14.5, 15.0, 15.5)))
