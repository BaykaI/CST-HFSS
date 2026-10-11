# -*- coding: utf-8 -*-
"""Combine the separated levers: L_arm/gap for the low band, w_arm for the high one."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=72, alpha_return=44,
             L_ground_h=6, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=4.3)
    p.update(kw)
    z_sh = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z_sh + 3.0), 1)
    return (name, p)
CASES = [
    case("A_arm38",          L_arm=38),
    case("B_arm38_gap07",    L_arm=38, gap_cpw=0.7),
    case("C_arm38_lr73",     L_arm=38, L_return=73),
    case("D_arm38_w46",      L_arm=38, w_arm=4.6),
    case("E_arm42",          L_arm=42),
    case("F_arm38_gap07_lr73", L_arm=38, gap_cpw=0.7, L_return=73),
    case("G_w45_arm38_gap08", L_arm=38, w_arm=4.5, gap_cpw=0.8),
    case("H_arm36_gap07",    L_arm=36, gap_cpw=0.7),
    case("I_arm38_cross65",  L_arm=38, L_cross=6.5),
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep10"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
