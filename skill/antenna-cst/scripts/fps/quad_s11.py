import json
import sys

import numpy as np

d = json.load(open(r"C:\WORK\fps\out\%s.json" % (sys.argv[1] if len(sys.argv) > 1 else "quadF")))
f = np.array(d["f"])
s11 = np.array([complex(*z) for z in d["S1,1"]])
tot = sum(np.abs(np.array([complex(*z) for z in d["S%d,1" % (2 + p)]])) ** 2 for p in range(16))
for q in np.arange(13.3, 15.21, 0.1):
    i = int(np.argmin(abs(f - q)))
    print("%.2f  S11 %6.1f дБ  на выходы %6.2f дБ" % (f[i], 20 * np.log10(abs(s11[i])), 10 * np.log10(tot[i])))
band = (f >= 13.5) & (f <= 15)
i = int(np.argmax(np.abs(s11) * band))
print("максимум S11 %.1f дБ на %.3f ГГц" % (20 * np.log10(abs(s11[i])), f[i]))
