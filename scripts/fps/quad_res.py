import json

import numpy as np

d = json.load(open(r"C:\WORK\fps\out\quadF.json"))
f = np.array(d["f"])
i0 = int(np.argmin(abs(f - 14.026)))
i1 = int(np.argmin(abs(f - 13.9)))
print("выход (rx,ry): |S| на 13.9 и 14.026 ГГц, дБ, разница")
for p in range(16):
    s = np.array([complex(*z) for z in d["S%d,1" % (2 + p)]])
    a, b = 20 * np.log10(abs(s[i1])), 20 * np.log10(abs(s[i0]))
    print("  (%d,%d): %6.2f  %6.2f  %+5.2f" % (p // 4, p % 4, a, b, b - a))
s11 = np.array([complex(*z) for z in d["S1,1"]])
k = np.where(20 * np.log10(np.abs(s11)) > -15)[0]
print("полоса резонанса (S11 > -15 дБ): %.3f..%.3f ГГц" % (f[k].min(), f[k].max()))
