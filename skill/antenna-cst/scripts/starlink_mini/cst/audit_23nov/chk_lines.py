# -*- coding: utf-8 -*-
"""Активные отражения отдельных линий пары при противофазном возбуждении: Г1 = S11 - S12, Г2 = S22 - S21; S_eff11 = (Г1 + Г2)/2."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
for tag in sys.argv[1:]:
    z, m = post.load(tag); f = z["f"]
    g = lambda a, b: post.g(z, a, b)
    band = ((f >= 10.7) & (f <= 12.7)) | ((f >= 14.0) & (f <= 14.5))
    for nm, (p, q) in (("A", (1, 2)), ("B", (3, 4))):
        G1 = g(p, p) - g(p, q); G2 = g(q, q) - g(q, p); Ge = (G1 + G2) / 2
        print("%s θ=%g φ=%g, пара %s: max|Г1 - Г2| в полосах %.4f; max|Г1| %.3f, max|Г2| %.3f, max|S_eff| %.3f; K линий %.2f и %.2f, K по S_eff %.2f" % (
            tag, m["params"]["theta"], m["params"]["phi"], nm, np.abs(G1 - G2)[band].max(), np.abs(G1)[band].max(), np.abs(G2)[band].max(),
            np.abs(Ge)[band].max(), post.vs(G1)[band].max(), post.vs(G2)[band].max(), post.vs(Ge)[band].max()))
