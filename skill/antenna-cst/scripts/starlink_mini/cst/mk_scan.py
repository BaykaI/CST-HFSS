# -*- coding: utf-8 -*-
"""Список заданий скана для scan.py: mk_scan.py best.json prefix [thetas] [phis] -> <prefix>.json
По умолчанию θ = 15, 30, 45, 55, 60 и φ = 0, 30, 60, 90, 120, 150 (φ+180 не нужны: взаимность)."""
import json
import sys

src, pre = sys.argv[1], sys.argv[2]
th = [float(v) for v in (sys.argv[3] if len(sys.argv) > 3 else "15,30,45,55,60").split(",")]
ph = [float(v) for v in (sys.argv[4] if len(sys.argv) > 4 else "0,30,60,90,120,150").split(",")]
js = json.load(open(src, encoding="utf-8"))
P = js.get("P", js.get("params", js))
jobs = []
for t in th:
    for p in ph:
        q = dict(P)
        q.update(theta=t, phi=p)
        jobs.append(["%s_t%02d_p%03d" % (pre, t, p), q])
json.dump(jobs, open(r"C:\WORK\starlink_mini\cst\%s.json" % pre, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(jobs), "заданий ->", pre + ".json")
