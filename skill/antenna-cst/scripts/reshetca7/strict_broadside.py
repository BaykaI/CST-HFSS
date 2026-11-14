# -*- coding: utf-8 -*-
"""Ширина широкого луча по нормали со строгим УБЛ для всех решёток: из всех допустимых фазовых решений (wphase, wscan "0")
берётся самое широкое, у которого строгий УБЛ ≤ −10 дБ на 33/34/35 ГГц -> итог/strict_broadside.json"""
import glob
import json
import os
import sys

import numpy as np

from synth import Array
from wide_lib import pattern
from strict_lib import sll_strict

out = {}
pps = sorted({os.path.basename(f)[7:-5].split("_free")[0].split("_anal")[0].split("_freem")[0]
              for f in glob.glob("итог/wphase_pp_*.json")})
for pp in pps:
    cands = []
    for f in glob.glob("итог/wphase_%s_*.json" % pp):
        d = json.load(open(f, encoding="utf-8"))
        for nm, v in (d["fam"].items() if "fam" in d else [("подбор фаз", d["best"])]):
            if v["ok"]:
                cands.append((v["W"], nm, v["ph"], v["D0"]))
    f = "итог/wscan_%s.json" % pp
    if os.path.exists(f):
        for nm, v in json.load(open(f, encoding="utf-8")).get("0", {}).items():
            if v and v["ok"]:
                cands.append((v["W"], nm, v["ph"], None))
    A = Array(pp)
    best = None
    for W, nm, ph, D0 in sorted(cands, key=lambda c: -c[0]):
        aw = np.exp(1j * np.radians(ph))
        s = max(sll_strict(pattern(A, aw, fq), 0.0, 0.0) for fq in ("33", "34", "35"))
        if s <= -9.95:
            best = {"W": W, "method": nm, "sll_strict": s, "D0": D0}
            break
    out[pp] = best or {"W": None}
    print(pp, best and "%.1f° %s (строгий %.1f)" % (best["W"], best["method"], best["sll_strict"]), flush=True)
json.dump(out, open("итог/strict_broadside.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
