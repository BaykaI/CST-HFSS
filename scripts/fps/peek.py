import json
import sys

import numpy as np

d = json.load(open(r"C:\WORK\fps\out\%s.json" % sys.argv[1]))
f = np.array(d["f"])
for fx in map(float, sys.argv[2:] or ["14.25"]):
    i = np.argmin(abs(f - fx))
    print("f =", f[i])
    for k, v in d.items():
        if k.startswith("S"):
            z = complex(*v[i])
            print("  %-12s %7.2f dB %7.1f deg" % (k, 20 * np.log10(abs(z) + 1e-15), np.degrees(np.angle(z))))
