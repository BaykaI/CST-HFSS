# -*- coding: utf-8 -*-
"""Local search around ret65_a44_gh6: strengthen the new 1884 MHz mode."""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
C = dict(L_return=65.5, alpha_return=44, L_ground_h=6)
CASES = [("anchor", dict(C))]
for lr in (62, 64, 67, 69):
    CASES.append(("lr%g" % lr, {**C, "L_return": lr}))
for ar in (38, 41, 47, 50):
    CASES.append(("ar%g" % ar, {**C, "alpha_return": ar}))
for gh in (8, 10, 13):
    CASES.append(("gh%g" % gh, {**C, "L_ground_h": gh}))
for gc in (0.35, 0.9, 1.4):
    CASES.append(("gap%g" % gc, {**C, "gap_cpw": gc}))
for wg in (1.2, 3.0):
    CASES.append(("wgnd%g" % wg, {**C, "w_gnd": wg}))
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep4"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
