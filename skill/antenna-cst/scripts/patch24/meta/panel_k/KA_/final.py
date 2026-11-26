# -*- coding: utf-8 -*-
"""Сводка своих расчётов (KA_) и опорных: полосы, K_стU макс., КЭ, КУ."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta")
import msobj
from pathlib import Path
tags = sys.argv[1:]
for t in tags:
    if not (msobj.ROOT / "runs" / t / "metrics.json").exists():
        print("%-28s нет результата" % t); continue
    d = msobj.load(t); J, s = msobj.evaluate("kbw", d)
    ke = float(np.interp(2.45, d["fa"], d["axis"]))
    sel = (d["f"] >= 2.5) & (d["f"] <= 2.65)
    g = d["GR"]
    print("%-28s K14 %s %3.0f | K2 %s %3.0f | Kmax(2,40-2,50) %.2f, горб 2,50-2,65 %.2f | КЭ(2,45) %.2f, полоса КЭ %s %3.0f | G_R 2,40/2,45/2,50 %s | яч %s" % (
        t, ("%.3f-%.3f" % s["K14"]) if s["K14"] else "-", s["wK"] * 1e3, ("%.3f-%.3f" % s["K2"]) if s["K2"] else "-", s["w2"] * 1e3, s["Kmax"], d["k"][sel].max(),
        ke, ("%.3f-%.3f" % s["E07"]) if s["E07"] else "-", s["wE"] * 1e3, "/".join("%.1f" % g[q] for q in (2.4, 2.45, 2.5) if q in g), (d["m"].get("mesh") or {}).get("nwl")))
