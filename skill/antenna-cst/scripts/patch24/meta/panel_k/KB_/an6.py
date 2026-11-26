# -*- coding: utf-8 -*-
import json, sys, collections
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))
def sig(r):
    s = []
    for b in r["boards"]:
        t = b["typ"]
        if t.startswith("реш"):
            t += "cc%d" % b["ccut"] + ("r%g" % b["rot"] if b["rot"] else "")
            t += "н" if b["gm"] < 13 else "в"
        else:
            t += ("r%g" % b["rot"] if b["rot"] else "")
        s.append(t)
    return " + ".join(s) or "патч"
fam = collections.defaultdict(list)
for r in T:
    if "ff" in r["extra"] or "ph245" not in r: continue
    fam[sig(r)].append(r)
print("%-55s %3s | %-14s | %-14s | %-11s | %-11s | %-9s" % ("семейство", "N", "w14 мин-макс", "ph245", "rat245", "КЭ245", "wE макс"))
for k, v in sorted(fam.items(), key=lambda x: -len(x[1])):
    a = lambda key: np.array([x[key] for x in v])
    print("%-55s %3d | %4.0f - %4.0f    | %4.0f - %4.0f    | %.2f - %.2f | %.2f - %.2f | %4.0f" % (k, len(v), a("w14").min(), a("w14").max(), a("ph245").min(), a("ph245").max(),
          a("rat245").min(), a("rat245").max(), a("e245").min(), a("e245").max(), a("we").max()))
