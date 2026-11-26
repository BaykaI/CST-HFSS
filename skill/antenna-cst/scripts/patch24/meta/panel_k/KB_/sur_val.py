# -*- coding: utf-8 -*-
import sys, json
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
import sur
M = sur.build()
print("параметры модели:", {p: [round(x[0], 2) for x in l] for p, l in M[4].items()})
RUNS = Path(r"C:\WORK\patch24\meta\runs")
for d in sorted(RUNS.iterdir()):
    if not (d.name.startswith("K9") or d.name.startswith("K7_L_ring")) or not (d / "metrics.json").exists(): continue
    P = json.load(open(d / "metrics.json", encoding="utf-8"))["params"]
    if int(P["low"]["Nm"]) != 3 or not P.get("top2"): continue
    rg = P["gm"]; Q = dict(L=P["top2"]["am"], lg=P["top2"]["gm"] - (rg - 21.8), rg=rg, ra=P["am"], la=P["low"]["am"], W=P["top2"]["amy"])
    miss = [k for k in Q if abs(Q[k] - sur.BASE[k]) > 1e-9 and k not in M[4]]
    f, s, fa, e = sur.load(d.name)
    print(d.name, Q, ("нет данных по " + ",".join(miss)) if miss else "")
    print("   расчёт:", sur.fmt(sur.summ(f, s, fa, e)))
    print("   модель:", sur.fmt(sur.summ(*sur.predict(M, Q))))
