# -*- coding: utf-8 -*-
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
for tag in sys.argv[1:]:
    o, m = post.analyze(tag)
    p = m["params"]; f = o["f"]
    print(tag, "lay", p.get("lay"), "lat", p.get("lat"), "θ", p.get("theta"), "φ", p.get("phi"), "nfl", p.get("nfl"))
    ls = o["loss_R"]
    # частота, где потери впервые превышают 0,12
    idx = np.where(ls > 0.12)[0]
    print("   потери R: мин %.3f макс %.3f; впервые > 0,12 на %.3f ГГц; на 13,0: %.3f, 13,3: %.3f, 13,5: %.3f, 14,0: %.3f, 14,5: %.3f, 15,5: %.3f" % (
        ls.min(), ls.max(), f[idx[0]] if len(idx) else float("nan"), *[ls[np.argmin(abs(f - x))] for x in (13.0, 13.3, 13.5, 14.0, 14.5, 15.5)]))
