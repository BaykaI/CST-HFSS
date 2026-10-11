import json
import sys

import numpy as np

for t in sys.argv[1:]:
    d = json.load(open(r"C:\WORK\fps\out\%s.json" % t))
    f = np.array(d["f"])
    s = np.array([complex(*z) for z in d["S1(1),1(1)"]])
    x = np.array([complex(*z) for z in d["S2(2),1(1)"]])
    fs = np.arange(13.0, 15.51, 0.25)
    idx = [np.argmin(abs(f - q)) for q in fs]
    print(t, "S11:", " ".join("%.1f" % (20 * np.log10(abs(s[i]))) for i in idx))
    print(t, "Xp :", " ".join("%.1f" % (20 * np.log10(abs(x[i]) + 1e-12)) for i in idx))
print("f  :", " ".join("%.2f" % q for q in np.arange(13.0, 15.51, 0.25)))
