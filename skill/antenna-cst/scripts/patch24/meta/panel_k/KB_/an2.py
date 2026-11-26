# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import T, line, bstr
# варианты без высоких плат (все платы ниже 13 мм): какой нижний рисунок сильнее всего увеличивает разность фаз
R = [r for r in T if r["nb"] >= 1 and all(b["gm"] < 13 for b in r["boards"]) and "ph245" in r and not r["tag"].startswith("TOL")]
R.sort(key=lambda r: -r["ph245"])
for r in R: print(line(r)[:260])
