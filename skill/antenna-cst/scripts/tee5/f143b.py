# -*- coding: utf-8 -*-
"""Перенос на 14,3 ГГц, локально: сетка по трём коэффициентам подобия.

kc - центральная секция (xV, yV, zV; xV3 = xV),
kH - элементы Н-плеча (xV2, zV2, r1, x1, h1, hs, ls),
kE - элементы Е-плеча (yV3, zV3, x2, z2, h2).
Высоты h1, h2 масштабируются от пола секции y0 = (b - yV)/2."""
import sys
from pathlib import Path
sys.path.insert(0, r"C:\WORK\tee5")
import t5

B = dict(xV=14.884, yV=6.527, zV=34.4, xV2=4.016, zV2=18.633, yV3=7.877, zV3=9.312,
         r1=1.524, h1=2.779, x1=13.638, x2=2.622, z2=6.933, h2=14.496, hs=0.908, ls=3.851)
GROUP = dict(xV="c", yV="c", zV="c", xV2="H", zV2="H", r1="H", x1="H", hs="H", ls="H",
             yV3="E", zV3="E", x2="E", z2="E")


def scaled(kc, kH, kE):
    k = dict(c=kc, H=kH, E=kE)
    p = {n: round(B[n] * k[g], 4) for n, g in GROUP.items()}
    y0_old = (8 - B["yV"]) / 2
    y0_new = (8 - p["yV"]) / 2
    p["h1"] = round(y0_new + (B["h1"] - y0_old) * kH, 4)
    p["h2"] = round(y0_new + (B["h2"] - y0_old) * kE, 4)
    return p


t5.SRC = Path(r"C:\WORK\tee5\tee5_final.cst")
t5.MESH_STEPS = 20
t5.BAND = (13.9, 14.7)
t5.BASE = dict(Lg=10, xV3="xV", f_min=13.3, f_max=15.3)

CASES = []
for kc in (0.972, 0.979):
    for kH in (0.972, 0.979):
        for kE in (0.935, 0.945, 0.955, 0.965):
            CASES.append(("c%.3f_H%.3f_E%.3f" % (kc, kH, kE), scaled(kc, kH, kE)))

if __name__ == "__main__":
    t5.run(CASES, "f143b", "g1")
