# -*- coding: utf-8 -*-
"""Посчитать одну точку, сохранить S11 и показать Zвх с оптимальной Cs.
  b26_point.py tag '{"L1":..}'   (python 3.12)"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b26_hfss as B  # noqa: E402
from b26_opt import deembed, with_cap, score  # noqa: E402

tag = sys.argv[1]
x = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
h = B.connect()
for k, v in x.items():
    h[k] = v if isinstance(v, str) else "%.3fmm" % v
h.analyze_setup("Setup1", cores=4, tasks=1, use_auto_settings=False)
f, s, dt = B.solve(h, tag) if False else (*B.s11(h), 0)
var = {k: h.get_evaluated_value(k) for k in h.variable_manager.design_variable_names}
os.makedirs(os.path.join(B.ROOT, "res", tag), exist_ok=True)
json.dump({"f": f.tolist(), "re": s.real.tolist(), "im": s.imag.tolist(), "vars": var},
          open(os.path.join(B.ROOT, "res", tag, "s11.json"), "w"))
h.release_desktop(close_projects=False, close_desktop=False)
j, C, vmax = score(f, s, float(var["Lc"]) * 1e3)
z, g, v = with_cap(f, deembed(f, s, float(var["Lc"]) * 1e3), C)
print("J %.3f Kmax %.3f C %.2f pF" % (j, vmax, C * 1e12))
for i in range(0, len(f), 6):
    print("%.3f  Z %6.1f %+6.1fj  K %.2f" % (f[i], z[i].real, z[i].imag, v[i]))
