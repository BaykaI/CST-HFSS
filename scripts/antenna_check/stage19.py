# -*- coding: utf-8 -*-
"""2D grid around the four-mode point: L_feed x alpha_return.

alpha_return sets the shoulder height, which sets how low L_feed may go before the
copper-touch guard trips - so the two are coupled and must be searched together.
"""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
CASES = []
for ar in (42, 43, 44):
    for lf in (54.5, 55.0, 55.5, 55.8, 56.0, 56.3):
        CASES.append(("G_a%d_f%.1f" % (ar, lf), dict(alpha_return=ar, L_feed=lf)))
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep19"), nworkers=4)
