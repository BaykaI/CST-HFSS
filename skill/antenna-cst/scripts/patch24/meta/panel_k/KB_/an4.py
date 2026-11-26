# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import T, line, bstr
import collections
c = collections.Counter()
for r in T:
    for b in r["boards"]:
        c[(b["typ"], b["ccut"], b["rot"], b["cscale"] > 0)] += 1
for k, v in sorted(c.items(), key=lambda x: -x[1]): print(k, v)
print()
for r in T:
    if r["tag"].startswith("TOL"): continue
    for b in r["boards"]:
        if (b["typ"] == "реш3x3" and b["ccut"] >= 2) or (b["typ"] == "реш2x2" and b["gm"] < 15) or (b["N"] != b["Ny"]) or (b["typ"] == "реш5x5"):
            print(line(r)[:250]); break
