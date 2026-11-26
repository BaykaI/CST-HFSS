# -*- coding: utf-8 -*-
"""Одноплатные низкие МП (g <= 13): сдвиги частот и множители добротности диагональных мод патча по модели."""
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from cmt import fit_bare
from cmt2 import fit_q
rows = json.load(open("all.json", encoding="utf-8"))
pb = fit_bare("b0")[0]
import re
out = []
for r in rows:
    b = r["br"]
    if "low:" in b or "top2:" in b or not b.startswith("main:") or r["nwl"] != 20:
        continue
    g = float(re.search(r" g([\d.]+)", b).group(1))
    if g > float(sys.argv[1]) or r["tag"].startswith("TOL"):
        continue
    try:
        q, e, ff, R = fit_q(pb, r["tag"], ["d1", "d2", "k1", "k2"], [0, 0, 1, 1], [-0.4, -0.4, 0.3, 0.3], [0.3, 0.3, 3, 3])
    except Exception as ex:
        continue
    out.append((q["d1"] - q["d2"], r["tag"], q, e, b, r))
for dd, tag, q, e, b, r in sorted(out):
    print("%-18s d1 %+4.0f d2 %+4.0f (разнос %+4.0f) Q x%.2f x%.2f СКО %.3f | K14 %3.0f КЭ %.2f | %s" % (tag, q["d1"] * 1e3, q["d2"] * 1e3, -dd * 1e3, q["k1"], q["k2"], e, r["w14"], r["e245"], b[6:]))
