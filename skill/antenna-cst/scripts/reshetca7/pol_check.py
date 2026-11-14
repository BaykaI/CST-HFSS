# -*- coding: utf-8 -*-
"""Угол поляризации каждого порта по полю в направлении нормали (должен быть ~90°, E ∥ y)."""
import sys
import numpy as np
from synth import Array, PHr
A = Array(sys.argv[1])
ang = []
for n in range(A.N):
    Et, Ep = A.E["34"][0][n], A.E["34"][1][n]
    ey = abs(Et[0, 0] * np.sin(PHr[0, 0]) + Ep[0, 0] * np.cos(PHr[0, 0]))
    ex = abs(Et[0, 0] * np.cos(PHr[0, 0]) - Ep[0, 0] * np.sin(PHr[0, 0]))
    ang.append(np.degrees(np.arctan2(ey, ex)))
print("%s: угол поляризации портов %.0f…%.0f°" % (sys.argv[1], min(ang), max(ang)))
sys.exit(0 if min(ang) > 80 else 1)
