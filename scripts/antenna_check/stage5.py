# -*- coding: utf-8 -*-
"""Push the coupling further; compensate the foot limit by trimming L_ground_h."""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
A = dict(L_return=65.5, alpha_return=44, L_ground_h=6)
CASES = [
    ("gap09_gh4",  {**A, "gap_cpw": 0.9, "L_ground_h": 4}),
    ("gap11_gh4",  {**A, "gap_cpw": 1.1, "L_ground_h": 4}),
    ("gap13_gh3",  {**A, "gap_cpw": 1.3, "L_ground_h": 3}),
    ("gap09_fg03", {**A, "gap_cpw": 0.9, "feed_gap": 0.3}),
    ("gap09_fg10", {**A, "gap_cpw": 0.9, "feed_gap": 1.0}),
    ("gap09_warm08", {**A, "gap_cpw": 0.9, "w_arm": 0.8}),
    ("gap09_warm20", {**A, "gap_cpw": 0.9, "w_arm": 2.0}),
    ("gap09_cross5",  {**A, "gap_cpw": 0.9, "L_cross": 5}),
    ("gap09_cross12", {**A, "gap_cpw": 0.9, "L_cross": 12}),
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep5"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
