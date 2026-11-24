# -*- coding: utf-8 -*-
"""Потери линии питания: проводниковые (правило приращения индуктивности Уилера) и диэлектрические."""
import math
import sys
import time

sys.dont_write_bytecode = True
from a7_z0 import z0, ETA0

t0 = time.time()
eps, tand, t = 3.66, 0.0037, 0.018
sigma = 5.8e7
for f in (11.7, 12.6, 14.25):
    rs = math.sqrt(math.pi * f * 1e9 * 4e-7 * math.pi / sigma)
    lam0 = 299.792458 / f                                    # мм
    ad = math.pi * math.sqrt(eps) * tand / lam0 * 8.686      # дБ/мм
    print("f = %.2f ГГц: Rs = %.4f Ом/кв, диэлектрические потери %.4f дБ/мм" % (f, rs, ad))
    for name, w, gu, gd in (("w = 0,18 (40,6 Ом), зазор 0,082, внутри резонатора", 0.18, 0.082, 0.682),
                            ("w = 0,18, зазор 0,082, вне резонатора (L3)", 0.18, 0.082, 0.332),
                            ("w = 0,053 (68 Ом), зазор 0,082, вне резонатора", 0.053, 0.082, 0.332),
                            ("w = 0,118 (50 Ом), зазор 0,082, внутри резонатора", 0.118, 0.082, 0.682)):
        d = 0.002
        zp = z0(w - 2 * d, t - 2 * d, gu + 2 * d, gd + 2 * d, eps, 0.0005)[0]
        zm = z0(w + 2 * d, t + 2 * d, gu - 2 * d, gd - 2 * d, eps, 0.0005)[0]
        zc = z0(w, t, gu, gd, eps, 0.0005)[0]
        dzdn = (zp - zm) / (2 * d * 1e-3)                    # Ом/м
        ac = rs * math.sqrt(eps) / (2 * zc * ETA0) * dzdn     # Нп/м
        ac_db = ac * 8.686 / 1000                            # дБ/мм
        lam_g = lam0 / math.sqrt(eps)
        print("   %-52s Z0 %.1f Ом: проводниковые %.4f дБ/мм (гладкая медь), всего %.4f дБ/мм; на длину волны в линии (%.2f мм) %.2f дБ" % (
            name, zc, ac_db, ac_db + ad, lam_g, (ac_db + ad) * lam_g))
print("время %.1f с" % (time.time() - t0))
