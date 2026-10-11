# -*- coding: utf-8 -*-
"""w4.0_lr71 showed FOUR modes (922/1790/2148/2393). Pull the 2148 one down to ~1950."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=71, alpha_return=44,
             L_ground_h=6, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=4.0)
    p.update(kw)
    z_sh = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z_sh + 3.0), 1)
    return (name, p)
CASES = [
    case("M_base71"),
    case("M_w38",       w_arm=3.8),
    case("M_w42",       w_arm=4.2),
    case("M_lr705",     L_return=70.5),
    case("M_lr715",     L_return=71.5),
    case("M_ar42",      alpha_return=42),
    case("M_ar46",      alpha_return=46),
    case("M_gh5",       L_ground_h=5),
    case("M_gh7",       L_ground_h=7),
    case("M_w42_ar46",  w_arm=4.2, alpha_return=46),
    case("M_w38_gh7",   w_arm=3.8, L_ground_h=7),
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep12"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
