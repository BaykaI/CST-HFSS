# -*- coding: utf-8 -*-
"""Чувствительность наклона ДН и КСВН к параметрам по точкам якобиана оптимизатора.
  jac_tilt.py tag0 tag1 ... (первый — базовая точка)"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl


def load(t):
    m = json.load(open(gl.ROOT / "runs" / t / "metrics.json", encoding="utf-8"))
    return m


b = load(sys.argv[1]); pb = b["params"]
fb = lambda m: (np.mean([m["tilt"][k] for k in ("1.710", "1.795", "1.880")]), m["tilt"]["0.920"], m["vswr1"], m["vswr2"],
                m["fmin1"], m["fmin2"])
tb = fb(b)
print("база %s: накл. B3 %+.2f B8 %+.2f дБ, КСВН %.2f/%.2f, рез. %.0f/%.0f МГц" % (sys.argv[1], tb[0], tb[1], tb[2], tb[3], tb[4] * 1e3, tb[5] * 1e3))
for t in sys.argv[2:]:
    try:
        m = load(t)
    except Exception:
        print(t, "нет"); continue
    p = m["params"]
    dk = [(k, p[k] - pb[k]) for k in pb if isinstance(pb[k], (int, float)) and abs(p.get(k, pb[k]) - pb[k]) > 1e-9]
    tt = fb(m)
    print("%s %-28s накл.B3 %+.2f (%+.2f) B8 %+.2f | КСВН %.2f/%.2f | рез. %.0f/%.0f" % (
        t, " ".join("%s%+.2f" % kv for kv in dk), tt[0], tt[0] - tb[0], tt[1], tt[2], tt[3], tt[4] * 1e3, tt[5] * 1e3))
