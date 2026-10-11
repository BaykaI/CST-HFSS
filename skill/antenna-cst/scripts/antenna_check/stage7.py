# -*- coding: utf-8 -*-
"""Refine around big_lr72 - the first variant that beats the baseline."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2

def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=72, alpha_return=44,
             L_ground_h=6, gap_cpw=0.9, L_arm=34, alpha_arm=35)
    p.update(kw)
    z_sh = p["L_return"] * math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z_sh + 3.0), 1)
    return (name, p)

CASES = [case("anchor72")]
for lr in (69, 70, 74, 76):
    CASES.append(case("lr%g" % lr, L_return=lr))
for wa in (1.6, 2.0, 2.6):
    CASES.append(case("warm%g" % wa, w_arm=wa))
for lc in (5, 12):
    CASES.append(case("cross%g" % lc, L_cross=lc))
for ar in (40, 48):
    CASES.append(case("ar%g" % ar, alpha_return=ar))
CASES.append(case("wt110", W_top=110))

OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep7"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
