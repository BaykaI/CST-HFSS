# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import T, line, bstr
for r in T:
    if r["tag"].startswith("TOL"): continue
    if any(b["typ"] == "реш4x4" and b["ccut"] == 2 and b["rot"] == 0 for b in r["boards"]) and r["nb"] >= 2:
        print(line(r)[:250])
print()
for r in T:
    if any(b["cscale"] > 0 for b in r["boards"]) and r["nb"] >= 2: print(line(r)[:250])
