# -*- coding: utf-8 -*-
"""Электростатическая ёмкость перемычки C_j(r_jr) при зазоре окна 0,3 (estat.py ветки S1), таблица."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import estat  # noqa: E402

if __name__ == "__main__":
    rr = [float(x) for x in sys.argv[1:]] or [0.70, 0.881, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.4, 2.8, 3.2]
    c0 = None
    for r in rr:
        c = estat.cj(r_p=0.4, r_a=r, r_b=r + 0.3, h=0.01)
        if c0 is None:
            c0 = c
        print("r_jr %.3f: C_j %.4f пФ (x%.3f)" % (r, c, c / c0), flush=True)
