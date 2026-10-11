# -*- coding: utf-8 -*-
"""Decouple the angle from the feed: hold the shoulder height fixed, vary only alpha_return.

Lowering alpha_return raises z_shoulder, which forces L_feed up, which drags the LOW
resonance down and wrecks that band. Holding L_return*cos(alpha) constant removes that
confound and isolates what the angle alone does.
"""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
Z_SH = 71.0 * math.cos(math.radians(42))   # 52.75 mm - the shoulder height of the new leader
def case(name, alpha, **kw):
    lr = Z_SH / math.cos(math.radians(alpha))
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=round(lr, 1), alpha_return=alpha,
             L_ground_h=7, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=4.2)
    p.update(kw)
    z = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z + 3.0), 1)
    return (name, p)
CASES = [
    case("K_a42", 42),
    case("K_a40", 40),
    case("K_a38", 38),
    case("K_a36", 36),
    case("K_a34", 34),
    case("K_a38_gh6", 38, L_ground_h=6),
    case("K_a36_gh6", 36, L_ground_h=6),
    case("K_a38_w44", 38, w_arm=4.4),
    case("K_a40_gh6", 40, L_ground_h=6),
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep14"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
