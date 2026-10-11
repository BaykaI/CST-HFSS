# -*- coding: utf-8 -*-
"""L_feed as a FREE parameter - it was slaved to a clearance rule for 112 runs.

Guard limit: feed_gap + L_feed - w_arm/2 > L_return*cos(alpha_return) + w_gnd/2
gives L_feed > 55.35 for this configuration, so the sweep starts just above it.
"""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
CASES = [("F%.1f" % v, dict(L_feed=v)) for v in
         (55.5, 56.0, 56.5, 57.0, 57.4, 58.0, 59.0, 60.0, 62.0, 64.0, 67.0, 70.0)]
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep18"), nworkers=4)
