# -*- coding: utf-8 -*-
"""Worst point is always the 1990 MHz edge: push the upper mode up, aim for one wide mode."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=72, alpha_return=44,
             L_ground_h=6, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=4.6)
    p.update(kw)
    z_sh = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z_sh + 3.0), 1)
    return (name, p)
CASES = [
    case("P_w46_lr70",        L_return=70),
    case("Q_w46_lr69",        L_return=69),
    case("R_w47_lr71",        w_arm=4.7, L_return=71),
    case("S_w48_lr70",        w_arm=4.8, L_return=70),
    case("T_w49_lr70",        w_arm=4.9, L_return=70),
    case("U_w46_gh8",         L_ground_h=8),
    case("V_w46_lr70_arm36",  L_return=70, L_arm=36),
    case("W_w48_lr69",        w_arm=4.8, L_return=69),
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep11"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
