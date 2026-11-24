# -*- coding: utf-8 -*-
"""Достаточность двух мод Флоке при 55°: сравнение прогонов с nfl=6 и nfl=2 при одинаковой геометрии."""
import os, sys, json, glob
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
R = r"C:\WORK\starlink_mini\cst\runs"
def params(tag):
    return json.load(open(os.path.join(R, tag, "metrics.json"), encoding="utf-8"))["params"]
refs = [t for t in ("chk_tri_phi0", "chk_tri_phi90", "chk_phi0", "chk_phi90", "chk_lat10")]
allp = {}
for d in glob.glob(os.path.join(R, "*")):
    t = os.path.basename(d)
    if os.path.exists(os.path.join(d, "metrics.json")) and os.path.exists(os.path.join(d, "data.npz")):
        try:
            allp[t] = params(t)
        except Exception:
            pass
for r in refs:
    if r not in allp:
        continue
    pr = allp[r]
    print(r, "nfl", pr.get("nfl"), "lat", pr.get("lat"), "θ", pr.get("theta"), "φ", pr.get("phi"), "hair", pr.get("hair"))
    for t, p in allp.items():
        if t == r:
            continue
        keys = set(pr) | set(p)
        diff = [k for k in keys if pr.get(k) != p.get(k)]
        if set(diff) <= {"nfl"} and diff:
            o1, _ = post.analyze(r); o2, _ = post.analyze(t)
            f = o1["f"]; rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
            z1, _ = post.load(r); z2, _ = post.load(t)
            n = post.nports(z1)
            S1 = np.array([[post.g(z1, i + 1, j + 1) for j in range(n)] for i in range(n)]); S2 = np.array([[post.g(z2, i + 1, j + 1) for j in range(n)] for i in range(n)])
            dS = np.abs(S1 - S2).max(axis=(0, 1))
            print("   пара %s (nfl %s): max|ΔS| вся полоса %.4f на %.3f ГГц, в приёме %.4f, в передаче %.4f; K полное приём %.3f / %.3f, передача %.3f / %.3f" % (
                t, p.get("nfl"), dS.max(), f[dS.argmax()], dS[rx].max(), dS[tx].max(),
                post.vs(o1["eR"])[rx].max(), post.vs(o2["eR"])[rx].max(), post.vs(o1["eL"])[tx].max(), post.vs(o2["eL"])[tx].max()))
