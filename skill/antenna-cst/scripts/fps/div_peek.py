import sys

import numpy as np

import cst.results as cr

m3 = cr.ProjectFile(sys.argv[1], allow_interactive=True).get_3d()


def g(n):
    tp = "1D Results\\S-Parameters\\" + n
    for r in sorted(m3.get_run_ids(tp), reverse=True):
        it = m3.get_result_item(tp, run_id=r)
        if np.abs(np.array(it.get_ydata())).max() > 0:
            break
    return np.array(it.get_xdata()), np.array(it.get_ydata())


f, s11 = g("S1,1")
_, s21 = g("S2,1")
_, s31 = g("S3,1")
for q in np.arange(12.5, 16.01, 0.25):
    i = np.argmin(abs(f - q))
    print("%.2f  S11 %6.1f  S21 %6.2f  S31 %6.2f" % (f[i], 20 * np.log10(abs(s11[i])), 20 * np.log10(abs(s21[i])),
                                                 20 * np.log10(abs(s31[i]))))
