# -*- coding: utf-8 -*-
"""Ширина узкого луча по нормали (−3 дБ, E/H, 34 ГГц) при равных амплитудах -> paper/bw_narrow.json"""
import glob
import json
import os
import sys

import numpy as np

BASE = r"C:\WORK\reshetca7"
sys.path.insert(0, BASE)
os.chdir(BASE)
from synth import Array  # noqa: E402
from wide_lib import pattern, cut, width_cut, CUTS  # noqa: E402

fn = os.path.join(BASE, "paper", "bw_narrow.json")
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {}
for f in sorted(glob.glob(os.path.join(BASE, "итог", "scan_pp_*.json"))):
    pp = os.path.basename(f)[5:-5]
    if pp in out:
        continue
    A = Array(pp)
    D = pattern(A, np.ones(A.N, complex), "34")
    pk = D[:91].max()
    w = {nm: width_cut(cut(D, ip), pk - 3)[0] for nm, ip in CUTS.items()}
    out[pp] = {"E": w["E"], "H": w["H"], "D": w["D"]}
    json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(pp, out[pp], flush=True)
print("ГОТОВО", len(out))
