# -*- coding: utf-8 -*-
"""alpha_return pulled mode 3 from 2148 down to 2076. Push that lever toward 1990."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=71, alpha_return=42,
             L_ground_h=7, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=4.2)
    p.update(kw)
    z_sh = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z_sh + 3.0), 1)
    return (name, p)
CASES = [
    case("N_ar42"),
    case("N_ar40",       alpha_return=40),
    case("N_ar38",       alpha_return=38),
    case("N_ar36",       alpha_return=36),
    case("N_ar34",       alpha_return=34),
    case("N_ar38_w40",   alpha_return=38, w_arm=4.0),
    case("N_ar38_lr73",  alpha_return=38, L_return=73),
    case("N_ar36_lr73",  alpha_return=36, L_return=73),
    case("N_ar38_gh6",   alpha_return=38, L_ground_h=6),
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep13"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
