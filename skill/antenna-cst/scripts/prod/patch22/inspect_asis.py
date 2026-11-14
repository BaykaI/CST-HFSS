# -*- coding: utf-8 -*-
"""Осмотр копии исходной модели: тела, материалы, габариты, объёмы, параметры (без расчёта)."""
import json
import sys
sys.path.insert(0, r"C:\WORK\prod\patch22")
import p22lib as L

dst = L.copy_project(L.SRC, "inspect")
de = L.start_de()
try:
    prj = de.open_project(str(dst))
    s = L.solids_info(prj, str(L.RUNS / "inspect" / "solids.txt"))
    p = L.params(prj, str(L.RUNS / "inspect" / "params.txt"))
    for x in s:
        print(x["name"], x["mat"], ["%.4f" % v for v in x["bb"]], "%.6f" % x["vol"])
    print(len(p), "параметров")
    json.dump(dict(solids=s, params=p), open(L.RUNS / "inspect" / "inspect.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    prj.close()
finally:
    de.close()
