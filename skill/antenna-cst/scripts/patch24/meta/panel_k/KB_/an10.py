# -*- coding: utf-8 -*-
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import line, bstr
from an6 import sig
T = json.load(open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", encoding="utf-8"))
R = [r for r in T if "ff" not in r["extra"] and "петля" in sig(r) and r["w20"] >= 400 and r.get("f1")]
for r in sorted(R, key=lambda r: -r["ph1"]):
    pred = 2 * np.degrees(np.arctan(336 / r["w20"]))
    print("f1 %.3f ph1 %3.0f (закон %3.0f) sl %.2f | %s" % (r["f1"], r["ph1"], pred, r["sl"], line(r)[:230]))
