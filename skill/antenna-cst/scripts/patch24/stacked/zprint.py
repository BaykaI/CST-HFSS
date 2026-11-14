import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core
for fn in sys.argv[1:]:
    d = np.load(fn)
    f, s = d["f"], d["s11"]
    z = core.ZC * (1 + s) / (1 - s)
    H = d["pEt"][0]
    print(fn)
    print("  " + " ".join("%.2f:%.0f%+.0fj|%.1f" % (f[k], z[k].real, z[k].imag, abs(np.interp(f[k], d["fp"], abs(H))))
                          for k in range(0, len(f), 20) if 2.0 <= f[k] <= 2.8))
