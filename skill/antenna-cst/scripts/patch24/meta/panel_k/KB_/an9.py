# -*- coding: utf-8 -*-
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import line, bstr
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))
R = [r for r in T if "ff" not in r["extra"] and r["w20"] > 300 and r["w14"] > 0 and r["kmax"] <= 1.35]
print("== наибольшая прямоугольность w14/w20 при w20 >= 380")
for r in sorted([r for r in R if r["w20"] >= 380], key=lambda r: -r["w14"] / r["w20"])[:14]:
    print("%.2f | %s" % (r["w14"] / r["w20"], line(r)[:230]))
# связь КЭ245 с фазой и отношением: КЭ = tan(0.5*asin(2 rho sin(phi)/(1+rho^2)))
def ke(rho, ph): return np.tan(0.5 * np.arcsin(2 * rho * np.sin(np.radians(ph)) / (1 + rho * rho)))
for ph in (67, 75, 80, 83, 85, 90):
    print("фаза %d: КЭ при отношении 1,0/1,1/1,2/1,3 = %s" % (ph, " ".join("%.2f" % ke(q, ph) for q in (1.0, 1.1, 1.2, 1.3))))
