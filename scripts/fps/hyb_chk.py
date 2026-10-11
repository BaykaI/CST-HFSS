import json
import sys

import numpy as np

for tag in sys.argv[1:]:
    d = json.load(open(r"C:\WORK\fps\out\%s_full.json" % tag))
    f = np.array(d["f"])
    g = lambda k: np.array([complex(*z) for z in d[k]])
    s21, s31, s24, s34 = g("S2,1"), g("S3,1"), g("S2,4"), g("S3,4")
    for q in (13.5, 13.875, 14.25, 14.625, 15.0):
        i = int(np.argmin(abs(f - q)))
        print("%s %.3f: |S21| %.2f |S31| %.2f дБ, фаза S31-S21 %.1f°, S34-S24 %.1f°, S24-S21 %.1f°" % (
            tag, f[i], 20 * np.log10(abs(s21[i])), 20 * np.log10(abs(s31[i])),
            np.degrees(np.angle(s31[i] / s21[i])), np.degrees(np.angle(s34[i] / s24[i])),
            np.degrees(np.angle(s24[i] / s21[i]))))
