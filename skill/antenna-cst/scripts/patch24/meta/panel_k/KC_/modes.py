# -*- coding: utf-8 -*-
"""Поля диагональных мод в зените по отдельности: модуль (дБ отн. общего максимума опорного) и фаза (за вычетом общей задержки)."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from mine_all import uv
ref = None
for tag in sys.argv[1:]:
    ff, E1, E2 = uv(tag)
    if ref is None:
        ref = (E1, E2, np.abs(np.concatenate([E1, E2])).max())
    # общая задержка: фаза опорного (первого) расчёта, среднее двух мод
    p0 = np.unwrap(np.angle(ref[0] * ref[1])) / 2
    print(tag)
    print("  f       ", " ".join("%6.0f" % (q * 1e3) for q in ff))
    for nm, E in (("d1", E1), ("d2", E2)):
        print("  |%s| дБ " % nm, " ".join("%6.1f" % v for v in 20 * np.log10(np.abs(E) / ref[2])))
        print("  ф %s    " % nm, " ".join("%6.0f" % v for v in np.rad2deg(np.unwrap(np.angle(E * np.exp(-1j * p0))))))
