# -*- coding: utf-8 -*-
"""Синфазная составляющая пары: излучает ли она, куда уходит её мощность; преобразование разностной в синфазную при скане."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
r2 = np.sqrt(2)
vA = np.array([1, -1, 0, 0]) / r2; vB = np.array([0, 0, 1, -1]) / r2
cA = np.array([1, 1, 0, 0]) / r2; cB = np.array([0, 0, 1, 1]) / r2
for tag in sys.argv[1:]:
    z, m = post.load(tag); f = z["f"]
    S = np.array([[post.g(z, i + 1, j + 1) for j in range(4)] for i in range(4)]).transpose(2, 0, 1)
    T = np.array([[post.fl(z, mm, j + 1) for j in range(4)] for mm in (1, 2)]).transpose(2, 0, 1)
    band = ((f >= 10.7) & (f <= 12.7)) | ((f >= 14.0) & (f <= 14.5))
    print(tag, "θ=%g φ=%g" % (m["params"]["theta"], m["params"]["phi"]))
    for nm, a in (("разностная A", vA), ("синфазная A", cA), ("разностная B", vB), ("синфазная B", cB)):
        b = S @ a; rad = (np.abs(T @ a) ** 2).sum(axis=1)
        print("   %-13s: излучено %.3f..%.3f; отражено всего %.3f..%.3f; в свою моду %.3f..%.3f; в синфазные %.4f..%.4f; в разностные %.4f..%.4f" % (
            nm, rad[band].min(), rad[band].max(), (np.abs(b) ** 2).sum(axis=1)[band].min(), (np.abs(b) ** 2).sum(axis=1)[band].max(),
            (np.abs(b @ a) ** 2)[band].min(), (np.abs(b @ a) ** 2)[band].max(),
            (np.abs(b @ cA) ** 2 + np.abs(b @ cB) ** 2)[band].min(), (np.abs(b @ cA) ** 2 + np.abs(b @ cB) ** 2)[band].max(),
            (np.abs(b @ vA) ** 2 + np.abs(b @ vB) ** 2)[band].min(), (np.abs(b @ vA) ** 2 + np.abs(b @ vB) ** 2)[band].max()))
