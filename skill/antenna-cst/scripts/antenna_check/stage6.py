# -*- coding: utf-8 -*-
"""Board is now a free parameter: open up the feasible region and hunt 1710-1990."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2

def case(name, W_sub, W_top, H_total, L_return, alpha_return=44, L_ground_h=6,
         gap_cpw=0.9, L_arm=34, alpha_arm=35):
    """L_feed must clear the return shoulder, or the copper regions touch."""
    z_sh = L_return * math.cos(math.radians(alpha_return))
    L_feed = max(49.0, z_sh + 3.0)
    return (name, dict(W_sub=W_sub, W_top=W_top, H_total=H_total, L_return=L_return,
                       alpha_return=alpha_return, L_ground_h=L_ground_h, gap_cpw=gap_cpw,
                       L_arm=L_arm, alpha_arm=alpha_arm, L_feed=round(L_feed, 1)))

CASES = []
for lr in (65, 72, 78, 84, 90):
    CASES.append(case("big_lr%d" % lr, 120, 95, 95, lr))
for h in (85, 105):
    CASES.append(case("big_h%d_lr78" % h, 120, 95, h, 78))
for wt in (80, 110):
    CASES.append(case("big_wt%d_lr78" % wt, 120, wt, 95, 78))
CASES.append(case("big_lr78_arm28", 120, 95, 95, 78, L_arm=28))
CASES.append(case("big_lr78_arm40", 120, 95, 95, 78, L_arm=40))

OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep6"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
