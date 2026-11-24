# -*- coding: utf-8 -*-
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
for tag in sys.argv[1:]:
    z, m = post.load(tag)
    f = z["f"]
    rx = (f >= 10.7) & (f <= 12.7); tx = (f >= 14.0) & (f <= 14.5)
    print(tag, "точек приём %d (%.15g..%.15g), передача %d (%.15g..%.15g); шаг %.6f; n=%d" % (
        rx.sum(), f[rx][0], f[rx][-1], tx.sum(), f[tx][0], f[tx][-1], np.diff(f).mean(), len(f)))
    for fe in (10.7, 12.7, 14.0, 14.5):
        i = np.argmin(abs(f - fe))
        print("   ближайший к %.1f: %.17g  в маске: %s" % (fe, f[i], bool((rx | tx)[i])))
    print("   подвыборка [::4] приём: последний %.4f, передача: последний %.4f" % (f[rx][::4][-1], f[tx][::4][-1]))
